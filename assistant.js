/* Sri Lanka Travel Map: the travel assistant panel.
   Answers come from assistant-core.js, which only uses our own places, routes and budget prices.
   It runs in the visitor's browser: no AI service, no running cost, and questions are not sent anywhere. */
(function(){
"use strict";
const LM=window.LM;if(!LM)return;
const MAXQ=300;
const esc=LM.esc,$=id=>document.getElementById(id),track=(event,o)=>(window.dataLayer=window.dataLayer||[]).push({event,...o});
const css=`
.as{position:fixed;z-index:56;display:none;flex-direction:column;background:var(--bg);color:var(--ink);box-shadow:var(--shadow);overflow:hidden;inset:0}
.as.open{display:flex}
.as .ah{display:flex;align-items:center;gap:10px;padding:calc(12px + env(safe-area-inset-top)) 12px 12px 16px;border-bottom:1px solid var(--line)}
.as .ah h2{margin:0;font-size:20px;line-height:1.2}.as .ah p{margin:2px 0 0;font-size:13px;color:var(--mute)}.as .ah div{flex:1}
.as .ax{flex:none;border:0;background:var(--soft);color:var(--ink);width:44px;height:44px;border-radius:50%;font-size:20px;line-height:1;cursor:pointer}
.as .log{flex:1;overflow:auto;padding:14px 16px;display:flex;flex-direction:column;gap:12px;overscroll-behavior:contain}
.as .ah img{width:44px;height:44px;border-radius:50%;flex:none}
.as .q{align-self:flex-end;max-width:85%;background:var(--sea);color:var(--ink);border-radius:18px 18px 4px 18px;padding:10px 14px;font-size:15px;line-height:1.4;overflow-wrap:anywhere}
.as .a{font-size:15px;line-height:1.5}.as .a>p{margin:0 0 8px;overflow-wrap:anywhere}
.as .chips2{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.as .chips2 button,.as .chips2 a{border:1px solid var(--line);background:none;color:var(--ink);border-radius:999px;padding:9px 14px;min-height:44px;font:700 13.5px "Lato",sans-serif;cursor:pointer;text-align:left;text-decoration:none;display:inline-flex;align-items:center}
.as .chips2 button:hover,.as .chips2 a:hover{background:var(--soft)}
.as .pl{border:1px solid var(--line);border-radius:18px;padding:4px 14px 14px;margin-top:4px}
.as .pl .pb{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.as .pl .pb button{flex:1 1 130px;border:0;border-radius:999px;min-height:46px;font:700 15px "Lato",sans-serif;background:var(--soft);color:var(--ink);cursor:pointer}.as .pl .pb .go{background:var(--btn);color:var(--on)}
.as form{display:flex;gap:8px;padding:10px 12px;border-top:1px solid var(--line)}
.as input{flex:1;min-width:0;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:999px;padding:12px 18px;font:inherit;font-size:16px}
.as form button{flex:none;border:0;border-radius:999px;background:var(--acc);color:#13233a;font:700 15px "Lato",sans-serif;padding:0 18px;min-height:48px;cursor:pointer}.as form button:disabled{opacity:.55}
.as .fine{margin:0;padding:0 14px calc(10px + env(safe-area-inset-bottom));font-size:12px;color:var(--mute);text-align:center}
.as button:focus-visible,.as a:focus-visible,.as input:focus-visible{outline:2px solid var(--link);outline-offset:2px}
.as .wait{color:var(--mute)}
@media(min-width:800px){.as{inset:16px 16px 16px auto;width:min(420px,calc(100vw - 460px));min-width:340px;border-radius:20px}}`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);

let core=null,data=null,prev=null,busy=false,back=null;
const el=document.createElement("section");el.className="as";el.id="assistant";el.setAttribute("role","dialog");el.setAttribute("aria-label","Travel assistant");
el.innerHTML=`<div class="ah"><img src="icons/assistant.svg" width="44" height="44" alt=""><div><h2>Travel Assistant</h2><p>Answers from the places on our map</p></div><button class="ax" type="button" aria-label="Close the assistant">×</button></div>
<div class="log" role="log" aria-live="polite" tabindex="-1"></div>
<form><input type="text" maxlength="${MAXQ}" autocomplete="off" enterkeyhint="send" aria-label="Your question" placeholder="Ask about a place or a trip" data-hj-suppress><button type="submit">Ask</button></form>
<p class="fine">Check opening times, tickets and roads before you go.</p>`;
document.body.appendChild(el);
const log=el.querySelector(".log"),inp=el.querySelector("input"),btn=el.querySelector("form button");
const json=(u,d)=>fetch(u).then(r=>r.ok?r.json():d).catch(()=>d);
/* Loaded the first time the panel opens, so the map itself stays light. Routes and prices are optional extras. */
const load=()=>data=data||Promise.all([import("./assistant-core.js?v=25d1d76b"),json("assistant-data.json",{}),json("budget/prices.json",null),json("routes.json",null)]).then(([c,d,prices,routes])=>{core=c;return{pop:d.popular||[],prices,routes:Array.isArray(routes)?routes:routes&&routes.routes||null}}).catch(e=>{data=null;throw e});
const isPhone=()=>!matchMedia("(min-width:800px)").matches;

function bubble(cls,html){const d=document.createElement("div");d.className=cls;d.innerHTML=html;log.appendChild(d);return d}
const chipsHTML=(L,links)=>L.length||links&&links.length?`<div class="chips2">${(links||[]).map(([t,u])=>`<a href="${esc(u)}">${esc(t)}</a>`).join("")}${L.map(c=>`<button type="button" data-q="${esc(c)}">${esc(c)}</button>`).join("")}</div>`:"";
function greet(){if(log.childElementCount)return;bubble("a",`<p>Where are you going, and what do you enjoy? I can find places and plan your days.</p>`+chipsHTML(core?core.START:["What can I do in Ella for two days?","Find beaches near Galle","Plan a seven-day trip under USD 1,000","Find family-friendly activities","What can I visit near Kandy?"]))}
function show(r){
 const t=r.plan,d=bubble("a",r.text.split(/\n+/).filter(Boolean).map(x=>`<p>${esc(x)}</p>`).join("")+(t?`<div class="pl">${LMTrips.daysHTML(t)}<div class="pb"><button class="go" type="button" data-p="save">Save to My Trips</button><button type="button" data-p="map">Show on Map</button></div></div>`:r.places.map(LMTrips.stopHTML).join(""))+chipsHTML(r.chips||[],r.links));
 d._trip=t;return d;
}
async function ask(q){
 q=q.replace(/\s+/g," ").trim().slice(0,MAXQ);if(!q||busy)return;
 busy=true;btn.disabled=true;inp.value="";
 log.querySelectorAll(".chips2 button").forEach(b=>b.remove());
 const u=bubble("q","");u.textContent=q;u.setAttribute("data-hj-suppress","");
 const w=bubble("a wait","<p>Looking through our places…</p>");log.scrollTop=log.scrollHeight;
 let r;
 try{const opt=await load();if(!LM.P.length)await new Promise(f=>document.addEventListener("lm:ready",f,{once:true}));
  r=core.answer(q,LM.P,{...opt,prev});prev=r.slots;
 }catch(_){r={text:"I couldn't load our places. Check your connection and try again.",places:[],chips:[q]}}
 w.remove();const d=show(r);busy=false;btn.disabled=false;
 log.scrollTop=u.offsetTop-log.offsetTop-10;/* keep the question in view with the answer below it */
 if(!isPhone())inp.focus({preventScroll:true});
 track("assistant_answer",{assistant_days:r.plan?r.plan.days.length:0,assistant_places:(r.places||[]).length});
 return d;
}
function open(q){
 if(!el.classList.contains("open")){back=document.activeElement;el.classList.add("open");document.body.classList.add("asking");track("assistant_open",{});load().catch(()=>{});
  if(isPhone())el.querySelector(".ax").focus({preventScroll:true});else inp.focus({preventScroll:true})}
 greet();if(q)ask(q);
}
/* pwa.js closes it on the phone Back button */
function close(){if(!el.classList.contains("open"))return;el.classList.remove("open");document.body.classList.remove("asking");
 if(back&&back.isConnected)back.focus({preventScroll:true})}
el.querySelector(".ax").addEventListener("click",()=>close());
el.querySelector("form").addEventListener("submit",e=>{e.preventDefault();ask(inp.value)});
el.addEventListener("click",e=>{
 const c=e.target.closest("[data-q]");if(c)return ask(c.dataset.q);
 const p=e.target.closest("[data-place]");if(p){if(isPhone())close();return LM.openPlace(p.dataset.place)}
 const a=e.target.closest("[data-p]");if(!a)return;const t=a.closest(".a")._trip;if(!t)return;
 if(a.dataset.p==="save"){track("assistant_save",{assistant_days:t.days.length});LMTrips.save(t,()=>{a.textContent="Saved";a.disabled=true;close();LM.setView("mine")})}
 else{if(innerWidth<1100)close();LMTrips.showOnMap(t)}
});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&el.classList.contains("open")&&!document.querySelector(".smodal,.tview")){e.stopImmediatePropagation();close()}},true);
document.addEventListener("lm:leave",()=>{if(isPhone())close()});
/* Any [data-ask] button or link to ?ask opens the panel; data-ask="question" asks it straight away. */
document.addEventListener("click",e=>{const b=e.target.closest('[data-ask],a[href$="?ask"]');if(!b)return;e.preventDefault();const m=$("drawer");if(m&&m.classList.contains("open"))m.querySelector("[data-close]").click();open(b.dataset.ask||"")});
const u=new URLSearchParams(location.search);
if(u.has("ask")){const q=u.get("ask");history.replaceState(null,"",location.pathname+location.hash);open(q)}
window.LMAsk=open;
})();
