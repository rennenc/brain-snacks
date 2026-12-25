// Shared by the hub and the seven topic pages: saved progress, the quiz, and the topic page's fixed parts.
import {topics,by,mix,M,G,Y} from './topics.js';
import {tub,stars,isle} from './art.js';

const KEY='archimedes-1',LEN=6;
export let S={stars:{},lab:{},best:null};
try{S={...S,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch{}
export const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch{}};
export const reset=()=>{S={stars:{},lab:{},best:null};save()};
export const pages=t=>t.p?`עמודים ${M(t.p)} בספר`:'';
export const rules=t=>`<ul>${t.s.map(s=>`<li>${s}</li>`).join('')}</ul>`;

const make=(id,i)=>({id,i,...by[id].g[i]()});
const cheers=['אאוריקה!','בול!','מעולה!','ארכימדס קופץ מהאמבטיה!','יופי של חשיבה!'];
const rnd=a=>a[Math.floor(Math.random()*a.length)];
const mark=(p,c='var(--good)')=>`<circle cx="${G(p[0])}" cy="${Y(p[1])}" r="11" fill="none" stroke="${c}" stroke-width="5"/>`;
const tiny=s=>s.replace('<svg ','<svg width="70" ');
const show=(a,q)=>q.k==='num'?(q.u==='°'?M(a+'°'):M(a)+(q.u||'')):q.k==='ch'?q.o[a]:'';

// host: element to draw in. id: a topic id, or 'exam' for two questions from every topic, one try each.
export function quiz(host,id,onEnd=()=>{}){
 const ex=id==='exam',$=s=>host.querySelector(s);let V={v:'intro'};
 const begin=()=>{const qs=ex?mix(topics.flatMap(t=>mix(t.g.map((_,i)=>i)).slice(0,2).map(i=>make(t.id,i)))):mix(by[id].g.map((_,i)=>i)).slice(0,LEN).map(i=>make(id,i));V={v:'q',qs,c:0,first:0,tries:0,st:'ask',bad:[],res:[],miss:[]};draw(1)};
 const answer=v=>{const q=V.qs[V.c];if(V.st==='done')return;
  const ok=q.k==='pt'?v[0]===q.a[0]&&v[1]===q.a[1]:v===q.a;
  if(ex){V.res.push(ok?1:0);if(!ok)V.miss.push({q,v});next();return}
  V.tries++;
  if(ok){V.st='done';V.ok=1;V.cheer=rnd(cheers);if(V.tries===1&&!q.re)V.first++}
  else{if(q.k==='ch')V.bad.push(v);if(q.tf||V.tries>1){V.st='done';V.ok=0;if(!q.re)V.qs.push({...make(q.id,q.i),re:1})}else V.st='retry'}
  draw()};
 const next=()=>{Object.assign(V,{c:V.c+1,tries:0,st:'ask',sel:null,hint:0,bad:[]});
  if(V.c>=V.qs.length){V.v='end';
   if(ex){V.score=Math.round(100*V.res.reduce((a,b)=>a+b,0)/V.qs.length);S.best=Math.max(S.best??0,V.score)}
   else{V.got=V.first>=5?3:V.first>=3?2:1;S.stars[id]=Math.max(S.stars[id]||0,V.got)}
   save();onEnd()}
  draw(1)};
 const intro=()=>ex?`<h2>מבצר מבחן הניסיון</h2><p>${topics.length*2} שאלות, שתיים מכל נושא. כמו במבחן אמיתי: תשובה אחת לכל שאלה, בלי רמזים. בסוף מגלים מה כבר יושב טוב ועל מה כדאי לחזור. כדאי להכין דף טיוטה ועיפרון.</p><button class="big" data-do="go">מתחילים את המבחן</button>`
  :`<h2>תרגול</h2><p>${LEN} שאלות. יש רמזים ויש ניסיון שני. שאלה שלא הצליחה חוזרת בהמשך עם מספרים אחרים.</p><div class="row"><button class="big" data-do="go">מתחילים לתרגל</button>${stars(S.stars[id]||0)}</div>`;
 const ques=()=>{const q=V.qs[V.c],d=V.st==='done';
  let c=`<div class="bar"><span>שאלה ${V.c+1} מתוך ${V.qs.length}</span><span class="pg">${ex?by[q.id].n:q.re?'שאלה שחזרה בגרסה חדשה':''}</span></div><div class="track ${d&&V.ok?'yay':''}" style="--p:${(V.c+(d?1:0))/V.qs.length}">${tub}</div><div class="q">${q.t}</div>${q.f||''}`;
  if(q.k==='ch')c+=`<div class="opts">${q.o.map((o,i)=>`<button data-o="${i}" ${d||V.bad.includes(i)?'disabled':''} class="${d&&i===q.a?'ok':V.bad.includes(i)?'no':''}">${o}</button>`).join('')}</div>`;
  else if(!d)c+=`<form>${q.k==='num'?`<label for="ans">התשובה:</label><input id="ans" inputmode="decimal" autocomplete="off"><span>${q.u||''}</span>`:''}<button class="big">בדיקה</button></form>`;
  c+='<div aria-live="polite">';
  if(d)c+=V.ok?`<div class="say g"><b class="h">${V.cheer}</b>${q.sol}</div>`:`<div class="say b"><b class="h">עוד לא. ${q.k==='pt'?'הנקודה הנכונה מסומנת בלוח.':'התשובה: '+(q.o?.[q.a]?.includes('<svg')?'הצורה המסומנת':show(q.a,q))}</b>${q.sol}${q.re?'':'<br>שאלה דומה תחזור בהמשך, להזדמנות נוספת.'}</div>`;
  else if(V.st==='retry')c+=`<div class="say b"><b class="h">כמעט. יש עוד ניסיון.</b>${q.hint}</div>`;
  else if(V.hint)c+=`<div class="say"><b class="h">רמז</b>${q.hint}</div>`;
  return c+`</div><div class="row">${d?`<button class="big" data-do="next">${V.c+1<V.qs.length?'לשאלה הבאה':'לסיום'}</button>`:!ex&&!q.tf&&!V.hint&&V.st==='ask'?'<button class="ghost" data-do="hint">רמז, בבקשה</button>':''}</div>`};
 const end=()=>{if(!ex)return `<h2>${['','הגעתם לחוף!','הפלגה יפה!','אאוריקה! האי נכבש!'][V.got]}</h2><div class="stars" style="zoom:2.400">${stars(V.got)}</div><p>${V.first} מתוך ${LEN} תשובות נכונות בניסיון ראשון. ${V.got<3?'חמש נכונות בניסיון ראשון מביאות שלושה כוכבים.':''}</p><div class="row"><button class="big" data-do="go">עוד סיבוב, מספרים חדשים</button></div>`;
  const r=topics.map(t=>({t,n:V.qs.reduce((a,q,i)=>a+(q.id===t.id?V.res[i]:0),0)})),w=r.filter(x=>x.n<2);
  return `<h2>ציון מבחן הניסיון: ${V.score}</h2><p>${w.length?'כדאי לחזור אל: '+w.map(x=>`<a href="../${x.t.path}/" style="color:inherit">${x.t.n}</a>`).join(', ')+'.':'הכול נכון. יש מוכנות מלאה למבחן!'}</p><div class="bars">${r.map(x=>`<div><span>${x.t.n}</span><i style="--w:${x.n*50}%"></i><b>${M(x.n+'/2')}</b></div>`).join('')}</div>${V.miss.length?'<h3>מה היה צריך לצאת</h3>'+V.miss.map(({q,v})=>`<div class="miss"><div class="q">${q.t}</div>${q.k==='pt'?q.f.replace('id="pt" tabindex="0"','').replace('<g id="sel"></g>',mark(q.a)):q.f||''}<p>${q.k==='pt'?'':`<b>התשובה שניתנה:</b> ${tiny(show(v,q))}<br><b>התשובה הנכונה:</b> ${tiny(show(q.a,q))}<br>`}${q.sol}</p></div>`).join(''):''}<div class="row"><button class="big" data-do="go">מבחן חדש</button></div>`};
 const sel=()=>{const g=$('#sel');if(!g||V.v!=='q')return;const q=V.qs[V.c];if(q.k!=='pt')return;g.innerHTML=(V.sel?mark(V.sel,V.st==='done'&&!V.ok||V.st==='retry'?'var(--hot)':'var(--sun)'):'')+(V.st==='done'?mark(q.a):'')};
 const draw=top=>{host.innerHTML={intro,q:ques,end}[V.v]();sel();
  if(top)host.scrollIntoView({block:'start'});
  if(V.v!=='q')return;
  const f=V.st==='done'?$('[data-do=next]'):matchMedia('(pointer:fine)').matches||V.st==='retry'?$('#ans'):null;f?.focus({preventScroll:V.st!=='done'})};
 const keepTyped=()=>{const a=$('#ans')?.value;V.hint=1;draw();if(a)$('#ans').value=a};
 const clamp=n=>Math.max(0,Math.min(10,Math.round(n)));
 host.addEventListener('click',e=>{const p=e.target.closest('#pt');
  if(p&&V.st!=='done'){const b=p.getBoundingClientRect(),s=400/Math.min(b.width,b.height),x=(e.clientX-b.left-(b.width-400/s)/2)*s,y=(e.clientY-b.top-(b.height-400/s)/2)*s;V.sel=[clamp((x-20)/36),clamp((380-y)/36)];sel();return}
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.o)answer(+b.dataset.o);else ({go:begin,next,hint:keepTyped})[b.dataset.do]?.()});
 host.addEventListener('submit',e=>{e.preventDefault();const q=V.qs[V.c];if(q.k==='pt'){if(V.sel)answer(V.sel);return}
  const s=$('#ans').value.trim().replace(',','.').replace('°','');if(s===''||isNaN(s)){$('#ans').focus();return}answer(+s)});
 host.addEventListener('keydown',e=>{if(e.target.id!=='pt'||V.st==='done')return;if(e.key==='Enter'&&V.sel){answer(V.sel);return}
  const d={ArrowRight:[1,0],ArrowLeft:[-1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(!d)return;e.preventDefault();V.sel=(V.sel||[5,5]).map((n,i)=>clamp(n+d[i]));sel()});
 host.__quiz=()=>V;draw()}

// Fills a topic page: picture, rules, quiz and the link onwards. The lab in #lab is the page's own.
export function topicPage(id){const i=topics.findIndex(t=>t.id===id),t=topics[i],n=topics[i+1];
 document.getElementById('pic').innerHTML=isle(id);
 document.getElementById('rules').innerHTML=`<h2>הסודות</h2><p class="pg">${pages(t)}</p>${rules(t)}`;
 document.getElementById('next').innerHTML=`<a class="ghost btn" href="../math-voyage/">חזרה למפת האיים</a><a class="big btn" href="../${n?n.path:'math-voyage'}/">${n?'לאי הבא: '+n.n:'למבחן הניסיון'}</a>`;
 quiz(document.getElementById('quiz'),id)}

// A row of goals for a lab. hit() marks the current one done and moves on; the last one records the lab as finished.
export function goals(host,id,names){let i=0;const draw=()=>host.innerHTML=names.map((n,j)=>`<li class="${j<i?'ok':j===i?'now':''}">${n}</li>`).join('');draw();
 return{get i(){return i},get done(){return i>=names.length},hit(){i++;if(i>=names.length){S.lab[id]=1;save()}draw()},again(){i=0;draw()}}}
export const say=(el,html,c='')=>{el.className='msg '+c;el.innerHTML=html};
