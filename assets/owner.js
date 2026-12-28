/* Owner page (stays/owner.html): owners find their stay, sign in and send its price, facilities and photos for review.
   Tables, limits and the review step: supabase/stays.sql. Nothing sent here is public before a moderator approves it. */
(function () {
"use strict";
const URL_ = "https://vcagxbtpwmefsvhkxzkl.supabase.co", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design; the database rules do the protecting
const $ = id => document.getElementById(id), app = $("owner"), form = $("oform"), auth = $("oauth");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const TYPE = { hotel: "Hotel", villa: "Villa or Bungalow", guest: "Guesthouse", homestay: "Homestay", hostel: "Hostel", camp: "Camping Site", eco: "Eco-Lodge", boutique: "Boutique Hotel" };
const FAC = ["wifi", "pool", "ac", "food", "beach", "access"]; // order of the bits in stays.json
const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const photo = n => `${URL_}/storage/v1/object/public/stays/${n}`, thumb = n => n.replace(/\.jpg$/, "-t.jpg");
const say = (id, t) => { $(id).textContent = t; };
if (!window.supabase) { say("ostate", "This page could not load. Check your connection and refresh."); return; }
const sb = supabase.createClient(URL_, KEY);
let me = null, stays = [], live = [], mine = [], managed = new Set(), cur = null, photos = [], map = null, pin = null, mode = "signup", seq = 0;

/* ---------- What we know: the public list, approved listings, and this account's own listings ---------- */
const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
const COLS = "stay_id,name,type,lat,lon,price_from,price_to,price_unit,facilities,phone,website,about,photos,updated_at";
async function loadPublic() {
  const [d, o] = await Promise.all([get("../stays.json"), sb.from("stay_public").select(COLS).limit(1000).then(r => r.data || [])]);
  live = o;
  stays = d.stays.map(r => ({ id: r[10], name: r[2], type: d.types[r[3]], lat: r[0], lon: r[1], facilities: FAC.filter((_, n) => r[5] >> n & 1), phone: r[7], website: r[8] }));
  const at = new Map(stays.map((s, i) => [s.id, i]));
  for (const x of o) { const s = { ...x, id: x.stay_id, own: true }; at.has(s.id) ? stays[at.get(s.id)] = s : stays.push(s); }
  stays.forEach(s => { s.key = slug(s.name); });
}
async function loadMine() {
  if (!me) { mine = []; managed = new Set(); return; }
  const [a, b] = await Promise.all([sb.from("stay_submissions").select("*").eq("user_id", me.id).order("created_at", { ascending: false }), sb.rpc("my_stays")]);
  if (a.error || b.error) throw a.error || b.error;
  mine = a.data; managed = new Set((b.data || []).map(x => typeof x === "string" ? x : x.my_stays));
}

/* ---------- Your listings ---------- */
function state(id) {
  const rows = mine.filter(r => r.stay_id === id), last = rows[0], on = managed.has(id);
  if (last.status === "pending") return [on ? "On the site. Your changes are waiting for review." : "Waiting for review", "wait"];
  if (last.status === "rejected") return [(on ? "On the site. Your last changes were not approved" : "Not approved") + (last.review_note ? ": " + last.review_note : "."), "no"];
  return on ? ["On the site", "yes"] : ["No longer on the site", "no"];
}
function paintMine() {
  const ids = [...new Set(mine.map(r => r.stay_id))], box = $("omine"); box.hidden = !ids.length;
  $("owho").hidden = !me; if (me) $("owho-n").textContent = me.email || "your account";
  $("olist").innerHTML = ids.map(id => { const r = mine.find(x => x.stay_id === id), [t, c] = state(id);
    return `<div class="oitem" data-id="${esc(id)}"><div><b>${esc(r.name)}</b><span class="ost ${c}">${esc(t)}</span></div><div class="sa"><button type="button" data-a="edit">Edit</button>${r.status === "pending" ? '<button type="button" data-a="withdraw">Withdraw</button>' : ""}${managed.has(id) ? `<a href="./?near=${slug(r.name)}">See It in the Finder</a><button type="button" data-a="down">Take Down</button>` : ""}</div></div>`; }).join("");
}
// Removes only photos that no other listing of this account still uses
async function dropPhotos(names, gone) {
  const used = new Set(mine.filter(r => !gone.includes(r.id)).flatMap(r => r.photos)), del = names.filter(n => !used.has(n));
  if (del.length) await sb.storage.from("stays").remove(del.flatMap(n => [n, thumb(n)]));
}
$("olist").addEventListener("click", async e => {
  const b = e.target.closest("button[data-a]"); if (!b) return; const id = b.closest(".oitem").dataset.id, r = mine.find(x => x.stay_id === id);
  if (b.dataset.a === "edit") return choose({ ...r, id, facilities: r.facilities });
  if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = b.dataset.a === "down" ? "Tap again to take it down" : "Tap again to withdraw"; return; }
  b.disabled = true;
  try {
    if (b.dataset.a === "down") { const x = await sb.rpc("unpublish_stay", { p_stay: id }); if (x.error) throw x.error; }
    const gone = b.dataset.a === "down" ? mine.filter(x => x.stay_id === id) : [r];
    const del = await sb.from("stay_submissions").delete().in("id", gone.map(x => x.id)); if (del.error) throw del.error;
    const names = [...new Set(gone.flatMap(x => x.photos))], pub = live.find(x => x.stay_id === id);
    await dropPhotos(b.dataset.a === "down" || !pub ? names : names.filter(n => !pub.photos.includes(n)), gone.map(x => x.id));
    if (cur && cur.id === id) show("find");
    await Promise.all([loadMine(), loadPublic()]); paintMine();
  } catch (x) { b.disabled = false; b.textContent = "That didn't work. Try again."; }
});

/* ---------- Step 1: find the stay ---------- */
function show(step) {
  $("ofind").hidden = step !== "find"; auth.hidden = step !== "auth"; form.hidden = step !== "form"; $("odone").hidden = step !== "done";
  if (step === "find") { cur = null; history.replaceState(null, "", location.pathname); }
}
function search() {
  const q = slug($("oq").value), box = $("ohits"); if (q.length < 3) { box.innerHTML = ""; return; }
  const hits = stays.filter(s => s.key.includes(q)).sort((a, b) => a.key.indexOf(q) - b.key.indexOf(q) || a.name.length - b.name.length).slice(0, 12);
  box.innerHTML = (hits.length ? hits.map(s => `<button type="button" class="ohit" data-id="${esc(s.id)}"><b>${esc(s.name)}</b><small>${TYPE[s.type]} · ${near(s)}</small></button>`).join("") : '<p class="small">No stay on our list has that name.</p>');
}
let towns = [];
function near(s) { let t = "", m = 1e9; for (const w of towns) { const x = (s.lon - w[2]) * .99, y = s.lat - w[1], d = x * x + y * y; if (d < m) { m = d; t = w[0]; } } return t ? "near " + esc(t) : ""; }
$("oq").addEventListener("input", search);
$("ohits").addEventListener("click", e => { const b = e.target.closest("[data-id]"); if (b) choose(stays.find(s => s.id === b.dataset.id)); });
$("onew").addEventListener("click", () => choose({ id: "new", name: $("oq").value.trim() }));
document.querySelectorAll("[data-back]").forEach(b => b.addEventListener("click", () => { show("find"); $("oq").focus(); }));

function choose(s) {
  cur = s; history.replaceState(null, "", location.pathname + (/^([nwr]\d+|new)$/.test(s.id) ? "#stay=" + s.id : ""));
  if (me) return fill();
  $("oauth-w").textContent = s.id === "new" ? "Sign in to add your place." : `Sign in to add details for ${s.name}.`;
  setMode(mode); show("auth"); auth.scrollIntoView({ block: "start" });
}

/* ---------- Step 2: sign in ---------- */
const nice = x => { const m = String(x && x.message || x); return /fetch|network|load failed/i.test(m) ? "No connection. Check your internet and try again." : m; };
function setMode(m) {
  mode = m; const up = m === "signup";
  $("oa-h").textContent = up ? "Create a Free Account" : "Sign In"; $("oa-name").hidden = !up; $("oa-go").textContent = up ? "Create Account" : "Sign In";
  $("oa-pw").autocomplete = up ? "new-password" : "current-password"; $("oa-legal").hidden = !up;
  $("oa-sw").textContent = up ? "I already have an account" : "Create an account instead"; say("oa-err", "");
}
$("oa-sw").addEventListener("click", () => setMode(mode === "signup" ? "signin" : "signup"));
$("oa-google").addEventListener("click", async e => {
  const b = e.currentTarget; b.disabled = true; say("oa-err", "");
  // Google sends people back to the home page; social.js then brings them here
  try { sessionStorage.setItem("lm_auth_next", "stays/owner.html" + location.hash); } catch (_) {}
  const { error } = await sb.auth.signInWithOAuth({ provider: "google", options: { redirectTo: location.origin + "/", queryParams: { prompt: "select_account" } } });
  if (error) { try { sessionStorage.removeItem("lm_auth_next"); } catch (_) {} say("oa-err", nice(error)); b.disabled = false; }
});
auth.addEventListener("submit", async e => {
  e.preventDefault(); const b = $("oa-go"), email = $("oa-em").value.trim(), password = $("oa-pw").value; b.disabled = true; say("oa-err", "");
  try {
    const r = mode === "signup" ? await sb.auth.signUp({ email, password, options: { data: { full_name: $("oa-nm").value.trim() } } }) : await sb.auth.signInWithPassword({ email, password });
    if (r.error) throw r.error;
    if (!r.data.session) say("oa-err", "Check your email to confirm your account, then sign in.");
    else await signedIn(r.data.session.user);
  } catch (x) { say("oa-err", /Invalid login/i.test(x.message) ? "Email or password is not right." : /already registered/i.test(x.message) ? "That email already has an account. Sign in instead." : nice(x)); }
  b.disabled = false;
});
async function signedIn(user) {
  me = user; try { await loadMine(); } catch (_) {} paintMine();
  if (cur) { const r = mine.find(x => x.stay_id === cur.id); if (r) cur = { ...r, id: r.stay_id }; fill(); }
}
$("o-out").addEventListener("click", async () => { await sb.auth.signOut(); me = null; mine = []; managed = new Set(); paintMine(); show("find"); });

/* ---------- Step 3: the form ---------- */
const F = form.elements;
function fill() {
  const s = cur, isNew = s.id === "new"; form.reset(); say("o-err", "");
  $("of-h").textContent = isNew ? "Add your place" : s.name;
  const other = live.some(x => x.stay_id === s.id) && !managed.has(s.id);
  $("of-taken").hidden = !other;
  F.name.value = s.name || ""; F.type.value = s.type || "guest"; F.price_from.value = s.price_from || ""; F.price_to.value = s.price_to || ""; F.price_unit.value = s.price_unit || "room";
  // A stranger may have written the listed phone and website, so owners of a stay already on the list see them filled in and can fix them
  F.phone.value = s.phone || ""; F.website.value = s.website || ""; F.about.value = s.about || ""; F.proof.value = s.proof || "";
  form.querySelectorAll("[name=f]").forEach(i => { i.checked = (s.facilities || []).includes(i.value); });
  photos.forEach(p => p.url && URL.revokeObjectURL(p.url)); photos = other ? [] : (s.photos || []).map(name => ({ name })); paintPhotos(); count();
  pin = s.lat ? [s.lat, s.lon] : null; paintPin(); $("o-mapbox").hidden = !isNew; if (isNew) loadMap(); else if (map) { map.remove(); map = null; }
  show("form"); form.scrollIntoView({ block: "start" });
}
const count = () => say("o-left", `${500 - F.about.value.length} characters left`); F.about.addEventListener("input", count);

/* Location: a pin on a map, or the owner's own position when they are at the stay */
const inLK = (a, o) => a > 5.7 && a < 10 && o > 79.4 && o < 82.1;
function paintPin() {
  say("o-pin", pin ? (cur.id === "new" ? "Pin placed. Drag it or tap the map to move it." : "Shown on our map already.") : "Tap the map where your place is.");
  $("o-move").hidden = !$("o-mapbox").hidden || cur.id === "new";
  if (!map) return; if (map.pin) map.pin.remove();
  if (pin) { map.pin = new maplibregl.Marker({ color: "#1a56a0", draggable: true }).setLngLat([pin[1], pin[0]]).addTo(map); map.pin.on("dragend", () => { const c = map.pin.getLngLat(); setPin(c.lat, c.lng); }); }
}
function setPin(a, o) { if (!inLK(a, o)) return say("o-pin", "That is outside Sri Lanka. Tap the map where your place is."); pin = [+a.toFixed(5), +o.toFixed(5)]; paintPin(); }
let lib = null;
function loadMap() {
  if (!lib) { document.head.insertAdjacentHTML("beforeend", '<link rel="stylesheet" href="../maplibre-gl.css">');
    lib = new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../maplibre-gl.js"; s.onload = ok; s.onerror = no; document.head.append(s); }); }
  return lib.then(() => {
    if (map) map.remove();
    map = new maplibregl.Map({ container: "o-map", style: new URL("../map-style.json", location.href).href, ...(pin ? { center: [pin[1], pin[0]], zoom: 16 } : { bounds: [[79.5, 5.85], [82, 9.9]] }), maxBounds: [[77.5, 4.4], [84, 11.4]], dragRotate: false, cooperativeGestures: matchMedia("(pointer:coarse)").matches, attributionControl: { compact: true } });
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.on("click", e => { setPin(e.lngLat.lat, e.lngLat.lng); if (map.getZoom() < 14) map.easeTo({ center: e.lngLat, zoom: Math.min(17, map.getZoom() + 3) }); });
    paintPin();
  }).catch(() => { lib = null; say("o-pin", "The map could not load. Use the button below if you are at your place now."); });
}
$("o-move").addEventListener("click", () => { $("o-mapbox").hidden = false; paintPin(); say("o-pin", "Drag the pin or tap the map to move it."); loadMap(); });
$("o-here").addEventListener("click", () => {
  if (!navigator.geolocation) return say("o-pin", "This browser can't share your location. Tap the map instead."); say("o-pin", "Finding you…");
  navigator.geolocation.getCurrentPosition(p => { setPin(p.coords.latitude, p.coords.longitude); if (map && pin) map.jumpTo({ center: [pin[1], pin[0]], zoom: 17 }); }, () => say("o-pin", "We couldn't find your location. Tap the map instead."), { enableHighAccuracy: true, timeout: 12000 });
});

/* Photos: made smaller in the browser (which also drops hidden details such as GPS), uploaded when the form is sent */
function resize(file, max) {
  return new Promise((ok, no) => { const u = URL.createObjectURL(file), im = new Image(), bad = () => { URL.revokeObjectURL(u); no(new Error("bad photo")); };
    im.onload = () => { const k = Math.min(1, max / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement("canvas"); c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); c.toBlob(b => b ? ok(b) : no(new Error("bad photo")), "image/jpeg", .82); };
    im.onerror = bad; im.src = u; });
}
function paintPhotos() {
  $("o-photos").innerHTML = photos.map((p, i) => `<div class="oph"><img src="${esc(p.url || photo(thumb(p.name)))}" alt="Photo ${i + 1}"><button type="button" data-rm="${i}" aria-label="Remove photo ${i + 1}">×</button></div>`).join("");
  $("o-addph").hidden = photos.length >= 5;
}
$("o-photos").addEventListener("click", e => { const b = e.target.closest("[data-rm]"); if (!b) return; const [p] = photos.splice(+b.dataset.rm, 1); if (p.url) URL.revokeObjectURL(p.url); paintPhotos(); });
$("o-file").addEventListener("change", async e => {
  const files = [...e.target.files], room = 5 - photos.length; e.target.value = ""; say("o-pherr", files.length > room ? "Only 5 photos fit, so we added the first ones." : "");
  for (const f of files.slice(0, room)) {
    try { const big = await resize(f, 1600), small = await resize(f, 720); photos.push({ big, small, url: URL.createObjectURL(small) }); paintPhotos(); }
    catch (_) { say("o-pherr", `We couldn't read ${f.name}. Try a JPG or PNG photo.`); }
  }
});
const uuid = () => { if (crypto.randomUUID) return crypto.randomUUID(); const b = crypto.getRandomValues(new Uint8Array(16)); b[6] = b[6] & 15 | 64; b[8] = b[8] & 63 | 128; return [...b].map((x, i) => ([4, 6, 8, 10].includes(i) ? "-" : "") + x.toString(16).padStart(2, "0")).join(""); };

function tel(v) { // "077 123 4567" and "0094 77 ..." become +94771234567; other countries keep their own code
  const s = v.replace("(0)", "").trim(); let d = s.replace(/\D/g, ""); if (!d) return null;
  if (/^\+/.test(s)) return "+" + d.replace(/^940/, "94"); if (d.startsWith("00")) return "+" + d.slice(2).replace(/^940/, "94");
  return "+94" + d.replace(/^94(?=\d{9})/, "").replace(/^0/, "");
}
function fail(msg, el) { say("o-err", msg); if (el) { el.focus({ preventScroll: true }); el.scrollIntoView({ block: "center" }); } return null; }
function read() {
  const v = n => F[n].value.trim(), num = n => { const d = v(n).replace(/[^\d]/g, ""); return d ? +d : null; };
  const r = { name: v("name"), type: v("type"), price_from: num("price_from"), price_to: num("price_to"), price_unit: v("price_unit"), facilities: [...form.querySelectorAll("[name=f]:checked")].map(i => i.value), phone: tel(v("phone")), website: v("website") || null, about: v("about") || null, proof: v("proof") };
  if (r.name.length < 2) return fail("Type the name of your place.", F.name);
  if (!pin) return fail("Show us where your place is on the map.", $("o-here"));
  if (r.price_from !== null && (r.price_from < 300 || r.price_from > 5e6)) return fail("Type the lowest price in rupees, such as 8500.", F.price_from);
  if (r.price_to !== null && r.price_from === null) return fail("Type the lowest price too.", F.price_from);
  if (r.price_to !== null && (r.price_to < r.price_from || r.price_to > 5e6)) return fail("The highest price must be more than the lowest price.", F.price_to);
  if (r.phone && !/^\+[0-9]{9,15}$/.test(r.phone) || r.phone && /^\+94/.test(r.phone) && r.phone.length !== 12) return fail("Check the phone number. A Sri Lankan number looks like 077 123 4567.", F.phone);
  if (r.website && !/^https?:\/\//i.test(r.website)) r.website = "https://" + r.website;
  if (r.website && (!/^https?:\/\/[^\s"'<>\\]+\.[^\s"'<>\\]+$/i.test(r.website) || r.website.length > 200)) return fail("Check the website address. It looks like www.example.lk.", F.website);
  if (r.proof.length < 5) return fail("Tell us how we can check that this is your place.", F.proof);
  if (!F.sure.checked) return fail("Tick the box to confirm you own or manage this place.", F.sure);
  return { ...r, lat: pin[0], lon: pin[1] };
}
form.addEventListener("submit", async e => {
  e.preventDefault(); say("o-err", ""); const r = read(); if (!r) return;
  const b = $("o-send"), up = [], n = photos.filter(p => p.big).length; b.disabled = true;
  const done = () => { b.disabled = false; b.textContent = "Send for Review"; };
  try {
    let k = 0;
    for (const p of photos) if (p.big) {
      b.textContent = `Uploading photo ${++k} of ${n}…`; const name = uuid() + ".jpg"; up.push(name);
      for (const [f, blob] of [[name, p.big], [thumb(name), p.small]]) { const x = await sb.storage.from("stays").upload(f, blob, { contentType: "image/jpeg", cacheControl: "31536000" }); if (x.error) throw x.error; }
      p.done = name;
    }
    b.textContent = "Sending…";
    const id = cur.id === "new" ? "new-" + uuid() : cur.id, old = mine.find(x => x.stay_id === id && x.status === "pending");
    // Changing a listing that still waits for review replaces it
    if (old) { const x = await sb.from("stay_submissions").delete().eq("id", old.id); if (x.error) throw x.error; mine = mine.filter(m => m !== old); }
    const x = await sb.from("stay_submissions").insert({ ...r, stay_id: id, photos: photos.map(p => p.done || p.name) }); if (x.error) throw x.error;
    (window.dataLayer = window.dataLayer || []).push({ event: "stay_owner_sent", stay_type: r.type, photos: photos.length, new_place: cur.id === "new" });
    if (old) { const pub = live.find(p => p.stay_id === id), keep = new Set([...photos.map(p => p.done || p.name), ...(pub ? pub.photos : [])]); dropPhotos(old.photos.filter(f => !keep.has(f)), []).catch(() => {}); }
    done(); try { await loadMine(); } catch (_) {} paintMine(); show("done"); $("odone").scrollIntoView({ block: "center" }); $("odone").focus({ preventScroll: true });
    history.replaceState(null, "", location.pathname);
  } catch (x) {
    if (up.length) sb.storage.from("stays").remove(up.flatMap(f => [f, thumb(f)])).catch(() => {}); photos.forEach(p => delete p.done);
    done(); fail(/waiting for review|did not finish/.test(x.message) ? x.message : /row-level|policy|Payload|exceeded/i.test(x.message) ? "A photo could not be uploaded. Remove it, or try again with fewer photos." : /JWT|not authenticated/i.test(x.message) ? "Your sign-in has expired. Refresh the page and sign in again." : nice(x));
  }
});

/* ---------- Start ---------- */
const want = new URLSearchParams(location.hash.slice(1) || location.search).get("stay"); // show("find") clears the address
(async () => {
  try {
    const [, sp, s] = await Promise.all([loadPublic(), get("spots.json"), sb.auth.getSession()]);
    towns = sp.filter(x => !x[3]); if (s.data.session) { me = s.data.session.user; await loadMine().catch(() => {}); }
  } catch (_) { say("ostate", "The list of stays could not load. Check your connection and refresh the page."); return; }
  $("ostate").hidden = true; paintMine(); show("find");
  const id = want;
  if (id === "new") choose({ id: "new", name: "" });
  else if (id) { const r = mine.find(x => x.stay_id === id), s = r ? { ...r, id } : stays.find(x => x.id === id); if (s) choose(s); }
})();

})();
