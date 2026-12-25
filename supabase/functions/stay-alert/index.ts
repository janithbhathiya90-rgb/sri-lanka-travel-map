// Emails info@srilankatravelmap.com when an owner sends a stay listing for review.
// The database (supabase/stay-alerts.sql) calls this with a one-time token. The token is the only way to get anything out of it,
// so the function needs no sign-in, and it only ever writes to our own mailbox.
// Secret MAIL_PASSWORD: an app password of the mailbox, set in Supabase > Edge Functions > Secrets. Never put it in this repository.
import nodemailer from "npm:nodemailer@6.9.16";

const BOX = "info@srilankatravelmap.com";
const DB = "https://vcagxbtpwmefsvhkxzkl.supabase.co/rest/v1/rpc/", KEY = "sb_publishable_pCMl0cyn6Mb0H2qpUKyn4A_V4xHitsm"; // public by design
const rpc = (name: string, token: string) => fetch(DB + name, { method: "POST", headers: { apikey: KEY, "content-type": "application/json" }, body: JSON.stringify({ p_token: token }) });
const line = (s: unknown) => String(s ?? "").replace(/\s+/g, " ").trim();
const rs = (n: number) => "Rs " + n.toLocaleString("en");
const TYPE: Record<string, string> = { hotel: "Hotel", villa: "Villa or bungalow", guest: "Guesthouse", homestay: "Homestay", hostel: "Hostel", camp: "Camping site", eco: "Eco-lodge", boutique: "Boutique hotel" };
const UNIT: Record<string, string> = { room: "per room", bed: "per bed", place: "for the whole place", tent: "per tent", person: "per person" };

Deno.serve(async (req) => {
  const pass = Deno.env.get("MAIL_PASSWORD");
  if (!pass) return new Response("mail password not set", { status: 503 }); // the database tries again later
  const token = (await req.json().catch(() => ({})))?.token;
  if (!/^[0-9a-f-]{36}$/.test(token ?? "")) return new Response("bad request", { status: 400 });
  const r = await rpc("stay_alert_claim", token), s = r.ok ? await r.json() : null;
  if (!s) return new Response("nothing to send", { status: r.ok ? 200 : 502 });
  const name = line(s.name);
  const price = s.price_from ? `${rs(s.price_from)}${s.price_to ? " to " + rs(s.price_to) : ""} ${UNIT[s.price_unit]} a night` : "Not given";
  try {
    await nodemailer.createTransport({ host: "mail.privateemail.com", port: 465, secure: true, auth: { user: BOX, pass }, connectionTimeout: 15000 }).sendMail({
      from: { name: "Sri Lanka Travel Map", address: BOX }, to: BOX,
      subject: `${s.live ? "Changed listing" : "New listing"} to review: ${name}`,
      text: `${s.live ? "An owner sent changes to a stay that is already on the site." : "An owner sent a new stay listing."} Nothing shows until you approve it.\n\nName: ${name}\nType: ${TYPE[s.type]}\nPrice: ${price}\nPhone: ${line(s.phone) || "Not given"}\nPhotos: ${s.photos}\nSent by: ${line(s.sender) || "unnamed account"}\nMap: https://www.google.com/maps/search/?api=1&query=${s.lat},${s.lon}\n\nReview it in the Stays tab: https://srilankatravelmap.com/admin.html\nListings waiting now: ${s.waiting}\n`,
    });
  } catch (e) {
    console.error("mail failed:", (e as { code?: string }).code, (e as { responseCode?: number }).responseCode);
    return new Response("mail failed", { status: 502 }); // the database tries again later
  }
  await rpc("stay_alert_done", token);
  return new Response("sent");
});
