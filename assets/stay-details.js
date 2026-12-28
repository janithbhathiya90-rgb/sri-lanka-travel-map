/* stay/details.html#<id>: the page of any stay that has no page of its own (built by tools/stay_pages.py).
   Fills the page from ../stays.json and near.json, with the owner's approved details (table stay_public) on top, then loads stay.js for the enquiry form. */
(function () {
"use strict";
const $ = id => document.getElementById(id), root = document.querySelector(".staypage"), id = decodeURIComponent(location.hash.slice(1));
const DB = "https://vcagxbtpwmefsvhkxzkl.supabase.co", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design
const TYPE = { hotel: "hotel", villa: "villa or bungalow", guest: "guesthouse", homestay: "homestay", hostel: "hostel", camp: "camping site", eco: "eco-lodge", boutique: "boutique hotel" };
const FAC = { wifi: "Wi-Fi", pool: "Pool", beach: "By a beach", ac: "Air conditioning", food: "Restaurant", access: "Wheelchair access" };
const SOCIAL = /\/\/([\w-]+\.)*(facebook|fb|instagram)\./, SHARED = /\/\/([\w-]+\.)*(booking|agoda|airbnb|abnb|hostelworld|expedia|tripadvisor|hotels|planetofhotels)\./;
const km = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.hypot(x, y) * 6371; };
const fmt = d => (d < .975 ? Math.max(50, Math.round(d * 20) * 50) + " m" : d < 10 ? d.toFixed(1) + " km" : Math.round(d) + " km").replace(" ", "\u00a0");
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const add = (p, tag, text, href) => { const x = document.createElement(tag); if (text) x.textContent = text; if (href) x.href = href; p.append(x); return x; };
const btn = (text, href, go, main) => { const a = add($("d-btns"), "a", text, href); a.className = "btn" + (main ? " go" : ""); a.dataset.go = go; if (!href.startsWith("tel:")) { a.target = "_blank"; a.rel = "noopener nofollow"; } };
const get = u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); });
const say = (h, t) => { $("d-h").textContent = h; $("d-lead").textContent = t + " "; add($("d-lead"), "a", "See all places to stay", "../stays/"); };
addEventListener("hashchange", () => location.reload());

if (!/^[\w-]{2,60}$/.test(id)) return say("Stay Not Found", "This link has no stay in it.");
const own = fetch(`${DB}/rest/v1/stay_public?select=name,type,lat,lon,facilities,phone,website&stay_id=eq.${id}`, { headers: { apikey: KEY } }).then(r => r.ok ? r.json() : []).then(l => l[0]).catch(() => null);
Promise.all([get("../stays.json"), get("near.json"), get("../stays/pages.json")]).then(async ([D, N, PAGE]) => {
  if (Object.hasOwn(PAGE, id)) return location.replace(PAGE[id] + ".html");
  const row = D.stays.find(r => r[10] === id);
  // Owners' details may be slow; the map's details are enough to start with. A stay that only its owner added has nothing else, so wait for it.
  const o = row ? await Promise.race([own, new Promise(ok => setTimeout(ok, 1500))]) : await own;
  if (!row && !o) return say("Stay Not Found", "This stay is no longer on our list, or the link is wrong.");
  const r = row || [], h = o ? { ...o, tel: o.phone, web: o.website } : { name: r[2], type: D.types[r[3]], lat: r[0], lon: r[1], facilities: D.facilities.filter((_, n) => r[5] >> n & 1), tel: r[7], web: r[8] };
  const by = (list, a, b) => list.map(x => [km(h.lat, h.lon, x[a], x[b]), x]).sort((x, y) => x[0] - y[0]);
  const [td, t] = by(N.towns, 1, 2)[0], town = t[0], sights = by(N.sights, 1, 2).filter(x => x[0] <= 25).slice(0, 6), known = sights.filter(x => x[1][4]), kind = TYPE[h.type] || "place to stay";
  const label = td > 10 || h.name.toLowerCase().includes(town.toLowerCase()) ? h.name : `${h.name}, ${town}`;
  document.title = `${label}: Contact and Directions`; $("d-h").textContent = label;
  const crumb = root.querySelector(".crumbs [aria-current]"); if (crumb) crumb.textContent = h.name;
  $("d-lead").textContent = `${h.name} is ${/^[aeiou]/.test(kind) ? "an" : "a"} ${kind} ${td < 2 ? "in " : td <= 10 ? "near " : fmt(td) + " from "}${town}, Sri Lanka.` + (sights.length ? ` It is ${(known.length ? known : sights).slice(0, 2).map(([d, p]) => `${fmt(d)} from ${p[0].split(" (")[0]}`).join(" and ")}.` : "");
  const n = h.tel && h.tel.startsWith("+94") ? "0" + h.tel.slice(3) : h.tel || "", tel = n.length === 10 ? `${n.slice(0, 3)} ${n.slice(3, 6)} ${n.slice(6)}` : n;
  if (tel) btn("Call " + tel, "tel:" + h.tel, "call", true);
  btn("Get Directions", `https://www.google.com/maps/dir/?api=1&destination=${h.lat},${h.lon}`, "directions", !tel);
  btn("Check Prices", "https://www.google.com/travel/search?q=" + encodeURIComponent(`${h.name} ${town} Sri Lanka`), "prices");
  if (/^https?:\/\//.test(h.web || "")) btn(SOCIAL.test(h.web) ? "Facebook or Instagram" : SHARED.test(h.web) ? "Online Page" : "Website", h.web, "website");
  const fac = Object.keys(FAC).filter(k => h.facilities.includes(k)).map(k => FAC[k]).join(", ");
  for (const [k, v] of [["Type", kind[0].toUpperCase() + kind.slice(1)], [td < 2 ? "Town" : "Nearest town", town], ["Phone", tel], ["Stars", r[6] ? String(r[6]) : ""], ["Facilities", fac]]) if (v) { const d = add($("d-facts"), "div"); add(d, "dt", k); add(d, "dd", v); }
  const landline = /^\+94(?!7)/.test(h.tel || "");
  $("d-ask").append($(tel ? landline ? "t-call" : "t-form" : "t-none").content.cloneNode(true));
  $("d-ask").querySelectorAll(".nm").forEach(x => x.textContent = h.name); $("d-ask").querySelectorAll(".tel").forEach(x => { x.textContent = tel; x.closest("a").href = "tel:" + h.tel; });
  const form = $("ask"); if (form) { form.dataset.tel = h.tel; form.dataset.name = h.name; }
  const list = (box, rows, fill) => { if (!rows.length) return $(box).remove(); const ul = $(box).querySelector("ul"); rows.forEach(x => fill(add(ul, "li"), x)); };
  list("d-sights", sights, (li, [d, p]) => { add(li, "a", p[0], `../place/${p[3]}.html`); li.append(": " + fmt(d)); });
  list("d-others", by(D.stays.filter(x => x[10] !== id), 0, 1).slice(0, 6).filter(x => x[0] <= 10), (li, [d, x]) => { add(li, "a", x[2], PAGE[x[10]] ? PAGE[x[10]] + ".html" : "#" + x[10]); li.append(`, ${TYPE[D.types[x[3]]]}, ${fmt(d)}`); });
  const more = (text, href) => add(add($("d-more"), "li"), "a", text, href);
  if (t[3] && td <= 10) more(`Where to Stay in ${town}`, `../stays/${t[3]}.html`); else more(`All Stays Near ${town}`, `../stays/#near=${slug(town)}`);
  if (slug(h.name).length > 2) more(`See ${h.name} on the Map`, `../stays/#near=${slug(h.name)}`);
  $("d-own").href = "../stays/owner.html#stay=" + id;
  if (o) $("d-src").textContent = "The details come from the owner of this stay."; else $("d-y").textContent = r[9];
  root.dataset.stay = id; $("d-all").hidden = false;
  const s = document.createElement("script"); s.src = root.dataset.js; document.body.append(s);
}).catch(() => say("Stay Details", "The details could not load. Check your connection and try again."));
})();
