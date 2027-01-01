/* The light page of a stay (stay/<name>-<town>.html, built by tools/stay_pages.py), and stay/details.html#<id>, its old address.
   Sends an old address to the new one. Fills the page from ../stays.json and near.json, with the owner's approved details (table stay_public) on top, then loads stay.js for the enquiry form. */
(function () {
"use strict";
const $ = id => document.getElementById(id), root = document.querySelector(".staypage"), mine = root.dataset.stay, id = mine || decodeURIComponent(location.hash.slice(1));
const DB = "https://vcagxbtpwmefsvhkxzkl.supabase.co", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design
const TYPE = { hotel: "hotel", villa: "villa or bungalow", guest: "guesthouse", homestay: "homestay", hostel: "hostel", camp: "camping site", eco: "eco-lodge", boutique: "boutique hotel" };
const FAC = { wifi: "Wi-Fi", pool: "Pool", beach: "By a beach", ac: "Air conditioning", food: "Restaurant", access: "Wheelchair access" };
const SOCIAL = /\/\/([\w-]+\.)*(facebook|fb|instagram)\./, SHARED = /\/\/([\w-]+\.)*(booking|agoda|airbnb|abnb|hostelworld|expedia|tripadvisor|hotels|planetofhotels)\./;
const km = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.hypot(x, y) * 6371; };
const fmt = d => (d < .975 ? Math.max(50, Math.round(d * 20) * 50) + " m" : d < 10 ? d.toFixed(1) + " km" : Math.round(d) + " km").replace(" ", "\u00a0");
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const add = (p, tag, text, href) => { const x = document.createElement(tag); if (text) x.textContent = text; if (href) x.href = href; p.append(x); return x; };
const btn = (text, href, go, main) => { const a = add($("d-btns"), "a", text, href); a.className = "btn" + (main ? " go" : ""); a.dataset.go = go; if (!href.startsWith("tel:")) { a.target = "_blank"; a.rel = "noopener nofollow"; } return a; };
const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
const say = (h, t) => { $("d-h").textContent = h; $("d-lead").textContent = t + " "; add($("d-lead"), "a", "See all places to stay", "../stays/"); };
if (!mine) addEventListener("hashchange", () => location.reload());

/* The enquiry goes to us by email (supabase/functions/stay-enquiry), not to the stay. */
function enquiry(stay, name) {
  const form = $("enq"), F = form.elements, err = $("enq-err"), t0 = Date.now(), send = form.querySelector("button");
  const iso = d => new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10), next = v => { const d = new Date(v + "T00:00"); d.setDate(d.getDate() + 1); return iso(d); };
  F.from.min = iso(new Date()); F.to.min = next(F.from.min);
  F.from.addEventListener("change", () => { if (!F.from.value) return; F.to.min = next(F.from.value); if (!F.to.value || F.to.value <= F.from.value) F.to.value = F.to.min; });
  form.addEventListener("submit", async e => {
    e.preventDefault(); err.textContent = "";
    const no = (t, f) => { err.textContent = t; if (f) f.focus(); }, v = k => F[k].value.trim();
    if (!v("from") || v("from") < F.from.min) return no("Choose your check-in date.", F.from);
    if (!v("to") || v("to") <= v("from")) return no("Choose a check-out date after your check-in.", F.to);
    if (!(+v("guests") >= 1 && +v("guests") <= 60)) return no("Enter how many guests, from 1 to 60.", F.guests);
    if (!v("who")) return no("Enter your name.", F.who);
    if (!/^[^\s@<>,;"']+@[^\s@<>,;"']+\.[a-z]{2,}$/i.test(v("email"))) return no("Check your email address, so that we can reply.", F.email);
    send.disabled = true; send.textContent = "Sending…";
    await new Promise(ok => setTimeout(ok, Math.max(0, 3500 - (Date.now() - t0)))); // the server treats anything faster as a robot
    const r = await fetch(DB + "/functions/v1/stay-enquiry", { method: "POST", headers: { apikey: KEY, "content-type": "application/json" }, body: JSON.stringify({ stay, name, from: v("from"), to: v("to"), guests: +v("guests"), who: v("who"), email: v("email"), phone: v("phone"), more: v("more"), company: v("x2"), seconds: Math.round((Date.now() - t0) / 1000) }) }).catch(() => null);
    send.disabled = false; send.textContent = "Send Enquiry";
    if (r && r.ok) { form.hidden = true; $("enq-ok").hidden = false; $("enq-ok").focus(); (window.dataLayer = window.dataLayer || []).push({ event: "stay_enquiry", channel: "email" }); return; }
    no(r && r.status === 429 ? "We have had too many enquiries today. Please email info@srilankatravelmap.com instead." : r && r.status === 400 ? "Something in the form isn't right. Check your dates and email address." : "Your enquiry was not sent. Check your connection and try again, or email info@srilankatravelmap.com.");
  });
}

if (!/^[\w-]{2,60}$/.test(id)) return say("Stay Not Found", "This link has no stay in it.");
const own = fetch(`${DB}/rest/v1/stay_public?select=name,type,lat,lon,facilities,phone,website&stay_id=eq.${id}`, { headers: { apikey: KEY } }).then(r => r.ok ? r.json() : []).then(l => l[0]).catch(() => null);
Promise.all([get("../stays.json"), get("near.json"), get("../stays/pages.json")]).then(async ([D, N, PAGE]) => {
  if (!mine && Object.hasOwn(PAGE, id)) return location.replace(PAGE[id] + ".html");
  const row = D.stays.find(r => r[10] === id);
  // Owners' details may be slow; the map's details are enough to start with. A stay that only its owner added has nothing else, so wait for it.
  const o = row ? await Promise.race([own, new Promise(ok => setTimeout(ok, 1500))]) : await own;
  if (!row && !o) return say("Stay Not Found", "This stay is no longer on our list, or the link is wrong.");
  const r = row || [], h = o ? { ...o, tel: o.phone, web: o.website } : { name: r[2], type: D.types[r[3]], lat: r[0], lon: r[1], facilities: D.facilities.filter((_, n) => r[5] >> n & 1), tel: r[7], web: r[8] };
  const by = (list, a, b) => list.map(x => [km(h.lat, h.lon, x[a], x[b]), x]).sort((x, y) => x[0] - y[0]);
  const [td, t] = by(N.towns, 1, 2)[0], town = t[0], sights = by(N.sights, 1, 2).filter(x => x[0] <= 25).slice(0, 6), known = sights.filter(x => x[1][4]), kind = TYPE[h.type] || "place to stay", at = root.dataset.near;
  const label = td > 10 || h.name.toLowerCase().includes(town.toLowerCase()) ? h.name : `${h.name}, ${town}`;
  if (!mine) { document.title = `${label}: Contact and Directions`; $("d-h").textContent = label; }
  const crumb = root.querySelector(".crumbs [aria-current]"); if (crumb) crumb.textContent = h.name;
  $("d-lead").textContent = `${h.name} is ${/^[aeiou]/.test(kind) ? "an" : "a"} ${kind} ${at && at !== town ? `near ${at}, ${fmt(td)} from ${town}` : (td < 2 ? "in " : td <= 10 ? "near " : fmt(td) + " from ") + town}, Sri Lanka.` + (sights.length ? ` It is ${(known.length ? known : sights).slice(0, 2).map(([d, p]) => `${fmt(d)} from ${p[0].split(" (")[0]}`).join(" and ")}.` : "");
  const n = h.tel && h.tel.startsWith("+94") ? "0" + h.tel.slice(3) : h.tel || "", tel = n.length === 10 ? `${n.slice(0, 3)} ${n.slice(3, 6)} ${n.slice(6)}` : n;
  if (tel) btn("Call " + tel, "tel:" + h.tel, "call", true);
  btn("Get Directions", `https://www.google.com/maps/dir/?api=1&destination=${h.lat},${h.lon}`, "directions", !tel);
  // The same affiliate link as for_stay() in tools/hotel_blocks.py
  const pr = btn("Check Prices", "https://www.stay22.com/allez/roam?" + new URLSearchParams({ aid: "jbholdings", hotelname: h.name, address: `${at || town}, Sri Lanka`, campaign: ("stay-" + location.pathname.split("/").pop().replace(".html", "")).slice(0, 60) }), "prices");
  pr.classList.add("hprice"); pr.rel = "sponsored nofollow noopener";
  if (/^https?:\/\//.test(h.web || "")) btn(SOCIAL.test(h.web) ? "Facebook or Instagram" : SHARED.test(h.web) ? "Online Page" : "Website", h.web, "website");
  const fac = Object.keys(FAC).filter(k => h.facilities.includes(k)).map(k => FAC[k]).join(", ");
  for (const [k, v] of [["Type", kind[0].toUpperCase() + kind.slice(1)], [td < 2 ? "Town" : at && at !== town ? "Nearest main town" : "Nearest town", town], ["Phone", tel], ["Stars", r[6] ? String(r[6]) : ""], ["Facilities", fac]]) if (v) { const d = add($("d-facts"), "div"); add(d, "dt", k); add(d, "dd", v); }
  root.querySelectorAll(".nm").forEach(x => x.textContent = h.name);
  enquiry(id, h.name);
  const list = (box, rows, fill) => { if (!rows.length) return $(box).remove(); const ul = $(box).querySelector("ul"); rows.forEach(x => fill(add(ul, "li"), x)); };
  list("d-sights", sights, (li, [d, p]) => { add(li, "a", p[0], `../place/${p[3]}.html`); li.append(": " + fmt(d)); });
  const pics = by(N.sights, 1, 2).filter(x => x[0] <= 25).slice(0, 12).filter(x => x[1][5]).slice(0, 4), pbox = document.querySelector("#d-sights .nph");
  if (pbox) pics.forEach(([d, p]) => { const a = add(pbox, "a", "", `../place/${p[3]}.html`), m = add(a, "img"); m.loading = "lazy"; m.width = 210; m.height = 150; m.alt = p[0]; m.src = "../" + p[5]; add(a, "b", p[0].split(" (")[0]); add(a, "small", fmt(d) + " away"); });
  if (pbox && !pics.length) pbox.remove();
  const near = (L, m) => by(L, 0, 1).filter(x => x[0] <= m && x[1][2]), rail = near(N.rail, 25)[0], bus = near(N.bus, 25)[0], way = $("d-there").querySelector("p");
  if (td >= 2) way.append(`${h.name} is ${fmt(td)} from the middle of ${town}. `);
  if (rail) { way.append(`The nearest railway station is ${rail[1][2]}, ${fmt(rail[0])} away. Some lines are closed for repairs, so `); add(way, "a", "check which trains run", "../trains/"); way.append(" first. "); }
  if (bus) way.append(`The closest bus stand on the map is ${bus[1][2]}, ${fmt(bus[0])} away. `);
  if (!way.textContent) $("d-there").hidden = true;
  const acts = N.acts.map(([name, sl, km_, spots]) => { const [d, x] = by(spots, 0, 1)[0]; return { name, sl, d, x, ok: d <= km_ }; }).filter(a => a.ok).sort((a, b) => a.d - b.d).slice(0, 5);
  list("d-acts", acts, (li, a) => { add(li, "a", a.name, `../experiences/${a.sl}.html`); li.append(`: ${a.x[2]}, ${fmt(a.d)}, ${a.x[3].replace("Any month", "any month")}`); });
  if (N.when[town] && td <= 15) { $("d-when").querySelector("h2").textContent = `When to Visit ${town}`; $("d-when").querySelector("p").textContent = N.when[town]; $("d-when").hidden = false; }
  get("local.json").then(L => { // a larger file, so it comes after the rest
    const seen = new Set([h.name.toLowerCase()]), food = by(L.food.filter(x => Math.abs(x[0] - h.lat) < .015), 0, 1).filter(([d, x]) => d <= 1.5 && !seen.has(x[2].toLowerCase()) && seen.add(x[2].toLowerCase())).slice(0, 6), b = L.beach[id];
    if (food.length) { list("d-food", food, (li, [d, x]) => li.append(`${x[2]}, ${x[3][0].toLowerCase() + x[3].slice(1)}, ${fmt(d)}`)); $("d-food").hidden = false; }
    if (b) { way.append(`The nearest named beach is ${b[0]}, ${b[1] < .05 ? "right next to it" : fmt(b[1]) + " away"}.`); $("d-there").hidden = false; }
  }).catch(() => {});
  list("d-others", by(D.stays.filter(x => x[10] !== id), 0, 1).slice(0, 6).filter(x => x[0] <= 10), (li, [d, x]) => { add(li, "a", x[2], PAGE[x[10]] ? PAGE[x[10]] + ".html" : "details.html#" + x[10]); li.append(`, ${TYPE[D.types[x[3]]]}, ${fmt(d)}`); });
  const more = (text, href) => add(add($("d-more"), "li"), "a", text, href);
  if (t[3] && td <= 10) more(`Where to Stay in ${town}`, `../stays/${t[3]}.html`); else more(`All Stays Near ${town}`, `../stays/#near=${slug(town)}`);
  if (slug(h.name).length > 2) more(`See ${h.name} on the Map`, `../stays/#near=${slug(h.name)}`);
  $("d-own").href = "../stays/owner.html#stay=" + id;
  if (o) $("d-src").textContent = "The details come from the owner of this stay."; else $("d-y").textContent = r[9];
  root.dataset.stay = id; $("d-all").hidden = false;
  const s = document.createElement("script"); s.src = root.dataset.js; document.body.append(s);
}).catch(() => say("Stay Details", "The details could not load. Check your connection and try again."));
})();
