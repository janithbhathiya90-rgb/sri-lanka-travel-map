/* Long weekend planner: countdown to the next break, and trip ideas by town and kind of trip. */
(function(){
 var $=function(i){return document.getElementById(i)},all=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
 /* "Today" in Sri Lanka, wherever the visitor is */
 var now=new Date(Date.now()+330*6e4),today=Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate());
 function days(s){return Math.round((Date.parse(s+"T00:00:00Z")-today)/864e5)}
 function left(a,b){var n=days(a),m=days(b);return m<0?"Finished":n<=0?"On now":n===1?"Tomorrow":n+" days to go"}
 /* Hotel links carry the dates of the weekend. Once it has started, search without dates. */
 all("a[data-in]").forEach(function(a){if(days(a.dataset.in)>=0)return;var u=new URL(a.href);u.searchParams.delete("checkin");u.searchParams.delete("checkout");a.href=u.href;a.querySelector("small").textContent="Choose your dates"});
 var next=null;
 all("[data-start]").forEach(function(x){var t=left(x.dataset.start,x.dataset.end),o=x.querySelector(".left");if(o)o.textContent=t;
  if(t==="Finished")x.classList.add("past");else if(!next)next=x});
 var box=$("nextwk");
 if(box&&next){var a=next.querySelector("h2 a"),s=document.createElement("small"),b=document.createElement("strong"),p=document.createElement("span"),l=document.createElement("a");
  s.textContent=left(next.dataset.start,next.dataset.end)==="On now"?"This long weekend":"Next long weekend: "+left(next.dataset.start,next.dataset.end);b.textContent=a.textContent;
  p.textContent=next.querySelector(".dt b").textContent+" "+next.querySelector(".dt").lastChild.textContent+", "+next.querySelector(".small").firstChild.textContent.trim();
  l.className="btn go";l.href=a.getAttribute("href");l.textContent="See the Trip Ideas";
  box.append(s,b,p,document.createElement("br"),l);box.hidden=false}
 var f=$("pick");if(!f)return;f.hidden=false;f.addEventListener("submit",function(e){e.preventDefault()});
 var city=$("city"),tag="",KEY="lm_plan";
 try{var v=JSON.parse(localStorage.getItem(KEY)||"{}");if(v.c&&all("option",city).some(function(o){return o.value===v.c}))city.value=v.c}catch(_){}
 function km(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return Math.sqrt(x*x+y*y)*6371}
 function draw(){
  var at=city.value?city.value.split(",").map(Number):null;
  all(".pills button",f).forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.t===tag))});
  all(".wk").forEach(function(w){var g=w.querySelector(".grid"),n=0,c=all(".tcard",g);
   c.forEach(function(x,i){if(x._i==null)x._i=i;var q=x.dataset.at.split(",").map(Number);x._d=at?km(at[0],at[1],q[0],q[1]):x._i;
    x.querySelector(".far").textContent=at?" · "+(x._d<10?"close by":"about "+Math.round(x._d/5)*5+" km"):"";
    x.hidden=!!tag&&x.dataset.tag!==tag;if(!x.hidden)n++});
   c.sort(function(a,b){return a._d-b._d}).forEach(function(x){g.appendChild(x)});
   w.querySelector(".none").hidden=n>0});
  $("pickn").textContent=at?"Nearest trips first. Distances are in a straight line, so the road is longer.":"";
 }
 function track(k,v){(window.dataLayer=window.dataLayer||[]).push({event:"planner_filter",planner_filter:k,planner_value:v})}
 city.addEventListener("change",function(){try{localStorage.setItem(KEY,JSON.stringify({c:city.value}))}catch(_){}draw();track("town",city.selectedOptions[0].textContent)});
 f.addEventListener("click",function(e){var b=e.target.closest("[data-t]");if(!b)return;tag=b.dataset.t;draw();track("kind",tag||"all")});
 draw();
})();
