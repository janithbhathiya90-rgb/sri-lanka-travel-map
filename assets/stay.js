/* Page of one stay (stay/<name>.html, built by tools/stay_pages.py; stay/details.html once stay-details.js has filled it in).
   The enquiry opens WhatsApp or the SMS app on the visitor's phone with the message written. Nothing they type is sent to us or stored.
   Details the owner sent and we approved (table stay_public) are shown on top; see supabase/stays.sql. */
(function () {
"use strict";
const root = document.querySelector(".staypage"), form = document.getElementById("ask"), err = document.getElementById("ask-err");
const DB = "https://vcagxbtpwmefsvhkxzkl.supabase.co", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design
const UNIT = { room: "per room a night", bed: "per bed a night", place: "for the whole place a night", tent: "per tent a night", person: "per person a night" };
const track = (event, o) => { (window.dataLayer = window.dataLayer || []).push({ event, ...o }); };
root.addEventListener("click", e => { const a = e.target.closest("[data-go]"); if (a) track("stay_" + a.dataset.go, { from: "stay_page" }); });

if (form) {
  const F = form.elements, iso = d => new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10), nice = v => new Date(v + "T00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "long", year: "numeric" });
  const next = v => { const d = new Date(v + "T00:00"); d.setDate(d.getDate() + 1); return iso(d); };
  F.from.min = iso(new Date()); F.to.min = next(F.from.min);
  F.from.addEventListener("change", () => { if (!F.from.value) return; F.to.min = next(F.from.value); if (!F.to.value || F.to.value <= F.from.value) F.to.value = F.to.min; });
  form.addEventListener("submit", e => {
    e.preventDefault(); err.textContent = "";
    const by = e.submitter && e.submitter.value === "sms" ? "sms" : "whatsapp", say = (t, f) => { err.textContent = t; f.focus(); };
    if (!F.from.value) return say("Choose your check-in date.", F.from);
    if (!F.to.value || F.to.value <= F.from.value) return say("Choose a check-out date after your check-in.", F.to);
    const n = +F.guests.value || 1, who = F.who.value.trim(), more = F.more.value.trim();
    const text = `Hello ${form.dataset.name}, I found you on srilankatravelmap.com. Do you have a room?\n\nCheck-in: ${nice(F.from.value)}\nCheck-out: ${nice(F.to.value)}\nGuests: ${n}${more ? `\n${more}` : ""}\n\nWhat is the price per night?${who ? `\nThank you, ${who}` : " Thank you."}`;
    track("stay_enquiry", { channel: by });
    const q = encodeURIComponent(text);
    if (by === "sms") location.href = `sms:${form.dataset.tel}${/iP(hone|ad|od)|Mac/.test(navigator.userAgent) ? "&" : "?"}body=${q}`;
    else window.open(`https://wa.me/${form.dataset.tel.slice(1)}?text=${q}`, "_blank", "noopener");
  });
}

/* ---------- Details from the owner ---------- */
const add = (p, tag, text, cls) => { const x = document.createElement(tag); if (text) x.textContent = text; if (cls) x.className = cls; p.append(x); return x; };
const FAC = { wifi: "Wi-Fi", pool: "Pool", beach: "By a beach", ac: "Air conditioning", food: "Restaurant", access: "Wheelchair access", parking: "Parking", breakfast: "Breakfast", hotwater: "Hot water", kitchen: "Kitchen", family: "Family rooms" };
function fact(name, text) {
  const dl = root.querySelector(".facts"), dt = [...dl.querySelectorAll("dt")].find(x => x.textContent.trim().toLowerCase() === name.toLowerCase());
  if (dt) dt.nextElementSibling.textContent = text; else { const d = add(dl, "div"); add(d, "dt", name); add(d, "dd", text); }
}
fetch(`${DB}/rest/v1/stay_public?select=name,price_from,price_to,price_unit,facilities,phone,website,about,photos,updated_at&stay_id=eq.${encodeURIComponent(root.dataset.stay)}`, { headers: { apikey: KEY } }).then(r => r.ok ? r.json() : []).then(([o]) => {
  if (!o) return;
  const box = document.getElementById("own"), rs = n => "Rs " + n.toLocaleString("en");
  if (o.photos.length) { const p = add(box, "div", "", "sp"); o.photos.forEach((n, i) => { const a = add(p, "a"), m = add(a, "img"); a.href = `${DB}/storage/v1/object/public/stays/${encodeURIComponent(n)}`; a.target = "_blank"; a.rel = "noopener"; m.alt = `Photo ${i + 1} of ${o.name}`; m.onerror = () => a.remove(); m.src = `${DB}/storage/v1/object/public/stays/${encodeURIComponent(n.replace(/\.jpg$/, "-t.jpg"))}`; }); }
  if (o.price_from) { const p = add(box, "p"); add(p, "b", o.price_to > o.price_from ? `${rs(o.price_from)} to ${o.price_to.toLocaleString("en")}` : "From " + rs(o.price_from)); p.append(" " + (UNIT[o.price_unit] || "")); }
  if (o.about) add(box, "p", o.about);
  if (o.phone) {
    const t = o.phone.startsWith("+94") ? "0" + o.phone.slice(3) : o.phone, nice = t.length === 10 ? `${t.slice(0, 3)} ${t.slice(3, 6)} ${t.slice(6)}` : t;
    root.querySelectorAll('a[href^="tel:"]').forEach(a => a.href = "tel:" + o.phone); root.querySelectorAll(".tel").forEach(x => x.textContent = nice); fact("Phone", nice);
    if (form) { form.dataset.tel = o.phone; form.hidden = o.phone.startsWith("+94") && !o.phone.startsWith("+947"); } // a landline can't get the message
  }
  if (/^https?:\/\//.test(o.website || "")) { let a = root.querySelector("[data-go=website]"); if (!a) { a = add(root.querySelector(".btns"), "a", "", "btn"); a.target = "_blank"; a.rel = "noopener nofollow"; a.dataset.go = "website"; } a.href = o.website; a.textContent = /\/\/([\w-]+\.)*(facebook|fb|instagram)\./.test(o.website) ? "Facebook or Instagram" : "Website"; }
  if (o.facilities.length) fact("Facilities", Object.keys(FAC).filter(k => o.facilities.includes(k)).map(k => FAC[k]).join(", "));
  add(box, "p", `Details from the owner, ${new Date(o.updated_at).toLocaleDateString("en-GB", { month: "long", year: "numeric" })}`, "small");
}).catch(() => {});
})();
