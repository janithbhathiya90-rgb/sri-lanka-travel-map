/* Travel budget calculator. Prices come from tools/budget_data.py (embedded in the page as #bdata). */
(function(){
"use strict";
function up(a,b){return Math.ceil(a/b)}
function get(L,k){return L.filter(function(x){return x.k===k})[0]}
/* Keep in step with total() in tools/budget_data.py */
function calc(D,s){
  var st=get(D.stay,s.stay),m=get(D.move,s.move),km=get(D.pace,s.pace).km*s.days,n=s.people,tr,a=s.who==="lk"?"l":"f";
  var rate=s.rate==null?st.rate:s.rate,food=s.meal==null?get(D.food,s.food).rate:s.meal;
  var stay=rate*(s.days-1)*(st.per==="bed"?n:up(n,2));
  if(m.k==="driver")tr=s.days*(n<=m.seats?m.veh_day:m.big_day*up(n,m.big_seats));
  else if(m.pp_km)tr=m.pp_km*km*n+m.tuk*s.days*up(n,3);
  else tr=up(n,m.seats)*(m.veh_km*km+(m.veh_day||0)*s.days+Math.max(0,km-(m.free_km||0)*s.days)*(m.over_km||0));
  var ac=0;D.acts.forEach(function(x){if(s.acts.indexOf(x.k)>=0)ac+=x[a]*n+(x[a+"g"]||0)*up(n,6)});
  var r={stay:stay,food:food*n*s.days,move:tr,acts:ac,extra:(s.extra||0)*n};
  r.total=r.stay+r.food+r.move+r.acts+r.extra;r.pp=r.total/n;return r;
}
if(typeof module!=="undefined"&&module.exports){module.exports=calc;return}

var D=JSON.parse(document.getElementById("bdata").textContent),F=document.getElementById("bform"),$=function(i){return document.getElementById(i)};
var MAXD=60,MAXP=30,cur="LKR",used=false;
function num(v,lo,hi,d){v=String(v).trim();if(v==="")return d;v=Math.round(Number(v));return isFinite(v)?Math.min(hi,Math.max(lo,v)):d}
function val(n){var e=F.querySelector('[name="'+n+'"]:checked');return e&&e.value}
function state(){
  return {who:val("who"),days:num(F.days.value,1,MAXD,1),people:num(F.people.value,1,MAXP,1),stay:val("stay"),food:val("food"),move:val("move"),pace:val("pace"),
    rate:num(F.rate.value,0,1e6,null),meal:num(F.meal.value,0,1e5,null),extra:num(F.extra.value,0,1e7,0),
    acts:[].map.call(F.querySelectorAll('[name="acts"]:checked'),function(e){return e.value})};
}
function group(n){return String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g,",")}
function money(v){if(cur==="USD"){v/=D.usd;return "$"+group(v)}return "Rs "+group(v<1000?v:Math.round(v/100)*100)}
function plural(n,w){return n+" "+w+(n===1?"":"s")}
function text(id,t){var e=$(id);if(e.textContent!==t)e.textContent=t}
function link(s){
  var q=["who="+s.who,"days="+s.days,"people="+s.people,"stay="+s.stay,"food="+s.food,"move="+s.move,"pace="+s.pace];
  if(s.acts.length)q.push("acts="+s.acts.join("."));
  if(s.rate!=null&&s.rate!==get(D.stay,s.stay).rate)q.push("rate="+s.rate);
  if(s.meal!=null&&s.meal!==get(D.food,s.food).rate)q.push("meal="+s.meal);
  if(s.extra)q.push("extra="+s.extra);
  return location.pathname+"?"+q.join("&");
}
function prices(who){
  var a=who==="lk"?"l":"f";
  D.acts.forEach(function(x){if(who==="lk"&&x.ln){text("p-"+x.k,x.ln);return}var g=x[a+"g"],t=x[a]?money(x[a])+" each":(g?"":"Free");if(g)t+=(t?" + ":"")+money(g)+(x.name.indexOf("safari")>0?" per jeep":" per group");text("p-"+x.k,t)});
}
function draw(){
  var s=state(),r=calc(D,s),st=get(D.stay,s.stay),nights=s.days-1,rooms=up(s.people,2);
  prices(s.who);
  text("rpp",money(r.pp));text("bpp",money(r.pp));
  text("rrange","Allow for "+money(r.pp*.8)+" to "+money(r.pp*1.25)+" per person");
  text("rtot",money(r.total));
  text("rfor","for "+plural(s.people,"person").replace("persons","people")+", "+plural(s.days,"day"));
  ["stay","food","move","acts","extra"].forEach(function(k){text("v-"+k,money(r[k]/s.people));$("m-"+k).style.width=(r.total?r[k]/r.total*100:0)+"%"});
  text("n-stay",nights?plural(nights,"night")+(st.k==="free"?"":st.per==="bed"?", "+plural(s.people,"bed"):", "+plural(rooms,"room")):"No nights on a day trip");
  text("n-food",plural(s.days,"day"));
  text("n-move","About "+group(get(D.pace,s.pace).km*s.days)+" km");
  text("n-acts",s.acts.length?s.acts.length+" chosen"+(s.who==="lk"&&D.acts.some(function(x){return x.ln&&s.acts.indexOf(x.k)>=0})?", some local tickets not counted":""):"None chosen yet");
  $("row-extra").hidden=!r.extra;$("raterow").hidden=st.k==="free"||!nights;
  text("ratelab",st.per==="bed"?"Price per bed, per night (Rs)":"Price per room, per night (Rs)");
  var u=link(s);if(used)history.replaceState(null,"",u);
}
function reset(n){if(n==="stay")F.rate.value=get(D.stay,val("stay")).rate;if(n==="food")F.meal.value=get(D.food,val("food")).rate}
function touch(){if(!used){used=true;(window.dataLayer=window.dataLayer||[]).push({event:"budget_calculator_used"})}}
F.addEventListener("input",function(e){touch();reset(e.target.name);draw()});
F.addEventListener("change",function(e){var n=e.target.name;if(n==="days"||n==="people"){e.target.value=state()[n];draw()}if((n==="rate"||n==="meal")&&e.target.value===""){reset(n==="rate"?"stay":"food");draw()}});
F.addEventListener("submit",function(e){e.preventDefault()});
F.addEventListener("click",function(e){var b=e.target.closest("[data-step]");if(!b)return;var i=F[b.getAttribute("data-for")];
  i.value=num(Number(i.value)+Number(b.getAttribute("data-step")),1,Number(i.max),1);touch();draw()});
document.querySelector(".bcur").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;cur=b.value;
  [].forEach.call(this.children,function(x){x.setAttribute("aria-pressed",x===b)});draw()});
$("bshare").addEventListener("click",function(){var t=this,s=state(),r=calc(D,s),u=location.origin+link(s);
  function ok(){t.textContent="Link copied";setTimeout(function(){t.textContent="Share This Budget"},2500)}
  if(navigator.share)navigator.share({title:"Sri Lanka trip budget",text:"Our Sri Lanka trip: about "+money(r.pp)+" per person for "+plural(s.days,"day"),url:u}).catch(function(){});
  else if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,function(){})});
/* A shared link fills the form in. Unknown values are ignored. */
(function(){var q=new URLSearchParams(location.search);
  function pick(n){var v=q.get(n);[].forEach.call(F.querySelectorAll('[name="'+n+'"]'),function(e){if(e.value===v)e.checked=true})}
  ["who","stay","food","move","pace"].forEach(pick);reset("stay");reset("food");
  if(q.has("days"))F.days.value=num(q.get("days"),1,MAXD,3);if(q.has("people"))F.people.value=num(q.get("people"),1,MAXP,2);
  if(q.has("acts")){var a=q.get("acts").split(".");[].forEach.call(F.querySelectorAll('[name="acts"]'),function(e){e.checked=a.indexOf(e.value)>=0})}
  if(q.has("rate"))F.rate.value=num(q.get("rate"),0,1e6,F.rate.value);if(q.has("meal"))F.meal.value=num(q.get("meal"),0,1e5,F.meal.value);
  if(q.has("extra"))F.extra.value=num(q.get("extra"),0,1e7,"");
})();
/* Phones: the small total bar shows until the full result is on screen. */
if("IntersectionObserver" in window)new IntersectionObserver(function(es){$("bbar").classList.toggle("off",es[0].isIntersecting||es[0].boundingClientRect.top<0)},{threshold:.15}).observe($("bres"));
draw();
})();
