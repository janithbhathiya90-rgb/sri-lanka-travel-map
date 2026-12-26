/* Nearby services: ATMs, hospitals, pharmacies, supermarkets, fuel, police, tourist info, toilets and parking.
   Adds the "Services" button on the map, its panel, the map pins, and "Services nearby" on each place.
   services.json (built by tools/services/build.py from OpenStreetMap) is only downloaded when somebody uses this. */
(function () {
"use strict";
const LM = window.LM; if (!LM || !LM.map) return;
const { map, esc, fmtKm } = LM, $ = id => document.getElementById(id);
const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* key: [button label, singular, colour, icon (24x24, white on the colour)] */
const S = "stroke='#fff' stroke-width='2.2' fill='none' stroke-linecap='round' stroke-linejoin='round'";
const T = {
  bank: ["ATMs & banks", "Bank", "#1d6b4f", `<path d='M3 9.5 12 4l9 5.5zM5.5 12.5v5M10 12.5v5M14 12.5v5M18.5 12.5v5M3.5 20.5h17' ${S}/>`],
  hospital: ["Hospitals & clinics", "Medical centre", "#c62839", `<path d='M12 4.5v15M4.5 12h15' stroke='#fff' stroke-width='5' fill='none'/>`],
  pharmacy: ["Pharmacies", "Pharmacy", "#0b8494", `<path d='M8.5 21a4.6 4.6 0 0 1-3.3-7.9l7.9-7.9a4.6 4.6 0 0 1 6.6 6.6l-7.9 7.9A4.6 4.6 0 0 1 8.5 21zM9 9.2l6.7 6.7' ${S}/>`],
  shop: ["Supermarkets", "Supermarket", "#a8560f", `<path d='M3 4h2.5l2.3 11h10l2.2-8H6.5' ${S}/><circle cx='9' cy='19.5' r='1.7' fill='#fff'/><circle cx='16.5' cy='19.5' r='1.7' fill='#fff'/>`],
  fuel: ["Petrol stations", "Petrol station", "#5a4a9c", `<path d='M4.5 20.500V5a1.5 1.5 0 0 1 1.5-1.500h6A1.5 1.5 0 0 1 13.5 5v15.500M3 20.500h12M7 8h4M13.5 12h2a1.5 1.5 0 0 1 1.5 1.500V16a1.7 1.7 0 0 0 3.4 0V9L17.5 6' ${S}/>`],
  police: ["Police stations", "Police station", "#1f3f8f", `<path d='M12 3.5 19 6v5.500c0 4.3-2.9 7.3-7 9-4.1-1.7-7-4.7-7-9V6zM9 12l2.2 2.200L15.2 10' ${S}/>`],
  info: ["Tourist information", "Tourist information", "#2272b8", `<path d='M12 11v8' stroke='#fff' stroke-width='3.4' fill='none' stroke-linecap='round'/><circle cx='12' cy='5.6' r='2.2' fill='#fff'/>`],
  toilet: ["Public toilets", "Public toilet", "#4a5c66", `<circle cx='7.5' cy='4.8' r='2' fill='#fff'/><circle cx='16.5' cy='4.8' r='2' fill='#fff'/><path d='M7.5 9v11M5 9.500h5M16.5 8.5 13.5 15h6zM16.5 15v5M12 3v18' ${S}/>`],
  parking: ["Parking", "Car park", "#33589c", `<path d='M8.5 20V4.500h4.800a4.4 4.4 0 0 1 0 8.800H8.5' stroke='#fff' stroke-width='3.2' fill='none' stroke-linecap='round' stroke-linejoin='round'/>`]
};
const KEYS = Object.keys(T), CARD = new Set(["bank", "hospital", "pharmacy", "shop", "fuel", "toilet"]);
const icon = (k, s = 16) => `<svg viewBox="0 0 24 24" width="${s}" height="${s}" aria-hidden="true">${T[k][3]}</svg>`;

document.head.insertAdjacentHTML("beforeend", `<style>
.fabs{align-items:flex-end;pointer-events:none}.fabs>*{pointer-events:auto}
.svfab{display:flex;align-items:center;gap:8px;height:48px;padding:0 15px 0 13px;border:0;border-radius:16px;background:var(--bg);color:var(--ink);box-shadow:var(--shadow);font:700 14px "Lato",sans-serif;cursor:pointer}
.svfab.on{background:var(--ink);color:var(--bg)}
.svfab b{min-width:20px;padding:0 6px;border-radius:999px;background:var(--acc);color:#1b1300;font-size:12px;line-height:20px;text-align:center}.svfab b:empty{display:none}
.svfab:focus-visible,.svp button:focus-visible,.svp a:focus-visible,.svnear button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.svp{position:fixed;z-index:45;background:var(--bg);color:var(--ink);box-shadow:var(--shadow);display:flex;flex-direction:column;overflow:hidden;right:16px;bottom:40px;width:348px;max-height:min(620px,calc(100vh - 56px));border-radius:24px}
.svp .svh{display:flex;align-items:center;gap:8px;padding:14px 12px 8px 18px;flex:none}.svp h2{margin:0;flex:1;font-size:20px;line-height:1.2}.svp h2:focus{outline:0}
.svp .svx{width:44px;height:44px;border:0;border-radius:50%;background:var(--soft);font-size:22px;line-height:1;cursor:pointer;flex:none}
.svp .svclr{border:0;background:none;color:var(--link);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;font-weight:700;font-size:13.5px;min-height:44px;padding:0 8px;cursor:pointer}
.svp .svt{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:0 14px 10px;flex:none}
.svp .svt button{display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:14px;background:none;padding:5px 8px 5px 6px;min-height:44px;font-weight:700;font-size:13px;line-height:1.15;text-align:left;cursor:pointer}
.svp .svt button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.svi{width:28px;height:28px;border-radius:9px;background:var(--c);display:grid;place-items:center;flex:none;font-style:normal}
.svp .svb{overflow-y:auto;overscroll-behavior:contain;flex:1;min-height:0;padding:0 14px 14px;border-top:1px solid var(--line)}
.svp .svfrom{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:13px;color:var(--mute);padding:4px 4px 0}
.svp .svfrom button{border:0;background:none;color:var(--link);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;font-weight:700;min-height:44px;padding:0;cursor:pointer;flex:none}
.svp .svr{display:flex;align-items:center;gap:10px;width:100%;border:0;background:none;text-align:left;padding:8px 6px;border-radius:14px;cursor:pointer;min-height:52px}
.svp .svr:hover{background:var(--soft)}
.svp .svr span{flex:1;min-width:0}.svp .svr b{display:block;font-size:14.5px;line-height:1.25;overflow-wrap:anywhere}.svp .svr small{display:block;font-size:12.5px;color:var(--mute);line-height:1.35}
.svp .svr em{font-style:normal;font-weight:700;font-size:13px;flex:none}
.svp .svm{font-size:14px;color:var(--mute);margin:12px 4px}.svp .svm+.pbtn{width:100%}
.svp .svsos{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 4px}.svp .svsos a{flex:1;text-align:center;background:var(--soft);border-radius:14px;padding:7px 6px;text-decoration:none;color:var(--ink);font-size:12.5px;line-height:1.3;min-height:44px}.svp .svsos b{display:block;font-size:16px}
.svp .svn{font-size:12px;color:var(--mute);line-height:1.45;margin:12px 4px 0}.svp .svn a{color:inherit}
/* Odd number of services: the last button fills the row */
.svp .svt button:last-child:nth-child(odd){grid-column:1/-1}
@media(prefers-color-scheme:dark){.svp .svclr,.svp .svfrom button{color:var(--acc)}}
.svpop{font-weight:400;font-size:13px;line-height:1.4;max-width:230px}.svpop b{display:block;font-size:15px;line-height:1.25;overflow-wrap:anywhere}.svpop div{display:flex;gap:6px;margin-top:8px}
.svpop a{flex:1;display:grid;place-items:center;min-height:44px;padding:0 14px;border-radius:12px;background:#c8452a;color:#fff;text-decoration:none;font-weight:700;white-space:nowrap}.svpop a+a{background:#f6ead9;color:#16323a}
.svnear{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
.svnear button{display:flex;align-items:center;gap:9px;border:0;border-radius:14px;background:var(--soft);color:var(--ink);padding:8px;text-align:left;cursor:pointer;min-height:48px;font:inherit}
.svnear b{display:block;font-size:13px;line-height:1.2}.svnear small{font-size:12.5px;color:var(--mute)}
.block .svall{margin-top:8px;width:100%}
@media(max-width:799px) and (min-height:501px),(max-width:639px){
 .svp{left:0;right:0;bottom:0;width:auto;max-height:62vh;border-radius:28px 28px 0 0;padding-bottom:var(--safeb)}
 .svp .svt{display:flex;overflow-x:auto;scrollbar-width:none;padding:0 14px 10px}.svp .svt::-webkit-scrollbar{display:none}.svp .svt button{flex:none;padding-right:12px;white-space:nowrap}
 .svp:not(.has) .svt{display:grid}.svp:not(.has) .svt button{white-space:normal}
}
@media(max-height:500px) and (min-width:640px){
 .svp{bottom:12px;right:12px;width:min(348px,46vw);max-height:calc(100vh - 24px)}
 .svp.has .svt{display:flex;overflow-x:auto;scrollbar-width:none}.svp.has .svt::-webkit-scrollbar{display:none}.svp.has .svt button{flex:none;padding-right:12px;white-space:nowrap}
}
/* Sideways phones and small tablets: no room for two panels and a map, so the places panel steps aside while Services is open */
@media(min-width:800px) and (max-width:999px),(min-width:640px) and (max-width:999px) and (max-height:500px){body.svopen .sheet{visibility:hidden}}
/* Wide screens: the filter panel sits above the round buttons, so Services goes beside them and its panel takes the filters' place while open */
@media(min-width:1000px){.svfab{position:absolute;right:60px;bottom:0;white-space:nowrap}.svp{top:16px;bottom:auto;max-height:calc(100vh - 56px)}body.svopen .rpanel{visibility:hidden}}
</style>`);

/* ---------- Data ---------- */
let data = null, loading = null;
function getData() {
  return data ? Promise.resolve(data) : loading || (loading = fetch("services.json").then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
    data = {}; KEYS.forEach(k => data[k] = (d.s[k] || []).map((r, i) => ({ k, id: k + i, lat: r[0], lon: r[1], name: r[2] || r[3] || T[k][1], type: r[3] || T[k][1], note: r[4] || "", tel: r[5] || "" })));
    return data;
  }).catch(e => { loading = null; throw e; }));
}
const nearest = (keys, o, n) => keys.flatMap(k => data[k]).map(s => [s, LM.km(o.lat, o.lon, s.lat, s.lon)]).sort((a, b) => a[1] - b[1]).slice(0, n);
const track = (event, o) => { if (typeof dataLayer !== "undefined") dataLayer.push({ event, ...o }); };

/* ---------- Button and panel ---------- */
const on = new Set(); let from = null, open = false, pop = null;   /* from: {t:"me"|"map"|"place", lat, lon, name} */
const fab = document.createElement("button");
fab.type = "button"; fab.className = "svfab"; fab.id = "svfab"; fab.setAttribute("aria-expanded", "false"); fab.setAttribute("aria-controls", "svp");
fab.innerHTML = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10v10h16V10M3 10l2-6h14l2 6zM10 20v-5h4v5"/></svg>Services<b></b>';
$("fabs").prepend(fab);
const box = document.createElement("section");
box.className = "svp"; box.id = "svp"; box.hidden = true; box.setAttribute("aria-label", "Nearby services");
box.innerHTML = `<div class="svh"><h2 tabindex="-1">Nearby services</h2><button class="svclr" type="button" hidden>Clear</button><button class="svx" type="button" aria-label="Close services">×</button></div>
<div class="svt" role="group" aria-label="Choose services">${KEYS.map(k => `<button type="button" data-k="${k}" aria-pressed="false" style="--c:${T[k][2]}"><i class="svi">${icon(k)}</i>${esc(T[k][0])}</button>`).join("")}</div><div class="svb" aria-live="polite"></div>`;
document.body.appendChild(box);
const body = box.querySelector(".svb");

function inLK(p) { return p && p[0] > 5.6 && p[0] < 10.1 && p[1] > 79.3 && p[1] < 82.2; }
function meFrom() { return inLK(LM.me) ? { t: "me", lat: LM.me[0], lon: LM.me[1] } : null; }
/* Middle of the part of the map you can see (not hidden by the panels) */
function viewPad() {
  const p = { ...LM.pad() }, r = box.getBoundingClientRect();
  if (open && !LM.desktop()) p.bottom = Math.min(r.height, innerHeight * .62) + 12;
  if (open && LM.desktop() && innerWidth < 1000) p.left = 16;
  if (open && LM.desktop()) p.right = Math.max(p.right, innerWidth - r.left + 12);
  return p;
}
function mapFrom() {
  const p = viewPad(), W = innerWidth, H = innerHeight, c = map.unproject([(p.left + W - p.right) / 2, (p.top + H - p.bottom) / 2]);
  return { t: "map", lat: c.lat, lon: c.lng, far: map.getZoom() < 9.5 };
}
function show(o) {
  open = o; box.hidden = !o; document.body.classList.toggle("svopen", o);
  fab.setAttribute("aria-expanded", o);
  $("fabs").toggleAttribute("inert", o && !LM.desktop());
  /* Sideways phones: the free part of the map changes sides, so keep the island (or the current area) in it */
  if (LM.desktop() && innerWidth < 1000) { if (map.getZoom() < 9.5) LM.fitIsland(); else LM.lockMap(); }
  if (o) { getData().then(paint, paint); if (!data) paint(); box.querySelector("h2").focus({ preventScroll: true }); }
  else { if (pop) pop.remove(); fab.focus({ preventScroll: true }); }
}
function paint() {
  box.classList.toggle("has", !!on.size);
  box.querySelectorAll(".svt button").forEach(b => b.setAttribute("aria-pressed", on.has(b.dataset.k)));
  box.querySelector(".svclr").hidden = !on.size;
  fab.querySelector("b").textContent = on.size || ""; fab.classList.toggle("on", !!on.size);
  fab.setAttribute("aria-label", "Nearby services" + (on.size ? ` (${on.size} shown on the map)` : ""));
  if (!open) return;
  const first = box.querySelector(".svt [aria-pressed=true]"), row = box.querySelector(".svt");
  if (first && row.scrollWidth > row.clientWidth && !paint.kept) row.scrollLeft = first.offsetLeft - row.offsetLeft - 14;
  paint.kept = false;
  const sos = !on.size || on.has("hospital") || on.has("police") || on.has("info") ?
    '<div class="svsos"><a href="tel:119"><b>119</b>Police</a><a href="tel:1990"><b>1990</b>Ambulance</a><a href="tel:1912"><b>1912</b>Tourist help</a></div>' : "";
  if (!on.size) { body.innerHTML = '<p class="svm">Choose what you need and it shows on the map, nearest first.</p>' + sos; return; }
  if (!data) {
    body.innerHTML = loading ? '<p class="svm">Loading services…</p>' : '<p class="svm">We couldn\'t load the services. Check your connection and try again.</p><button class="pbtn" type="button" data-retry>Try again</button>';
    return;
  }
  if (!from) from = meFrom() || mapFrom();
  if (from.t === "map" && from.far) {
    body.innerHTML = sos + '<p class="svm">Zoom in to a town, or use your location, to see what is nearest.</p><button class="pbtn go" type="button" data-me>Use my location</button>'; return;
  }
  const rows = nearest([...on], from, 25), label = from.t === "me" ? "Nearest to you" : from.t === "place" ? "Nearest to " + esc(from.name) : "Nearest to the middle of the map";
  body.innerHTML = sos + `<div class="svfrom"><span>${label}</span>${from.t === "map" ? '<button type="button" data-me>Use my location</button>' : '<button type="button" data-area>Search map area</button>'}</div>` +
    rows.map(([s, d]) => `<button class="svr" type="button" data-id="${s.id}" style="--c:${T[s.k][2]}"><i class="svi">${icon(s.k)}</i><span><b>${esc(s.name)}</b><small>${esc([s.type !== s.name ? s.type : "", s.note].filter(Boolean).join(" · "))}</small></span><em>${fmtKm(d)}</em></button>`).join("") +
    '<p class="svn">Straight-line distances. Services come from <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>, so some may be missing or closed. Check before a long trip.</p>';
}
/* Show the nearest few of the chosen services together with the starting point */
function frame() {
  if (!data || !on.size || !from || from.far) return;
  const b = new maplibregl.LngLatBounds([from.lon, from.lat], [from.lon, from.lat]);
  on.forEach(k => nearest([k], from, 3).forEach(([s, d]) => { if (d < 40) b.extend([s.lon, s.lat]); }));
  self = true; map.setPadding({ top: 0, bottom: 0, left: 0, right: 0 }); map.fitBounds(b, { padding: fitPad(), maxZoom: 15, duration: RM ? 0 : 700 });
}
function fitPad() { const p = viewPad(), H = innerHeight; if (p.top + p.bottom > H - 90) p.top = Math.max(8, H - 90 - p.bottom); return p; }
let self = false;
map.on("moveend", e => { if (self) { self = false; return; } if (open && from && from.t === "map") { from = mapFrom(); paint(); } });

function setTypes() { setSource(); paint(); }
box.addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.classList.contains("svx")) show(false);
  else if (b.classList.contains("svclr")) { on.clear(); if (pop) pop.remove(); setTypes(); }
  else if (b.dataset.k) {
    paint.kept = box.classList.contains("has"); /* don't move the row under the finger */
    const k = b.dataset.k; on.has(k) ? on.delete(k) : (on.add(k), track("services", { service: k }));
    if (pop) pop.remove();
    if (!from || from.t === "map") from = meFrom() || mapFrom();
    paint(); getData().then(() => { setTypes(); if (on.has(k)) frame(); }, () => paint());
  }
  else if ("retry" in b.dataset) { getData().then(() => { setTypes(); frame(); }, () => paint()); paint(); }
  else if ("me" in b.dataset) LM.locate(() => { from = meFrom(); if (!from) LM.toast("You seem to be outside Sri Lanka"); else { paint(); frame(); } });
  else if ("area" in b.dataset) { from = mapFrom(); paint(); }
  else if (b.dataset.id) pick(find(b.dataset.id), true);
});
document.addEventListener("keydown", e => { if (e.key === "Escape" && open) { e.stopImmediatePropagation(); show(false); } }, true);
fab.addEventListener("click", () => { if (open) return show(false); const m = from && from.t === "place" ? null : meFrom(); from = m || mapFrom(); show(true); });
addEventListener("resize", () => { if (open) $("fabs").toggleAttribute("inert", !LM.desktop()); });
const find = id => { for (const k of KEYS) if (id.startsWith(k)) { const s = data[k].find(x => x.id === id); if (s) return s; } };

function pick(s, fly) {
  if (!s) return; if (pop) pop.remove();
  const sub = [s.type !== s.name ? s.type : "", s.note].filter(Boolean).join(" · ");
  pop = new maplibregl.Popup({ offset: 16, closeButton: false, maxWidth: "260px", focusAfterOpen: false }).setLngLat([s.lon, s.lat])
    .setHTML(`<div class="svpop"><b>${esc(s.name)}</b>${esc(sub)}<div><a href="https://www.google.com/maps/dir/?api=1&destination=${s.lat},${s.lon}" target="_blank" rel="noopener">Directions</a>${s.tel ? `<a href="tel:${esc(s.tel)}">Call</a>` : ""}</div></div>`).addTo(map);
  if (fly) { self = true; map.setPadding({ top: 0, bottom: 0, left: 0, right: 0 }); const p = fitPad(); p.top += 90; map.fitBounds([[s.lon, s.lat], [s.lon, s.lat]], { padding: LM.desktop() ? viewPad() : p, maxZoom: Math.max(map.getZoom(), 15.5), duration: RM ? 0 : 600 }); }
  track("service_open", { service: s.k });
}

/* ---------- Map pins ---------- */
const empty = { type: "FeatureCollection", features: [] };
function setSource() {
  const src = map.getSource && map.getSource("svc"); if (!src) return;
  src.setData(on.size && data ? { type: "FeatureCollection", features: [...on].flatMap(k => data[k]).map(s => ({ type: "Feature", properties: { id: s.id, k: s.k }, geometry: { type: "Point", coordinates: [s.lon, s.lat] } })) } : empty);
  /* While services are on, the numbered place circles step back so the two don't get mixed up */
  map.setPaintProperty("clusters", "circle-opacity", on.size ? .3 : .96); map.setPaintProperty("clusters", "circle-stroke-opacity", on.size ? .3 : 1);
  map.setPaintProperty("cluster-n", "text-opacity", on.size ? .35 : 1);
}
const img = k => new Promise(res => {
  const i = new Image(56, 56); i.onload = () => {
    const c = document.createElement("canvas"); c.width = c.height = 56; const g = c.getContext("2d"); g.drawImage(i, 0, 0, 56, 56);
    if (!map.hasImage("svc-" + k)) map.addImage("svc-" + k, g.getImageData(0, 0, 56, 56), { pixelRatio: 2 }); res();
  }; i.onerror = res;
  i.src = "data:image/svg+xml," + encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='56' height='56' viewBox='0 0 28 28'><rect x='1' y='1' width='26' height='26' rx='8' fill='${T[k][2]}' stroke='#fff' stroke-width='2'/><g transform='translate(6 6) scale(.6667)'>${T[k][3]}</g></svg>`);
});
let layersOn = false;
async function addLayers() {
  if (layersOn) return; layersOn = true;
  await Promise.all(KEYS.map(img));
  map.addSource("svc", { type: "geojson", data: empty, cluster: true, clusterRadius: 44, clusterMaxZoom: 13 });
  map.addLayer({ id: "svc-c", type: "circle", source: "svc", filter: ["has", "point_count"], paint: { "circle-color": "#16323a", "circle-radius": ["step", ["get", "point_count"], 13, 10, 16, 100, 20], "circle-stroke-color": "#fff", "circle-stroke-width": 2 } }, "sel-halo");
  map.addLayer({ id: "svc-n", type: "symbol", source: "svc", filter: ["has", "point_count"], layout: { "text-field": ["get", "point_count_abbreviated"], "text-font": ["Noto Sans Bold"], "text-size": 12, "text-allow-overlap": true }, paint: { "text-color": "#fff" } }, "sel-halo");
  map.addLayer({ id: "svc-p", type: "symbol", source: "svc", filter: ["!", ["has", "point_count"]], layout: { "icon-image": ["concat", "svc-", ["get", "k"]], "icon-allow-overlap": true } }, "sel-halo");
  map.on("click", "svc-c", async e => { const f = e.features[0], z = await map.getSource("svc").getClusterExpansionZoom(f.properties.cluster_id); map.easeTo({ center: f.geometry.coordinates, zoom: z + .3, padding: viewPad(), duration: RM ? 0 : 500 }); });
  map.on("click", "svc-p", e => { const s = find(e.features[0].properties.id); setTimeout(() => pick(s, !LM.desktop()), 0) /* phones: bring the pin clear of the top buttons */; });
  for (const l of ["svc-c", "svc-p"]) { map.on("mouseenter", l, () => map.getCanvas().style.cursor = "pointer"); map.on("mouseleave", l, () => map.getCanvas().style.cursor = ""); }
  setSource();
}
/* A tap that lands on a service pin must not also open the place under it (checked by index.html) */
LM.svcAt = pt => layersOn && !!map.getLayer("svc-p") && map.queryRenderedFeatures(pt, { layers: ["svc-p", "svc-c"] }).length > 0;
if (LM.ready) addLayers(); else map.once("load", () => setTimeout(addLayers, 0));

/* ---------- "Services nearby" on a place ---------- */
function openFor(p, k) {
  from = { t: "place", lat: p.lat, lon: p.lon, name: p.name }; if (k) { on.clear(); on.add(k); track("services", { service: k, place_id: p.id }); }
  if (!LM.desktop()) LM.setSnap("low"); show(true); getData().then(() => { setTypes(); frame(); }, () => paint());
}
function placeBlock(id) {
  const p = LM.byId[id], host = $("svnear"); if (!p || !host) return;
  const io = new IntersectionObserver(es => { if (!es.some(x => x.isIntersecting)) return; io.disconnect();
    getData().then(() => { if (!host.isConnected) return;
      host.innerHTML = `<h3>Services nearby</h3><div class="svnear">${KEYS.filter(k => CARD.has(k)).map(k => { const [s, d] = nearest([k], p, 1)[0]; return `<button type="button" data-k="${k}" style="--c:${T[k][2]}"><i class="svi">${icon(k)}</i><span><b>${esc(k === "bank" ? "ATM or bank" : k === "hospital" ? "Hospital or clinic" : T[k][1])}</b><small>${fmtKm(d)} away</small></span></button>`; }).join("")}</div><button class="pbtn svall" type="button">See all services</button>`;
      host.onclick = e => { const b = e.target.closest("button"); if (b) { e.stopPropagation(); openFor(p, b.dataset.k); } };
    }, () => host.remove());
  }, { root: $("place"), rootMargin: "300px" });
  io.observe(host);
}
document.addEventListener("lm:place", e => placeBlock(e.detail));
if (LM.cur) placeBlock(LM.cur);

/* Shareable link: /#s=fuel or /#s=bank,fuel ("#s" alone opens the panel). The side menu uses it too. */
function fromHash() {
  const h = location.hash.match(/^#s(?:=([a-z,]*))?$/); if (!h) return;
  const x = document.querySelector("#drawer.open [data-close]"); if (x) x.click();
  if (h[1]) { on.clear(); h[1].split(",").forEach(k => T[k] && on.add(k)); }
  history.replaceState(null, "", location.pathname + location.search);
  from = meFrom(); show(true); getData().then(setTypes, () => paint());
}
addEventListener("hashchange", fromHash); fromHash();
})();
