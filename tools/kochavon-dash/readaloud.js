/* ================= ReadAloud: answer a gate by reading a Hebrew word aloud =================
 *
 * Self-contained, no build step. Paste inside a <script> (not type=module).
 * Defines window.ReadAloud = { supported, enable, listen, stop, status, ... }.
 *
 * PRIVACY: where the child's voice goes (same two listeners as Rotem's Sky Letters)
 *   - Whisper, running in the browser (transformers.js in a Web Worker): ON THE DEVICE.
 *     Only the model files are downloaded (from cdn.jsdelivr.net and huggingface.co, then
 *     cached by the browser). No audio leaves the device on this path.
 *   - Chrome's built-in speech service (window.SpeechRecognition / webkitSpeechRecognition):
 *     SENDS AUDIO TO GOOGLE (in Safari, the same API sends audio to Apple). It is only
 *     started while a gate is listening (plus a short grace period, CFG.keepBrowserMs), and
 *     it can be switched off with ReadAloud.config.browser = false before enable().
 *
 * How it decides (mirrors Rotem):
 *   1. A level meter on the microphone finds where speech starts and stops and cuts the clip.
 *   2. Whisper (multilingual whisper-tiny, <|he|> prefix) does not transcribe freely: it
 *      scores how likely each of the three words on the gate is for the clip, so it can only
 *      ever pick one of them. It fires only if the best word wins clearly.
 *   3. Chrome's listener runs alongside; its transcript is matched to the three words
 *      (nikud stripped, final letters normalised, punctuation ignored, edit distance).
 *      While Whisper is ready, Chrome's listener only fires on an exact word (as in Rotem).
 *
 * CPU: nothing runs between gates. The microphone stream stays open (so the browser doesn't
 * ask again), but the audio tap is disconnected and the Whisper worker is idle until listen().
 *
 * Never throws: every public method catches its own errors, sets status = 'error' when nothing
 * can listen any more, and returns false, so the game falls back to tapping / swiping.
 */
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.ReadAloud) return;

  var CFG = {
    lang: 'he-IL',
    browser: true,                 // use Chrome's speech service too (sends audio to Google)
    whisper: 'auto',               // 'auto': WebGPU fp32 if available, else WASM q8 (as Rotem); 'wasm': q8 only (smaller download); 'off'
    model: 'Xenova/whisper-tiny',  // the multilingual model Rotem uses for Hebrew
    keepBrowserMs: 6000,           // keep Chrome's listener open this long after stop(), so back-to-back gates don't restart it
    // Whisper judging (log-likelihood, 0 = certain). Rotem: clear answers -4..-11, noise below -14.
    noise: -14,                    // best word below this: it wasn't speech
    whisperFloor: -11,             // best word must score above this to fire
    whisperGap: 3,                 // ...and beat the runner-up by this much
    // Text judging (Chrome's transcript)
    minSim: 0.75,                  // best word must be at least this similar (1 = exact)
    margin: 0.2,                   // ...and this much more similar than the runner-up
    debug: false
  };

  var TRANSFORMERS_URL = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.0.2';   // same pin as Rotem

  /* ---------------- Hebrew normalisation and matching (pure, testable) ---------------- */
  var FINALS = { 'ך': 'כ', 'ם': 'מ', 'ן': 'נ', 'ף': 'פ', 'ץ': 'צ' };   // ך→כ ם→מ ן→נ ף→פ ץ→צ
  // letters that sound the same; only used to refuse gates whose options can't be told apart by ear
  var SOUND = { 'ט': 'ת', 'ק': 'כ', 'ח': 'כ', 'ע': 'א', 'ה': 'א', 'ב': 'ו' };   // ט→ת ק→כ ח→כ ע→א ה→א ב→ו

  // strip nikud and cantillation, normalise final letters, keep only Hebrew letters and single spaces
  function norm(t) {
    return String(t == null ? '' : t)
      .replace(/[־׳״\-_/]/g, ' ')                       // maqaf, geresh, gershayim, hyphen: word breaks
      .replace(/[֑-ׇ]/g, '')                                  // nikud and te'amim
      .replace(/[ךםןףץ]/g, function (c) { return FINALS[c]; })
      .replace(/[^א-ת]+/g, ' ')
      .trim();
  }
  // how it sounds: also merges letters kids (and recognisers) confuse. ש with a sin dot sounds like ס.
  function soundKey(t) {
    var s = String(t == null ? '' : t).replace(/ש[֑-׀׃-ׇ]*ׂ/g, 'ס');
    return norm(s).replace(/[טקחעהב]/g, function (c) { return SOUND[c]; }).replace(/ /g, '');
  }
  function lev(a, b) {
    if (a === b) return 0;
    var m = a.length, n = b.length; if (!m) return n; if (!n) return m;
    var prev = new Array(n + 1), cur = new Array(n + 1), i, j;
    for (j = 0; j <= n; j++) prev[j] = j;
    for (i = 1; i <= m; i++) {
      cur[0] = i;
      for (j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1));
      var t = prev; prev = cur; cur = t;
    }
    return prev[n];
  }
  function sim(a, b) { return a === b ? 1 : 1 - lev(a, b) / Math.max(a.length, b.length, 1); }
  var PREFIX = /^[והשבלמכ]/;   // ו ה ש ב ל מ כ: one-letter prefixes a recogniser may glue on

  // How well one heard text fits one option (both already normalised). Looks at every run of
  // heard words as long as the option, joined and spaced, and with a glued-on prefix letter.
  function fit(heard, opt) {
    if (!heard || !opt) return 0;
    var hw = heard.split(' '), k = opt.split(' ').length, ow = opt.replace(/ /g, ''), best = 0;
    for (var len = Math.max(1, k - 1); len <= k + 1; len++) {
      for (var i = 0; i + len <= hw.length; i++) {
        var piece = hw.slice(i, i + len).join('');
        var s = sim(piece, ow);
        if (s < 1 && PREFIX.test(piece) && piece.length > 2) s = Math.max(s, sim(piece.slice(1), ow) - 0.05);
        if (len !== k) s -= 0.05;
        if (s > best) best = s;
      }
    }
    return best;
  }

  /**
   * Decide which option was read. alts: transcript string or array of alternatives (best first).
   * Returns {index, scores, reason}; index is -1 unless one option is clearly the best.
   * opts.exactOnly: only an exact word counts (used for interim results, and while Whisper is on).
   */
  function match(alts, words, opts) {
    opts = opts || {};
    var minSim = opts.minSim != null ? opts.minSim : CFG.minSim, margin = opts.margin != null ? opts.margin : CFG.margin;
    if (!Array.isArray(alts)) alts = [alts];
    var ow = words.map(norm), keys = words.map(soundKey);
    var scores = ow.map(function (o) {
      var b = 0;
      alts.forEach(function (a, j) { var s = fit(norm(a), o) - 0.02 * j; if (s > b) b = s; });   // later alternatives count a little less
      return Math.max(0, +b.toFixed(3));
    });
    var order = scores.map(function (s, i) { return i; }).sort(function (a, b) { return scores[b] - scores[a]; });
    var top = order[0], second = order[1];
    var res = { index: -1, scores: scores, reason: '' };
    if (!ow[top]) { res.reason = 'no hebrew'; return res; }
    var best = scores[top], next = second == null ? 0 : scores[second];
    if (opts.exactOnly && best < 0.98) { res.reason = 'not exact'; return res; }
    if (best < minSim) { res.reason = 'too far'; return res; }
    if (best - next < margin) { res.reason = 'tie'; return res; }
    // the same spelling twice, or options that sound alike (טלפון/תלפון): reading can't tell them apart
    for (var i = 0; i < ow.length; i++) if (i !== top && (ow[i] === ow[top] || keys[i] === keys[top])) { res.reason = 'sounds alike'; return res; }
    res.index = top; res.reason = best >= 0.98 ? 'exact' : 'near';
    return res;
  }

  // Can the three options be told apart by ear at all? (spelling gates: no)
  function distinguishable(words) {
    if (!Array.isArray(words) || words.length < 2) return false;
    var ks = words.map(soundKey);
    for (var i = 0; i < ks.length; i++) {
      if (!ks[i]) return false;
      for (var j = i + 1; j < ks.length; j++) if (ks[i] === ks[j]) return false;
    }
    return true;
  }

  /* ---------------- state ---------------- */
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  var RA = {
    status: 'off', progress: 0, lastError: '', config: CFG,
    onstatus: null,                     // optional: function(status, detail) for a settings label
    _norm: norm, _soundKey: soundKey, _match: match, _distinguishable: distinguishable
  };
  var cur = null;                       // {words, onMatch, onHeard, done, id}
  var gateId = 0;
  function log() { if (CFG.debug) try { console.info.apply(console, ['ReadAloud:'].concat([].slice.call(arguments))); } catch (e) {} }
  function setStatus(s, detail) {
    if (RA.status === s && !detail) return;
    RA.status = s;
    if (typeof RA.onstatus === 'function') try { RA.onstatus(s, detail); } catch (e) { log('onstatus threw', e); }
  }
  function usable() { return whisperReady() || (rec && !micBlocked); }
  function settle() {                   // status after a change, when not listening
    if (cur && !cur.done) return setStatus('listening');
    if (usable()) return setStatus('ready');
    if (wh.state === 'loading') return setStatus('loading');
    setStatus(enabled ? 'error' : 'off');
  }
  function fail(why, e) {
    RA.lastError = why + (e ? ': ' + (e && e.message || e) : '');
    try { console.warn('ReadAloud:', RA.lastError); } catch (x) {}
    settle();
  }
  function fire(i, source, detail) {
    if (!cur || cur.done) return;
    var c = cur; c.done = true;
    log('match', c.words[i], source, detail);
    stopInternal(); settle();
    try { c.onMatch(i, {source: source, detail: detail}); } catch (e) { try { console.warn('ReadAloud: onMatch threw', e); } catch (x) {} }
  }
  function heard(text, info) {
    if (!cur || cur.done || typeof cur.onHeard !== 'function') return;
    try { cur.onHeard(text, info); } catch (e) { log('onHeard threw', e); }
  }

  /* ---------------- microphone, level meter and tape (only connected while listening) ---------------- */
  var enabled = false, actx = null, stream = null, srcNode = null, proc = null, mute = null, tapOn = false;
  var tape = { buf: null, rate: 48000, pos: 0 };
  var vox = { floor: 0.05, on: false, onSince: 0, quietSince: 0, startPos: 0 };
  function buildTap() {
    if (!actx) actx = new (window.AudioContext || window.webkitAudioContext)();
    srcNode = actx.createMediaStreamSource(stream);
    tape.rate = actx.sampleRate; tape.buf = new Float32Array(Math.round(actx.sampleRate * 6));
    proc = actx.createScriptProcessor(2048, 1, 1);
    proc.onaudioprocess = onAudio;
    mute = actx.createGain(); mute.gain.value = 0;
    mute.connect(actx.destination);
  }
  function tapStart() {
    if (!srcNode || tapOn) return;
    try {
      if (actx.state === 'suspended') actx.resume();
      tape.pos = 0; tape.buf.fill(0); vox.on = false; vox.floor = 0.05;
      srcNode.connect(proc); proc.connect(mute); tapOn = true;
    } catch (e) { log('tap start', e); }
  }
  function tapStop() {
    if (!tapOn) return;
    tapOn = false;
    try { srcNode.disconnect(proc); } catch (e) {}
    try { proc.disconnect(mute); } catch (e) {}   // a processor left connected keeps firing; unplugged, no audio callbacks run between gates
  }
  function onAudio(e) {
    try {
      if (!tapOn) return;
      var d = e.inputBuffer.getChannelData(0), n = tape.buf.length, s = 0, i;
      for (i = 0; i < d.length; i++) { tape.buf[(tape.pos + i) % n] = d[i]; s += d[i] * d[i]; }
      tape.pos += d.length;
      if (whisperReady()) trackVoice(Math.min(1, Math.sqrt(s / d.length) * 6), performance.now());
    } catch (err) { log('audio', err); }
  }
  // Rotem's voice tracker (it ran per animation frame; here per 2048-sample buffer, about 23 per second)
  function trackVoice(level, now) {
    vox.floor = level < vox.floor ? level : vox.floor + (level - vox.floor) * 0.005;
    var loud = level > Math.max(0.16, vox.floor * 3);
    if (loud) {
      vox.quietSince = 0;
      if (!vox.on) { vox.on = true; vox.onSince = now; vox.startPos = tape.pos; }
      else if (now - vox.onSince > 3200) { vox.on = false; sendClip(vox.startPos); }   // too long: judge what we have
    } else if (vox.on) {
      if (!vox.quietSince) vox.quietSince = now;
      if (now - vox.quietSince > 350) {
        vox.on = false;
        if (vox.quietSince - vox.onSince > 120) sendClip(vox.startPos);   // a real utterance, not a click
      }
    }
  }
  // cut from just before the child started (pre-roll) to now, resampled to the 16 kHz Whisper expects
  function cutClip(fromPos) {
    var n = tape.buf.length, pre = Math.round(tape.rate * 0.3);
    var start = Math.max(0, fromPos - pre, tape.pos - n + 1);
    var len = Math.min(tape.pos - start, Math.round(tape.rate * 3.5));
    start = tape.pos - len;
    var out = new Float32Array(Math.floor(len * 16000 / tape.rate)), step = tape.rate / 16000;
    for (var i = 0; i < out.length; i++) {
      var x = i * step, j = Math.floor(x), f = x - j, a = tape.buf[(start + j) % n], b = tape.buf[(start + j + 1) % n];
      out[i] = a + (b - a) * f;
    }
    return out;
  }

  /* ---------------- Whisper in a worker, on this device (Rotem's scoring worker) ---------------- */
  var WORKER_SRC = [
    "import { AutoProcessor, AutoTokenizer, WhisperForConditionalGeneration, Tensor, cat } from '" + TRANSFORMERS_URL + "';",
    "const models = {};",
    "const progress = p => { if (p.status === 'progress') postMessage({type:'progress', file:p.file, loaded:p.loaded, total:p.total}); };",
    "async function load(name, mode){",
    "  if (models[name]) return models[name];",
    "  const processor = await AutoProcessor.from_pretrained(name, {progress_callback:progress});",
    "  const tokenizer = await AutoTokenizer.from_pretrained(name, {progress_callback:progress});",
    "  let model, device;",
    "  try {",
    "    if (mode === 'wasm' || !navigator.gpu || !(await navigator.gpu.requestAdapter())) throw new Error('no webgpu');",
    "    model = await WhisperForConditionalGeneration.from_pretrained(name, {device:'webgpu', dtype:'fp32', progress_callback:progress});",
    "    device = 'webgpu';",
    "  } catch (e) {",
    "    model = await WhisperForConditionalGeneration.from_pretrained(name, {device:'wasm', dtype:'q8', progress_callback:progress});",
    "    device = 'wasm';",
    "  }",
    "  const special = t => tokenizer.model.tokens_to_ids.get(t);",
    "  models[name] = {processor, tokenizer, model, special, device};",
    "  return models[name];",
    "}",
    // how likely Whisper finds each written-out answer for this clip; it can only pick from the list
    "async function score(name, lang, audio, cands){",
    "  const { processor, tokenizer, model, special } = models[name];",
    "  const EOT = special('<|endoftext|>');",
    "  const prefix = [special('<|startoftranscript|>'), special('<|' + lang + '|>'), special('<|transcribe|>'), special('<|notimestamps|>')];",
    "  const { input_features } = await processor(audio);",
    "  const prep = await model._prepare_encoder_decoder_kwargs_for_generation({",
    "    inputs_tensor:input_features, model_inputs:{input_features}, model_input_name:'input_features', generation_config:{}});",
    "  const seqs = [];",
    "  for (const c of cands) for (const text of c.texts) seqs.push({id:c.id, text, ids:[...prefix, ...tokenizer.encode(text, {add_special_tokens:false}), EOT]});",
    "  const N = seqs.length, T = Math.max(...seqs.map(q => q.ids.length));",
    "  const flat = new BigInt64Array(N*T);",
    "  seqs.forEach((q, i) => { for (let t = 0; t < T; t++) flat[i*T+t] = BigInt(q.ids[t] ?? EOT); });",
    "  const res = await model({ encoder_outputs:cat(Array.from({length:N}, () => prep.encoder_outputs), 0), decoder_input_ids:new Tensor('int64', flat, [N, T]) });",
    "  const V = res.logits.dims[2], L = res.logits.data;",
    "  const best = {};",
    "  seqs.forEach((q, i) => {",
    "    let lp = 0;",
    "    for (let t = prefix.length - 1; t < q.ids.length - 1; t++){",
    "      const o = (i*T + t)*V;",
    "      let max = -Infinity; for (let k = 0; k < V; k++) if (L[o+k] > max) max = L[o+k];",
    "      let sum = 0; for (let k = 0; k < V; k++) sum += Math.exp(L[o+k] - max);",
    "      lp += L[o+q.ids[t+1]] - max - Math.log(sum);",
    "    }",
    "    if (!best[q.id] || lp > best[q.id].lp) best[q.id] = {id:q.id, lp, text:q.text};",
    "  });",
    "  return Object.values(best).sort((a, b) => b.lp - a.lp);",
    "}",
    "let queue = Promise.resolve(), newestClip = 0;",
    "onmessage = e => {",
    "  const m = e.data;",
    "  if (m.type === 'score') newestClip = m.id;",
    "  queue = queue.then(async () => {",
    "    if (m.type === 'score' && m.id < newestClip){ postMessage({type:'skipped', id:m.id}); return; }",
    "    try {",
    "      if (m.type === 'load'){",
    "        const md = await load(m.model, m.mode);",
    // warm up: one pass on half a second of silence compiles the WebGPU shaders / WASM kernels now, not at the first gate
    "        try { await score(m.model, 'he', new Float32Array(8000), [{id:0, texts:[' א']}]); } catch (w) {}",
    "        postMessage({type:'ready', model:m.model, device:md.device});",
    "      }",
    "      if (m.type === 'score'){",
    "        const t0 = performance.now();",
    "        const ranked = await score(m.model, m.lang, m.audio, m.cands);",
    "        postMessage({type:'scores', id:m.id, ranked, ms:Math.round(performance.now() - t0)});",
    "      }",
    "    } catch (err) { postMessage({type:'error', id:m.id, kind:m.type, message:String(err && err.stack || err)}); }",
    "  });",
    "};"
  ].join('\n');

  var wh = { worker: null, state: 'off', files: {}, nextId: 1, pending: {}, device: '' };
  var readyWaiters = [];
  function whisperReady() { return wh.state === 'ready'; }
  function loadWhisper() {
    if (CFG.whisper === 'off' || wh.state === 'loading' || wh.state === 'ready') return;
    if (typeof Worker === 'undefined' || typeof WebAssembly === 'undefined') { wh.state = 'failed'; return; }
    try {
      var url = URL.createObjectURL(new Blob([WORKER_SRC], { type: 'text/javascript' }));
      wh.worker = new Worker(url, { type: 'module' });
    } catch (e) { wh.state = 'failed'; fail('whisper worker', e); return; }
    wh.state = 'loading'; wh.files = {};
    wh.worker.onerror = function (e) { wh.state = 'failed'; flushWaiters(); fail('whisper worker error', e && e.message); };
    wh.worker.onmessage = function (e) {
      try {
        var m = e.data;
        if (m.type === 'progress') {
          wh.files[m.file] = [m.loaded || 0, m.total || 0];
          var l = 0, t = 0; for (var k in wh.files) { l += wh.files[k][0]; t += wh.files[k][1]; }
          if (t) { RA.progress = l / t; if (typeof RA.onstatus === 'function') try { RA.onstatus(RA.status, {progress: RA.progress}); } catch (x) {} }
        } else if (m.type === 'ready') {
          wh.state = 'ready'; wh.device = m.device; RA.progress = 1; RA.device = m.device;
          log('whisper ready on', m.device); flushWaiters();
          if (cur && !cur.done) tapStart();                          // ready in the middle of a gate: start cutting clips now
          settle();
        } else if (m.type === 'skipped') {
          delete wh.pending[m.id];
        } else if (m.type === 'scores') {
          var clip = wh.pending[m.id]; delete wh.pending[m.id];
          if (clip) judgeClip(clip, m.ranked, m.ms);
        } else if (m.type === 'error') {
          delete wh.pending[m.id];
          if (m.kind === 'load') { wh.state = 'failed'; flushWaiters(); fail('could not load Whisper (is the internet on?)', m.message); }
          else log('whisper', m.message);
        }
      } catch (err) { log('worker message', err); }
    };
    wh.worker.postMessage({ type: 'load', model: CFG.model, mode: CFG.whisper });
  }
  function flushWaiters() { var w = readyWaiters; readyWaiters = []; w.forEach(function (f) { try { f(); } catch (e) {} }); }
  // Whisper tends to write a repeated word only once, so phrases are also scored joined up (Rotem's wordSpellings)
  function spellingsFor(w) {
    var bare = String(w).replace(/[֑-ׇ]/g, '').replace(/[^א-ת\s]/g, ' ').replace(/\s+/g, ' ').trim();
    var parts = bare.split(' '), forms = [bare];
    if (parts.length > 1) { forms.push(parts.join('')); forms.push(parts.join('-')); if (parts.every(function (p) { return p === parts[0]; })) forms.push(parts[0]); }
    var out = []; forms.forEach(function (f) { if (out.indexOf(' ' + f) < 0) out.push(' ' + f, ' ' + f + '.'); });
    return out;
  }
  function sendClip(fromPos) {
    if (!cur || cur.done || !whisperReady()) return;
    var audio16 = cutClip(fromPos);
    if (audio16.length < 16000 * 0.2) return;
    var id = wh.nextId++;
    wh.pending[id] = { gate: cur.id };
    heard('…', { source: 'whisper', final: false });
    try {
      wh.worker.postMessage({ type: 'score', id: id, model: CFG.model, lang: 'he', audio: audio16,
        cands: cur.words.map(function (w, i) { return { id: i, texts: spellingsFor(w) }; }) }, [audio16.buffer]);
    } catch (e) { delete wh.pending[id]; log('send clip', e); }
  }
  function judgeClip(clip, ranked, ms) {
    if (!cur || cur.done || cur.id !== clip.gate || !ranked || !ranked.length) return;
    var top = ranked[0], next = ranked[1];
    var summary = ranked.map(function (r) { return cur.words[r.id] + ' ' + r.lp.toFixed(1); }).join(' · ');
    log('whisper', ms + 'ms', summary);
    if (top.lp < CFG.noise) return;                                   // not speech
    heard(cur.words[top.id], { source: 'whisper', final: true, scores: ranked });
    var gap = next ? top.lp - next.lp : Infinity;
    if (top.lp < CFG.whisperFloor || gap < CFG.whisperGap) return;   // not sure: keep listening
    if (!distinguishable(cur.words)) return;
    fire(top.id, 'whisper', summary);
  }

  /* ---------------- Chrome's speech service (sends audio to Google) ---------------- */
  var rec = null, recWanted = false, recRunning = false, micBlocked = false, keepTimer = 0, ignoreBelow = 0, seen = 0;
  function initRec() {
    if (!SR || rec || !CFG.browser) return;
    try {
      rec = new SR();
      rec.lang = CFG.lang; rec.continuous = true; rec.interimResults = true; rec.maxAlternatives = 5;
      rec.onstart = function () { recRunning = true; seen = 0; ignoreBelow = 0; };
      rec.onend = function () { recRunning = false; if (recWanted) setTimeout(startRec, 120); };
      rec.onerror = function (e) {
        if (e && (e.error === 'not-allowed' || e.error === 'service-not-allowed')) { micBlocked = true; recWanted = false; fail('speech service blocked', e.error); }
        else log('speech service', e && e.error);
      };
      rec.onresult = onSpeech;
    } catch (e) { rec = null; log('no speech service', e); }
  }
  function startRec() { if (!rec || recRunning || !recWanted || micBlocked) return; recRunning = true; try { rec.start(); } catch (e) { recRunning = false; } }
  function stopRec(now) {
    clearTimeout(keepTimer);
    var halt = function () { recWanted = false; if (rec && recRunning) try { rec.abort(); } catch (e) {} };
    if (now) halt(); else keepTimer = setTimeout(halt, CFG.keepBrowserMs);
  }
  function onSpeech(e) {
    try {
      seen = e.results.length;
      if (!cur || cur.done) return;
      for (var i = Math.max(e.resultIndex, ignoreBelow); i < e.results.length; i++) {
        var r = e.results[i], alts = [];
        for (var j = 0; j < r.length; j++) alts.push(r[j].transcript);
        if (alts[0]) heard(alts[0].trim(), { source: 'browser', final: !!r.isFinal });
        // interim results and (while Whisper listens too) final ones: only an exact word counts, as in Rotem
        var m = match(alts, cur.words, { exactOnly: !r.isFinal || whisperReady() });
        if (m.index >= 0) { fire(m.index, 'browser', alts.join(' / ')); return; }
      }
    } catch (err) { log('speech result', err); }
  }

  /* ---------------- public API ---------------- */
  function hasMic() { return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia); }
  RA.supported = function () {
    try {
      if (!hasMic() || !window.isSecureContext && location.protocol !== 'file:') return false;
      var whisperOk = CFG.whisper !== 'off' && typeof Worker !== 'undefined' && typeof WebAssembly !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext);
      return !!((SR && CFG.browser) || whisperOk);
    } catch (e) { return false; }
  };

  var enabling = null;
  // Call from a user tap. Resolves true once something can listen (Chrome's listener at once,
  // or Whisper once downloaded); Whisper keeps loading in the background either way.
  RA.enable = function () {
    if (enabling) return enabling;
    enabling = (async function () {
      try {
        if (!RA.supported()) { setStatus('error'); RA.lastError = 'not supported'; return false; }
        setStatus('loading');
        // the AudioContext must be created inside the tap on iOS, so do it before any await
        try { actx = null; var AC = window.AudioContext || window.webkitAudioContext; if (AC) { actx = new AC(); actx.resume(); } } catch (e) { actx = null; }
        try {
          stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
        } catch (e) { micBlocked = true; enabled = true; fail('microphone refused', e && e.name); setStatus('error'); return false; }
        enabled = true;
        try { buildTap(); } catch (e) { srcNode = null; log('no audio tap, Whisper off', e); CFG.whisper = 'off'; }
        initRec();
        if (srcNode) loadWhisper();
        if (!rec && wh.state === 'loading') await new Promise(function (res) { readyWaiters.push(res); });   // Whisper is the only listener: wait for it
        settle();
        if (!usable()) { fail('no listener available'); setStatus('error'); return false; }
        return true;
      } catch (e) { fail('enable', e); setStatus('error'); return false; }
      finally { enabling = null; }
    })();
    return enabling;
  };

  // Start listening for one gate. Returns true if it is listening.
  RA.listen = function (words, onMatch, onHeard) {
    try {
      stopInternal();
      if (!enabled || !usable() || !Array.isArray(words) || typeof onMatch !== 'function') return false;
      if (!distinguishable(words)) { log('options sound alike or are not Hebrew, not listening', words); return false; }
      cur = { words: words.map(String), onMatch: onMatch, onHeard: onHeard, done: false, id: ++gateId };
      ignoreBelow = seen;                                             // what was said before this gate doesn't count
      if (whisperReady()) tapStart();
      if (rec && !micBlocked) { clearTimeout(keepTimer); recWanted = true; startRec(); }
      setStatus('listening');
      return true;
    } catch (e) { cur = null; fail('listen', e); return false; }
  };

  function stopInternal() {
    try { tapStop(); } catch (e) {}
    try { if (rec) stopRec(false); } catch (e) {}
    wh.pending = {};
    if (cur) cur.done = true;
    cur = null;
  }
  RA.stop = function () { try { stopInternal(); settle(); } catch (e) { fail('stop', e); } };
  // Turn it all off (settings toggle off): releases the microphone.
  RA.disable = function () {
    try {
      stopInternal(); stopRec(true);
      if (stream) stream.getTracks().forEach(function (t) { try { t.stop(); } catch (e) {} });
      stream = null; srcNode = null; enabled = false; micBlocked = false;
      setStatus('off');
    } catch (e) { fail('disable', e); }
  };

  try {
    document.addEventListener('visibilitychange', function () {
      try {
        if (document.hidden) { stopRec(true); tapStop(); }
        else if (cur && !cur.done) { if (whisperReady()) tapStart(); if (rec && !micBlocked) { recWanted = true; startRec(); } }
      } catch (e) {}
    });
  } catch (e) {}

  window.ReadAloud = RA;
})();
