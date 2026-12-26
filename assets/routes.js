/* Live map on the ready-made route pages. The drawn map stays in place until this one is ready, or if it can't load. */
(function(){
"use strict";
var box=document.getElementById("rbox"),chips=document.getElementById("rchips"),el=document.getElementById("rdata");if(!box||!el)return;
var D=JSON.parse(el.textContent),RM=matchMedia("(prefers-reduced-motion: reduce)").matches,started=false;
function add(tag,at){return new Promise(function(ok,no){var n=document.createElement(tag);for(var k in at)n[k]=at[k];n.onload=ok;n.onerror=no;document.head.appendChild(n)})}
function start(){if(started)return;started=true;
 Promise.all([add("link",{rel:"stylesheet",href:"../maplibre-gl.css"}),add("script",{src:"../maplibre-gl.js"}),fetch(D.geo).then(function(r){return r.json()})]).then(function(x){draw(x[2].days)}).catch(function(){started=false})}
function bounds(lines){var b=new maplibregl.LngLatBounds();lines.forEach(function(l){l.forEach(function(c){b.extend(c)})});return b}
function draw(days){
 var div=document.createElement("div");div.className="live";box.appendChild(div);var map;
 try{map=new maplibregl.Map({container:div,style:new URL("../map-style.json",location.href).href,bounds:bounds(days),fitBoundsOptions:{padding:36},maxBounds:[[77.5,4.4],[84,11.4]],cooperativeGestures:true,attributionControl:{compact:true}})}catch(_){div.remove();return}
 map.addControl(new maplibregl.NavigationControl({showCompass:false}),"top-right");
 var marks=[];
 map.on("load",function(){
  if(innerWidth<700){var at=div.querySelector(".maplibregl-ctrl-attrib");if(at){at.classList.remove("maplibregl-compact-show");at.removeAttribute("open")}}
  map.addSource("r",{type:"geojson",data:{type:"FeatureCollection",features:days.map(function(c,i){return{type:"Feature",properties:{d:i+1},geometry:{type:"LineString",coordinates:c}}})}});
  var lay={"line-join":"round","line-cap":"round"};
  map.addLayer({id:"rc",type:"line",source:"r",layout:lay,paint:{"line-color":"#fff","line-width":7}});
  map.addLayer({id:"rl",type:"line",source:"r",layout:lay,paint:{"line-color":"#1a56a0","line-width":4}});
  var seen={};
  D.stops.forEach(function(s){var key=s[4];if(seen[key]){seen[key].days.push(s[0]);return}
   var b=document.createElement("button");b.type="button";b.className="sk";b.style.setProperty("--c",s[5]);b.setAttribute("aria-label",s[1]+", day "+s[0]);
   var p=document.createElement("div"),t=document.createElement("span"),sm=document.createElement("small"),a=document.createElement("a");
   t.textContent=s[1];sm.textContent="Day "+s[0];a.textContent="Photos and Details";a.href="../place/"+s[4]+".html";p.append(t,sm,a);
   var m=new maplibregl.Marker({element:b}).setLngLat([s[3],s[2]]).setPopup(new maplibregl.Popup({offset:14,maxWidth:"240px"}).setDOMContent(p)).addTo(map);
   seen[key]={days:[s[0]],m:m};marks.push(seen[key])});
  D.nights.forEach(function(n){var k=document.createElement("div");k.className="mk";k.textContent=n[0];k.title="Sleep in "+n[1];new maplibregl.Marker({element:k}).setLngLat([n[2][1],n[2][0]]).addTo(map)});
  box.classList.add("on");chips.hidden=false;
 });
 chips.addEventListener("click",function(ev){var b=ev.target.closest("button");if(!b)return;var d=+b.dataset.d;
  chips.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});
  map.setPaintProperty("rl","line-color",d?["case",["==",["get","d"],d],"#1a56a0","#8a9aa0"]:"#1a56a0");
  map.setPaintProperty("rl","line-opacity",d?["case",["==",["get","d"],d],1,.55]:1);
  marks.forEach(function(k){k.m.getElement().style.display=!d||k.days.indexOf(d)>-1?"":"none";if(k.m.getPopup().isOpen())k.m.togglePopup()});
  var B=bounds(d?[days[d-1]]:days);if(d)D.stops.forEach(function(s){if(s[0]===d)B.extend([s[3],s[2]])});
  map.fitBounds(B,{padding:d?60:36,maxZoom:12,duration:RM?0:700});
  if(window.dataLayer)dataLayer.push({event:"route_day",route:location.pathname.split("/").pop(),day:d})});
}
if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){if(es.some(function(x){return x.isIntersecting})){io.disconnect();start()}},{rootMargin:"200px"});io.observe(box)}else start();
})();
