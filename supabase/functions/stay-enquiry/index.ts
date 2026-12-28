// "Ask about a room" on the light stay pages: emails a visitor's enquiry to info@srilankatravelmap.com, and to nobody else.
// Nothing is stored. The email's reply address is the visitor's. No copy goes to the visitor, so the form can't be used to email strangers.
// Spam: only from our own pages, a hidden field people never see, a minimum time on the form, and daily limits (supabase/stay-enquiries.sql).
// Secret MAIL_PASSWORD: see stay-alert.
import nodemailer from "npm:nodemailer@6.9.16";

const BOX = "info@srilankatravelmap.com", SITE = "https://srilankatravelmap.com";
const cors = { "access-control-allow-origin": SITE, "access-control-allow-headers": "content-type, apikey", "access-control-allow-methods": "POST", "vary": "Origin" };
const say = (status: number, result: string) => new Response(JSON.stringify({ result }), { status, headers: { ...cors, "content-type": "application/json" } });
const line = (s: unknown, n: number) => String(s ?? "").replace(/[\s\u0000-\u001f\u007f]+/g, " ").trim().slice(0, n);
const day = (s: unknown) => /^\d{4}-\d\d-\d\d$/.test(String(s)) && !isNaN(Date.parse(String(s))) ? String(s) : "";
const nice = (s: string) => new Date(s + "T00:00Z").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  if (req.method !== "POST" || req.headers.get("origin") !== SITE) return say(403, "not allowed");
  const raw = await req.text();
  if (raw.length > 6000) return say(413, "too long");
  let b: Record<string, unknown>;
  try { b = JSON.parse(raw); if (!b || typeof b !== "object") throw 0; } catch { return say(400, "bad request"); }
  if (b.company || !(Number(b.seconds) >= 3)) return say(200, "sent"); // a robot: let it think it worked
  const id = line(b.stay, 60), who = line(b.who, 60), email = line(b.email, 120), phone = line(b.phone, 30), from = day(b.from), to = day(b.to), guests = Math.round(Number(b.guests));
  const more = String(b.more ?? "").replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, " ").trim().slice(0, 600);
  if (!/^[\w-]{2,60}$/.test(id) || !who || !/^[^\s@<>,;"']+@[^\s@<>,;"']+\.[a-z]{2,}$/i.test(email) || !from || !to || to <= from || !(guests >= 1 && guests <= 60)) return say(400, "check the form");
  const pass = Deno.env.get("MAIL_PASSWORD"), key = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, db = Deno.env.get("SUPABASE_URL")!;
  if (!pass) return say(503, "mail is not set up");

  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim();
  const hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(ip + key)))].map((x) => x.toString(16).padStart(2, "0")).join("");
  const ok = await fetch(db + "/rest/v1/rpc/stay_enquiry_allow", { method: "POST", headers: { apikey: key, authorization: "Bearer " + key, "content-type": "application/json" }, body: JSON.stringify({ p_sender: hash }) });
  if (!ok.ok) { console.error("limit check failed", ok.status); return say(502, "try again later"); }
  if (await ok.json() !== true) return say(429, "too many");

  // Contact details from our own list, so they can be trusted. The name in the request is only used when the list has no such stay.
  let page = `stay/details.html#${id}`, name = line(b.name, 80), contact = "This stay is not in stays.json. It may be one that its owner added.";
  try {
    const s = (await (await fetch(SITE + "/stays.json", { signal: AbortSignal.timeout(6000) })).json()).stays.find((r: unknown[]) => r[10] === id);
    if (s) { name = s[2]; contact = `Phone: ${s[7] || "not known"}\nWebsite: ${s[8] || "not known"}\nMap: https://www.google.com/maps/search/?api=1&query=${s[0]},${s[1]}`; }
  } catch { contact = "The contact details could not be looked up."; }
  try {
    const p = await (await fetch(SITE + "/stays/pages.json", { signal: AbortSignal.timeout(6000) })).json();
    if (Object.hasOwn(p, id)) page = `stay/${p[id]}.html`;
  } catch { /* the old address leads to the same page */ }

  try {
    await nodemailer.createTransport({ host: "mail.privateemail.com", port: 465, secure: true, auth: { user: BOX, pass }, connectionTimeout: 15000 }).sendMail({
      from: { name: "Sri Lanka Travel Map", address: BOX }, to: BOX, replyTo: { name: who, address: email },
      subject: `Room enquiry: ${line(name, 80)}, ${from} to ${to}`,
      text: `A visitor asked about a room. Reply to this email to answer them.\n\nSTAY\n${name}\n${contact}\nPage: ${SITE}/${page}\n\nENQUIRY\nCheck-in: ${nice(from)}\nCheck-out: ${nice(to)}\nGuests: ${guests}\nName: ${who}\nEmail: ${email}\nPhone: ${phone || "not given"}\nMessage: ${more || "none"}\n\nThe visitor was told that this is not a booking and that we are not the hotel.\n`,
    });
  } catch (e) {
    console.error("mail failed:", (e as { code?: string }).code, (e as { responseCode?: number }).responseCode);
    return say(502, "try again later");
  }
  return say(200, "sent");
});
