/* Sri Lanka Travel Map: day-by-day trips saved to My Trips.
   Shared by the travel assistant, the quiz and the ready-made routes.
     LMTrips.save({title, source, days:[{title, base, stops:["W-001"], note}]})   asks for sign-in, stores it, shows it in My Trips
     LMTrips.open(trip)                                                          shows a trip with a Save button
     /#route=HE-012/HE-001.H-020                                                 a route on the map at once: days split by "/", places by "."
     /#places=W-001.W-002                                                        places on the map at once, numbered, with no line (travel guides)
     LMTrips.link(trip)                                                          link any page can use: /#trip=<base64url of the UTF-8 JSON above>
   Kept in this browser (lm_trips) and synced to the trips table (supabase/trips.sql) when signed in. */
(function(){
"use strict";
const LM=window.LM;if(!LM)return;
const esc=LM.esc,KEY="lm_trips",GONE="lm_trips_del",WAIT="lm_trip_wait",$=id=>document.getElementById(id);
const get=k=>{try{const v=JSON.parse(localStorage.getItem(k)||"[]");return Array.isArray(v)?v:[]}catch(_){return[]}};
const put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
const uuid=()=>crypto.randomUUID?crypto.randomUUID():"10000000-1000-4000-8000-100000000000".replace(/[018]/g,c=>(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16));
const s=(v,n)=>String(v==null?"":v).replace(/\s+/g," ").trim().slice(0,n);
/* Trips can arrive from a link, so keep only known fields and place ids that exist. */
function clean(t){
 if(!t||!Array.isArray(t.days))return null;
 const days=t.days.slice(0,31).map(d=>({title:s(d&&d.title,120),base:s(d&&d.base,60),stops:(Array.isArray(d&&d.stops)?d.stops:[]).map(String).filter((x,i,a)=>LM.byId[x]&&a.indexOf(x)===i).slice(0,12),note:s(d&&d.note,400)}));
 if(!days.length||!days.some(d=>d.stops.length||d.title))return null;
 return{title:s(t.title,120)||"My Sri Lanka trip",source:s(t.source,30),days};
}
const enc=t=>{const b=new TextEncoder().encode(JSON.stringify({title:t.title,source:t.source,days:t.days}));let r="";b.forEach(x=>r+=String.fromCharCode(x));return btoa(r).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"")};
const dec=x=>{try{const b=atob(x.replace(/-/g,"+").replace(/_/g,"/"));return clean(JSON.parse(new TextDecoder().decode(Uint8Array.from(b,c=>c.charCodeAt(0)))))}catch(_){return null}};
const link=t=>new URL("./#trip="+enc(t),location.href.split("#")[0].split("?")[0]).href;
const user=async()=>{const sb=window.LMSB;if(!sb)return null;const{data}=await sb.auth.getSession();return data.session&&data.session.user};
/* true when the trip is safely on the server */
async function push(t){try{const u=await user();if(!u)return false;const{error}=await window.LMSB.from("trips").upsert({id:t.id,title:t.title,source:t.source||null,days:t.days},{onConflict:"id"});return!error}catch(_){return false}}
let syncing=null;
function sync(){return syncing=syncing||(async()=>{try{
 const u=await user();if(!u)return;const sb=window.LMSB;
 for(const id of get(GONE)){const{error}=await sb.from("trips").delete().eq("id",id);if(!error)put(GONE,get(GONE).filter(x=>x!==id))}
 const{data,error}=await sb.from("trips").select("id,title,source,days,created_at").order("created_at",{ascending:false});if(error)return;
 const here=get(KEY),ids=new Set(data.map(d=>d.id)),dead=new Set(get(GONE));
 for(const t of here)if(!ids.has(t.id)&&(!t.uid||t.uid===u.id)&&!t.up)await push(t);
 const mine=data.filter(d=>!dead.has(d.id)).map(d=>{const c=clean(d);return c&&{...c,id:d.id,at:d.created_at,uid:u.id,up:1}}).filter(Boolean);
 const local=get(KEY).filter(t=>!ids.has(t.id)&&!t.up&&(!t.uid||t.uid===u.id));
 put(KEY,[...local.map(t=>({...t,uid:u.id})),...mine]);paint();
 }catch(_){}finally{syncing=null}})()}
function save(trip,then){
 const c=clean(trip);if(!c){LM.toast("That trip has no places we know yet");return}
 /* Google sign-in reloads the page, so remember what was being saved and finish it on return. */
 const go=async()=>{try{sessionStorage.removeItem(WAIT)}catch(_){}const t={...c,id:uuid(),at:new Date().toISOString()},u=await user().catch(()=>null);if(u)t.uid=u.id;
  put(KEY,[t,...get(KEY)]);LM.toast("Saved to My Trips");paint();then&&then(t);
  if(await push(t))put(KEY,get(KEY).map(x=>x.id===t.id?{...x,up:1}:x))};
 try{if(window.LMAUTH&&!window.LMAUTH.signedIn())sessionStorage.setItem(WAIT,JSON.stringify({at:Date.now(),trip:c}))}catch(_){}
 if(window.LMAUTH&&!window.LMAUTH.require("Sign in to save this itinerary to your trips.",go))return;
 go();
}
function remove(id){put(KEY,get(KEY).filter(t=>t.id!==id));put(GONE,[...new Set([...get(GONE),id])]);paint();sync()}

const css=`
.trow{display:flex;gap:12px;align-items:center;width:100%;border:0;border-bottom:1px solid var(--line);background:none;color:var(--ink);padding:12px 2px;font:inherit;text-align:left;cursor:pointer}
.trow i{flex:none;width:44px;height:44px;border-radius:12px;background:var(--sea);color:var(--ink);display:grid;place-items:center;font:700 18px "Lato",sans-serif}
.trow b{display:block;font-size:15px}.trow small{color:var(--mute);font-size:13px}
.tview{position:fixed;inset:0;z-index:58;background:rgba(5,15,22,.55);display:grid;place-items:center;padding:16px}
.tview>div{background:var(--bg);color:var(--ink);width:min(560px,100%);max-height:calc(100dvh - 32px);display:flex;flex-direction:column;border-radius:22px;box-shadow:var(--shadow);overflow:hidden}
.tview .th{display:flex;gap:12px;align-items:flex-start;padding:18px 18px 10px}.tview h2{margin:0;font-size:22px;flex:1;line-height:1.25}
.tview .tx{flex:none;border:0;background:var(--soft);color:var(--ink);width:44px;height:44px;border-radius:50%;font-size:20px;line-height:1;cursor:pointer}
.tview .tb{overflow:auto;padding:0 18px 12px}.tview .tf{display:flex;flex-wrap:wrap;gap:8px;padding:12px 18px calc(14px + env(safe-area-inset-bottom));border-top:1px solid var(--line)}
.tview .tf button{flex:1 1 auto;border:0;border-radius:999px;min-height:46px;padding:10px 14px;font:700 15px "Lato",sans-serif;background:var(--soft);color:var(--ink);cursor:pointer}.tview .tf .go{background:var(--btn);color:var(--on)}
.tday{padding:12px 0;border-top:1px solid var(--line)}.tday:first-child{border:0}.tday h3{margin:0 0 2px;font:700 16px "Lato",sans-serif}.tday p{margin:4px 0 6px;color:var(--mute);font-size:14px;line-height:1.45}
.tstop{display:flex;gap:10px;align-items:center;width:100%;border:0;background:none;color:var(--ink);font:inherit;text-align:left;padding:6px 0;min-height:56px;cursor:pointer}
.tstop .im{flex:none;width:52px;height:52px;border-radius:14px;background:color-mix(in srgb,var(--c) 14%,var(--bg)) center/cover;color:var(--c);display:grid;place-items:center}
.tstop b{display:block;font-size:15px}.tstop small{color:var(--mute);font-size:13px}
.tview button:focus-visible,.trow:focus-visible{outline:2px solid var(--link);outline-offset:2px}
@media(max-width:639px){.tview{padding:0;place-items:end stretch}.tview>div{width:100%;max-height:92dvh;border-radius:20px 20px 0 0}}
.tnum{width:26px;height:26px;border-radius:50%;background:#1a56a0;color:#fff;border:2px solid #fff;display:grid;place-items:center;font:700 12px "Lato",sans-serif;box-shadow:0 2px 6px rgba(0,0,0,.3)}
.tclear{position:fixed;left:12px;z-index:16;border:0;border-radius:999px;background:var(--ink);color:var(--bg);font:700 14px "Lato",sans-serif;padding:0 18px;min-height:44px;box-shadow:var(--shadow);cursor:pointer}`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);

const count=t=>t.days.reduce((n,d)=>n+d.stops.length,0);
const stopHTML=id=>{const p=LM.byId[id];if(!p)return"";const c=LM.COL[p.category];return`<button class="tstop" type="button" data-place="${esc(id)}" style="--c:${c}"><span class="im"${p.img?` style="background-image:url('${esc((LM.thumb||String)(p.img))}')"`:""}>${p.img?"":LM.svg(LM.ICO[p.category],24)}</span><span><b>${esc(p.name)}</b><small>${esc(LM.tc(p.subcategory))} · ${esc(p.nearest_town||p.district)}</small></span></button>`};
const daysHTML=t=>t.days.map((d,i)=>`<div class="tday"><h3>Day ${i+1}${d.title?`: ${esc(LM.tc(d.title))}`:""}</h3>${d.base&&!d.title.includes(d.base)?`<p>Stay in ${esc(d.base)}</p>`:""}${d.note?`<p>${esc(d.note)}</p>`:""}${d.stops.map(stopHTML).join("")}</div>`).join("");
let marks=[],closeView=null,faded=[];
/* While a trip is on the map the other places step back, so its numbers are easy to follow. */
const FADE=[["clusters","circle-opacity"],["clusters","circle-stroke-opacity"],["cluster-n","text-opacity"],["pts","icon-opacity"]];
function fade(on){const m=LM.map;try{if(on&&!faded.length)FADE.forEach(([l,k])=>{if(m.getLayer(l)){faded.push([l,k,m.getPaintProperty(l,k)]);m.setPaintProperty(l,k,.22)}});else if(!on){faded.forEach(([l,k,v])=>m.setPaintProperty(l,k,v));faded=[]}}catch(_){}}
function clearMap(){fade(false);marks.forEach(m=>m.remove());marks=[];const m=LM.map;try{if(m.getLayer("trip-line"))m.removeLayer("trip-line");if(m.getSource("trip-line"))m.removeSource("trip-line")}catch(_){}const b=$("tclear");if(b)b.remove()}
/* o.list: places of a guide, numbered as on its page, without a line between them */
function showOnMap(t,o){
 const list=!!(o&&o.list);
 clearMap();const pts=t.days.flatMap((d,i)=>d.stops.map(id=>({p:LM.byId[id],n:i+1}))).filter(x=>x.p);if(!pts.length)return;
 if(LM.showMap)LM.showMap();
 fade(true);
 const m=LM.map,co=pts.map(x=>[x.p.lon,x.p.lat]);
 pts.forEach(({p,n})=>{const e=document.createElement("button");e.type="button";e.className="tnum";e.textContent=n;e.addEventListener("click",v=>{v.stopPropagation();LM.openPlace(p.id)});marks.push(new maplibregl.Marker({element:e}).setLngLat([p.lon,p.lat]).addTo(m));e.setAttribute("aria-label",(list?"":"Day ")+n+": "+p.name)});
 if(!list)try{m.addSource("trip-line",{type:"geojson",data:{type:"Feature",properties:{},geometry:{type:"LineString",coordinates:co}}});m.addLayer({id:"trip-line",type:"line",source:"trip-line",paint:{"line-color":"#1a56a0","line-width":2.5,"line-dasharray":[2,2]}})}catch(_){}
 const b=co.reduce((a,c)=>a.extend(c),new maplibregl.LngLatBounds(co[0],co[0]));
 setTimeout(()=>{m.setPadding({top:0,bottom:0,left:0,right:0});const pd=LM.pad();if(document.body.classList.contains("asking"))pd.right=Math.max(pd.right,456);else if(innerWidth<640){pd.top+=60;pd.bottom+=84;pd.right=76}m.fitBounds(b,{padding:pd,maxZoom:12,duration:600})},60);
 const x=document.createElement("button");x.type="button";x.id="tclear";x.className="tclear";x.textContent=(o&&o.hide)||"Hide Trip";x.addEventListener("click",clearMap);if(matchMedia("(min-width:800px),(min-width:640px) and (max-height:500px)").matches){x.style.left=LM.pad().left-4+"px";x.style.bottom="42px"}else{x.style.bottom="auto";x.style.top=LM.pad().top+2+"px"}document.body.appendChild(x);
}
/* saved: a trip from My Trips (can be deleted); otherwise one that can be saved */
function open(trip,saved){
 const t=saved?trip:clean(trip);if(!t){LM.toast("That trip link doesn't work any more");return}
 if(closeView)closeView();
 const back=document.activeElement,w=document.createElement("div");w.className="tview";w.setAttribute("role","dialog");w.setAttribute("aria-modal","true");w.setAttribute("aria-label",t.title);
 w.innerHTML=`<div><div class="th"><h2>${esc(LM.tc(t.title))}</h2><button class="tx" type="button" aria-label="Close">×</button></div><div class="tb" tabindex="-1">${daysHTML(t)}<p style="color:var(--mute);font-size:13px">Check opening times, tickets and road conditions before you go.</p></div>
 <div class="tf">${saved?"":`<button class="go" type="button" data-t="save">Save to My Trips</button>`}<button type="button" data-t="map"${saved?' class="go"':""}>Show on Map</button><button type="button" data-t="share">Share</button>${saved?`<button type="button" data-t="del">Delete</button>`:""}</div></div>`;
 const close=()=>{w.remove();closeView=null;document.removeEventListener("keydown",key,true);if(back&&back.isConnected)back.focus({preventScroll:true})};closeView=close;
 const key=e=>{if(document.querySelector(".smodal"))return;if(e.key==="Escape"){e.stopPropagation();close()}else if(e.key==="Tab"){const f=[...w.querySelectorAll("button")],i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&(i<0||i===f.length-1)){e.preventDefault();f[0].focus()}}};
 document.addEventListener("keydown",key,true);
 w.addEventListener("click",async e=>{
  if(e.target===w||e.target.closest(".tx"))return close();
  const pl=e.target.closest("[data-place]");if(pl){close();document.dispatchEvent(new CustomEvent("lm:leave"));LM.openPlace(pl.dataset.place);return}
  const b=e.target.closest("[data-t]");if(!b)return;const a=b.dataset.t;
  if(a==="save")save(t,()=>{close();document.dispatchEvent(new CustomEvent("lm:leave"));LM.setView("mine")});
  else if(a==="map"){close();document.dispatchEvent(new CustomEvent("lm:leave"));showOnMap(t)}
  else if(a==="share"){const url=link(t);try{if(navigator.share)await navigator.share({title:t.title,url});else{await navigator.clipboard.writeText(url);LM.toast("Link copied")}}catch(_){}}
  else if(a==="del"){if(!b.dataset.sure){b.dataset.sure=1;b.textContent="Tap again to delete";return}close();remove(t.id);LM.toast("Trip deleted")}
 });
 document.body.appendChild(w);w.querySelector(".tx").focus({preventScroll:true});
}
function paint(){
 const el=$("mytrips");if(!el)return;const L=get(KEY);
 el.innerHTML=`<h3>My Itineraries · ${L.length}</h3>`+(L.length?L.map(t=>`<button class="trow" type="button" data-trip="${esc(t.id)}"><i>${t.days.length}</i><span><b>${esc(LM.tc(t.title))}</b><small>${t.days.length} day${t.days.length===1?"":"s"} · ${count(t)} places</small></span></button>`).join(""):`<p class="empty" style="padding:14px 6px">Ask the travel assistant to plan a trip, then save it here.</p>`)+`<div class="quick" style="margin:0 0 6px"><button class="qbtn hot" type="button" data-ask>Plan a New Trip</button></div>`;
}
$("mine").addEventListener("click",e=>{const r=e.target.closest("[data-trip]");if(r){const t=get(KEY).find(x=>x.id===r.dataset.trip);if(t)open(t,true)}});
document.addEventListener("lm:mine",paint);
/* /#trip=... links */
/* /#route=... and /#places=... come from the travel guides and go straight to the map. The line needs the map's own style, so wait for it, but not for ever. */
function direct(h){const m=/^#(route|places)=([\w./-]+)$/.exec(h);if(!m)return false;
 history.replaceState(null,"",location.pathname+location.search);
 const list=m[1]==="places",days=m[2].split(list?".":"/").slice(0,40).map(d=>({title:"",stops:list?[d]:d.split(".")}));
 if(!days.some(d=>d.stops.some(x=>LM.byId[x]))){LM.toast("That map link doesn't work any more");return true}
 const t0=Date.now();(function go(){if(!LM.ready&&Date.now()-t0<8000)return setTimeout(go,80);showOnMap({days},{list,hide:list?"Hide Places":"Hide Route"})})();return true}
function fromHash(){const h=location.hash;if(direct(h))return;if(!h.startsWith("#trip="))return;const t=dec(h.slice(6));history.replaceState(null,"",location.pathname+location.search);if(t)open(t);else LM.toast("That trip link doesn't work any more")}
/* Place ids can only be checked once the places are loaded. */
const ready=f=>LM.P.length?f():document.addEventListener("lm:ready",f,{once:true});
function resume(){let w=null;try{w=JSON.parse(sessionStorage.getItem(WAIT)||"null");sessionStorage.removeItem(WAIT)}catch(_){}
 if(w&&Date.now()-w.at<6e5)save(w.trip,()=>LM.setView("mine"))}
window.LMTrips={save,open,link,showOnMap,daysHTML,stopHTML,encode:enc,decode:dec,all:()=>get(KEY),sync};
if(window.LMSB)window.LMSB.auth.onAuthStateChange((ev,ss)=>{
 if(ev==="SIGNED_OUT"){put(KEY,get(KEY).filter(t=>!t.up&&!t.uid));put(GONE,[]);paint()}
 else if(ss&&ev!=="TOKEN_REFRESHED")setTimeout(()=>ready(()=>sync().then(()=>{if(ev==="INITIAL_SESSION"||location.hash.includes("access_token")||performance.now()<15000)resume()})),0)});
addEventListener("hashchange",fromHash);
ready(fromHash);
})();
