"""One page for each stay we know enough about (stay/<name>-<town>.html).

Which stays: see good(). A page must have a way to contact the stay, enough facts about the stay itself, and enough around it to help somebody
decide. Every other stay shares stay/details.html#<id>, which assets/stay-details.js fills in: Google sees one page there and is told not to
list it, because it treats thousands of pages with nothing but a name and a pin as spam.
Everything on a page is worked out from stays.json, tools/stays/extra.json, places.json and services.json, so nothing here may praise or judge a stay.
tools/stay_slugs.json keeps each address once it is used, also when the stay changes its name on the map. A page once opened stays open.
The room enquiry goes from the visitor's phone straight to the stay (assets/stay.js). The site neither sends nor stores it."""
import experience_pages as XP
import hashlib, html, json, os, re, shutil, unicodedata
from urllib.parse import quote
from seo_data import TOWNS
from stay_towns import STAY_TOWNS
e = html.escape
OLDEST = 2019  # a map entry nobody has touched since then may be a closed stay
BAR = 4         # see good()
X = json.load(open("tools/stays/extra.json", encoding="utf-8"))
SLUGS = "tools/stay_slugs.json"
# Pages on other people's sites: the stay still has no website of its own
SHARED = re.compile(r"//([\w-]+\.)*(booking|agoda|airbnb|abnb|hostelworld|expedia|tripadvisor|hotels|facebook|fb|instagram|planetofhotels)\.")
SOCIAL = re.compile(r"//([\w-]+\.)*(facebook|fb|instagram)\.")
# Chains and well-known hotels, which people find without us
BIG = re.compile(r"jetwing|cinnamon|hilton|heritance|amaya|\buga\b|\baitken|shangri|marriott|anantara|hyatt|radisson", re.I)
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
# On stay/details.html. It goes to us, not to the stay: supabase/functions/stay-enquiry emails it to info@srilankatravelmap.com.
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
def ask_call(tel):
    return f'<div class="askbox"><h2>Ask about a room</h2><p>This stay has a landline, so the quickest way is to call <a href="tel:{e(tel)}" data-go="call"><span class="tel">{e(show(tel))}</span></a>. {FEE} take bookings or charge a fee.</p></div>'
def prices(n, town): return f'<a class="btn" href="https://www.google.com/travel/search?q={quote(f"{n} {town} Sri Lanka")}" target="_blank" rel="noopener" data-go="prices">Check prices</a>'
def href(s, slugs):
    """Where a stay's name leads, from stays/ or stay/: its own page, or else the shared details page."""
    return f"../stay/{slugs[s[10]]}.html" if s[10] in slugs else f"../stay/details.html#{s[10]}"

def score(s):
    """How much we know about the stay itself. The phone number and website count most, because they let a traveller check the rest."""
    x = X["stays"].get(s[10], {})
    return 2 * bool(s[7]) + (0 if not s[8] else 1 if SHARED.search(s[8]) else 2) + bin(s[5]).count("1") + bool(s[6]) + sum(k in x for k in ("rooms", "street", "in", "floors")) + (s[9] >= 2023)
def around(s, km):
    """Named places to eat within 1.5 km, nearest station, nearest bus station."""
    la, lo = s[0], s[1]; box = lambda L, d: [(km(la, lo, x[0], x[1]), x) for x in L if abs(x[0] - la) < d and abs(x[1] - lo) < d]
    one = lambda L, m: min((x for x in box(L, m / 100) if x[0] <= m), key=lambda x: x[0], default=None)
    seen, food = set(), []
    for d, x in sorted(box(X["food"], .015), key=lambda x: x[0]):
        if d <= 1.5 and x[2].lower() not in seen and x[2].lower() != s[2].lower(): seen.add(x[2].lower()); food.append((d, x))
    return food, one(X["rail"], 25), one(X["bus"], 25)
def good(s, km, sights):
    """The quality bar for a page of its own: contact details, BAR points of facts, a recent map entry, and at least two of: sights, places to eat, a beach or station."""
    if not (s[7] or s[8]) or s[9] < OLDEST or BIG.search(s[2]) or score(s) < BAR: return False
    food, rail, _ = around(s, km)
    return (sum(km(s[0], s[1], *p) <= 10 for p in sights) >= 3) + (len(food) >= 3) + ("beach" in X["stays"].get(s[10], {}) or bool(rail and rail[0] <= 5)) >= 2

def pick(S, mine, km, sights):
    """[(stay, town, area number or -1)] for the stays that get a page, and {stay id: slug}."""
    place = {s[10]: (t, i) for t, L in mine.items() for s, i in L}
    slugs = json.load(open(SLUGS, encoding="utf-8")) if os.path.exists(SLUGS) else {}
    used, out = set(slugs.values()), []
    has = [s for s in S if s[10] in slugs]; norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    def twin(s):
        """The same stay under another entry, or one so close to a stay with a page that both pages would say almost the same."""
        return any(d < .1 or s[7] and s[7] == o[7] or d < 2 and norm(s[2]) == norm(o[2]) or s[8] and s[8] == o[8] for o in has for d in [km(s[0], s[1], o[0], o[1])])
    for s in sorted(S, key=lambda s: (s[10] not in slugs, -score(s), s[10])):
        if s[10] not in slugs:
            if not good(s, km, sights) or twin(s): continue
        if s[10] in place: t, i = place[s[10]]
        else:
            d, t = min((km(la, lo, s[0], s[1]), n) for n, la, lo in TOWNS); i = -1
            if d > 10 and s[10] not in slugs: continue
        if s[10] not in slugs: has.append(s)
        if s[10] not in slugs:
            w = lambda x: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", re.sub(r"['’]", "", x)).encode("ascii", "ignore").decode().lower()).strip("-")
            a, b = w(s[2]), w(t); k = a if re.search(rf"(^|-){b}(-|$)", a) else f"{a}-{b}"
            slugs[s[10]] = k if k not in used else f"{k}-{s[10]}"
            used.add(slugs[s[10]])
        out.append((s, t, i))
    json.dump(slugs, open(SLUGS, "w", encoding="utf-8"), indent=0, sort_keys=True)
    return out, {s[10]: slugs[s[10]] for s, _, _ in out}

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
        label = n if town.lower() in n.lower() else f"{n}, {town}"
        sights = sorted(((km(la, lo, p["lat"], p["lon"]), p) for p in g["INDEXED"] if abs(p["lat"] - la) < .3), key=lambda x: x[0])
        sights = [x for x in sights if x[0] <= 25][:6]
        known = [x for x in sights if x[1]["id"] in g["NOTES"]] or sights  # the well-known ones first
        fac = [SP.FAC[f] for i, f in enumerate(SP.D["facilities"]) if s[5] >> i & 1]
        tpage = f'../stays/{SP.tslug(town)}.html' if town in guide else f'../stays/#near={SP.tslug(town)}'
        where = f"in {town}" if a or km(la, lo, *next(t[1:] for t in TOWNS if t[0] == town)) < 2 else f"near {town}"
        lead = f"{n} is {an(SP.KIND[k][1])} {where}, Sri Lanka."
        if sights: lead += " It is " + " and ".join(f"{nice(d, fmt_km)} from {p['name'].split(' (')[0]}" for d, p in known[:2]) + "."
        facts = [("Type", SP.KIND[k][1][0].upper() + SP.KIND[k][1][1:]), ("Area", a[0] if a else town), *([("Phone", show(tel))] if tel else [])]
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
<div class="btns">{call}{dirs}{prices(n, town)}{online}</div>
<div id="own"></div>
<dl class="facts">{"".join(f"<div><dt>{x}</dt><dd>{e(y)}</dd></div>" for x, y in facts)}</dl>
{ask}
<h2>About {e(n)}</h2><p>{e(about(g, SP, s, town, rows[town]))}</p>
<h2>How to get there</h2><p>{there(s, x, rail, bus, town, dtown, fmt_km)}</p>
{f'<h2>What to see near {e(n)}</h2><div class="tblwrap"><table class="tbl"><thead><tr><th scope="col">Place</th><th scope="col">What it is</th><th scope="col">Distance</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="../place/{p["slug"]}.html">{e(p["name"])}</a></td><td>{e(p["subcategory"])}</td><td>{nice(d, fmt_km)}</td></tr>' for d, p in sights) + '</tbody></table></div>' if sights else ""}
{'<h2>Things to do nearby</h2><div class="xps">' + "".join(XP.link(g, a, f'{XP.spot_name(sp, g["by"])}, {fmt_km(d)} · {XP.mtext(sp["m"])}', "../") for a, sp, d in acts) + '</div>' if acts else ""}
{f'<h2>Places to eat close by</h2><p>The map shows {len(food)} place{"s" if len(food) > 1 else ""} to eat within 1.5 km' + (f", {sum(d <= .5 for d, _ in food)} of them within 500 m" if any(d <= .5 for d, _ in food) and len(food) > 1 else "") + '. These are the closest, not a recommendation.</p><div class="tblwrap"><table class="tbl"><tbody>' + "".join(f'<tr><th scope="row">{e(y[2])}</th><td>{e(eat_kind(y))}</td><td>{nice(d, fmt_km)}</td></tr>' for d, y in food[:6]) + '</tbody></table></div>' if food else ""}
{f'<h2>Shops and services close by</h2><div class="tblwrap"><table class="tbl"><tbody>{"".join(near)}</tbody></table></div>' if near else ""}
<p class="small">Distances are straight lines, so the way by road is longer.</p>
{f'<h2>When to visit {e(town)}</h2><p>{e(w["best"])}</p>' if w and dtown <= 15 else ""}
{f'<h2>Other stays close by</h2><ul>' + "".join(f'<li>{olink(x)}, {SP.KIND[kind(x)][1]}, {nice(d, fmt_km)}</li>' for d, x in others) + '</ul>' if others else ""}
<ul class="more"><li><a href="{tpage}">{f"Where to stay in {e(town)}" if town in guide else f"All stays near {e(town)}"}</a></li><li><a href="../stays/#near={e(slug_key(n))}">See {e(n)} on the map</a></li>{f'<li><a href="../weather/{w["slug"]}.html">{e(town)} weather and best months</a></li>' if w else ""}</ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" href="../stays/owner.html#stay={e(s[10])}">Add your details</a></div>
<p class="small">The name, position and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in {s[9]}. We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p>
<p class="small">Last updated %%UPDATED%%</p>
<script defer src="../assets/stay.js?v={ver('assets/stay.js')}"></script></article>"""
        ld = {"@context": "https://schema.org", "@type": SCHEMA.get(k, "LodgingBusiness"), "@id": BASE + path + "#stay", "name": n, **({"telephone": tel} if tel else {}), "mainEntityOfPage": BASE + path,
              "address": {"@type": "PostalAddress", "addressLocality": town, "addressCountry": "LK"}, "geo": {"@type": "GeoCoordinates", "latitude": la, "longitude": lo},
              **({"amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in fac]} if fac else {}), **({"sameAs": [s[8]]} if s[8] else {})}
        what = SP.KIND[k][1].split(" or ")[0]
        title = g["fit_title"](*([f"{label}: phone, location & room enquiry", f"{label}: phone & location"] if tel else [f"{label}: location, website & nearby", f"{label}: location"]), label)
        write(path, layout(title, g["trim"](f"{n}, {an(what)} {where}, Sri Lanka. {f"Phone {show(tel)}, directions" if tel else "Website, directions"}, places to eat, stations and sights nearby."), path, body, 1, None, [ld, cr_ld],
            head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))
        pages.append((path, None))
    details(g, SP, crumbs, layout, write, guide)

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
    """stay/details.html#<id>: one page that shows any stay without a page of its own. Not in the sitemap."""
    near = {"towns": [[n, la, lo, SP.tslug(n) if n in guide else ""] for n, la, lo in TOWNS],
            "sights": [[p["name"], round(p["lat"], 5), round(p["lon"], 5), p["slug"], int(p["id"] in g["NOTES"])] for p in g["INDEXED"]]}
    near["acts"] = [[a[1], a[0], a[4], [x[:4] for x in a[5]]] for a in XP.app_data(g)]
    near["rail"], near["bus"] = X["rail"], X["bus"]
    near["when"] = {t[0]: g["WXT"][t[0]]["best"] for t in TOWNS if t[0] in g["WXT"]}
    json.dump({"food": [[*x[:3], eat_kind(x)] for x in X["food"]], "beach": {k: v["beach"] for k, v in X["stays"].items() if "beach" in v}}, open("stay/local.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(near, open("stay/near.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    cr, _ = crumbs([("Places to stay", "stays/"), ("Stay details", None)], 1)
    body = f"""<article class="wrap post staypage" data-js="../assets/stay.js?v={ver('assets/stay.js')}">{cr}
<h1 id="d-h">Stay details</h1>
<p class="lead" id="d-lead" role="status">Loading the details of this stay…</p>
<noscript><p class="note">This page needs JavaScript. <a href="../stays/">See all places to stay</a>.</p></noscript>
<div id="d-all" hidden><div class="btns" id="d-btns"></div>
<div id="own"></div>
<dl class="facts" id="d-facts"></dl>
{ENQUIRY}
<div id="d-there"><h2>How to get there</h2><p></p></div>
<div id="d-sights"><h2>What to see nearby</h2><ul></ul></div>
<div id="d-acts"><h2>Things to do nearby</h2><ul></ul></div>
<div id="d-food" hidden><h2>Places to eat close by</h2><p>The closest places on the map, not a recommendation.</p><ul></ul></div>
<div id="d-when" hidden><h2>When to visit</h2><p></p></div>
<div id="d-others"><h2>Other stays close by</h2><ul></ul></div>
<p class="small">Distances are straight lines, so the way by road is longer.</p>
<ul class="more" id="d-more"></ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" id="d-own" href="../stays/owner.html">Add your details</a></div>
<p class="small"><span id="d-src">The name, position and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in <span id="d-y"></span>.</span> We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p></div>
<script defer src="../assets/stay-details.js?v={ver('assets/stay-details.js')}"></script></article>"""
    write("stay/details.html", layout("Stay details: contact, directions and what is nearby", "Contact details, directions and sights near this place to stay in Sri Lanka.", "stay/details.html", body, 1, None, None, robots="noindex,follow",
        head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))

def slug_key(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
