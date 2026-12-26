/* Sri Lanka Travel Map community layer: accounts, photo posts, likes, comments, feed, leaderboard, suggestions.
   Uses Supabase (public URL + publishable key; all access is protected by row level security). */
(function(){
"use strict";
const URL_="https://vcagxbtpwmefsvhkxzkl.supabase.co",KEY="sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm";
if(!window.supabase||!window.LM)return;
const sb=window.supabase.createClient(URL_,KEY,{auth:{persistSession:true,autoRefreshToken:true}});
const LM=window.LM,esc=LM.esc,$=id=>document.getElementById(id);
window.LMS=true;window.LMSB=sb;const SITEB="";
let me=null,profile=null;const photoUrl=p=>p?`${URL_}/storage/v1/object/public/photos/${p}`:"";const thumbPath=p=>p.replace(/\.jpg$/,"-t.jpg");
const ago=t=>{const s=(Date.now()-new Date(t))/1e3;if(s<60)return"just now";if(s<3600)return Math.floor(s/60)+"m ago";if(s<86400)return Math.floor(s/3600)+"h ago";if(s<2592e3)return Math.floor(s/86400)+"d ago";return new Date(t).toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric"})};
const nice=x=>{const m=(x&&x.message)||String(x||"");return /fetch|network|timeout|Load failed|NetworkError/i.test(m)?"Couldn't connect. Check your internet and try again.":m||"Something went wrong. Please try again."};
const tmo=(q,ms=12000)=>Promise.race([q,new Promise(r=>setTimeout(()=>r({data:null,error:{message:"timeout"}}),ms))]);
const retryBox=(msg,id)=>`<div class="sempty">${msg}<br><button class="sbtn ghost" type="button" id="${id}" style="margin-top:10px">Try Again</button></div>`;
const nameOf=r=>r.display_name||r.username||"Traveller";
const initials=n=>(n||"?").trim().split(/\s+/).slice(0,2).map(w=>w[0]).join("").toUpperCase();
const av=(r,s=34)=>r&&r.avatar_url?`<img class="sav" src="${esc(r.avatar_url)}" alt="" style="width:${s}px;height:${s}px">`:`<span class="sav" style="width:${s}px;height:${s}px">${esc(initials(nameOf(r||{})))}</span>`;

/* ---------- styles ---------- */
const css=`
.smodal{position:fixed;inset:0;z-index:80;background:rgba(5,15,22,.55);display:grid;place-items:center;padding:16px;backdrop-filter:blur(4px)}
.smodal>div{background:var(--bg);color:var(--ink);width:min(440px,100%);max-height:calc(100vh - 32px);overflow:auto;border-radius:22px;box-shadow:var(--shadow);padding:22px}
.smodal h2{margin:0 0 4px;font-size:21px}.smodal p.sub{margin:0 0 16px;color:var(--mute);font-size:14px}
.smodal label{display:block;font-size:12px;font-weight:700;color:var(--mute);margin:12px 0 5px}
.smodal input,.smodal textarea,.smodal select{width:100%;box-sizing:border-box;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:12px;padding:11px 12px;font:inherit;font-size:16px}
.smodal textarea{min-height:84px;resize:vertical} .smodal a{color:var(--ink);text-decoration-color:var(--acc);text-underline-offset:2px;font-weight:700}
.sbtn{border:0;border-radius:999px;background:var(--brand);color:#fff;font-weight:700;padding:12px 18px;min-height:44px;cursor:pointer;font:inherit;font-weight:700}
.sbtn.ghost{background:var(--soft);color:var(--ink)}.sbtn.full{width:100%;margin-top:16px}.sbtn:disabled{opacity:.55;cursor:default}
.srow{display:flex;gap:8px;align-items:center}.srow.end{justify-content:flex-end;margin-top:16px}
.slink{background:none;border:0;color:var(--brand);font-weight:700;cursor:pointer;padding:6px 0;font:inherit;font-weight:700}
@media(prefers-color-scheme:dark){.slink{color:var(--acc)}}
.sgoogle{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:48px;border:1px solid var(--line);background:#fff;color:#1f1f1f;border-radius:999px;font:inherit;font-weight:700;font-size:15px;cursor:pointer;padding:10px 18px;box-shadow:0 1px 2px rgba(120,70,30,.08)}
.sgoogle:hover{background:#fff7ee}.sgoogle:disabled{opacity:.6;cursor:default}.sgoogle svg{flex:none}
.sor{display:flex;align-items:center;gap:10px;color:var(--mute);font-size:12px;font-weight:700;margin:14px 0 2px;text-transform:uppercase;letter-spacing:.06em}.sor:before,.sor:after{content:"";flex:1;height:1px;background:var(--line)}
.serr{color:#c0392b;font-size:13px;margin-top:10px;min-height:1em}
.sx{float:right;border:0;background:var(--soft);color:var(--ink);width:44px;height:44px;border-radius:50%;cursor:pointer;font-size:18px;line-height:1}
.sav{display:inline-grid;place-items:center;border-radius:50%;background:var(--maroon);color:#fff;font-size:12px;font-weight:700;flex:none;object-fit:cover}
.spick{display:grid;place-items:center;border:2px dashed var(--line);border-radius:16px;min-height:170px;cursor:pointer;background:var(--soft) center/cover no-repeat;color:var(--mute);font-weight:700;text-align:center;padding:10px}
.sposts{display:grid;gap:12px}.spost{border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--bg)}
.spost .h{display:flex;gap:10px;align-items:center;padding:10px 12px}.spost .h b{display:block;font-size:14px}.spost .h small{color:var(--mute);font-size:12px}
.spost img.ph{display:block;width:100%;max-height:420px;object-fit:cover;background:var(--soft);cursor:zoom-in}
.spost .c{padding:10px 12px 0;font-size:14px;white-space:pre-wrap;word-break:break-word}
.spost .a{display:flex;gap:4px;padding:6px 6px 8px;align-items:center}
.spost .a button{border:0;background:none;color:var(--ink);font:inherit;font-size:14px;font-weight:700;padding:8px 10px;border-radius:10px;cursor:pointer;display:flex;gap:6px;align-items:center;min-height:40px}
.spost .a button:hover{background:var(--soft)}.spost .a button[aria-pressed=true]{color:#e0245e}.spost .a .sp{flex:1}
.spost .pl{margin:0 12px;font-size:12px;font-weight:700;color:var(--mute);background:none;border:0;padding:8px 0 0;cursor:pointer;text-align:left}
.scom{padding:0 12px 12px}.scom div{font-size:13px;padding:5px 0;border-top:1px solid var(--line)}.scom div b{margin-right:6px}.scom small{color:var(--mute)}
.scom form{display:flex;gap:6px;margin-top:6px}.scom input{flex:1;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:999px;padding:9px 12px;font:inherit;font-size:16px}
.scta{display:flex;gap:10px;align-items:center;justify-content:space-between;background:var(--soft);border-radius:16px;padding:12px 14px;margin:8px 0}
.scta span{font-size:13px;color:var(--mute)} #fjoin{flex:none;white-space:nowrap}.scta b{display:block;color:var(--ink);font-size:14px}
.sfirst{position:absolute;left:12px;bottom:12px;background:rgba(0,0,0,.55);color:#fff;font-size:12px;padding:5px 10px;border-radius:999px;font-weight:700}
.slb{display:grid;gap:6px}.slb div{display:flex;gap:10px;align-items:center;padding:8px 10px;border-radius:12px;background:var(--soft);font-size:14px}.slb div i{font-style:normal;font-weight:700;width:22px;color:var(--mute)}.slb div b{flex:1}.slb div em{font-style:normal;font-weight:700}
.sfeedtop{display:flex;gap:8px;margin:6px 0 4px}.sfeedtop button{flex:1}
.sempty{text-align:center;color:var(--mute);padding:28px 10px;font-size:14px}
.slight{position:fixed;inset:0;z-index:90;background:rgba(0,0,0,.92);display:grid;place-items:center;cursor:zoom-out}.slight img{max-width:96vw;max-height:92vh;border-radius:8px}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);

/* ---------- modal helper ---------- */
function modal(html,onMount){
 const w=document.createElement("div");w.className="smodal";w.setAttribute("role","dialog");w.setAttribute("aria-modal","true");
 w.innerHTML=`<div><button class="sx" type="button" aria-label="Close">×</button>${html}</div>`;
 const close=()=>{w.remove();document.removeEventListener("keydown",k,true)};const k=e=>{if(e.key==="Escape"){e.stopPropagation();close()}};
 w.addEventListener("click",e=>{if(e.target===w||e.target.classList.contains("sx"))close()});document.addEventListener("keydown",k,true);
 document.body.appendChild(w);const f=w.querySelector("input,textarea");if(f&&matchMedia("(pointer:fine)").matches)f.focus();
 onMount&&onMount(w.firstElementChild,close);return close;
}
function needAuth(why,then){if(me)return true;authModal(why,"signup",then);return false}
/* lets the map app ask for sign-in before personal or contributing actions */
window.LMAUTH={signedIn:()=>!!me,require:(why,then,view)=>{if(me)return true;pendingView=view||null;authModal(why,"signup",then);return false}};
let pendingView=null;

/* ---------- auth ---------- */
function authModal(why,mode="signup",then){
 modal(`<h2 id="sat">${mode==="signup"?"Join Sri Lanka Travel Map":"Welcome Back"}</h2><p class="sub">${esc(why||"Share photos, track the places you've been and help other travellers.")}</p>
 <button class="sgoogle" type="button" id="sgoogle"><svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.2-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.2-.1-2.4-.4-3.5z"/></svg>Continue With Google</button><div class="sor">or use email</div>
 <form id="saf"><div id="snm"${mode==="signup"?"":" hidden"}><label for="sname">Your Name</label><input id="sname" autocomplete="name" maxlength="60"></div>
 <label for="semail">Email</label><input id="semail" type="email" autocomplete="email" required>
 <label for="spw">Password</label><input id="spw" type="password" autocomplete="${mode==="signup"?"new-password":"current-password"}" minlength="6" required>
 ${mode==="signup"?`<p style="font-size:12px;color:var(--mute);margin:12px 0 0">By creating an account you agree to our <a href="${SITEB}terms.html" target="_blank">terms</a>, <a href="${SITEB}community.html" target="_blank">community rules</a> and <a href="${SITEB}privacy.html" target="_blank">privacy policy</a>.</p>`:""}<div class="serr" id="serr"></div><button class="sbtn full" id="sgo" type="submit">${mode==="signup"?"Create Account":"Sign In"}</button></form>
 <p style="text-align:center;margin:12px 0 0;font-size:14px" id="ssw">${mode==="signup"?'Already a member? <button class="slink" type="button" data-m="signin">Sign In</button>':'New here? <button class="slink" type="button" data-m="signup">Create an Account</button>'}</p>
 <p style="text-align:center;margin:4px 0 0"><button class="slink" type="button" id="sforgot"${mode==="signin"?"":" hidden"}>Forgot Password?</button></p>`,(el,close)=>{
  el.querySelector("#sgoogle").addEventListener("click",async e=>{const b=e.currentTarget,er=el.querySelector("#serr");b.disabled=true;er.textContent="";
   try{sessionStorage.setItem("lm_auth_back",location.hash||"");if(pendingView)sessionStorage.setItem("lm_auth_view",pendingView)}catch(_){}
   const{error}=await sb.auth.signInWithOAuth({provider:"google",options:{redirectTo:location.origin+location.pathname,queryParams:{prompt:"select_account"}}});
   if(error){er.textContent=/not enabled|Unsupported provider/i.test(error.message)?"Google sign-in isn't switched on yet. Please use email for now.":nice(error);b.disabled=false}});
  el.querySelector("#ssw").addEventListener("click",e=>{const m=e.target.dataset&&e.target.dataset.m;if(m){close();authModal(why,m,then)}});
  el.querySelector("#sforgot").addEventListener("click",async()=>{const em=el.querySelector("#semail").value.trim();if(!em){el.querySelector("#serr").textContent="Type your email first.";return}
   const{error}=await sb.auth.resetPasswordForEmail(em,{redirectTo:location.origin+location.pathname});el.querySelector("#serr").textContent=error?nice(error):"If that email has an account, a reset link is on its way."});
  el.querySelector("#saf").addEventListener("submit",async e=>{e.preventDefault();const b=el.querySelector("#sgo"),er=el.querySelector("#serr");b.disabled=true;er.textContent="";
   const email=el.querySelector("#semail").value.trim(),password=el.querySelector("#spw").value;
   try{let r;if(mode==="signup"){const full_name=el.querySelector("#sname").value.trim();r=await sb.auth.signUp({email,password,options:{data:{full_name}}})}
    else r=await sb.auth.signInWithPassword({email,password});
    if(r.error)throw r.error;
    if(!r.data.session){er.textContent="Check your email to confirm your account, then sign in.";b.disabled=false;return}
    me=r.data.session.user;close();LM.toast(mode==="signup"?"Welcome to Sri Lanka Travel Map!":"Signed in");pendingView=null;then&&then()}
   catch(x){er.textContent=/Invalid login/i.test(x.message)?"Email or password is not right.":/already registered/i.test(x.message)?"That email already has an account. Try signing in.":nice(x);b.disabled=false}});
 });
}
function profileModal(){
 if(!me)return authModal();
 const p=profile||{};
 modal(`<div class="srow" style="gap:12px;margin-bottom:8px">${av(p,52)}<div><h2 style="margin:0">${esc(nameOf(p))}</h2><p class="sub" style="margin:0">${esc(me.email||"")}</p></div></div>
 <p class="sub" id="sstats">Loading your stats…</p>
 <form id="spf"><label for="pdn">Display Name</label><input id="pdn" maxlength="60" value="${esc(p.display_name||"")}">
 <label for="pun">Username (a–z, 0–9, _)</label><input id="pun" maxlength="24" pattern="[a-z0-9_]{3,24}" value="${esc(p.username||"")}">
 <label for="pht">Home Town</label><input id="pht" maxlength="60" value="${esc(p.home_town||"")}">
 <label for="pbio">About You</label><textarea id="pbio" maxlength="280">${esc(p.bio||"")}</textarea>
 <div class="serr" id="perr"></div>
 <div class="srow end"><button class="sbtn ghost" type="button" id="pout">Sign Out</button><button class="sbtn" type="submit">Save</button></div></form>
 <p style="font-size:13px;margin:18px 0 0;color:var(--mute)" id="pmore"><a href="${SITEB}privacy.html">Privacy</a> · <a href="${SITEB}terms.html">Terms</a> · <a href="${SITEB}community.html">Community rules</a> · <button class="slink" type="button" id="pdel" style="color:#c0392b">Delete My Account</button></p>`,async(el,close)=>{
  el.querySelector("#pout").addEventListener("click",async()=>{await sb.auth.signOut();close();LM.toast("Signed out")});
  el.querySelector("#pdel").addEventListener("click",async e=>{const b=e.target;if(!b.dataset.armed){b.dataset.armed=1;b.textContent="Tap again to delete your account, photos, comments and likes forever";return}
   b.disabled=true;b.textContent="Deleting…";
   try{const{data:files}=await sb.storage.from("photos").list(me.id,{limit:1000});if(files&&files.length)await sb.storage.from("photos").remove(files.map(f=>`${me.id}/${f.name}`));
    const{data:sts}=await sb.from("stay_submissions").select("photos").eq("user_id",me.id);const sp=[...new Set((sts||[]).flatMap(s=>s.photos))];if(sp.length)await sb.storage.from("stays").remove(sp.flatMap(n=>[n,thumbPath(n)]));
    const{error}=await sb.rpc("delete_my_account");if(error)throw error;await sb.auth.signOut();close();LM.toast("Your account has been deleted")}
   catch(x){b.disabled=false;b.textContent="Couldn't delete: "+nice(x)}});
  sb.from("admins").select("user_id").eq("user_id",me.id).maybeSingle().then(({data})=>{if(data){const m=el.querySelector("#pmore");if(m)m.insertAdjacentHTML("afterbegin",`<a href="${SITEB}admin.html"><b>Moderation</b></a> · `)}});
  el.querySelector("#spf").addEventListener("submit",async e=>{e.preventDefault();const er=el.querySelector("#perr");er.textContent="";
   const upd={display_name:el.querySelector("#pdn").value.trim()||null,username:el.querySelector("#pun").value.trim().toLowerCase()||null,home_town:el.querySelector("#pht").value.trim()||null,bio:el.querySelector("#pbio").value.trim()||null};
   const{error}=await sb.from("profiles").update(upd).eq("id",me.id);
   if(error){er.textContent=/duplicate|unique/i.test(error.message)?"That username is taken.":/check/i.test(error.message)?"Usernames are 3 to 24 letters, numbers or _.":nice(error);return}
   profile={...profile,...upd};paintMe();close();LM.toast("Profile saved")});
  const[a,b]=await Promise.all([sb.from("posts").select("id",{count:"exact",head:true}).eq("user_id",me.id),sb.from("visits").select("place_id",{count:"exact",head:true}).eq("user_id",me.id)]);
  const s=el.querySelector("#sstats");if(s)s.textContent=`${b.count||0} places visited · ${a.count||0} photos shared`;
 });
}
function paintMe(){const b=$("me");if(!b)return;if(me){const n=nameOf(profile||{});b.innerHTML=profile&&profile.avatar_url?`<img src="${esc(profile.avatar_url)}" alt="" style="width:100%;height:100%;border-radius:12px;object-fit:cover">`:esc(initials(n));b.setAttribute("aria-label","Your profile: "+n)}
 else{b.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>';b.setAttribute("aria-label","Sign in or create an account")}}
$("me").addEventListener("click",()=>me?profileModal():authModal());

/* ---------- sync saves + visits ---------- */
function persist(){try{localStorage.setItem("lm_saved",JSON.stringify([...LM.SAVED]));localStorage.setItem("lm_been",JSON.stringify([...LM.BEEN]))}catch(_){}}
async function sync(){
 if(!me)return;
 const[v,s]=await Promise.all([sb.from("visits").select("place_id"),sb.from("saves").select("place_id")]);
 if(v.error||s.error)return;
 const sv=new Set(v.data.map(r=>r.place_id)),ss=new Set(s.data.map(r=>r.place_id));
 const upV=[...LM.BEEN].filter(id=>!sv.has(id)).map(place_id=>({place_id})),upS=[...LM.SAVED].filter(id=>!ss.has(id)).map(place_id=>({place_id}));
 if(upV.length)await sb.from("visits").upsert(upV,{onConflict:"user_id,place_id",ignoreDuplicates:true});
 if(upS.length)await sb.from("saves").upsert(upS,{onConflict:"user_id,place_id",ignoreDuplicates:true});
 sv.forEach(id=>LM.byId[id]&&LM.BEEN.add(id));ss.forEach(id=>LM.byId[id]&&LM.SAVED.add(id));persist();LM.afterChange();
}
async function setRow(table,id,on){if(!me)return;if(on)await sb.from(table).upsert({place_id:id},{onConflict:"user_id,place_id",ignoreDuplicates:true});else await sb.from(table).delete().eq("user_id",me.id).eq("place_id",id)}
document.addEventListener("lm:been",e=>setRow("visits",e.detail.id,e.detail.on));
document.addEventListener("lm:save",e=>setRow("saves",e.detail.id,e.detail.on));

/* ---------- posts ---------- */
const HEART='<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21s-7.5-4.6-9.5-9.3C1.1 8.4 3.3 5 6.8 5c2 0 3.6 1.1 5.2 3 1.6-1.9 3.2-3 5.2-3 3.5 0 5.7 3.4 4.3 6.7C19.5 16.4 12 21 12 21z"/></svg>';
const BUBBLE='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>';
let myLikes=new Set();
async function loadLikes(ids){if(!me||!ids.length)return;const{data}=await sb.from("likes").select("post_id").eq("user_id",me.id).in("post_id",ids);(data||[]).forEach(r=>myLikes.add(r.post_id))}
function postHTML(r,showPlace){
 const p=LM.byId[r.place_id];
 return `<article class="spost" data-pid="${r.id}">
 <div class="h">${av(r)}<div style="flex:1;min-width:0"><b>${esc(nameOf(r))}</b><small>${ago(r.created_at)}${r.visited_on?" · visited "+esc(new Date(r.visited_on).toLocaleDateString("en-GB",{month:"short",year:"numeric"})):""}</small></div></div>
 ${r.photo_path?`<img class="ph" loading="lazy" src="${esc(photoUrl(thumbPath(r.photo_path)))}" data-full="${esc(photoUrl(r.photo_path))}" onerror="if(this.src!==this.dataset.full)this.src=this.dataset.full" alt="${esc((p?p.name:"Place")+" photo by "+nameOf(r))}">`:""}
 ${showPlace&&p?`<button class="pl" type="button" data-open="${esc(p.id)}">📍 ${esc(p.name)} · ${esc(p.district||"")}</button>`:""}
 ${r.caption?`<div class="c">${esc(r.caption)}</div>`:""}
 <div class="a"><button type="button" data-like aria-pressed="${myLikes.has(r.id)}">${HEART}<span>${r.like_count||0}</span></button><button type="button" data-com>${BUBBLE}<span>${r.comment_count||0}</span></button><span class="sp"></span>
 ${me&&me.id===r.user_id?'<button type="button" data-del>Delete</button>':'<button type="button" data-rep aria-label="Report this post">Report</button>'}</div>
 <div class="scom" hidden></div></article>`;
}
async function onPostClick(e){
 const art=e.target.closest(".spost");if(!art)return;const id=+art.dataset.pid;
 const op=e.target.closest("[data-open]");if(op){LM.setView("explore");LM.openPlace(op.dataset.open);return}
 if(e.target.matches("img.ph")){const l=document.createElement("div");l.className="slight";l.innerHTML=`<img src="${esc(e.target.dataset.full||e.target.src)}" alt="">`;l.onclick=()=>l.remove();document.body.appendChild(l);return}
 const b=e.target.closest("button");if(!b)return;
 if(b.hasAttribute("data-like")){if(!needAuth("Sign in to like photos."))return;const on=b.getAttribute("aria-pressed")!=="true",n=b.querySelector("span");
  b.setAttribute("aria-pressed",on);n.textContent=+n.textContent+(on?1:-1);
  const{error}=on?await sb.from("likes").insert({post_id:id}):await sb.from("likes").delete().eq("post_id",id).eq("user_id",me.id);
  if(error&&!/duplicate/i.test(error.message)){b.setAttribute("aria-pressed",!on);n.textContent=+n.textContent+(on?-1:1)}else on?myLikes.add(id):myLikes.delete(id)}
 else if(b.hasAttribute("data-com")){const box=art.querySelector(".scom");box.hidden=!box.hidden;if(!box.hidden)loadComments(id,box)}
 else if(b.hasAttribute("data-del")){if(!confirmInline(b))return;const{data}=await sb.from("posts").select("photo_path").eq("id",id).single();
  const{error}=await sb.from("posts").delete().eq("id",id);if(error)return LM.toast(nice(error));if(data&&data.photo_path)await sb.storage.from("photos").remove([data.photo_path,thumbPath(data.photo_path)]);art.remove();LM.toast("Post deleted")}
 else if(b.hasAttribute("data-rep")){if(!needAuth("Sign in to report a post."))return;if(!confirmInline(b,"Report?"))return;await sb.from("reports").insert({post_id:id,reason:"Reported from post"});b.textContent="Reported";b.disabled=true}
}
function confirmInline(b,label="Sure?"){if(b.dataset.armed){return true}b.dataset.armed=1;const t=b.textContent;b.textContent=label;setTimeout(()=>{if(b.isConnected){delete b.dataset.armed;b.textContent=t}},3000);return false}
async function loadComments(id,box){
 box.innerHTML='<small>Loading…</small>';
 const{data,error}=await sb.from("comments").select("id,body,created_at,user_id,profiles(display_name,username)").eq("post_id",id).eq("hidden",false).order("created_at").limit(100);
 if(error){box.innerHTML=`<small>${esc(nice(error))}</small>`;return}
 box.innerHTML=data.map(c=>`<div><b>${esc(nameOf(c.profiles||{}))}</b>${esc(c.body)} <small>${ago(c.created_at)}</small></div>`).join("")+
  `<form><input maxlength="500" placeholder="${me?"Add a comment…":"Sign in to comment"}" aria-label="Add a comment"><button class="sbtn" style="padding:8px 14px;min-height:38px">Post</button></form>`;
 box.querySelector("form").addEventListener("submit",async e=>{e.preventDefault();if(!needAuth("Sign in to comment."))return;const i=e.target.querySelector("input"),body=i.value.trim();if(!body)return;
  const{error}=await sb.from("comments").insert({post_id:id,body});if(error)return LM.toast(nice(error));
  const cnt=box.parentElement.querySelector("[data-com] span");cnt.textContent=+cnt.textContent+1;loadComments(id,box)});
}

/* ---------- place section ---------- */
let placeSeq=0;
async function renderPlace(pid){
 const el=$("social");if(!el)return;const seq=++placeSeq,p=LM.byId[pid];
 el.innerHTML=`<div class="block"><h3>Traveller Photos</h3><div class="scta"><div><b>Been to ${esc(p?p.name:"this place")}?</b><span>Share a photo and tips for other travellers.</span></div><button class="sbtn" type="button" id="spost">Share</button></div><div class="sposts" id="splist"><small style="color:var(--mute)">Loading photos…</small></div></div>`;
 $("spost").onclick=()=>composer(pid);
 const{data,error}=await tmo(sb.from("feed").select("*").eq("place_id",pid).order("created_at",{ascending:false}).limit(30));
 if(seq!==placeSeq)return;const list=$("splist");if(!list)return;
 if(error){list.innerHTML=retryBox("Couldn't load traveller photos right now.","sretry");$("sretry").onclick=()=>renderPlace(pid);return}
 await loadLikes(data.map(r=>r.id));if(seq!==placeSeq)return;
 list.innerHTML=data.length?data.map(r=>postHTML(r,false)).join(""):`<div class="sempty">No traveller photos yet. Be the first!</div>`;
 list.onclick=onPostClick;
 // first community photo becomes the hero for places with no photo
 const withPhoto=data.filter(r=>r.photo_path);
 if(p&&!p.img&&withPhoto.length){const first=withPhoto[withPhoto.length-1],hero=document.querySelector("#place .hero");
  if(hero){hero.classList.remove("np");hero.style.backgroundImage=`url('${photoUrl(first.photo_path)}')`;hero.style.position=hero.style.position||"relative";
   hero.querySelectorAll(":scope>div").forEach(d=>d.style.display="none");const t=document.createElement("span");t.className="sfirst";t.textContent="First Photo by "+nameOf(first);hero.appendChild(t)}}
}
document.addEventListener("lm:place",e=>renderPlace(e.detail));
document.addEventListener("lm:add",e=>composer(e.detail));

/* ---------- composer ---------- */
function resize(file,max=1600){return new Promise((res,rej)=>{const u=URL.createObjectURL(file),im=new Image();im.onload=()=>{let w=im.naturalWidth,h=im.naturalHeight;const k=Math.min(1,max/Math.max(w,h));w=Math.round(w*k);h=Math.round(h*k);
 const c=document.createElement("canvas");c.width=w;c.height=h;c.getContext("2d").drawImage(im,0,0,w,h);URL.revokeObjectURL(u);c.toBlob(b=>b?res(b):rej(new Error("Could not read that photo")),"image/jpeg",.84)};im.onerror=()=>{URL.revokeObjectURL(u);rej(new Error("Could not read that photo"))};im.src=u})}
function composer(pid){
 const p=LM.byId[pid];if(!p)return;if(!needAuth(`Sign in to share your photo of ${p.name}.`))return;
 let blob=null,thumb=null;
 modal(`<h2>Share ${esc(p.name)}</h2><p class="sub">Your photo helps other travellers decide where to go.</p>
 <label class="spick" id="cpick" for="cfile">Tap to Choose a Photo</label><input id="cfile" type="file" accept="image/*" hidden>
 <label for="ccap">Caption and Tips</label><textarea id="ccap" maxlength="1000" placeholder="Road conditions, best time to visit, entry fee, parking…"></textarea>
 <label for="cwhen">When Did You Visit?</label><input id="cwhen" type="month" max="${new Date().toISOString().slice(0,7)}">
 <div class="serr" id="cerr"></div><button class="sbtn full" id="cgo" type="button">Post</button>`,(el,close)=>{
  el.querySelector("#cfile").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;const pk=el.querySelector("#cpick");pk.textContent="Preparing photo…";
   try{blob=await resize(f);thumb=await resize(f,720);pk.style.backgroundImage=`url('${URL.createObjectURL(blob)}')`;pk.textContent=""}catch(x){pk.textContent=x.message;blob=null}});
  el.querySelector("#cgo").addEventListener("click",async()=>{const b=el.querySelector("#cgo"),er=el.querySelector("#cerr"),cap=el.querySelector("#ccap").value.trim(),when=el.querySelector("#cwhen").value;
   if(!blob&&!cap){er.textContent="Add a photo or a few words.";return}b.disabled=true;b.textContent="Posting…";er.textContent="";
   try{let path=null;if(blob){path=`${me.id}/${Date.now()}-${pid}.jpg`;const up=await sb.storage.from("photos").upload(path,blob,{contentType:"image/jpeg",cacheControl:"31536000"});if(up.error)throw up.error;if(thumb)await sb.storage.from("photos").upload(thumbPath(path),thumb,{contentType:"image/jpeg",cacheControl:"31536000"})}
    const{error}=await sb.from("posts").insert({place_id:pid,caption:cap||null,photo_path:path,visited_on:when?when+"-01":null});if(error)throw error;
    if(!LM.BEEN.has(pid)){LM.BEEN.add(pid);persist();setRow("visits",pid,true);LM.afterChange()}
    close();LM.toast("Posted! Thanks for sharing.");if(LM.cur===pid)renderPlace(pid)}
   catch(x){er.textContent=nice(x);b.disabled=false;b.textContent="Post"}});
 });
}

/* ---------- feed view ---------- */
let feedMode="latest";
async function renderFeed(){
 const el=$("feed");if(!el)return;
 el.innerHTML=`<div class="scta"><div><b>${me?"Hi "+esc(nameOf(profile||{}).split(" ")[0])+"!":"The Sri Lanka Travel Map Community"}</b><span>${me?"Share a photo from any place page.":"Photos from travellers around Sri Lanka. Sign up free to post your own, like and comment."}</span></div>${me?"":'<button class="sbtn" type="button" id="fjoin">Join to Post</button>'}</div>
 <div class="sfeedtop"><button class="sbtn${feedMode==="latest"?"":" ghost"}" type="button" data-fm="latest">Latest Photos</button><button class="sbtn${feedMode==="top"?"":" ghost"}" type="button" data-fm="top">Top Travellers</button></div><div id="fbody" class="sposts"><small style="color:var(--mute)">Loading…</small></div>`;
 const j=$("fjoin");if(j)j.onclick=()=>authModal();
 el.querySelectorAll("[data-fm]").forEach(b=>b.onclick=()=>{feedMode=b.dataset.fm;renderFeed()});
 const body=$("fbody");
 if(feedMode==="top"){const{data,error}=await tmo(sb.from("leaderboard").select("*").limit(50));if(error){body.innerHTML=retryBox("Couldn't load the leaderboard. Check your connection.","fretry");$("fretry").onclick=renderFeed;return}
  body.className="slb";body.innerHTML=data.length?data.map((r,i)=>`<div><i>${i+1}</i>${av(r,30)}<b>${esc(nameOf(r))}</b><em>${r.places_visited}</em></div>`).join(""):`<div class="sempty">No travellers on the board yet. Mark places as visited to climb it.</div>`;return}
 const{data,error}=await tmo(sb.from("feed").select("*").order("created_at",{ascending:false}).limit(40));
 if(error){body.innerHTML=retryBox("Couldn't load traveller photos. Check your connection.","fretry");$("fretry").onclick=renderFeed;return}
 await loadLikes(data.map(r=>r.id));
 body.innerHTML=data.length?data.map(r=>postHTML(r,true)).join(""):`<div class="sempty">No posts yet. Open any place and tap <b>Share</b> to post the very first photo.</div>`;
 body.onclick=onPostClick;
}
document.addEventListener("lm:feed",renderFeed);

/* ---------- suggest a place ---------- */
document.addEventListener("lm:suggest",()=>{
 if(!needAuth("Sign in to add a missing place."))return;
 const cats=Object.keys(LM.COL),c=LM.map.getCenter();let ll={lat:+c.lat.toFixed(5),lon:+c.lng.toFixed(5)};
 modal(`<h2>Add a Missing Place</h2><p class="sub">We'll review it and add it to the map.</p>
 <label for="gname">Place Name</label><input id="gname" maxlength="120" required>
 <label for="gcat">Category</label><select id="gcat">${cats.map(x=>`<option value="${esc(x)}">${esc(LM.tc(x))}</option>`).join("")}</select>
 <label>Location</label><div class="srow"><span id="gll" style="flex:1;font-size:14px">Map centre: ${ll.lat}, ${ll.lon}</span><button class="sbtn ghost" type="button" id="ghere">Use My Location</button></div>
 <label for="gnote">Directions or Notes</label><textarea id="gnote" maxlength="1000" placeholder="How to get there, what makes it special…"></textarea>
 <div class="serr" id="gerr"></div><button class="sbtn full" id="ggo" type="button">Send Suggestion</button>`,(el,close)=>{
  el.querySelector("#ghere").onclick=()=>{if(!navigator.geolocation)return;navigator.geolocation.getCurrentPosition(p=>{ll={lat:+p.coords.latitude.toFixed(5),lon:+p.coords.longitude.toFixed(5)};el.querySelector("#gll").textContent=`Your location: ${ll.lat}, ${ll.lon}`},()=>{el.querySelector("#gerr").textContent="Couldn't get your location. Move the map to the place instead."})};
  el.querySelector("#ggo").onclick=async()=>{const er=el.querySelector("#gerr"),name=el.querySelector("#gname").value.trim();if(name.length<2){er.textContent="Add the place name.";return}
   if(ll.lat<5.5||ll.lat>10.2||ll.lon<79.3||ll.lon>82.2){er.textContent="That location is outside Sri Lanka. Move the map to the place.";return}
   const{error}=await sb.from("place_suggestions").insert({name,category:el.querySelector("#gcat").value,lat:ll.lat,lon:ll.lon,note:el.querySelector("#gnote").value.trim()||null});
   if(error){er.textContent=nice(error);return}close();LM.toast("Thanks! We'll review your suggestion.")};
 });
});

/* ---------- session ---------- */
async function loadProfile(){if(!me){profile=null;return}const{data}=await sb.from("profiles").select("*").eq("id",me.id).maybeSingle();profile=data||{display_name:(me.user_metadata||{}).full_name}}
/* back from Google: show errors, reopen the place the visitor was on */
(function(){const q=new URLSearchParams(location.search+"&"+location.hash.slice(1));const d=q.get("error_description");
 if(d){history.replaceState(null,"",location.pathname);try{sessionStorage.removeItem("lm_auth_back");sessionStorage.removeItem("lm_auth_next")}catch(_){}setTimeout(()=>LM.toast(/cancel|denied/i.test(d)?"Google sign-in was cancelled":"Google sign-in didn't work. Please try again."),300)}})();
function backAfterAuth(){try{const n=sessionStorage.getItem("lm_auth_next");sessionStorage.removeItem("lm_auth_next");/* the owner page signs people in through the home page */if(n&&/^stays\/owner\.html(\?stay=([nwr]\d{1,12}|new))?$/.test(n)){location.replace(n);return}}catch(_){}
 let h="",v=null;try{h=sessionStorage.getItem("lm_auth_back");v=sessionStorage.getItem("lm_auth_view");sessionStorage.removeItem("lm_auth_view");if(h===null)return;sessionStorage.removeItem("lm_auth_back")}catch(_){return}
 if(v&&LM.setView)LM.setView(v);
 LM.toast("Signed in with Google");const id=(h||"").slice(1);if(id&&LM.byId&&LM.byId[id]){history.replaceState(null,"",location.pathname+h);LM.openPlace(id,true,false)}}
sb.auth.onAuthStateChange((ev,session)=>{const was=me&&me.id;me=session?session.user:null;if(!me&&was&&LM.setView&&($("mine")&&!$("mine").hidden||$("feed")&&!$("feed").hidden))LM.setView("explore");if(ev==="SIGNED_IN"&&me)setTimeout(backAfterAuth,0);
 if((me&&me.id)!==was){myLikes=new Set();setTimeout(async()=>{await loadProfile();paintMe();await sync();if(LM.cur)renderPlace(LM.cur);if(!$("feed").hidden)renderFeed()},0)}});
paintMe();
if(LM.cur)renderPlace(LM.cur);
})();
