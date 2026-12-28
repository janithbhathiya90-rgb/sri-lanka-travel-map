"""One page for each small stay that travellers can contact but that has no website of its own (stay/<name>-<town>.html).

Which stays: a phone number, no website of its own, map details edited in RECENT or later, and within reach of a town we know. The rest share
stay/details.html#<id>, which assets/stay-details.js fills in: Google sees one page there and is told not to list it, because it treats thousands of
pages with nothing but a name and a pin as spam.
Everything on a page is worked out from stays.json, places.json and services.json, so nothing here may praise or judge a stay.
tools/stay_slugs.json keeps each address once it is used, also when the stay changes its name on the map.
The room enquiry goes from the visitor's phone straight to the stay (assets/stay.js). The site neither sends nor stores it."""
import hashlib, html, json, os, re, shutil, unicodedata
from urllib.parse import quote
from seo_data import TOWNS
from stay_towns import STAY_TOWNS
e = html.escape
RECENT = 2022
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
def ask_call(tel):
    return f'<div class="askbox"><h2>Ask about a room</h2><p>This stay has a landline, so the quickest way is to call <a href="tel:{e(tel)}" data-go="call"><span class="tel">{e(show(tel))}</span></a>. {FEE} take bookings or charge a fee.</p></div>'
def prices(n, town): return f'<a class="btn" href="https://www.google.com/travel/search?q={quote(f"{n} {town} Sri Lanka")}" target="_blank" rel="noopener" data-go="prices">Check prices</a>'
def href(s, slugs):
    """Where a stay's name leads, from stays/ or stay/: its own page, or else the shared details page."""
    return f"../stay/{slugs[s[10]]}.html" if s[10] in slugs else f"../stay/details.html#{s[10]}"

def pick(S, mine, km):
    """[(stay, town, area number or -1)] for the stays that get a page, and {stay id: slug}."""
    place = {s[10]: (t, i) for t, L in mine.items() for s, i in L}
    slugs = json.load(open(SLUGS, encoding="utf-8")) if os.path.exists(SLUGS) else {}
    used, out = set(slugs.values()), []
    for s in S:
        if not s[7] or s[9] < RECENT or s[8] and not SHARED.search(s[8]) or BIG.search(s[2]): continue
        if s[10] in place: t, i = place[s[10]]
        else:
            d, t = min((km(la, lo, s[0], s[1]), n) for n, la, lo in TOWNS); i = -1
            if d > 5: continue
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
        facts = [("Type", SP.KIND[k][1][0].upper() + SP.KIND[k][1][1:]), ("Area", a[0] if a else town), ("Phone", show(tel))]
        if s[6]: facts.append(("Stars", str(s[6])))
        if fac: facts.append(("Facilities", ", ".join(fac)))
        online = f'<a class="btn" href="{e(s[8])}" target="_blank" rel="noopener nofollow" data-go="website">{"Facebook or Instagram" if SOCIAL.search(s[8]) else "Online page"}</a>' if s[8] else ""
        dirs = f'<a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination={la},{lo}" target="_blank" rel="noopener" data-go="directions">Get directions</a>'
        ask = ask_form(tel, n) if tel.startswith("+947") else ask_call(tel)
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
<div class="btns"><a class="btn go" href="tel:{e(tel)}" data-go="call">Call\u00a0<span class="tel">{e(show(tel))}</span></a>{dirs}{prices(n, town)}{online}</div>
<div id="own"></div>
<dl class="facts">{"".join(f"<div><dt>{x}</dt><dd>{e(y)}</dd></div>" for x, y in facts)}</dl>
{ask}
{f'<h2>What is near {e(n)}</h2><ul>' + "".join(f'<li><a href="../place/{p["slug"]}.html">{e(p["name"])}</a>: {nice(d, fmt_km)}</li>' for d, p in sights) + '</ul>' if sights else ""}
{f'<h2>Shops and services close by</h2><div class="tblwrap"><table class="tbl"><tbody>{"".join(near)}</tbody></table></div>' if near else ""}
<p class="small">Distances are straight lines, so the way by road is longer.</p>
{f'<h2>Other stays close by</h2><ul>' + "".join(f'<li>{olink(x)}, {SP.KIND[kind(x)][1]}, {nice(d, fmt_km)}</li>' for d, x in others) + '</ul>' if others else ""}
<ul class="more"><li><a href="{tpage}">{f"Where to stay in {e(town)}" if town in guide else f"All stays near {e(town)}"}</a></li><li><a href="../stays/#near={e(slug_key(n))}">See {e(n)} on the map</a></li>{f'<li><a href="../weather/{w["slug"]}.html">{e(town)} weather and best months</a></li>' if w else ""}</ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" href="../stays/owner.html#stay={e(s[10])}">Add your details</a></div>
<p class="small">The name, position and phone number come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in {s[9]}. We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p>
<p class="small">Last updated %%UPDATED%%</p>
<script defer src="../assets/stay.js?v={ver('assets/stay.js')}"></script></article>"""
        ld = {"@context": "https://schema.org", "@type": SCHEMA.get(k, "LodgingBusiness"), "@id": BASE + path + "#stay", "name": n, "telephone": tel, "mainEntityOfPage": BASE + path,
              "address": {"@type": "PostalAddress", "addressLocality": town, "addressCountry": "LK"}, "geo": {"@type": "GeoCoordinates", "latitude": la, "longitude": lo},
              **({"amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in fac]} if fac else {}), **({"sameAs": [s[8]]} if s[8] else {})}
        what = SP.KIND[k][1].split(" or ")[0]
        title = g["fit_title"](f"{label}: phone, location & room enquiry", f"{label}: phone & location", label)
        write(path, layout(title, g["trim"](f"{n}, {an(what)} {where}, Sri Lanka. Phone {show(tel)}, directions, what is nearby and a free way to ask about a room."), path, body, 1, None, [ld, cr_ld],
            head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))
        pages.append((path, None))
    details(g, SP, crumbs, layout, write, guide)

def details(g, SP, crumbs, layout, write, guide):
    """stay/details.html#<id>: one page that shows any stay without a page of its own. Not in the sitemap."""
    near = {"towns": [[n, la, lo, SP.tslug(n) if n in guide else ""] for n, la, lo in TOWNS],
            "sights": [[p["name"], round(p["lat"], 5), round(p["lon"], 5), p["slug"], int(p["id"] in g["NOTES"])] for p in g["INDEXED"]]}
    json.dump(near, open("stay/near.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    cr, _ = crumbs([("Places to stay", "stays/"), ("Stay details", None)], 1)
    body = f"""<article class="wrap post staypage" data-js="../assets/stay.js?v={ver('assets/stay.js')}">{cr}
<h1 id="d-h">Stay details</h1>
<p class="lead" id="d-lead" role="status">Loading the details of this stay…</p>
<noscript><p class="note">This page needs JavaScript. <a href="../stays/">See all places to stay</a>.</p></noscript>
<div id="d-all" hidden><div class="btns" id="d-btns"></div>
<div id="own"></div>
<dl class="facts" id="d-facts"></dl>
<div id="d-ask"></div>
<div id="d-sights"><h2>What is nearby</h2><ul></ul></div>
<div id="d-others"><h2>Other stays close by</h2><ul></ul></div>
<p class="small">Distances are straight lines, so the way by road is longer.</p>
<ul class="more" id="d-more"></ul>
<div class="cta"><strong>Is this your place?</strong><span>Add your prices, facilities and photos to this page, or ask us to change or remove it. It is free.</span><a class="btn go" id="d-own" href="../stays/owner.html">Add your details</a></div>
<p class="small"><span id="d-src">The name, position and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), last edited in <span id="d-y"></span>.</span> We have not visited this stay and are not connected to it. Something wrong? <a href="mailto:{g["CONTACT"]}">Tell us</a>.</p></div>
<template id="t-form">{ask_form("", "")}</template><template id="t-call">{ask_call("+94000000000")}</template>
<template id="t-none"><div class="askbox"><h2>Ask about a room</h2><p>We don't have a phone number for this stay yet. Tap Check Prices to see if Google has one. {FEE} take bookings or charge a fee.</p></div></template>
<script defer src="../assets/stay-details.js?v={ver('assets/stay-details.js')}"></script></article>"""
    write("stay/details.html", layout("Stay details: contact, directions and what is nearby", "Contact details, directions and sights near this place to stay in Sri Lanka.", "stay/details.html", body, 1, None, None, robots="noindex,follow",
        head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n'))

def slug_key(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
