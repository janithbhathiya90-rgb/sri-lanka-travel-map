/* Find your perfect Sri Lanka trip: five questions, then destinations and a day-by-day plan.
   Data comes from trip-quiz/data.json (built by tools/quiz.py). */
(function (root) {
"use strict";

/* ---------- Questions ---------- */
const Q = [
  { k: "interest", q: "What Do You Want Most From This Trip?", opts: [
    { v: "beach", t: "Beach", s: "Sea, sand and sunsets" }, { v: "mountains", t: "Mountains", s: "Tea hills, hikes and waterfalls" },
    { v: "wildlife", t: "Wildlife", s: "Elephants, leopards and birds" }, { v: "culture", t: "Culture", s: "Ancient cities and temples" }] },
  { k: "style", q: "Adventure or Relaxation?", opts: [
    { v: "adventure", t: "Adventure", s: "Early starts, climbs and full days" }, { v: "relax", t: "Relaxation", s: "Slow mornings and fewer stops" }] },
  { k: "budget", q: "Budget or Luxury?", opts: [
    { v: "budget", t: "Budget", s: "Guesthouses, buses and trains", i: "bag" }, { v: "luxury", t: "Luxury", s: "Boutique hotels and a private driver", i: "star" }] },
  { k: "who", q: "Who Are You Travelling With?", three: 1, opts: [
    { v: "alone", t: "On My Own", i: "one" }, { v: "friends", t: "With Friends", i: "many" }, { v: "family", t: "With Family", i: "home" }] },
  { k: "days", q: "How Many Days Do You Have?", three: 1, opts: [
    { v: 3, t: "3 Days", s: "A long weekend, one region" }, { v: 5, t: "5 Days", s: "One region, done well" }, { v: 7, t: "7 Days", s: "Two regions" },
    { v: 10, t: "10 Days", s: "Two or three regions" }, { v: 14, t: "14 Days", s: "Most of the island" }, { v: 21, t: "21 Days", s: "The full loop" }] }
];
const DAYS = [3, 5, 7, 10, 14, 21];
const SHORT = { beach: "Beach", mountains: "Mountains", wildlife: "Wildlife", culture: "Culture", adventure: "Adventure", relax: "Relaxation", budget: "Budget", luxury: "Luxury", alone: "On My Own", friends: "With Friends", family: "With Family" };

/* ---------- Matching ---------- */
/* The plan for these answers: D.plans lists day codes, D.days holds each day (see tools/quiz_plans.py). */
function compose(a, D) {
  const days = D.plans[`${a.interest}.${a.style}.${a.days}`].map((c, i) => ({ day: i + 1, ...D.days[c] })), n = {};
  days.forEach(d => { if (d.r) n[d.r] = (n[d.r] || 0) + 1; });
  const used = Object.keys(n).sort((x, y) => n[y] - n[x]);
  /* Short trips can be made only of their own days: then point to the closest ready-made route */
  const near = used[0] || { beach: "southern-coast-route", mountains: "hill-country-route", wildlife: "wildlife-and-nature-route", culture: "cultural-triangle-route" }[a.interest];
  return { days, used, near, exact: used.length === 1 && n[used[0]] === days.length && D.routes[used[0]].n === days.length };
}

/* Six recommended destinations, best match first. Places already in the plan come with their day. */
function recommend(a, plan, D) {
  const day = {}; plan.days.forEach(d => d.s.forEach(id => day[id] = day[id] || d.day));
  const I = a.interest[0], S = a.style[0], W = { alone: "s", friends: "f", family: "k" }[a.who], T = a.budget[0];
  return Object.keys(D.picks).map((id, n) => {
    const [i, s, w, t] = D.picks[id];
    const score = (i[0] === I ? 6 : i.includes(I) ? 4 : 0) + (s === S ? 2 : s.includes(S) ? 1.5 : -1) + (w.includes(W) ? 1 : -2) + (t.includes(T) ? 1 : 0) + (day[id] && i.includes(I) ? 3 : 0);
    return { id, score, n, day: day[id] || 0 };
  }).filter(x => D.places[x.id]).sort((x, y) => y.score - x.score || x.n - y.n).slice(0, 6);
}

const NAMES = {
  beach: { adventure: "Surf, Reefs and Salty Hair", relax: "Slow Days by the Sea" },
  mountains: { adventure: "Peaks, Waterfalls and Wild Trails", relax: "Tea Hills and Misty Mornings" },
  wildlife: { adventure: "Safaris and Wild Corners", relax: "Easy Days With Elephants" },
  culture: { adventure: "Rock Fortresses and Lost Cities", relax: "Temples, Old Towns and Good Tea" }
};
function tips(a, plan) {
  const t = [], has = id => plan.days.some(d => d.s.includes(id));
  t.push(a.budget === "budget"
    ? "<b>Stay and get around:</b> book family-run guesthouses and homestays, and use trains and buses between towns. Allow more time than the plan shows, as its driving times are by car."
    : "<b>Stay and get around:</b> look for boutique hotels, tea bungalows or tented camps near each night's stop, and hire a car with a driver for the whole trip so you can start early and stop where you like.");
  if (a.interest === "wildlife") t.push(a.budget === "budget"
    ? "<b>Safaris:</b> jeeps are usually priced per vehicle, so sharing one with other travellers cuts the cost."
    : "<b>Safaris:</b> book a private jeep with a naturalist and go for the first slot of the morning.");
  t.push({ alone: "<b>On your own:</b> pick guesthouses with a shared table, tell someone your route before a hike, and hire a local guide for remote trails.",
    friends: "<b>With friends:</b> split a van with a driver between you to save time between stops. Book rooms early for long weekends.",
    family: "<b>With family:</b> keep long drives to every other day, start early to beat the heat, and skip steep or unfenced viewpoints with small children." }[a.who]);
  if (a.who === "family" && (has("H-001") || has("H-007") || has("W-003"))) t.push("<b>Hard climbs:</b> Adam's Peak, Ella Rock and the pools above Diyaluma Falls are tough or risky with young children. Leave them out and take the easier stops that day.");
  t.push(a.style === "adventure"
    ? "<b>Pace:</b> be on the trail by 6 am for clear views, and check the weather and local advice before hikes, waterfalls and swimming."
    : "<b>Pace:</b> do one main thing a day and leave the afternoon free. Drop any stop that feels like a rush.");
  return t;
}
/* Shared by the static-page link into the map app's My Trips (trips.js). */
function tripLink(t) { return "../#trip=" + btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(t)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }

function parse(h) {
  const p = String(h || "").replace(/^#/, "").split("."), a = {};
  if (p.length !== 5) return null;
  for (let i = 0; i < 4; i++) { if (!Q[i].opts.some(o => o.v === p[i])) return null; a[Q[i].k] = p[i]; }
  if (!/^\d{1,2}$/.test(p[4]) || +p[4] < 1) return null;
  a.days = DAYS.reduce((b, d) => Math.abs(d - p[4]) < Math.abs(b - p[4]) ? d : b); /* other lengths use the closest plan */
  return a;
}
if (typeof module !== "undefined") { module.exports = { Q, DAYS, compose, recommend, parse, tips, tripLink }; return; }

/* ---------- Page ---------- */
const box = document.getElementById("quiz"); if (!box) return;
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
const IC = {
  bag: '<path d="M8 7V5a4 4 0 0 1 8 0v2M6 21h12a1 1 0 0 0 1-1V11a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v9a1 1 0 0 0 1 1zM9 13h6v4H9z"/>',
  star: '<path d="m12 3 2.7 5.7 6.3.8-4.6 4.3 1.2 6.2L12 17l-5.6 3 1.2-6.2L3 9.5l6.3-.8z"/>',
  one: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  many: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c1-3.5 3.5-5.5 6.5-5.5s5.5 2 6.5 5.5M16 5a3.5 3.5 0 0 1 0 6.5M18 15c2 .8 3.2 2.6 3.8 5"/>',
  home: '<path d="M4 11 12 4l8 7v9H4zM12 17.5c-2-1.3-3-2.3-3-3.5a1.5 1.5 0 0 1 3-.5 1.5 1.5 0 0 1 3 .5c0 1.2-1 2.2-3 3.5z"/>'
};
const icon = n => `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]}</svg>`;
const track = (event, o) => { (window.dataLayer = window.dataLayer || []).push(Object.assign({ event }, o)); };
let A = {}, step = 0, edit = false, D = null, map = null, started = false;
const load = () => D ? Promise.resolve(D) : fetch(box.dataset.src).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => D = d);
const lead = on => { document.getElementById("qlead").hidden = !on; };
const PH = JSON.parse(box.dataset.photos);

function ask(focus) {
  const q = Q[step];
  lead(true); dropMap();
  box.innerHTML = `<div class="qtop">${step || edit ? `<button type="button" class="qback">‹ ${edit ? "Back to My Trip" : "Back"}</button>` : ""}<p class="qstep">Question ${step + 1} of ${Q.length}</p></div>
<div class="qbar" aria-hidden="true"><i style="width:${(step + 1) / Q.length * 100}%"></i></div>
<h2 tabindex="-1" id="qh">${q.q}</h2>
<div class="qopts${q.three ? " three" : ""}" role="group" aria-labelledby="qh">${q.opts.map(o => `<button type="button" class="qopt${PH[o.v] ? " ph" : ""}" data-v="${o.v}" aria-pressed="${A[q.k] === o.v}"${PH[o.v] ? ` style="background-image:url('../${PH[o.v]}')"` : ""}>${o.i ? icon(o.i) : ""}<b>${o.t}</b>${o.s ? `<small>${o.s}</small>` : ""}</button>`).join("")}</div>`;
  if (focus) { document.getElementById("qh").focus({ preventScroll: true }); toTop(); }
}
function toTop() { const y = box.getBoundingClientRect().top + scrollY - 76; if (scrollY > y) scrollTo(0, Math.max(0, y)); }
const code = () => Q.map(q => A[q.k]).join(".");
function go() { edit = false; const h = "#" + code(); if (location.hash === h) result(); else location.hash = h; }

box.addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.classList.contains("qopt")) {
    if (!started) { started = true; track("quiz_start"); }
    A[Q[step].k] = step === 4 ? +b.dataset.v : b.dataset.v;
    if (edit || step === Q.length - 1) return go();
    step++; ask(true);
  } else if (b.classList.contains("qback")) { if (edit) { A = parse(location.hash) || A; edit = false; result(); } else { step--; ask(true); } }
  else if (b.dataset.edit) { step = +b.dataset.edit; edit = true; ask(true); }
  else if (b.dataset.act === "again") { A = {}; step = 0; edit = false; history.pushState(null, "", location.pathname); ask(true); }
  else if (b.dataset.act === "print") print();
  else if (b.dataset.act === "share") share(b);
  else if (b.dataset.act === "retry") result();
});
function share(b) {
  const u = location.href, t = document.querySelector(".qtitle").textContent;
  track("quiz_share", { quiz: code() });
  if (navigator.share) navigator.share({ title: t, text: "My Sri Lanka trip: " + t, url: u }).catch(() => {});
  else if (navigator.clipboard) navigator.clipboard.writeText(u).then(() => { b.textContent = "Link copied"; setTimeout(() => b.textContent = "Share My Trip", 2500); }).catch(() => {});
}
addEventListener("hashchange", route);
function route() { const a = parse(location.hash); if (a) { A = a; edit = false; result(); } else { A = {}; step = 0; edit = false; ask(); } }

function hours(m) { if (m < 60) return `about ${m} minutes`; const h = Math.round(m / 30) / 2; return `about ${h === 1 ? "1 hour" : h + " hours"}`; }
function result() {
  box.innerHTML = '<p class="lead" role="status">Putting your trip together…</p>';
  load().then(paint).catch(e => { if (e instanceof Error) console.error(e); box.innerHTML = '<p class="note" role="alert">We couldn\'t load your trip. Check your connection and try again.</p><p><button type="button" class="btn go" data-act="retry">Try Again</button></p>'; });
}
function paint() {
  dropMap(); lead(false);
  const plan = compose(A, D), rec = recommend(A, plan, D), pl = D.places;
  const title = `${NAMES[A.interest][A.style]}: ${A.days} Days in Sri Lanka`;
  const bases = []; plan.days.forEach(d => { if (!bases.includes(d.b) && (d.day < plan.days.length || d.b !== "Colombo")) bases.push(d.b); });
  const main = D.routes[plan.near], end = plan.days[plan.days.length - 1].b;
  const chip = Q.map((q, i) => `<button type="button" data-edit="${i}" aria-label="Change answer: ${q.k === "days" ? A.days + " Days" : SHORT[A[q.k]]}">${q.k === "days" ? A.days + " Days" : SHORT[A[q.k]]}</button>`).join("");
  const trip = { title, source: "quiz", days: plan.days.map(d => ({ title: d.t, base: d.b, stops: d.s.slice(0, 12), note: d.x.slice(0, 400) })) };
  box.innerHTML = `<div class="qres"><div class="qans" role="group" aria-label="Your answers, tap one to change it">${chip}</div>
<h2 class="qtitle" tabindex="-1">${esc(title)}</h2>
<p class="lead">${end === "Colombo" ? "Starts and ends in Colombo." : `Starts in Colombo and ends in ${esc(end)}.`} You'll stay in ${esc(bases.length > 1 ? bases.slice(0, -1).join(", ") + " and " + bases[bases.length - 1] : bases[0])}.</p>
<div class="btns">${D.save ? `<a class="btn go" id="qsave" href="${esc(tripLink(trip))}">Save to My Trips</a>` : ""}<button type="button" class="btn${D.save ? "" : " go"}" data-act="share">Share My Trip</button><button type="button" class="btn" data-act="print">Print</button><button type="button" class="btn" data-act="again">Start Again</button></div>
<h2>Recommended for You</h2>
<div class="qrecs">${rec.map(r => { const p = pl[r.id]; return `<a class="qrec" href="../place/${p.s}.html"><img src="../${esc(p.i)}" alt="" loading="lazy" decoding="async" width="280" height="140"><span>${r.day ? `<em>Day ${r.day}</em>` : ""}<b>${esc(p.n)}</b><small>${esc(p.d)} District</small></span></a>`; }).join("")}</div>
<h2>Your ${A.days}-Day Itinerary</h2>
<div class="qmap" id="qmap" role="region" aria-label="Map of where you stay each night"></div>
${plan.days.map(d => `<section class="qday"><b>DAY<span>${d.day}</span></b><div><h3>${esc(d.t)}</h3>
<p class="qmeta">${d.m ? `Driving: ${hours(d.m)}` : "No driving"} · ${d.day === plan.days.length ? "Ends in" : "Stay in"} ${esc(d.b)}</p>
<p>${esc(d.x)}</p>${d.tip ? `<p class="qtip"><b>Tip:</b> ${esc(d.tip)}</p>` : ""}
<ul class="qstops">${d.s.map(id => { const p = pl[id]; return `<li><a href="../place/${p.s}.html">${p.i ? `<img src="../${esc(p.i)}" alt="" loading="lazy" decoding="async" width="44" height="36">` : ""}${esc(p.n)}</a></li>`; }).join("")}</ul></div></section>`).join("")}
<h2>Make It Work for You</h2>
<ul class="qtips">${A.days === 21 ? `<li><b>Make it yours:</b> ${esc(D.tilt[A.interest])}</li>` : ""}<li><b>When to go:</b> ${esc(main.season)} <a href="../months/">Check your month</a>.</li>${tips(A, plan).map(t => `<li>${t}</li>`).join("")}</ul>
<p>${plan.exact ? "This is our ready-made route" : plan.used.length ? "Built with days from our ready-made routes" : "Have more time? See our ready-made route"}: ${(plan.used.length ? plan.used : [plan.near]).map(u => `<a href="../routes/${esc(u)}.html">${esc(D.routes[u].t)}</a>`).join(", ")}. Next, <a href="../budget/?days=${A.days}&amp;stay=${A.budget === "budget" ? "guest" : "lux"}&amp;move=${A.budget === "budget" ? "bus" : "driver"}&amp;people=${{ alone: 1, friends: 4, family: 4 }[A.who]}">work out what your trip will cost</a>.</p>
<p class="small">Driving times, opening hours, tickets and road conditions change. Check locally before you travel.</p></div>`;
  box.querySelector(".qtitle").focus({ preventScroll: true }); toTop();
  const s = document.getElementById("qsave"); if (s) s.addEventListener("click", () => track("quiz_save", { quiz: code() }));
  track("quiz_complete", { quiz: code(), quiz_interest: A.interest, quiz_style: A.style, quiz_budget: A.budget, quiz_who: A.who, quiz_days: A.days });
  watchMap(plan);
}

/* ---------- Map: loaded only when it scrolls near the screen ---------- */
let io = null;
function dropMap() { if (io) { io.disconnect(); io = null; } if (map) { map.remove(); map = null; } }
function lib() {
  if (root.maplibregl) return Promise.resolve();
  const c = document.createElement("link"); c.rel = "stylesheet"; c.href = "../maplibre-gl.css"; document.head.appendChild(c);
  return new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../maplibre-gl.js"; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
}
function watchMap(plan) {
  const el = document.getElementById("qmap"); if (!el) return;
  const go = () => lib().then(() => { if (el.isConnected) draw(el, plan); }).catch(() => { el.hidden = true; });
  if (!("IntersectionObserver" in root)) return go();
  io = new IntersectionObserver(x => { if (x.some(i => i.isIntersecting)) { io.disconnect(); io = null; go(); } }, { rootMargin: "300px" }); io.observe(el);
}
function draw(el, plan) {
  const pts = []; plan.days.forEach(d => { const l = pts[pts.length - 1]; if (l && l.base === d.b) l.to = d.day; else pts.push({ base: d.b, ll: [d.ll[1], d.ll[0]], a: d.day, to: d.day }); });
  const same = {}; pts.forEach(p => { (same[p.base] = same[p.base] || { ...p, lab: [] }).lab.push(p.a === p.to ? p.a : p.a + "-" + p.to); });
  const b = new maplibregl.LngLatBounds(); pts.forEach(p => b.extend(p.ll));
  map = new maplibregl.Map({ container: el, style: new URL("../map-style.json", location.href).href, bounds: b, fitBoundsOptions: { padding: { top: 40, bottom: 70, left: 45, right: 55 }, maxZoom: 10 }, cooperativeGestures: true, dragRotate: false, attributionControl: { compact: true } });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  Object.values(same).forEach(p => { const m = document.createElement("div"); m.className = "qpin"; m.textContent = p.lab.join(", ");
    new maplibregl.Marker({ element: m }).setLngLat(p.ll).setPopup(new maplibregl.Popup({ offset: 16, closeButton: false }).setText(`${p.base}: day ${p.lab.join(", ")}`)).addTo(map); });
  const m = map; m.on("load", () => { if (pts.length < 2) return;
    m.addSource("r", { type: "geojson", data: { type: "Feature", properties: {}, geometry: { type: "LineString", coordinates: pts.map(p => p.ll) } } });
    m.addLayer({ id: "r", type: "line", source: "r", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#1a56a0", "line-width": 3, "line-dasharray": [1, 2] } }); });
}
route();
})(typeof window !== "undefined" ? window : globalThis);
