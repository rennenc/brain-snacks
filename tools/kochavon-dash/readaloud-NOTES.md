# ReadAloud: notes

`readaloud.js` lets the child answer a Kochavon Dash gate by reading one of its three Hebrew
words aloud. It is a plain script that defines `window.ReadAloud`. Paste it into a classic
`<script>` (not `type=module`). It uses the same two listeners as Rotem's Sky Letters.

## Integrating it into Kochavon Dash

```js
// settings toggle (must run inside the tap handler: the mic prompt and the iOS AudioContext need it)
readToggle.onclick = async () => {
  if (!ReadAloud.supported()) { /* hide the toggle */ return; }
  const ok = await ReadAloud.enable();        // false: mic refused / nothing works -> keep tap/swipe only
  readToggle.classList.toggle('on', ok);
};
ReadAloud.onstatus = (s, d) => { /* optional label: 'loading' + d.progress (0..1), 'ready', 'error' */ };

// when a gate's question appears (in newGate(), or when the gate comes into view)
const listening = ReadAloud.listen(gate.ans, i => steerTo(i), text => showHeard(text));
// i: 0 = left lane, 1 = middle, 2 = right (gate.ans order). Called at most once per listen().
// listen() returns false when it can't listen for this gate (see Limitations). Then just play by tap/swipe.

// when the gate is passed or answered by tap
ReadAloud.stop();

// toggle turned off: release the microphone
ReadAloud.disable();
```

- `onMatch(i, {source})`: `source` is `'whisper'` or `'browser'`.
- `onHeard(text, {source, final})` is for live feedback. It gets Chrome's transcript, `'…'` while
  Whisper is scoring a clip, and then the word Whisper scored highest.
- `status`: `'off' | 'loading' | 'ready' | 'listening' | 'error'`. `ReadAloud.lastError`
  says why it failed. `ReadAloud.progress` is the download progress (0 to 1).
- Settings go in `ReadAloud.config`, before `enable()`:
  - `whisper`: `'auto'` (Rotem's behaviour), `'wasm'`, or `'off'`
  - `browser`: `false` turns off Chrome's speech service (nothing goes to Google)
  - `debug`: `true` logs every score to the console
  - thresholds: `minSim`, `margin`, `whisperFloor`, `whisperGap`, `noise`
- Steering to lane `i` is the game's own code, and whether a wrong lane costs a heart is the
  game's decision. One idea: let a spoken wrong word move the hero but give it a short cooldown,
  as Rotem does.

## What it downloads the first time (Whisper; cached by the browser afterwards)

| File | From | Size |
|---|---|---|
| transformers.js `@huggingface/transformers@3.0.2` (same pin as Rotem) | cdn.jsdelivr.net | ~0.7–1.8 MB |
| ONNX Runtime WASM (`ort-wasm-simd-threaded.jsep.wasm`) | cdn.jsdelivr.net | 21.6 MB |
| `Xenova/whisper-tiny` tokenizer and configs | huggingface.co | ~4 MB |
| Model on **WASM** (q8): encoder 10.1 MB + merged decoder 30.7 MB | huggingface.co | ~41 MB |
| Model on **WebGPU** (fp32): encoder 32.9 MB + merged decoder 118.6 MB | huggingface.co | ~152 MB |

In total that is about **67 MB on WASM**, or **about 178 MB when WebGPU is available**. The
`'auto'` setting does what Rotem does: WebGPU fp32 first, then WASM q8. On tablets I'd set
`ReadAloud.config.whisper = 'wasm'`, which caps the download at about 67 MB. Chrome's
listener downloads nothing.

## Privacy

- **Whisper** runs on the device, in a Web Worker. Audio never leaves the device. Only the
  model files are fetched.
- **Chrome's speech service sends the audio to Google.** Safari's version of the same API
  sends it to Apple. It runs only while a gate is listening, plus 6 seconds afterwards
  (`keepBrowserMs`) so that back-to-back gates don't restart it. To turn it off, set
  `config.browser = false`.
- This matches Rotem's behaviour and the README wording.

## How it decides

1. **Chrome's transcript.** The transcript and its alternatives are normalised: nikud and
   cantillation are stripped, ך→כ ם→מ ן→נ ף→פ ץ→צ, punctuation and maqaf become word breaks,
   and only Hebrew letters are kept.
   - Each option is compared with every run of heard words of matching length, using
     Levenshtein similarity. It also tries the word with one glued-on prefix letter removed
     (ו/ה/ש/ב/ל/מ/כ), at a small penalty.
   - It fires only if the best option scores **≥ 0.75** and leads the runner-up by **≥ 0.2**.
   - Interim results count only when the match is exact. While Whisper is ready, final
     results also count only when exact. That mirrors Rotem.
2. **Whisper.** A level meter cuts each utterance from the microphone. Whisper then scores the
   three written words (Rotem's scoring worker, `<|he|>` prefix). It fires only if the best
   word scores above −11 and leads the runner-up by at least 3 log-likelihood. Anything
   below −14 counts as not speech.
3. **Words that sound alike.** If two options sound the same, `listen()` returns false. It
   treats these letters as the same sound: ט/ת, כ/ק/ח, א/ע/ה, ב/ו, and ש with a sin dot = ס.
   This covers every spelling gate (חתול/חטול/כתול), plus number and English gates, where an
   option has no Hebrew letters. Reading aloud can't answer those, and Chrome would just write
   the correct spelling.

## Known limitations and risks

- **Not tested with a real child or a real microphone.** All the thresholds come from Rotem's
  tuning (−14 noise and so on) or are my own first guesses (gap 3, similarity 0.75 / 0.2).
  They need a play session with `debug: true` to tune.
- **whisper-tiny is weak at Hebrew.** That is why Rotem lets Chrome's listener catch real words
  and makes Whisper very sure before it acts. On Firefox (no SpeechRecognition), Whisper is the
  only listener, and it will often stay silent rather than guess.
- **The sound-alike rule is deliberately conservative.** It also refuses real pairs that
  differ in vowels, such as מלך/מלח.
- **The microphone may hear the game's own sound effects.** Echo cancellation is on, but there
  is no "ignore while the game plays a sound" window like Rotem's TTS guard.
- **Restarting the listener.** Chrome's listener is started and stopped per gate, with the
  6-second grace period. Opened as `file://`, or in Safari without a saved "Allow", the
  browser may ask for the microphone again on restarts. Rotem avoids this by leaving it
  running for the whole visit.
- **Low CPU between gates.** The microphone stays open, but the audio tap is unplugged, so no
  audio callbacks run. The worker only runs when a clip arrives, and the WebGPU / WASM warm-up
  happens once, at load.
- **WebGPU fp32 download.** The default ~152 MB model is large on mobile data. See the size
  table above.
- `ScriptProcessorNode` is deprecated but still works everywhere. Rotem uses it too.

## How it was tested (headless only)

- `node --check readaloud.js` passes. The Whisper worker's source was pulled out of the string
  and passes `node --check` as a module. The file has no top-level import or export.
- 30 matching cases ran in Node, through the exposed `ReadAloud._match` and
  `ReadAloud._distinguishable`. All pass. Highlights:
  - "סוס" vs סוס/סוף/סוד → 0 (scores 1 / .667 / .667). "סוף" → 1. "סוד." → 2.
  - "סוּס" with nikud → 0. Options given with nikud work. "סופ" → סוף. "ילדימ" → ילדים.
    "מלכ" → מלך.
  - "הסוס" and "זה סוס" → 0. בית־ספר with a maqaf, and joined "ביתספר", → 0.
  - Must not fire, and doesn't:
    - "סוק" (.667 against all three)
    - "סו"
    - "סוס סוף" (tie)
    - alternatives [סוס, סוף] (tie)
    - "חתולים" vs חתול (.667, too far)
    - English text and empty input
    - an interim near-match
    - מלך vs מלך/מלח/מלא (sound alike)
  - Spelling gates and number gates are refused.
- A mocked browser (fake `SpeechRecognition`, `getUserMedia` and `AudioContext`) checked the
  life cycle:
  - status goes off → ready → listening → ready
  - `onMatch` fires once; results after a match or after `stop()` are ignored
  - an `onMatch` that throws is swallowed
  - a `not-allowed` error → `status = 'error'`, and `listen()` returns false
- **Not tested:** the Whisper path end to end (it needs a browser, a download and audio), and
  real recognition quality.
