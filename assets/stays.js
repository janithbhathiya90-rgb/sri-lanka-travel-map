/* Accommodation finder (stays/). List: ../stays.json, built by tools/stays/build.py. Links: #near=ella, #place=W-001 or #near=Name&at=lat,lon, plus km, t, b and f.
   They come after a # so that search engines see one page, not a copy for every search. Older links with a ? still work.
   Owners' approved details (price, photos, more facilities) come from the table stay_public and replace the map's details; see supabase/stays.sql. */
(function () {
"use strict";
const $ = id => document.getElementById(id), root = document.querySelector(".stays"), form = $("sform");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const TYPE = { hotel: "Hotel", villa: "Villa or Bungalow", guest: "Guesthouse", homestay: "Homestay", hostel: "Hostel", camp: "Camping Site", eco: "Eco-Lodge", boutique: "Boutique Hotel" };
const FAC = { wifi: "Wi-Fi", pool: "Pool", beach: "By a Beach", ac: "Air Conditioning", food: "Restaurant", access: "Wheelchair Access", parking: "Parking", breakfast: "Breakfast", hotwater: "Hot Water", kitchen: "Kitchen", family: "Family Rooms" };
const UNIT = { room: "per room a night", bed: "per bed a night", place: "for the whole place a night", tent: "per tent a night", person: "per person a night" };
const DB = "https://vcagxbtpwmefsvhkxzkl.supabase.co", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design
const BUD = ["", "Budget", "Mid-Range", "High-End"];
const RM = matchMedia("(prefers-reduced-motion: reduce)").matches, wide = matchMedia("(min-width:800px)");
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const km = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.hypot(x, y) * 6371; };
const fmt = d => d < 1 ? Math.max(50, Math.round(d * 20) * 50) + " m" : d < 10 ? d.toFixed(1) + " km" : Math.round(d) + " km";
const track = (event, o) => { (window.dataLayer = window.dataLayer || []).push({ event, ...o }); };
let PAGE = {}, PICS = {}, S = [], spots = [], towns = [], from = null, word = "", rows = [], shown = 0, map = null, ready = false, pop = null, sel = -1;

const picked = n => [...form.querySelectorAll(`input[name=${n}]:checked`)].map(i => i.value);
const nFilters = () => form.querySelectorAll("input:checked").length;

/* ---------- Where: a town or place from the list, a stay's name, or the visitor's location ---------- */
function setWhere(text) {
  const q = text.trim(), s = slug(q); word = ""; from = null;
  if (!q) return;
  const hit = spots.find(x => slug(x.name) === s) || (s.length > 2 && spots.find(x => slug(x.name).startsWith(s)));
  const named = S.some(h => h.key.includes(s));
  if (hit && (slug(hit.name) === s || !named)) from = hit; else word = s;
}
function near(me) { from = { name: "you", lat: me[0], lon: me[1], me: true }; word = ""; $("s-where").value = "My location"; update(true); }
$("s-me").addEventListener("click", () => {
  const b = $("s-me"), say = t => { $("s-count").textContent = t; };
  if (!navigator.geolocation) return say("This browser can't share your location. Type a town instead.");
  b.disabled = true; b.textContent = "Finding…"; const done = () => { b.disabled = false; b.textContent = "Near Me"; };
  navigator.geolocation.getCurrentPosition(p => { done(); const c = p.coords;
    if (c.latitude < 5.6 || c.latitude > 10.1 || c.longitude < 79.3 || c.longitude > 82.2) return say("You seem to be outside Sri Lanka. Type a town instead.");
    near([c.latitude, c.longitude]);
  }, x => { done(); say(x.code === 1 ? "Location is blocked for this site. Allow it in your browser settings, or type a town." : "We couldn't find your location. Check that Location is on, or type a town."); }, { timeout: 12000, maximumAge: 6e5 });
});

/* ---------- Filter ---------- */
function filter() {
  const t = new Set(picked("t")), b = new Set(picked("b").map(Number)), f = picked("f"), r = +$("s-km").value;
  rows = [];
  for (const h of S) {
    if (t.size && !t.has(h.type) || b.size && !b.has(h.b) || !f.every(x => h.f.has(x)) || word && !h.key.includes(word)) continue;
    h.d = from ? km(from.lat, from.lon, h.lat, h.lon) : null;
    if (from && h.d > r) continue;
    rows.push(h);
  }
  if (from) rows.sort((x, y) => x.d - y.d); else rows.sort((x, y) => !!y.own - !!x.own || !!PICS[y.id] - !!PICS[x.id]); // stays with details from their owner first, then those with a photo
}
function card(h) {
  const t = h.town, where = from ? `${fmt(h.d)} from ${from.me ? "you" : esc(from.name)}` : t[1] < 1.5 ? "In " + esc(t[0]) : `${fmt(t[1])} from ${esc(t[0])}`;
  const o = h.own, rs = n => "Rs " + n.toLocaleString("en"), pics = o && o.photos.length ? `<div class="sp">${o.photos.map((n, i) => `<a href="${DB}/storage/v1/object/public/stays/${esc(n)}" target="_blank" rel="noopener"><img src="${DB}/storage/v1/object/public/stays/${esc(n.replace(/\.jpg$/, "-t.jpg"))}" alt="Photo ${i + 1} of ${esc(h.name)}" loading="lazy"></a>`).join("")}</div>` : (PICS[h.id] || []).length ? `<div class="sp">${PICS[h.id].map((n, i) => `<a href="${page(h)}" data-go="details"><img src="../img/t/${esc(n)}.webp" alt="Photo ${i + 1} of ${esc(h.name)}" loading="lazy"></a>`).join("")}</div>` : "";
  const price = o && o.price_from ? `<p class="spr"><b>${o.price_to && o.price_to > o.price_from ? `${rs(o.price_from)} to ${o.price_to.toLocaleString("en")}` : "From " + rs(o.price_from)}</b> ${UNIT[o.price_unit]}</p>` : "";
  const src = o ? `Details from the owner, ${new Date(o.updated_at).toLocaleDateString("en-GB", { month: "long", year: "numeric" })}` : `Map details from ${h.y}`;
  return `<article class="sc${h.i === sel ? " on" : ""}" data-i="${h.i}">${pics}<h3><a href="${page(h)}" data-go="details">${esc(h.name)}</a></h3><p>${TYPE[h.type]}${h.s ? ` · ${h.s} star${h.s > 1 ? "s" : ""}` : ""} · ${where}</p>${price}<p>${price ? "" : `Usual level: ${BUD[h.b]} · `}${src}</p>${o && o.about ? `<p class="sab">${esc(o.about)}</p>` : ""}${h.f.size ? `<ul class="sf">${Object.keys(FAC).filter(k => h.f.has(k)).map(k => `<li>${FAC[k]}</li>`).join("")}</ul>` : ""}<div class="sa"><a href="${page(h)}" data-go="details" aria-label="Find Out More About ${esc(h.name)}">Find Out More</a><button type="button" data-map="${h.i}">Show on Map</button></div></article>`;
}
// Every stay has a page: its own, or the shared one that assets/stay-details.js fills in. Call, website, directions and prices are there.
const page = h => PAGE[h.id] ? `../stay/${PAGE[h.id]}.html` : `../stay/details.html#${encodeURIComponent(h.id)}`;
function more() {
  const old = $("s-next"); if (old) old.remove();
  const next = rows.slice(shown, shown + 20); shown += next.length;
  $("s-list").insertAdjacentHTML("beforeend", next.map(card).join("") + (shown < rows.length ? '<button class="btn" type="button" id="s-next">Show More</button>' : ""));
}
function update(move) {
  if (!S.length) return;
  filter(); shown = 0; sel = -1; if (pop) pop.remove();
  const n = rows.length, F = nFilters(), stays = `${n.toLocaleString("en")} place${n === 1 ? "" : "s"} to stay`;
  $("s-count").textContent = from ? `${stays} within ${$("s-km").value} km of ${from.name}` : word ? `${stays} matching “${$("s-where").value.trim()}”` : `${stays} in Sri Lanka`;
  $("s-n").textContent = F || ""; $("s-clear").hidden = !(F || from || word);
  $("s-km").disabled = !from;
  $("s-list").innerHTML = "";
  if (n) more(); else {
    const next = from && [...$("s-km").options].map(o => +o.value).find(v => v > +$("s-km").value);
    $("s-list").innerHTML = `<div class="sempty"><p>${word ? "No stay, town or place has that name. Check the spelling or try the nearest town." : F ? "Nothing matches all of these filters. Remove one, or search a wider area." : "We don't know any stays this close."}</p>${next ? `<button class="btn go" type="button" id="s-wide" data-km="${next}">Search Within ${next} km</button> ` : ""}${F ? '<button class="btn" type="button" id="s-nof">Remove Filters</button>' : ""}</div>`;
  }
  const u = new URLSearchParams(); // the visitor's own location never goes in the link
  if (from && !from.me) from.id ? u.set("place", from.id) : u.set("near", slug(from.name)); else if (word) u.set("near", word);
  if (from && from.at) u.set("at", from.lat + "," + from.lon);
  if (from && !from.me) u.set("km", $("s-km").value);
  for (const k of ["t", "b", "f"]) { const v = picked(k); if (v.length) u.set(k, v.join(".")); }
  history.replaceState(null, "", location.pathname + (String(u) ? "#" + u : ""));
  paint(move);
}

/* ---------- Map (loaded when it is first shown) ---------- */
function loadMap() {
  if (loadMap.p) return loadMap.p;
  document.head.insertAdjacentHTML("beforeend", '<link rel="stylesheet" href="../maplibre-gl.css">');
  return loadMap.p = new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../maplibre-gl.js"; s.onload = ok; s.onerror = no; document.head.append(s); }).then(() => {
    map = new maplibregl.Map({ container: "s-map", style: new URL("../map-style.json", location.href).href, bounds: [[79.5, 5.85], [82, 9.9]], fitBoundsOptions: { padding: 20 }, maxBounds: [[77.5, 4.4], [84, 11.4]], dragRotate: false, pitchWithRotate: false, cooperativeGestures: !wide.matches, attributionControl: { compact: true } });
    map.touchZoomRotate.disableRotation(); map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.on("load", () => {
      map.addSource("st", { type: "geojson", data: fc(), cluster: true, clusterRadius: 44, clusterMaxZoom: 14 });
      map.addSource("c", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addLayer({ id: "c", type: "circle", source: "c", paint: { "circle-radius": 9, "circle-color": "#13233a", "circle-stroke-color": "#fff", "circle-stroke-width": 3 } });
      map.addLayer({ id: "st-c", type: "circle", source: "st", filter: ["has", "point_count"], paint: { "circle-color": "#fff", "circle-radius": ["step", ["get", "point_count"], 15, 10, 18, 100, 23], "circle-stroke-color": "#1a56a0", "circle-stroke-width": 1.5 } });
      map.addLayer({ id: "st-n", type: "symbol", source: "st", filter: ["has", "point_count"], layout: { "text-field": ["get", "point_count_abbreviated"], "text-font": ["Noto Sans Bold"], "text-size": 13, "text-allow-overlap": true }, paint: { "text-color": "#1a56a0" } });
      map.addLayer({ id: "st-p", type: "circle", source: "st", filter: ["!", ["has", "point_count"]], paint: { "circle-color": "#1a56a0", "circle-radius": 8, "circle-stroke-color": "#fff", "circle-stroke-width": 2 } });
      map.on("click", "st-c", async e => { const f = e.features[0], z = await map.getSource("st").getClusterExpansionZoom(f.properties.cluster_id); map.easeTo({ center: f.geometry.coordinates, zoom: z + .3, duration: RM ? 0 : 500 }); });
      map.on("click", "st-p", e => pick(e.features[0].properties.i, false));
      for (const l of ["st-c", "st-p"]) { map.on("mouseenter", l, () => map.getCanvas().style.cursor = "pointer"); map.on("mouseleave", l, () => map.getCanvas().style.cursor = ""); }
      ready = true; paint(true); if (sel >= 0) pick(sel, true);
    });
  }).catch(() => { loadMap.p = null; $("s-map").innerHTML = '<p class="note" style="margin:16px">The map could not load. The list still works.</p>'; });
}
const fc = () => ({ type: "FeatureCollection", features: rows.map(h => ({ type: "Feature", properties: { i: h.i }, geometry: { type: "Point", coordinates: [h.lon, h.lat] } })) });
function paint(move) {
  if (!ready) return;
  map.getSource("st").setData(fc());
  map.getSource("c").setData({ type: "FeatureCollection", features: from ? [{ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: [from.lon, from.lat] } }] : [] });
  if (!move) return;
  const b = new maplibregl.LngLatBounds(); if (from) b.extend([from.lon, from.lat]); rows.forEach(h => b.extend([h.lon, h.lat]));
  map.resize(); map.fitBounds(b.isEmpty() || !from && !word ? [[79.5, 5.85], [82, 9.9]] : b, { padding: 40, maxZoom: 14.5, duration: RM ? 0 : 500 });
}
function view(v) {
  root.classList.toggle("map", v === "map");
  document.querySelectorAll(".sview button").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === v));
  if (v === "map") { loadMap(); if (map) map.resize(); }
}
function mark(i) { sel = i; document.querySelectorAll(".sc").forEach(c => c.classList.toggle("on", +c.dataset.i === i)); }
function pick(i, fly) {
  const h = S[i]; mark(i); if (!ready) return; if (pop) pop.remove();
  pop = new maplibregl.Popup({ offset: 12, maxWidth: "260px", focusAfterOpen: false }).setLngLat([h.lon, h.lat]).setHTML(`<div class="spop"><b><a href="${page(h)}" data-go="details">${esc(h.name)}</a></b>${TYPE[h.type]} · ${BUD[h.b]}<div><a href="${page(h)}" data-go="details">Find Out More</a></div></div>`).addTo(map);
  if (fly) map.easeTo({ center: [h.lon, h.lat], zoom: Math.max(map.getZoom(), 15.2), duration: RM ? 0 : 600 });
  else if (wide.matches) { const c = document.querySelector(`.sc[data-i="${i}"]`); if (c) c.scrollIntoView({ block: "center", behavior: RM ? "auto" : "smooth" }); }
}

/* ---------- Events ---------- */
let wait; const typed = () => { clearTimeout(wait); const v = $("s-where").value; if (from && from.me && v === "My location") return; setWhere(v); update(true); };
$("s-where").addEventListener("input", e => { clearTimeout(wait); if (e.inputType === "insertReplacementText" || !e.inputType) typed(); else wait = setTimeout(typed, 600); });
$("s-where").addEventListener("change", typed);
$("s-where").addEventListener("focus", e => { if (from && from.me) e.target.select(); });
form.addEventListener("submit", e => { e.preventDefault(); typed(); $("s-where").blur(); });
form.addEventListener("change", e => { if (e.target.name || e.target.id === "s-km") { update(e.target.id === "s-km"); if (e.target.name && e.target.checked) track("stays_filter", { filter: e.target.value }); } });
$("s-more").addEventListener("click", () => { const o = $("s-filters").classList.toggle("open"); $("s-more").setAttribute("aria-expanded", o); });
$("s-clear").addEventListener("click", () => { form.querySelectorAll("input:checked").forEach(i => i.checked = false); $("s-where").value = ""; $("s-km").value = "10"; from = null; word = ""; update(true); });
document.querySelector(".sview").addEventListener("click", e => { const b = e.target.closest("button"); if (b) view(b.dataset.v); });
root.addEventListener("click", e => {
  const a = e.target.closest("a,button"); if (!a) return;
  if (a.dataset.go) { const c = a.closest(".sc"), h = S[c ? +c.dataset.i : sel]; track("stay_" + a.dataset.go, { stay_type: h && h.type }); }
  else if (a.id === "s-next") { const at = shown; more(); const c = $("s-list").children[at]; if (c) { c.tabIndex = -1; c.focus({ preventScroll: true }); } }
  else if (a.id === "s-wide") { $("s-km").value = a.dataset.km; update(true); }
  else if (a.id === "s-nof") { form.querySelectorAll("input:checked").forEach(i => i.checked = false); update(true); }
  else if (a.dataset.map) { const i = +a.dataset.map; if (!wide.matches) { view("map"); document.querySelector(".sview").scrollIntoView({ block: "start" }); scrollBy(0, -70); } pick(i, true); }
});
const onWide = () => { if (wide.matches) loadMap(); }; wide.addEventListener("change", onWide);

/* ---------- Details from owners ---------- */
const townOf = (a, o) => { let t = null, m = 1e9; for (const w of towns) { const k = km(w.lat, w.lon, a, o); if (k < m) { m = k; t = w.name; } } return [t, m]; };
const fromOwners = fetch(DB + "/rest/v1/stay_public?select=stay_id,name,type,lat,lon,price_from,price_to,price_unit,facilities,phone,website,about,photos,updated_at&order=updated_at.desc&limit=1000", { headers: { apikey: KEY } }).then(r => r.ok ? r.json() : []).catch(() => []);
function addOwners(list) {
  const at = new Map(S.map(h => [h.id, h]));
  for (const o of list) {
    let h = at.get(o.stay_id); if (!h) { h = { i: S.length, id: o.stay_id, b: 2, s: 0, y: "" }; S.push(h); }
    if (o.price_from && o.price_unit !== "place") h.b = o.price_from < 10000 ? 1 : o.price_from <= 25000 ? 2 : 3;
    Object.assign(h, { own: o, name: o.name, key: slug(o.name), type: o.type, lat: o.lat, lon: o.lon, f: new Set(o.facilities), tel: o.phone, web: /^https?:\/\//.test(o.website || "") ? o.website : "", town: townOf(o.lat, o.lon) });
  }
}
root.addEventListener("error", e => { if (e.target.tagName === "IMG" && e.target.closest(".sp")) e.target.closest("a").remove(); }, true); // a photo its owner has deleted

/* ---------- Start ---------- */
function start() {
  const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
  return Promise.all([get("../stays.json"), get("spots.json"), get("pages.json").catch(() => ({})), get("photos.json").catch(() => ({}))]).then(async ([d, p, pg, ph]) => {
    PAGE = pg; PICS = ph;
    spots = p.map(x => ({ name: x[0], lat: x[1], lon: x[2], id: x[3] })); towns = spots.filter(x => !x.id);
    S = d.stays.map((r, i) => ({ i, id: r[10], lat: r[0], lon: r[1], name: r[2], key: slug(r[2]), type: d.types[r[3]], b: r[4], f: new Set(d.facilities.filter((_, n) => r[5] >> n & 1)), s: r[6], tel: r[7], web: /^https?:\/\//.test(r[8]) ? r[8] : "", y: r[9], town: townOf(r[0], r[1]) }));
    // Wait a moment for the owners' details; if they are slow, show the list and add them when they arrive
    const own = await Promise.race([fromOwners, new Promise(ok => setTimeout(ok, 1500))]);
    if (own) addOwners(own); else fromOwners.then(l => { if (l.length) { addOwners(l); if (shown <= 20 && sel < 0) update(false); } });
    $("s-spots").innerHTML = [...new Set(spots.map(x => x.name))].map(n => `<option value="${esc(n)}">`).join("");
    const u = new URLSearchParams(location.hash.slice(1) || location.search), id = u.get("place"), n = u.get("near");
    if ([...$("s-km").options].some(o => o.value === u.get("km"))) $("s-km").value = u.get("km");
    for (const k of ["t", "b", "f"]) (u.get(k) || "").split(".").forEach(v => { const i = [...form.querySelectorAll(`input[name=${k}]`)].find(i => i.value === v); if (i) i.checked = true; });
    const typedNow = $("s-where").value.trim();
    if (typedNow) setWhere(typedNow);
    else if (id && (from = spots.find(x => x.id === id) || null)) $("s-where").value = from.name;
    else if (n && u.get("at")) { const c = u.get("at").split(",").map(Number); // a town the assistant knows
      if (c[0] > 5.6 && c[0] < 10.1 && c[1] > 79.3 && c[1] < 82.2) from = towns.find(x => slug(x.name) === slug(n)) || { name: n.slice(0, 40), lat: c[0], lon: c[1], at: 1 };
      if (from) { $("s-where").value = from.name; if (from.at) spots.push(from); } }
    else if (n) { const s = towns.find(x => slug(x.name) === slug(n)); const t = s ? s.name : n.replace(/-/g, " "); $("s-where").value = t; setWhere(t); }
    update(true); onWide();
  }).catch(() => { $("s-count").textContent = "The list could not load. Check your connection."; $("s-list").innerHTML = '<button class="btn go" type="button" id="s-retry">Try Again</button>'; $("s-retry").onclick = () => { $("s-count").textContent = "Loading places to stay…"; $("s-list").innerHTML = ""; start(); }; });
}
addEventListener("hashchange", () => location.reload()); // somebody opened another search link in this tab
start();
})();
