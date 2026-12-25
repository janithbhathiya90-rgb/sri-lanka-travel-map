/* Live weather on the map: a "Weather by town" button with the temperature, town badges over the map, and the nearest town's weather
   on an open place. Data and rules live in assets/weather.js; towns come from WT in index.html (written by tools/build_pages.py). */
(() => {
"use strict";
const $ = i => document.getElementById(i), W = window.LMWeather; if (!window.LM || !W) return;
const { map, esc, km, fmtKm } = LM, LAYERS = ["clusters", "cluster-n", "pts"];
const TOWNS = LM.WT.map(([name, lat, lon, alt, url]) => ({ name, lat, lon, alt, url }));
const track = (event, o) => { if (typeof dataLayer !== "undefined") dataLayer.push({ event, ...o }); };
const get = t => W.load(t.lat, t.lon, t.alt || undefined).then(s => { const c = W.current(s.j, Date.now()); if (!c) throw 0; return { c, days: W.summarise(s.j, Date.now()) }; });
const near = (lat, lon) => TOWNS.map(t => [t, km(lat, lon, t.lat, t.lon)]).sort((a, b) => a[1] - b[1])[0];
const today = D => D ? (D.over ? W.verdict(D).text : "Today: " + W.verdict(D).text.toLowerCase()) : "";

const st = document.createElement("style");
st.textContent = `.wxfab{display:flex;align-items:center;gap:8px;height:48px;padding:0 14px 0 9px;border:0;border-radius:16px;background:var(--bg);color:var(--ink);box-shadow:var(--shadow);font:700 14px/1.2 "Lato",sans-serif;cursor:pointer;text-align:left;white-space:nowrap}
.wxfab svg{width:30px;height:30px;flex:none}.wxfab small{display:block;font-weight:400;font-size:12.5px;color:var(--mute)}
.wxfab.on{background:var(--ink);color:var(--bg)}.wxfab.on small{color:inherit}
.wxb{display:flex;align-items:center;gap:4px;border:0;border-radius:14px;padding:3px 9px 3px 4px;min-height:40px;background:var(--bg);color:var(--ink);box-shadow:0 2px 8px rgba(0,0,0,.28);font:700 15px/1.1 "Lato",sans-serif;cursor:pointer;text-align:left}
.wxb svg{width:28px;height:28px;flex:none}.wxb small{display:block;font-weight:400;font-size:11.5px}
.wxfab:focus-visible,.wxb:focus-visible,.wxbar button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.wxpop .maplibregl-popup-content{background:var(--bg);color:var(--ink);border-radius:18px;padding:14px 16px;font:400 14px/1.45 "Lato",sans-serif;box-shadow:var(--shadow)}
.wxpop b{display:block;font-size:15px}.wxpop .t{font-size:24px;font-weight:700;margin-right:6px}.wxpop p{margin:4px 0}.wxpop a{color:var(--coral);font-weight:700}
.wxpop .maplibregl-popup-tip{display:none}.wxpop .maplibregl-popup-close-button{width:36px;height:36px;font-size:20px;color:var(--ink);border-radius:12px}
.pwx{display:flex;align-items:center;gap:10px;min-height:60px;margin:12px 0;padding:6px 14px 6px 8px;border-radius:14px;background:var(--soft);color:var(--ink);text-decoration:none;font-size:14px;line-height:1.35}
.pwx svg{width:38px;height:38px;flex:none}.pwx small{display:block;font-size:12.5px;color:var(--mute)}.pwx:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
@media(max-width:799px) and (min-height:501px),(max-width:639px){.top .wxfab{pointer-events:auto;margin:10px 0 0 auto}body:has(.maphint:not([hidden])) .top .wxfab{margin-top:88px}body.srch .wxfab,body:has(#sheet.detail) .wxfab{display:none}}
@media(min-width:640px) and (max-width:999px) and (max-height:500px){.wxfab span{font-size:0}}
@media(min-width:800px),(min-width:640px) and (max-height:500px){.fabs .wxfab{position:absolute;right:150px;bottom:0}}
@media(min-width:1360px){header.top{display:flex;align-items:flex-start;gap:10px}.top .searchbar{flex:1 1 300px;min-width:0}.top .wxfab{pointer-events:auto;flex:none;height:56px;border-radius:18px;padding:0 16px 0 11px}.top .chips{display:none}}
.wxbar a{color:inherit}.wxpop .cr{font-size:12px;color:var(--mute)}`;
document.head.appendChild(st);

/* ---------- Button: your nearest town, the middle of a zoomed-in map, or Colombo ---------- */
const fab = document.createElement("button");
fab.type = "button"; fab.className = "wxfab"; fab.id = "wxfab"; fab.setAttribute("aria-pressed", "false");
fab.innerHTML = W.icon("part") + "<span>Weather by town<small>Live</small></span>";
/* Wide screens: beside the search bar. Phones: under the category chips, over the sea. In between: with the other map buttons. */
const wide = matchMedia("(min-width:1360px)"), phone = matchMedia("(max-width:799px) and (min-height:501px),(max-width:639px)");
function seat() { if (wide.matches) document.querySelector(".top .searchbar").after(fab); else if (phone.matches) document.querySelector("header.top").append(fab); else $("fabs").prepend(fab); }
wide.addEventListener("change", seat); phone.addEventListener("change", seat); seat();
let on = false, turn = 0;
function pick() {
  if (map.getZoom() > map.getMinZoom() + 1.6) { const c = map.getCenter(); return near(c.lat, c.lng)[0]; }
  if (LM.me) { const n = near(LM.me[0], LM.me[1]); if (n[1] < 60) return n[0]; }
  return TOWNS[0];
}
function button() {
  const t = pick(), my = ++turn;
  if (on) return;
  get(t).then(({ c }) => { if (my !== turn || on) return;
    fab.innerHTML = W.icon(c.icon) + `<span>Weather by town<small>${Math.round(c.temp)}° ${esc(t.name)}</small></span>`;
    fab.setAttribute("aria-label", `Show live weather on the map. ${t.name} now: ${Math.round(c.temp)}°C, ${c.text.toLowerCase()}`);
  }).catch(() => {});
}

/* ---------- Town badges ---------- */
const marks = new Map(); let pop = null, bar = null;
function badge(t) {
  const el = document.createElement("button"); el.type = "button"; el.className = "wxb";
  el.innerHTML = W.icon("cloud") + `<span>…<small>${esc(t.name)}</small></span>`; el.setAttribute("aria-label", "Weather in " + t.name);
  el.addEventListener("click", e => { e.stopPropagation(); card(t); });
  const m = new maplibregl.Marker({ element: el }).setLngLat([t.lon, t.lat]).addTo(map);
  fill(t, el); marks.set(t, { m, el });
}
function fill(t, el) {
  get(t).then(({ c }) => { el.innerHTML = W.icon(c.icon) + `<span>${Math.round(c.temp)}°<small>${esc(t.name)}</small></span>`; el.setAttribute("aria-label", `${t.name}: ${Math.round(c.temp)}°C, ${c.text.toLowerCase()}. Show details`); })
    .catch(() => { el.querySelector("span").firstChild.textContent = "–"; });
}
/* Towns are listed most important first, so they keep their place when badges would overlap */
function place() {
  if (!on) return;
  const W_ = innerWidth, H = innerHeight, kept = [];
  TOWNS.forEach(t => {
    const p = map.project([t.lon, t.lat]), w = 27 + t.name.length * 3.4, inside = p.x > -40 && p.y > -30 && p.x < W_ + 40 && p.y < H + 30;
    const ok = inside && !kept.some(k => Math.abs(k.x - p.x) < k.w + w + 6 && Math.abs(k.y - p.y) < 46);
    if (ok) { kept.push({ x: p.x, y: p.y, w }); if (!marks.has(t)) badge(t); }
    else if (marks.has(t)) { marks.get(t).m.remove(); marks.delete(t); }
  });
}
function card(t) {
  if (pop) pop.remove();
  pop = new maplibregl.Popup({ className: "wxpop", maxWidth: "270px", offset: 22, focusAfterOpen: false }).setLngLat([t.lon, t.lat]).setHTML(`<b>${esc(t.name)}</b><p>Loading…</p>`).addTo(map);
  const mine = pop;
  get(t).then(({ c, days }) => mine.setHTML(`<b>${esc(t.name)} now</b><p><span class="t">${Math.round(c.temp)}°C</span>${c.text}</p><p>${c.mm === null ? "" : `Rain this hour: ${c.mm < .1 ? "none" : Math.round(c.mm * 10) / 10 + " mm"}<br>`}Wind: ${Math.round(c.wind)} km/h</p><p>${today(days[0])}</p><a href="${t.url}">5-day forecast</a><p class="cr">Estimate for this hour, MET Norway</p>`),
    () => mine.setHTML(`<b>${esc(t.name)}</b><p>The live weather could not load. Check your connection and try again.</p>`));
  track("weather_map_town", { weather_town: t.name });
}
function toggle(v) {
  if (v === on) return;
  on = v; fab.classList.toggle("on", on); fab.setAttribute("aria-pressed", on);
  LAYERS.forEach(l => map.getLayer(l) && map.setLayoutProperty(l, "visibility", on ? "none" : "visible"));
  if (on) {
    const tip = document.querySelector("#maphint .mx"); if (tip) tip.click();
    fab.innerHTML = W.icon("part") + "<span>Weather by town<small>Back to places</small></span>"; fab.setAttribute("aria-label", "Hide the weather and show places again");
    bar = document.createElement("div"); bar.className = "maperr maphint wxbar"; bar.setAttribute("role", "status");
    bar.innerHTML = '<span>Tap a town for its weather, or zoom in for more towns. Data: <a href="https://www.met.no/en" target="_blank" rel="noopener">MET Norway</a></span><button class="mx" type="button" aria-label="Hide the weather">×</button>';
    bar.querySelector("button").addEventListener("click", () => { toggle(false); fab.focus({ preventScroll: true }); });
    document.body.appendChild(bar); place(); const b = bar; setTimeout(() => b.remove(), 9000); /* it covers the north of the map */ track("weather_map_open");
  } else {
    marks.forEach(x => x.m.remove()); marks.clear(); if (pop) pop.remove(); if (bar) bar.remove(); button();
  }
}
function open() {
  const x = document.querySelector("#drawer.open [data-close]"); if (x) x.click();
  if (LM.cur || !LM.desktop()) LM.showMap();
  if (LM.ready) toggle(true); else map.once("load", () => setTimeout(() => toggle(true), 0));
}
fab.addEventListener("click", () => on ? toggle(false) : open());
map.on("moveend", () => { place(); button(); });
/* Looking for places again brings them back */
document.addEventListener("click", e => { if (on && e.target.closest("#chips button, #rcats button, #svp button")) toggle(false); });
$("q").addEventListener("input", () => toggle(false));
setInterval(() => { if (document.hidden) return; button(); marks.forEach((x, t) => fill(t, x.el)); }, 10 * 60e3);

/* ---------- An open place ---------- */
function onPlace(id) {
  toggle(false);
  const p = LM.byId[id], el = $("pwx"); if (!p || !el) return;
  const [t, d] = near(p.lat, p.lon);
  el.href = t.url; el.hidden = false; el.innerHTML = W.icon("cloud") + `<span>Weather in ${esc(t.name)}<small>Loading…</small></span>`;
  get(t).then(({ c, days }) => { el.innerHTML = W.icon(c.icon) + `<span><b>Now in ${esc(t.name)}: ${Math.round(c.temp)}°C, ${c.text.toLowerCase()}</b><small>${d < 2 ? "" : fmtKm(d) + " away · "}${today(days[0])} · 5-day forecast</small></span>`; })
    .catch(() => { el.querySelector("small").textContent = "5-day forecast"; });
}
document.addEventListener("lm:place", e => onPlace(e.detail));
if (LM.cur) onPlace(LM.cur);

/* /#weather opens the badges (used by the weather pages) */
const hash = () => { if (location.hash === "#weather") open(); };
addEventListener("hashchange", hash); hash(); button();
})();
