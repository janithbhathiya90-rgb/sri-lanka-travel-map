"""One page for each stay (stay/<name>-<town>.html).

Two kinds. A stay we know enough about, see good(), has a full page that Google may list: a way to contact the stay, enough facts about the
stay itself, and enough around it to help somebody decide. Every other stay has a light page at the same kind of address: its name, type and
town are in the page, and assets/stay-details.js fills in the rest. Those are noindexed and not in the sitemap, because Google treats
thousands of pages with nothing but a name and a pin as spam.
stay/details.html#<id> is the old address of the light pages. It sends people on, and still shows a stay that only its owner added.
Everything on a page is worked out from stays.json, tools/stays/extra.json, places.json and services.json, so nothing here may praise or judge a stay.
tools/stay_slugs.json keeps the address of every stay for good, also when the stay changes its name on the map or its page becomes a full one.
tools/stay_open.json lists the stays with a full page. A page once opened stays open.
The room enquiry on a full page goes from the visitor's phone straight to the stay (assets/stay.js). The site neither sends nor stores it."""
import experience_pages as XP
import hotel_blocks, thumbs
import hashlib, html, json, os, re, shutil, unicodedata
from urllib.parse import quote
from seo_data import TOWNS
from stay_towns import STAY_TOWNS
e = html.escape
OLDEST = 2019  # a map entry nobody has touched since then may be a closed stay
BAR = 5         # see good(). It was 4 until 28 December 2026. Batch 2: set it back to 4 once Google has listed most of the pages opened then
X = json.load(open("tools/stays/extra.json", encoding="utf-8"))
V = json.load(open("tools/stays/overture.json", encoding="utf-8"))["stays"]  # tools/stays/overture.py: contact details from a second open source
PH = json.load(open("tools/stays/photos.json", encoding="utf-8"))  # {stay id: photos of the stay itself, best first}, all from Wikimedia Commons
SLUGS, OPEN = "tools/stay_slugs.json", "tools/stay_open.json"
# Pages on other people's sites: the stay still has no website of its own
SHARED = re.compile(r"//([\w-]+\.)*(booking|agoda|airbnb|abnb|hostelworld|expedia|tripadvisor|hotels|facebook|fb|instagram|planetofhotels)\.")
SOCIAL = re.compile(r"//([\w-]+\.)*(facebook|fb|instagram)\.")
SERVICE = [("shop", "Supermarket or shop"), ("bank", "Bank or ATM"), ("pharmacy", "Pharmacy"), ("hospital", "Doctor or hospital"), ("fuel", "Petrol station")]
SCHEMA = {"hotel": "Hotel", "hostel": "Hostel", "camp": "Campground"}
ver = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
an = lambda w: ("an " if w[0] in "aeiou" else "a ") + w

def nice(d, fmt_km): return (fmt_km(d) if d >= .975 else f"{max(50, round(d * 20) * 50)} m").replace(" ", "\u00a0")
def show(tel):
    """+94771234567 -> 077 123 4567, the way it is dialled in Sri Lanka."""
    t = "0" + tel[3:]
    return f"{t[:3]} {t[3:6]} {t[6:]}"

FEE = "We are a travel guide, not the hotel: we don't"
def ask_form(tel, n):
    return f"""<form id="ask" class="askbox" data-tel="{e(tel)}" data-name="{e(n)}"><h2>Ask about a room</h2>
<p>Fill this in and we write the message for you. It goes from your phone straight to <span class="nm">{e(n)}</span>.</p>
<div class="askrow"><label>Check-in<input type="date" name="from"></label><label>Check-out<input type="date" name="to"></label><label>Guests<input type="number" name="guests" min="1" max="60" value="2" inputmode="numeric"></label></div>
<label>Your name<input name="who" maxlength="60" autocomplete="name"></label>
<label>Anything else? <small>For example meals, parking or a late arrival</small><textarea name="more" maxlength="300" rows="2"></textarea></label>
<p class="oerr" id="ask-err" role="alert"></p>
<div class="btns"><button class="btn go" type="submit" value="whatsapp">Ask on WhatsApp</button><button class="btn" type="submit" value="sms">Send as SMS</button></div>
<p class="small">Not every number has WhatsApp. If yours can't find it, send an SMS or call. {FEE} see your message, take bookings or charge a fee. Agree the price and pay the stay directly.</p>
<noscript><p class="note">The form needs JavaScript. You can still call {e(show(tel))}.</p></noscript></form>"""
# On the light pages. It goes to us, not to the stay: supabase/functions/stay-enquiry emails it to info@srilankatravelmap.com.
ENQUIRY = """<form id="enq" class="askbox" novalidate><h2>Ask about a room</h2>
<p>Send your dates to Sri Lanka Travel Map. We will try to contact <span class="nm">the stay</span> for you and reply by email. This is not a booking.</p>
<div class="askrow"><label>Check-in<input type="date" name="from"></label><label>Check-out<input type="date" name="to"></label><label>Guests<input type="number" name="guests" min="1" max="60" value="2" inputmode="numeric"></label></div>
<label>Your name<input name="who" maxlength="60" autocomplete="name"></label>
<label>Your email<input name="email" type="email" maxlength="120" autocomplete="email"></label>
<label>Your phone or WhatsApp number <small>If you like</small><input name="phone" type="tel" maxlength="30" autocomplete="tel"></label>
<label>Anything else? <small>For example your budget, meals or a late arrival</small><textarea name="more" maxlength="600" rows="2"></textarea></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="x2" tabindex="-1" autocomplete="off"></label></div>
<p class="oerr" id="enq-err" role="alert"></p>
<div class="btns"><button class="btn go" type="submit">Send enquiry</button></div>
<p class="small">We are a travel guide, not the hotel, and we can't promise a room or an answer from the stay. It is free. We use your details only to answer you. See our <a href="../privacy.html#enquiries">privacy policy</a>.</p></form>
<div id="enq-ok" class="askbox" role="status" tabindex="-1" hidden><h2>We have your enquiry</h2><p>We will try to contact the stay and reply to your email. Nothing is booked yet, so don't travel until the stay has confirmed your room.</p></div>"""
V_NOTE = ', and from <a href="https://overturemaps.org/" rel="noopener">Overture Maps</a>'
def ask_call(tel):
    return f'<div class="askbox"><h2>Ask about a room</h2><p>This stay has a landline, so the quickest way is to call <a href="tel:{e(tel)}" data-go="call"><span class="tel">{e(show(tel))}</span></a>. {FEE} take bookings or charge a fee.</p></div>'
def href(s, slugs):
    """Where a stay's name leads, from stays/ or stay/."""
    return f"../stay/{slugs[s[10]]}.html"

def credit(p): return f'Photo: {p["credit"]} ({p["license"]}), Wikimedia Commons'
def photos(g, s):
    """The stay's own photos: the first one large, the others in a row, each with its author and licence."""
    L = PH.get(s[10])
    if not L: return ""
    alt = lambda p: e(f"{p['what']} at {s[2]}" if p.get("what") else s[2]); w, h = g["img_size"](L[0]["img"]) or (500, 375)
    lab = lambda p: {"": "", "View": "View From the Hotel. "}.get(p.get("what") or "", f"{p.get('what')}. ")
    big = f'<figure class="hero"><img src="../{e(L[0]["img"])}" alt="{alt(L[0])}" width="{w}" height="{h}" fetchpriority="high"><figcaption><a href="{e(L[0]["page"])}" rel="noopener">{e(lab(L[0]) + credit(L[0]))}</a></figcaption></figure>'
    row = "".join(f'<figure><a href="{e(p["page"])}" rel="noopener"><img src="../{e(p["img"])}" alt="{alt(p)}" width="210" height="150" loading="lazy" decoding="async"></a><figcaption>{e(lab(p) + credit(p).replace(", Wikimedia Commons", ""))}</figcaption></figure>' for p in L[1:])
    return f'<div class="stph">{big}{f"""<div class="more-ph" tabindex="0" role="group" aria-label="More photos of {e(s[2])}">{row}</div>""" if row else ""}<p class="small">Photos from Wikimedia Commons, not from the stay. Rooms and buildings may look different today.</p></div>'
def sight_photos(sights, fmt_km):
    """Pictures of the places nearby, named as such, so nobody takes them for the stay. The credit is on each place's own page."""
    L = [(d, p) for d, p in sights if p.get("img")][:4]
    return '<div class="nph">' + "".join(f'<a href="../place/{p["slug"]}.html"><img src="../{e(thumbs.small(p["img"]))}" alt="{e(p["name"])}" width="210" height="150" loading="lazy" decoding="async"><b>{e(p["name"].split(" (")[0])}</b><small>{nice(d, fmt_km)} away</small></a>' for d, p in L) + '</div>' if L else ""

def score(s):
    """How much we know about the stay itself. The phone number and website count most, because they let a traveller check the rest."""
    x = X["stays"].get(s[10], {})
    return 2 * bool(s[7]) + (0 if not s[8] else 1 if SHARED.search(s[8]) else 2) + bin(s[5]).count("1") + bool(s[6]) + sum(k in x for k in ("rooms", "in", "floors")) + ("street" in x or "addr" in V.get(s[10], {})) + (s[9] >= 2023)
def around(s, km):
    """Named places to eat within 1.5 km, nearest station, nearest bus station."""
    la, lo = s[0], s[1]; box = lambda L, d: [(km(la, lo, x[0], x[1]), x) for x in L if abs(x[0] - la) < d and abs(x[1] - lo) < d]
    one = lambda L, m: min((x for x in box(L, m / 100) if x[0] <= m), key=lambda x: x[0], default=None)
    seen, food = set(), []
    for d, x in sorted(box(X["food"], .015), key=lambda x: x[0]):
        if d <= 1.5 and x[2].lower() not in seen and x[2].lower() != s[2].lower(): seen.add(x[2].lower()); food.append((d, x))
    return food, one(X["rail"], 25), one(X["bus"], 25)
def good(s, km, sights):
    """The quality bar for a page of its own: contact details, BAR points of facts, a sign that it still exists (a recent map edit, or Overture is sure of it), and at least two of: sights, places to eat, a beach or station."""
    if not (s[7] or s[8]) or s[9] < OLDEST and "sure" not in V.get(s[10], {}) or score(s) < BAR: return False
    food, rail, _ = around(s, km)
    return (sum(km(s[0], s[1], *p) <= 10 for p in sights) >= 3) + (len(food) >= 3) + ("beach" in X["stays"].get(s[10], {}) or bool(rail and rail[0] <= 5)) >= 2

def word(x): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", re.sub(r"['’]", "", x)).encode("ascii", "ignore").decode().lower()).strip("-")
def town_of(s, km):
    """The town in a stay's address: one of ours within 5 km, else the closest village or station we know, else the nearest of ours."""
    d, t = min((km(la, lo, s[0], s[1]), n) for n, la, lo in TOWNS)
    if d <= 5: return t
    ours = {n for n, _, _ in TOWNS}  # a place in the wild may give a town far away as its nearest
    c = min(((km(a, b, s[0], s[1]) + more, n) for L, more in ((VILLAGE, 0), (((x[0], x[1], x[2]) for x in X["rail"]), 1)) for a, b, n in L
             if n and n not in ours and re.fullmatch(r"[A-Za-z][A-Za-z' -]+", n) and abs(a - s[0]) < .05 and abs(b - s[1]) < .05), default=(9, ""))
    return re.sub(r"( (North|South|EPZ|Town|Jct|Junction))+$", "", c[1]) if c[0] <= 4 else t if d <= 15 else ""
VILLAGE = [(p["lat"], p["lon"], p.get("nearest_town") or "") for p in json.load(open("places.json", encoding="utf-8"))]
def address(s, town, used):
    """orenco-hotel-ambalangoda. The number after a second stay with the same name and town is kept in SLUGS, so it never moves."""
    a = word(re.sub(r"[ ,(]*\b(pvt|private)\b\W*(ltd|limited)\W*$", "", s[2], flags=re.I)) or "stay"; b = word(town or "Sri Lanka")
    k = a if any(re.search(rf"(^|-){x}(-|$)", a) for x in [b, *(word(t[0]) for t in TOWNS)]) else f"{a}-{b}"; n = 2
    if k in used or k == "details":
        while f"{k}-{n}" in used: n += 1
        k = f"{k}-{n}"
    return k

def pick(S, mine, km, sights):
    """[(stay, town, area number or -1)] for the stays with a full page, and {stay id: slug} for every stay."""
    place = {s[10]: (t, i) for t, L in mine.items() for s, i in L}
    load = lambda f, d: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else d
    slugs, opened, out = load(SLUGS, {}), set(load(OPEN, [])), []
    has = [s for s in S if s[10] in opened]; norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    def twin(s):
        """The same stay under another entry, or one so close to a stay with a page that both pages would say almost the same."""
        return any(d < .1 or s[7] and s[7] == o[7] or d < 2 and norm(s[2]) == norm(o[2]) or s[8] and s[8] == o[8] for o in has for d in [km(s[0], s[1], o[0], o[1])])
    order = sorted(S, key=lambda s: (s[10] not in opened, -score(s), s[10]))
    for s in order:
        if s[10] not in opened and (not good(s, km, sights) or twin(s)): continue
        if s[10] in place: t, i = place[s[10]]
        else:
            d, t = min((km(la, lo, s[0], s[1]), n) for n, la, lo in TOWNS); i = -1
            if (d > 10 and not town_of(s, km) or d > 40) and s[10] not in opened: continue
        if s[10] not in opened: has.append(s); opened.add(s[10])
        out.append((s, t, i))
    used = set(slugs.values())
    for s in order:
        if s[10] not in slugs: slugs[s[10]] = address(s, town_of(s, km), used); used.add(slugs[s[10]])
    json.dump(slugs, open(SLUGS, "w", encoding="utf-8"), indent=0, sort_keys=True)
    json.dump(sorted(opened), open(OPEN, "w", encoding="utf-8"), indent=0)
    return out, {s[10]: slugs[s[10]] for s in S}

def build(g, SP, picked, slugs):
    """SP = the stays_page module (list, kinds, facilities)."""
    km, fmt_km, crumbs, layout, write, pages, BASE, WXT = (g[k] for k in ("km", "fmt_km", "crumbs", "layout", "write", "pages", "BASE", "WXT"))
    services = json.load(open("services.json", encoding="utf-8"))["s"]
    guide = {t["town"]: t for t in STAY_TOWNS}
    kind = lambda s: SP.D["types"][s[3]]
    rows = {}
    for x in SP.S:
        d, t = min((km(la, lo, x[0], x[1]), n) for n, la, lo in TOWNS)
        if d <= 5: rows.setdefault(t, []).append(x)
    for s, t, _ in picked: rows.setdefault(t, [])
    shutil.rmtree("stay", ignore_errors=True)
    for s, town, area in picked:
        n, la, lo, tel = s[2], s[0], s[1], s[7]; k = kind(s); path = f"stay/{slugs[s[10]]}.html"
        a = guide[town]["areas"][area] if town in guide and area >= 0 else None
        far = km(la, lo, *next(t[1:] for t in TOWNS if t[0] == town)); vil = town_of(s, km) if far > 10 else ""; vil = "" if vil == town else vil  # Orenco Hotel: near Ambalangoda, 13 km from Hikkaduwa
        label = n if (vil or town).lower() in n.lower() else f"{n}, {vil or town}"
        sights = sorted(((km(la, lo, p["lat"], p["lon"]), p) for p in g["INDEXED"] if abs(p["lat"] - la) < .3), key=lambda x: x[0])
        near_ph = [x for x in sights if x[0] <= 25][:12]; sights = near_ph[:6]
        known = [x for x in sights if x[1]["id"] in g["NOTES"]] or sights  # the well-known ones first
        fac = [SP.FAC[f] for i, f in enumerate(SP.D["facilities"]) if s[5] >> i & 1]
        tpage = f'../stays/{SP.tslug(town)}.html' if town in guide else f'../stays/#near={SP.tslug(town)}'
        where = f"near {vil}, {fmt_km(far)} from {town}" if vil else f"in {town}" if a or far < 2 else f"near {town}"
        lead = f"{n} is {an(SP.KIND[k][1])} {where}, Sri Lanka."
        if sights: lead += " It is " + " and ".join(f"{nice(d, fmt_km)} from {p['name'].split(' (')[0]}" for d, p in known[:2]) + "."
        facts = [("Type", SP.KIND[k][1][0].upper() + SP.KIND[k][1][1:]), ("Area", a[0] if a else vil or town), *([("Phone", show(tel))] if tel else [])]
        if "rooms" in X["stays"].get(s[10], {}): facts.append(("Rooms", str(X["stays"][s[10]]["rooms"])))
        if s[6]: facts.append(("Stars", str(s[6])))
        if fac: facts.append(("Facilities", ", ".join(fac)))
        online = f'<a class="btn" href="{e(s[8])}" target="_blank" rel="noopener nofollow" data-go="website">{"Facebook or Instagram" if SOCIAL.search(s[8]) else "Online page" if SHARED.search(s[8]) else "Website"}</a>' if s[8] else ""
        call = f'<a class="btn go" href="tel:{e(tel)}" data-go="call">Call\u00a0<span class="tel">{e(show(tel))}</span></a>' if tel else ""
        dirs = f'<a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination={la},{lo}" target="_blank" rel="noopener" data-go="directions">Get directions</a>'
        ask = ask_form(tel, n) if tel.startswith("+947") else ask_call(tel) if tel else f'<div class="askbox"><h2>Ask about a room</h2><p>We don\'t have a phone number for this stay, so ask on <a href="{e(s[8])}" target="_blank" rel="noopener nofollow" data-go="website">its own page</a>. {FEE} take bookings or charge a fee.</p></div>'
        x = X["stays"].get(s[10], {}); food, rail, bus = around(s, km); dtown = km(la, lo, *next(t[1:] for t in TOWNS if t[0] == town))
        acts = XP.nearby(la, lo, g["by"], km)
        near = []
        for sk, name in SERVICE:
            c = min(((km(la, lo, x[0], x[1]), x) for x in services[sk] if abs(x[0] - la) < .2), key=lambda x: x[0], default=None)
            if c and c[0] <= 15: near.append(f'<tr><th scope="row">{name}</th><td>{e(c[1][2]) if len(c[1]) > 2 and c[1][2] else "Name not recorded"}</td><td>{nice(c[0], fmt_km)}</td></tr>')
        others = sorted(((km(la, lo, x[0], x[1]), x) for x in SP.S if x is not s and abs(x[0] - la) < .05), key=lambda x: x[0])[:6]
        olink = lambda x: f'<a href="{href(x, slugs)}">{e(x[2])}</a>'
        cr, cr_ld = crumbs([("Places to stay", "stays/")] + ([(town, f"stays/{SP.tslug(town)}.html")] if town in guide else []) + [(n, None)], 1)
        w = WXT.get(town)
        body = f"""<article class="wrap post staypage" data-stay="{e(s[10])}">{cr}
<h1>{e(label)}</h1>
<p class="lead">{e(lead)}</p>
{photos(g, s)}
<div class="btns">{call}{dirs}{hotel_blocks.for_stay(n, vil or town, slugs[s[10]])}{online}</div>
{hotel_blocks.STAY_NOTE}
<div id="own"></div>
<dl class="facts">{"".join(f"<div><dt>{x}</dt><dd>{e(y)}</dd></div>" for x, y in facts)}</dl>
{ask}
<h2>About {e(n)}</h2><p>{e(about(g, SP, s, town, rows[town]))}</p>
<h2>How to get there</h2><p>{there(s, x, rail, bus, town, dtown, fmt_km)}</p>
{f'<h2>What to see near {e(n)}</h2>{sight_photos(near_ph, fmt_km)}<div class="tblwrap"><table class="tbl"><thead><tr><th scope="col">Place</th><th scope="col">What it is</th><th scope="col">Distance</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="../place/{p["slug"]}.html">{e(p["name"])}</a></td><td>{e(p["subcategory"])}</td><td>{nice(d, fmt_km)}</td></tr>' for d, p in sights) + '</tbody></table></div>' if sights else ""}
{'<h2>Things to do nearby</h2><div class="xps">' + "".join(XP.link(g, a, f'{XP.spot_name(sp, g["by"])}, {fmt_km(d)} · {XP.mtext(sp["m"])}', "../") for a, sp, d in acts) + '</div>' if acts else ""}
{f'<h2>Places to eat close by</h2><p>The map shows {len(food)} place{"s" if len(food) > 1 else ""} to eat within 1.5 km' + (f", {sum(d <= .5 for d, _ in food)} of them within 500 m" if any(d <= .5 for d, _ in food) and len(food) > 1 else "") + '. These are the closest, not a recommendation.</p><div class="tblwrap"><table class="tbl"><tbody>' + "".join(f'<tr><th scope="row">{e(y[2])}</th><td>{e(eat_kind(y))}</td><td>{nice(d, fmt_km)}</td></tr>' for d, y in food[:6]) + '</tbody></table></div>' if food else ""}
{f'<h2>Shops and services close by</h2><div class="tblwrap"><table class="tbl"><tbody>{"".join(near)}</tbody></table></div>' if near else ""}
<p class="small">Distances are straight lines, so the way by road is longer.</p>
{f'<h2>When to visit {e(town)}</h2><p>{e(w["best"])}</p>' if w and dtown <= 15 else ""}
{hotel_blocks.map_box('', la, lo, f'stay-{slugs[s[10]]}'[:60], heading=f'Hotel prices near {n}', address=f'{vil or town}, Sri Lanka')}
{f'<h2>Other stays close by</h2><ul>' + "".join(f'<li>{olink(x)}, {SP.KIND[kind(x)][1]}, {nice(d, fmt_km)}</li>' for d, x in others) + '</ul>' if others else ""}
<ul class="more"><li><a href="{tpage}">{f"Where to stay in {e(town)}" if town in guide else f"All stays near {e(town)}"}</a></li><li><a href="../stays/#near={e(slug_key(n))}">See {e(n)} on the map</a></li>{f'<li><a href="../weather/{w["slug"]}.html">{e(town)} weather and best months</a></li>' if w else ""}</ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" href="../stays/owner.html#stay={e(s[10])}">Add your details</a></div>
<p class="small">The name, position and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in {s[9]}{V_NOTE if s[10] in V and (V[s[10]]["fill"] or "addr" in V[s[10]]) else ""}. We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p>
<p class="small">Last updated %%UPDATED%%</p>
<script defer src="../assets/stay.js?v={ver('assets/stay.js')}"></script></article>"""
        ld = {"@context": "https://schema.org", "@type": SCHEMA.get(k, "LodgingBusiness"), "@id": BASE + path + "#stay", "name": n, **({"telephone": tel} if tel else {}), "mainEntityOfPage": BASE + path, **({"image": [BASE + p["img"] for p in PH[s[10]]]} if s[10] in PH else {}),
              "address": {"@type": "PostalAddress", **({"streetAddress": V[s[10]]["addr"]} if "addr" in V.get(s[10], {}) else {}), "addressLocality": vil or town, "addressCountry": "LK"}, "geo": {"@type": "GeoCoordinates", "latitude": la, "longitude": lo},
              **({"amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in fac]} if fac else {}), **({"sameAs": [s[8]]} if s[8] else {})}
        what = SP.KIND[k][1].split(" or ")[0]
        title = g["fit_title"](*([f"{label}: phone, location & room enquiry", f"{label}: phone & location"] if tel else [f"{label}: location, website & nearby", f"{label}: location"]), label)
        write(path, layout(title, g["trim"](f"{n}, {an(what)} {where}, Sri Lanka. {f"Phone {show(tel)}, directions" if tel else "Website, directions"}, places to eat, stations and sights nearby."), path, body, 1, PH[s[10]][0]["img"] if s[10] in PH else None, [ld, cr_ld],
            head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))
        pages.append((path, PH[s[10]][0]["img"] if s[10] in PH else None))
    details(g, SP, crumbs, layout, write, guide)
    light(g, SP, {s[10] for s, _, _ in picked}, slugs, km)

def eat_kind(x):
    c = x[4].replace("_", " ").strip().lower()
    c = c if c and re.fullmatch(r"[a-z ]{3,24}", c) and c not in ("yes", "regional", "local") else ""
    c = {"sri lankan": "Sri Lankan", "srilankan": "Sri Lankan", "italian": "Italian", "indian": "Indian", "chinese": "Chinese", "asian": "Asian", "thai": "Thai", "japanese": "Japanese", "american": "American", "french": "French", "korean": "Korean", "mexican": "Mexican", "arab": "Arabic", "coffee shop": ""}.get(c, c)
    k = {"restaurant": "Restaurant", "cafe": "Cafe", "fast_food": "Quick meals"}[x[3]]
    return f"{k}, {c}" if c else k
def and_(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]

def about(g, SP, s, town, rows):
    """Sentences on the stay itself and how it compares with the others in town. Only counted facts."""
    x = X["stays"].get(s[10], {}); n = s[2]; k = SP.D["types"][s[3]]; out = []
    size = []
    if "rooms" in x: size.append(f"{x['rooms']} room{'s' if x['rooms'] > 1 else ''}")
    if "floors" in x: size.append(f"{x['floors']} floors")
    if size: out.append(f"The map lists {and_(size)} for {n}.")
    if "street" in x: out.append(f"The address is on {x['street']}.")
    elif "addr" in V.get(s[10], {}): out.append(f"The address is recorded as {V[s[10]]['addr']}.")
    if "in" in x: out.append(f"Check-in is from {x['in']}" + (f" and check-out is by {x['out']}." if "out" in x else "."))
    if x.get("freewifi"): out.append("Wi-Fi is recorded as free.")
    same = [r_ for r_ in rows if r_[3] == s[3]]
    if len(same) >= 5:
        have = [(sum(r_[5] >> i & 1 for r_ in same), SP.FAC[f]) for i, f in enumerate(SP.D["facilities"]) if s[5] >> i & 1]
        t = f"It is one of {len(same)} {SP.KIND[k][2]} on our list for {town}"
        c = min(have, default=None)
        words = {"Wi-Fi": "Wi-Fi", "Pool": "a pool", "By a beach": "a beach within 300 m", "Air conditioning": "air conditioning", "Restaurant": "a restaurant", "Wheelchair access": "wheelchair access"}
        out.append(t + (f", and one of the {c[0]} recorded with {words[c[1]]}." if c and 1 < c[0] < len(same) * .6 else f", and the only one recorded with {words[c[1]]}." if c and c[0] == 1 else "."))
    miss = [w for w, i in (("Wi-Fi", 0), ("a pool", 1), ("air conditioning", 2), ("meals", 3)) if not s[5] >> i & 1]
    if miss: out.append(f"Nobody has recorded {and_(miss[:3]).replace(' and ', ' or ')} for this stay yet, so ask before you book if you need {'it' if len(miss) == 1 else 'them'}.")
    return " ".join(out)

def there(s, x, rail, bus, town, dtown, fmt_km):
    """How to get there: station, bus stand, beach."""
    out = [f"{e(s[2])} is {nice(dtown, fmt_km)} from the middle of {e(town)}."] if dtown >= 2 else []
    if rail: out.append(f"The nearest railway station is {e(rail[1][2])}, {nice(rail[0], fmt_km)} away.")
    if rail: out.append('Some lines are closed for repairs, so <a href="../trains/">check which trains run</a> first.')
    if bus: out.append(f"The closest bus stand on the map is {e(bus[1][2])}, {nice(bus[0], fmt_km)} away.")
    if "beach" in x: b, d = x["beach"]; out.append(f"The nearest named beach is {e(b)}, " + (f"{nice(d, fmt_km)} away." if d >= .05 else "right next to it."))
    return " ".join(out)

def details(g, SP, crumbs, layout, write, guide):
    """stay/details.html#<id>, the old address of every light page, and the pattern that light() fills in. Not in the sitemap."""
    near = {"towns": [[n, la, lo, SP.tslug(n) if n in guide else ""] for n, la, lo in TOWNS],
            "sights": [[p["name"], round(p["lat"], 5), round(p["lon"], 5), p["slug"], int(p["id"] in g["NOTES"]), thumbs.small(p["img"]) if p.get("img") else ""] for p in g["INDEXED"]]}
    near["acts"] = [[a[1], a[0], a[4], [x[:4] for x in a[5]]] for a in XP.app_data(g)]
    near["rail"], near["bus"] = X["rail"], X["bus"]
    near["when"] = {t[0]: g["WXT"][t[0]]["best"] for t in TOWNS if t[0] in g["WXT"]}
    json.dump({"food": [[*x[:3], eat_kind(x)] for x in X["food"]], "beach": {k: v["beach"] for k, v in X["stays"].items() if "beach" in v}}, open("stay/local.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(near, open("stay/near.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    cr, _ = crumbs([("Places to stay", "stays/"), ("Stay details", None)], 1)
    body = f"""<article class="wrap post staypage" data-stay="" data-js="../assets/stay.js?v={ver('assets/stay.js')}">{cr}
<h1 id="d-h">Stay details</h1>
<p class="lead" id="d-lead" role="status">Loading the details of this stay…</p>
<noscript><p class="note">This page needs JavaScript. <a href="../stays/">See all places to stay</a>.</p></noscript>
<div id="d-ph"></div>
<div id="d-all" hidden><div class="btns" id="d-btns"></div>
{hotel_blocks.STAY_NOTE}
<div id="own"></div>
<dl class="facts" id="d-facts"></dl>
{ENQUIRY}
<div id="d-there"><h2>How to get there</h2><p></p></div>
<div id="d-sights"><h2>What to see nearby</h2><div class="nph"></div><ul></ul></div>
<div id="d-acts"><h2>Things to do nearby</h2><ul></ul></div>
<div id="d-food" hidden><h2>Places to eat close by</h2><p>The closest places on the map, not a recommendation.</p><ul></ul></div>
<div id="d-when" hidden><h2>When to visit</h2><p></p></div>
<div id="d-others"><h2>Other stays close by</h2><ul></ul></div>
<p class="small">Distances are straight lines, so the way by road is longer.</p>
<ul class="more" id="d-more"></ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" id="d-own" href="../stays/owner.html">Add your details</a></div>
<p class="small"><span id="d-src">The name, position and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in <span id="d-y"></span>. Some phone numbers and websites come from <a href="https://overturemaps.org/" rel="noopener">Overture Maps</a>.</span> We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p></div>
<script defer src="../assets/stay-details.js?v={ver('assets/stay-details.js')}"></script></article>"""
    write("stay/details.html", layout("Stay details: contact, directions and what is nearby", "Contact details, directions and sights near this place to stay in Sri Lanka.", "stay/details.html", body, 1, None, None, robots="noindex,follow",
        head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))

def light(g, SP, full, slugs, km):
    """The light pages: stay/details.html with the stay's name, type, town and phone number written in."""
    T = open("stay/details.html", encoding="utf-8").read(); find = lambda p: re.search(p, T, re.S)[1]
    title, desc, alt = find(r"<title>(.*?)</title>"), find(r'<meta name="description" content="(.*?)"'), find(r'og:image:alt" content="(.*?)"')
    crumb = find(r'aria-current="page">(Stay [^<]*)<'); h1 = find(r'(<h1 id="d-h">.*?</h1>)'); lead = find(r'id="d-lead" role="status">(.*?)</p>'); nojs = find(r'(<noscript><p class="note">.*?</noscript>)')
    cut = lambda t, n: t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0] + "…"
    for s in SP.S:
        if s[10] in full: continue
        n, town, kind = s[2], town_of(s, km), SP.KIND[SP.D["types"][s[3]]][1]
        label = n if not town or any(t.lower() in n.lower() for t in [town, *(t[0] for t in TOWNS)]) else f"{n}, {town}"
        text = f"{n} is {an(kind)}{f' near {town}' if town else ''}, Sri Lanka." if town else f"{n} is {an(kind)} in Sri Lanka."
        call = f'<a href="tel:{e(s[7])}">Call {e(show(s[7]) if s[7].startswith("+94") else s[7])}</a>, or ' if s[7] else ""
        h = T
        for a, b in ((f"<title>{title}<", f"<title>{e(cut(label, 45))}: Contact and Directions<"), (f'content="{title}"', f'content="{e(cut(label, 45))}: Contact and Directions"'), (f'content="{desc}"', f'content="{e(text)} Contact details, directions and what is nearby."'), (f'content="{alt}"', f'content="{e(label)}"'),
                     ("stay/details.html", f"stay/{slugs[s[10]]}.html"), (f'aria-current="page">{crumb}<', f'aria-current="page">{e(n)}<'), (h1, f'<h1 id="d-h">{e(label)}</h1>'), (f'role="status">{lead}<', f'role="status">{e(text)}<'),
                     ('<div id="d-ph"></div>', photos(g, s)), (nojs, f'<noscript><p class="note">{call}<a href="https://www.google.com/maps/dir/?api=1&amp;destination={s[0]},{s[1]}">get directions</a>. The rest of this page needs JavaScript.</p></noscript>'), ('data-stay=""', f'data-stay="{e(s[10])}" data-near="{e(town)}"')):
            assert a in h, a
            h = h.replace(a, b)
        open(f"stay/{slugs[s[10]]}.html", "w", encoding="utf-8").write(h)

def slug_key(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
