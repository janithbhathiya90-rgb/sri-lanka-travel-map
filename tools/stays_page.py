"""Builds the accommodation finder (stays/). The list is stays.json (tools/stays/build.py); the page logic is assets/stays.js.
stays/owner.html is where owners send their own prices, facilities and photos (assets/owner.js, supabase/stays.sql).
stays/<town>.html ("Where to stay in Ella") are built by towns(); their text is in stay_towns.py.
Links into the finder and the owner form carry their choice after a #, never a ?, so that Google sees one page instead of thousands of copies.
Called from build_pages.py with its helpers in `g`. near(p) also writes the "Stays nearby" part of each place page."""
import hashlib, html, json, os
from seo_data import TOWNS
from stay_towns import STAY_TOWNS
import stay_pages, hotel_blocks, sys
D = json.load(open("stays.json", encoding="utf-8"))
S = D["stays"]
e = html.escape
# key: (filter label, one, many)
KIND = {"hotel": ("Hotels", "hotel", "hotels"), "villa": ("Villas", "villa or bungalow", "villas and bungalows"), "guest": ("Guesthouses", "guesthouse", "guesthouses"),
        "homestay": ("Homestays", "homestay", "homestays"), "hostel": ("Hostels", "hostel", "hostels"), "camp": ("Camping sites", "camping site", "camping sites"),
        "eco": ("Eco-lodges", "eco-lodge", "eco-lodges"), "boutique": ("Boutique hotels", "boutique hotel", "boutique hotels")}
FAC = {"wifi": "Wi-Fi", "pool": "Pool", "beach": "By a beach", "ac": "Air conditioning", "food": "Restaurant", "access": "Wheelchair access"}
# Same price steps as the budget calculator (tools/budget_data.py)
BUDGET = [(1, "Budget", "Often under Rs 10,000"), (2, "Mid-range", "Often Rs 10,000 to 25,000"), (3, "High-end", "Often over Rs 25,000")]
# Only owners can add these; the map data has none
OWNER_FAC = {"parking": "Parking", "breakfast": "Breakfast", "hotwater": "Hot water", "kitchen": "Kitchen", "family": "Family rooms"}
ver = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
ROUND = len(S) // 100 * 100

def counts(rows):
    c = {}
    for r in rows: c[D["types"][r[3]]] = c.get(D["types"][r[3]], 0) + 1
    return sorted(c.items(), key=lambda t: -t[1])
def words(rows, n=3):
    c = counts(rows); t = [f"{v} {KIND[k][1 if v == 1 else 2]}" for k, v in c[:n]]
    rest = len(rows) - sum(v for _, v in c[:n])
    if rest: t.append(f"{rest} other{'s' if rest > 1 else ''}")
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1]
def within(km, lat, lon, r): return [s for s in S if abs(s[0] - lat) < r / 110 and km(lat, lon, s[0], s[1]) <= r]

tslug = lambda n: n.lower().replace(" ", "-")
def by_town(km):
    """{town: [(stay, number of its area or -1)]}. Each stay counts for one town only: the nearest area that reaches it, or else the nearest town within 5 km."""
    A = [(t["town"], i, *a[1:4]) for t in STAY_TOWNS for i, a in enumerate(t["areas"])]
    out = {t["town"]: [] for t in STAY_TOWNS}
    for s in S:
        c = [(d, t, i) for t, i, la, lo, r in A for d in [km(la, lo, s[0], s[1])] if d <= r]
        if c: _, t, i = min(c)
        else:
            d, t = min((km(la, lo, s[0], s[1]), n) for n, la, lo in TOWNS); i = -1
            if d > 5: continue
        if t in out: out[t].append((s, i))
    return out

def near(p, km, prices=""):
    """prices = the affiliate button to hotel prices, on pages that may have one."""
    for r in (5, 10, 25):
        L = within(km, p["lat"], p["lon"], r)
        if len(L) >= 3: break
    if not L: return ""
    t, d = min(((t, min(km(p["lat"], p["lon"], a[1], a[2]) for a in t["areas"])) for t in STAY_TOWNS), key=lambda x: x[1])
    guide = f'<a class="btn" href="../stays/{tslug(t["town"])}.html">Where to stay in {e(t["town"])}</a>' if d <= 10 else ""
    return (f'<h2>Stays nearby</h2><p>Our list has {len(L)} place{"s" if len(L) > 1 else ""} to stay within {r} km of {e(p["name"])}: {words(L)}.</p>'
            f'<div class="btns"><a class="btn" href="../stays/#place={p["id"]}&amp;km={r}">See stays near {e(p["name"])}</a>{prices}{guide}</div>'
            + ('<p class="small">Check hotel prices is an affiliate link through Stay22: if you book, we may earn a commission, at no extra cost to you.</p>' if prices else ""))

def build(g):
    P, km, crumbs, layout, write, pages, faq_html, faq_ld, BASE = (g[k] for k in ("P", "km", "crumbs", "layout", "write", "pages", "faq_html", "faq_ld", "BASE"))
    os.makedirs("stays", exist_ok=True)
    # Towns and places the search box knows: [name, lat, lon, place id or ""]
    spots = [[t[0], t[1], t[2], ""] for t in sorted(TOWNS)] + [[p["name"], round(p["lat"], 4), round(p["lon"], 4), p["id"]] for p in sorted(P, key=lambda p: p["name"])]
    json.dump(spots, open("stays/spots.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tot = dict(counts(S))
    chip = lambda name, k, t, sub="": f'<label class="schip"><input type="checkbox" name="{name}" value="{k}"><span>{t}{f"<small>{sub}</small>" if sub else ""}</span></label>'
    mine = by_town(km)
    picked, slugs = stay_pages.pick(S, mine, km, [(p["lat"], p["lon"]) for p in g["INDEXED"]])
    json.dump({i: [os.path.basename(p["img"])[:-4] for p in L[:3]] for i, L in stay_pages.PH.items()}, open("stays/photos.json", "w", encoding="utf-8"), separators=(",", ":"))  # small pictures for the finder
    json.dump(slugs, open("stays/pages.json", "w", encoding="utf-8"), separators=(",", ":"))  # the finder links names to these pages
    town = "".join(f'<a class="wtown" href="{tslug(n)}.html"><b>Where to stay in {e(n)}</b><br><small>{len(mine[n])} stays: {words([s for s, _ in mine[n]], 2)}</small></a>' for n in (t["town"] for t in STAY_TOWNS))
    faq = [("How do I find a place to stay near a waterfall, beach or hike?", "Type the name of the place in the Where box, or tap \"See stays near\" on any place page. The list then shows the nearest stays first."),
           ("Are the budget levels real prices?", "No. They show what that type of stay usually costs per room and night, based on the type and star rating, because room prices change every day. When an owner has given us a price, we show that instead, with the month they sent it. Open the page of the stay to check prices on booking sites or call before you go."),
           ("Can I book a room here?", "Not on this site. Tap \"Find out more\" on a stay to call it, ask about a room, open its website or check its price on booking sites. If you book through a Check Prices link or a hotel price map, we may earn a commission, at no extra cost to you. Nobody pays us to be on the list."),
           ("Why is a facility missing from a stay?", "Facilities are only shown when somebody has recorded them, and many small stays have few details. If you need something, such as a pool or wheelchair access, ask the stay before you book."),
           ("I own a place to stay. How do I add or correct it?", "Use our free owner page to send your prices, facilities and photos. We check every listing before it shows here."),
           ("How do I correct a stay I don't own?", "The list comes from OpenStreetMap, which anyone can edit for free. Fix the stay there, or email us and we will look at it.")]
    cr, cr_ld = crumbs([("Places to stay", None)], 1)
    body = f"""<article class="wrap stays">{cr}
<h1>Places to stay in Sri Lanka</h1>
<p class="lead">Find hotels, villas, guesthouses, homestays and campsites near the places you want to visit.</p>
<noscript><p class="note">The finder needs JavaScript. The number of stays in each town is listed below.</p></noscript>
<form id="sform" autocomplete="off" role="search" aria-label="Find a place to stay">
<div class="swhere"><label for="s-where">Where?</label><div class="sbox"><input id="s-where" type="search" list="s-spots" placeholder="Town, beach, waterfall or hotel name" enterkeyhint="search"><button class="btn" type="button" id="s-me">Near me</button></div><datalist id="s-spots"></datalist></div>
<label class="skm"><span>Distance</span><select id="s-km"><option value="2">2 km</option><option value="5">5 km</option><option value="10" selected>10 km</option><option value="25">25 km</option></select></label>
<button class="btn" type="button" id="s-more" aria-expanded="false" aria-controls="s-filters">Filters<b id="s-n"></b></button>
<div id="s-filters">
<fieldset><legend>Property type</legend><div class="schips">{"".join(chip("t", k, KIND[k][0]) for k in KIND if tot.get(k))}</div></fieldset>
<fieldset><legend>Budget level <small>per room and night</small></legend><div class="schips">{"".join(chip("b", k, n, t) for k, n, t in BUDGET)}</div><p class="small">A guide from the type and star rating, unless the owner gave us a price.</p></fieldset>
<fieldset><legend>Facilities</legend><div class="schips">{"".join(chip("f", k, n) for k, n in FAC.items())}</div><p class="small">Many stays don't list their facilities, so these filters hide some that may have them.</p></fieldset>
</div></form>
<div class="sview" role="group" aria-label="View"><button type="button" data-v="list" aria-pressed="true">List</button><button type="button" data-v="map" aria-pressed="false">Map</button></div>
<div class="shead"><p id="s-count" role="status">Loading places to stay…</p><button type="button" id="s-clear" hidden>Clear all</button></div>
<div class="sgrid"><div id="s-list"></div><div id="s-mapbox"><div id="s-map"></div></div></div>
<p class="small">The list comes from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), downloaded on {g["nice_date"](D["updated"])}, with some phone numbers and websites from <a href="https://overturemaps.org/" rel="noopener">Overture Maps</a>. We have not visited these stays and don't recommend one over another. Some may have closed or changed their name, so call before you travel. Prices and photos marked as from the owner were sent by the stay itself.</p>
<div class="cta"><strong>Do you own a place to stay?</strong><span>Add your prices, facilities and photos to this list. It is free.</span><a class="btn go" href="owner.html">Add your place</a></div>
<script defer src="../assets/stays.js?v={ver('assets/stays.js')}"></script>
<h2>Stays in popular towns</h2><div class="grid">{town}</div>
%%BOOK%%
<h2>Which type of stay suits you?</h2>
<ul><li><b>Guesthouses and homestays</b> are usually the cheapest private rooms. In a homestay you live with a family, often with home-cooked meals.</li>
<li><b>Villas and bungalows</b> are often rented as a whole house, which can work out cheaper per person for a family or group.</li>
<li><b>Hostels</b> sell beds in shared rooms and are most common in Ella, Colombo and the south coast surf towns.</li>
<li><b>Camping sites</b> inside national parks and forests need a permit or booking in advance. See our <a href="../blog/camping-in-sri-lanka.html">camping guide</a>.</li>
<li><b>Eco-lodges and boutique hotels</b> are small places with more character. Ask what is included, because some only sell packages with meals.</li></ul>
<p>To see what a whole trip could cost, use the <a href="../budget/">travel budget calculator</a>. Rooms fill early on <a href="../long-weekends/">long weekends</a>.</p>
<h2>Common questions</h2>{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p></article>"""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Sri Lanka accommodation finder", "url": BASE + "stays/", "applicationCategory": "TravelApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "publisher": {"@id": BASE + "#org"}}
    write("stays/index.html", layout("Places to stay in Sri Lanka: hotels, villas, homestays", f"Find {ROUND:,}+ hotels, villas, guesthouses, homestays, hostels and campsites in Sri Lanka near any beach, waterfall or town. Filter by type, budget and facilities.",
        "stays/", body, 1, None, [ld, cr_ld, faq_ld(faq)], head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n',
        card={"title": "Find a place to stay in Sri Lanka", "kicker": "Accommodation finder", "sub": "Hotels, villas, guesthouses, homestays and campsites", "color": "#1a56a0", "icon": ""}))
    pages.append(("stays/", None))
    towns(g, mine, slugs, {s[10] for s, _, _ in picked})
    stay_pages.build(g, sys.modules[__name__], picked, slugs)
    owner(g, chip)

SCHEMA = {"hotel": "Hotel", "hostel": "Hostel", "camp": "Campground"}
def towns(g, mine, slugs, full):
    """One page per town in stay_towns.py: areas, stays close to each sight, and the stays we know most about."""
    km, fmt_km, crumbs, layout, write, pages, faq_html, faq_ld, BASE, WXT, GUIDE_OF, NOTES = (g[k] for k in ("km", "fmt_km", "crumbs", "layout", "write", "pages", "faq_html", "faq_ld", "BASE", "WXT", "GUIDE_OF", "NOTES"))
    centre = {t["town"]: t["areas"][0][1:3] for t in STAY_TOWNS}
    score = lambda s: 2 * bool(s[7]) + 2 * bool(s[8]) + bin(s[5]).count("1") + bool(s[6])
    fac = lambda s: [FAC[k] for i, k in enumerate(D["facilities"]) if s[5] >> i & 1]
    link = lambda s: f'<a href="{stay_pages.href(s, slugs)}">{e(s[2])}</a>'
    web = lambda s: s[8] if s[8].startswith(("https://", "http://")) else ""
    for t in STAY_TOWNS:
        n = t["town"]; path = f"stays/{tslug(n)}.html"; L = mine[n]; rows = [s for s, _ in L]; la, lo = centre[n]
        cr, cr_ld = crumbs([("Places to stay", "stays/"), (n, None)], 1)
        finder = f'./#near={tslug(n)}&amp;km=5'
        areas = ""
        for i, a in enumerate(t["areas"]):
            R = [s for s, j in L if j == i]
            areas += f'<h3>{e(a[0])}</h3><p>{e(a[4])}</p><p class="small">{len(R)} stays on our list: {words(R)}.</p>'
        # Sights with a page of their own and a stay in walking distance or a short ride
        P = [(p, d) for p in g["INDEXED"] for d in [km(la, lo, p["lat"], p["lon"])] if d <= 8]
        P.sort(key=lambda x: (x[0]["id"] not in NOTES, not x[0].get("img"), x[1]))
        sights = ""; shown = []
        for p, _ in P:
            N = sorted(((km(p["lat"], p["lon"], s[0], s[1]), s[2], s) for s in S if abs(s[0] - p["lat"]) < .03), key=lambda x: x[0])
            N = [x for x in N if x[0] <= 2]
            if len(N) < 3: continue
            shown.append(p)
            sights += f'<tr><td><a href="../place/{p["slug"]}.html">{e(p["name"])}</a></td><td>{sum(x[0] <= 1 for x in N)}</td><td>{", ".join(f"{link(x)} ({stay_pages.nice(d, fmt_km)})" for d, _, x in N[:3])}</td></tr>'
            if len(shown) == 8: break
        # The stays with the most details, by type
        lists, listed = "", []
        for k, c in counts(rows):
            R = sorted((x for x in L if D["types"][x[0][3]] == k and score(x[0]) >= 2), key=lambda x: (-score(x[0]), x[0][2]))[:6]
            if c < 3 or len(R) < 2: continue
            lists += f'<h3>{KIND[k][2][0].upper() + KIND[k][2][1:]} in {e(n)} <small>({c})</small></h3><ul class="stl">'
            for s, i in R:
                listed.append((s, k)); f = fac(s)
                star = f'{s[6]} star{"s" if s[6] > 1 else ""}' if s[6] else ""
                line = " · ".join(x for x in (e(t["areas"][i][0]) if i >= 0 else "", star, ", ".join(f)) if x)
                pic = stay_pages.PH.get(s[10]); pic = f'<a class="stp" href="{stay_pages.href(s, slugs)}" tabindex="-1" aria-hidden="true"><img src="../{stay_pages.thumbs.small(pic[0]["img"])}" alt="" width="360" height="200" loading="lazy" decoding="async"></a>' if pic else ""
                lists += f'<li>{pic}<b>{link(s)}</b><span class="stf">{line}</span><a class="btn" href="{stay_pages.href(s, slugs)}" aria-label="Find out more about {e(s[2])}">Find out more</a></li>'
            lists += "</ul>"
        rest = sorted((s for s in rows if s[10] in full and s not in [x for x, _ in listed]), key=lambda s: s[2].lower())
        if rest: lists += f'<h3>More stays you can contact</h3><p>{" · ".join(link(s) for s in rest)}</p>'
        have = [f"{v} list {w}" for w, v in (("Wi-Fi", sum(s[5] & 1 for s in rows)), ("a pool", sum(s[5] >> 1 & 1 for s in rows))) if v] + [f"{v} are by a beach" for v in [sum(s[5] >> 4 & 1 for s in rows)] if v]
        have = (", ".join(have[:-1]) + " and " + have[-1] if len(have) > 1 else have[0]) if have else ""
        guide = GUIDE_OF.get(n)
        others = sorted((x for x in centre if x != n), key=lambda x: km(la, lo, *centre[x]))[:6]
        w = WXT.get(n)
        more = (f'<li><a href="{guide}">{"Things to do in Ella" if n == "Ella" else f"Places to visit in {e(n)}"}</a></li>' if guide else "") + (f'<li><a href="../weather/{w["slug"]}.html">{e(n)} weather and best months</a></li>' if w else "") + '<li><a href="../budget/">Travel budget calculator</a></li><li><a href="../long-weekends/">Long weekends, when rooms fill early</a></li>'
        body = f"""<article class="wrap post staytown">{cr}
<h1>Where to stay in {e(n)}</h1>
<p class="lead">{e(t["intro"])}</p>
<p>Our list has <b>{len(rows)} places to stay</b> in and around {e(n)}: {words(rows, 4)}.{f" Of these, {have}." if have else ""}</p>
<div class="btns"><a class="btn go" href="{finder}">See stays in {e(n)} on the map</a></div>
{hotel_blocks.map_box(n, la, lo, f'stays-{tslug(n)}')}
%%BOOK%%
<h2>Which area of {e(n)} to stay in</h2>{areas}
{f'<h2>Stays close to the sights</h2><div class="tblwrap"><table class="tbl"><thead><tr><th scope="col">Sight</th><th scope="col">Stays within 1 km</th><th scope="col">Closest stays</th></tr></thead><tbody>{sights}</tbody></table></div><p class="small">Distances are straight lines, so the way by road is longer.</p>' if sights else ""}
<h2>Hotels and other stays in {e(n)}</h2>
<p>These are the stays we have the most details for, not a ranking. <a href="{finder}">The finder</a> shows all of them, with filters for type, budget level and facilities.</p>
{lists}
<h2>Good to know before you book</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in t["tips"])}</ul>
<h2>Common questions</h2>{faq_html(t["faq"])}
<h2>Plan your stay</h2><ul class="more">{more}</ul>
<h2>Where to stay in other towns</h2><ul class="more">{"".join(f'<li><a href="{tslug(x)}.html">Where to stay in {e(x)}</a></li>' for x in others)}<li><a href="./">All places to stay in Sri Lanka</a></li></ul>
<div class="cta"><strong>Do you own a place to stay in {e(n)}?</strong><span>Add your prices, facilities and photos to this list. It is free.</span><a class="btn go" href="owner.html">Add your place</a></div>
<p class="small">Names, positions and contact details come from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), downloaded on {g["nice_date"](D["updated"])}, and some phone numbers and websites from <a href="https://overturemaps.org/" rel="noopener">Overture Maps</a>. We have not visited these stays and don't get paid to list them. We may earn a commission when you book through a hotel price map or a Check Prices link. Some may have closed or changed their name, so call before you travel.</p>
<p class="small">Last updated %%UPDATED%%</p></article>"""
        item = lambda s, k: {"@type": SCHEMA.get(k, "LodgingBusiness"), "name": s[2], "address": {"@type": "PostalAddress", "addressLocality": n, "addressCountry": "LK"}, "geo": {"@type": "GeoCoordinates", "latitude": s[0], "longitude": s[1]}, **({"telephone": s[7]} if s[7] else {}), **({"url": web(s)} if web(s) else {})}
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Where to stay in {n}", "url": BASE + path, "dateModified": "%%UPDATED%%", "about": {"@type": "Place", "name": f"{n}, Sri Lanka"},
              "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": item(s, k)} for i, (s, k) in enumerate(listed)]}}
        kinds = [KIND[k][0] for k, _ in counts(rows)[:3]]
        title = g["fit_title"](f"Where to stay in {n}: best areas, {kinds[0].lower()} & {kinds[1].lower()}", f"Where to stay in {n}: areas, {kinds[0].lower()} & {kinds[1].lower()}", f"Where to stay in {n}: best areas & hotels")
        near_ = " and ".join(p["name"].split(" (")[0] for p in shown[:2])
        meta = g["trim"](f"Where to stay in {n}, Sri Lanka: {len(t['areas'])} areas compared and {len(rows)} {kinds[0].lower()}, {kinds[1].lower()} and {kinds[2].lower()}" + (f", with the closest stays to {near_}." if near_ else "."))
        ph = next((p["img"] for p in shown if p.get("img")), None)
        write(path, layout(title, meta, path, body, 1, ph, [ld, cr_ld, faq_ld(t["faq"])], head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n',
            card={"title": f"Where to stay in {n}", "kicker": "Places to stay", "sub": f"{len(rows)} stays and the best areas", "color": "#1a56a0", "icon": ""}))
        pages.append((path, ph))

def owner(g, chip):
    crumbs, layout, write, pages, faq_html, faq_ld = (g[k] for k in ("crumbs", "layout", "write", "pages", "faq_html", "faq_ld"))
    faq = [("How much does it cost?", "Nothing. Listing your place is free, and we don't take a commission from your guests."),
           ("When will my place show on the site?", "After we have checked it. Sign in on this page at any time to see if it is waiting, on the site or not approved."),
           ("How do you check that I'm the owner?", "You tell us how. For example, we can call the number on your sign or your website, or look at your Facebook page or tourist board (SLTDA) registration. Only our moderators see that note."),
           ("Can I change my prices later?", "Yes. Sign in here, tap Edit and send the new details. Your old details stay on the site until we approve the new ones."),
           ("Somebody else has listed my place. What do I do?", "Send your own details and explain it in the last box. We will check who runs the place before we change anything.")]
    cr, cr_ld = crumbs([("Places to stay", "stays/"), ("Add your place", None)], 1)
    opts = "".join(f'<option value="{k}">{v[1][0].upper() + v[1][1:]}</option>' for k, v in KIND.items())
    units = "".join(f'<option value="{k}">{v}</option>' for k, v in (("room", "per room"), ("bed", "per bed"), ("place", "for the whole place"), ("tent", "per tent"), ("person", "per person")))
    body = f"""<article class="wrap owner">{cr}
<h1>List your place to stay for free</h1>
<p class="lead">Do you run a hotel, villa, guesthouse, homestay, hostel or campsite in Sri Lanka? Add your prices, facilities and photos so travellers can find you.</p>
<ol class="osteps"><li><b>Find Your Place</b>It may already be on our list of {ROUND:,}+ stays.</li><li><b>Add Your Details</b>Prices, facilities, a phone number and up to 5 photos.</li><li><b>We Check It</b>Then travellers see it in our finder.</li></ol>
<div id="owner">
<p id="owho" hidden><span>Signed in as <b id="owho-n"></b></span><button class="olink" type="button" id="o-out">Sign out</button></p>
<section class="obox" id="omine" hidden><h2>Your listings</h2><div id="olist"></div></section>
<p id="ostate" class="note" role="status">Loading the list of stays…</p><noscript><p class="note">This form needs JavaScript.</p></noscript>
<section class="obox" id="ofind" hidden><h2>Find your place</h2><label for="oq">Name of your place</label><input id="oq" type="search" autocomplete="off" placeholder="Type at least 3 letters"><div id="ohits" aria-live="polite"></div>
<p style="margin:14px 0 0"><button class="btn" type="button" id="onew">My place isn't on the list</button></p></section>
<form class="obox" id="oauth" hidden><h2 id="oa-h">Create a free account</h2><p id="oauth-w"></p>
<button class="btn" type="button" id="oa-google">Continue with Google</button><p class="oor">or use email</p>
<div id="oa-name"><label for="oa-nm">Your name</label><input id="oa-nm" autocomplete="name" maxlength="60"></div>
<label for="oa-em">Email</label><input id="oa-em" type="email" autocomplete="email" required><label for="oa-pw">Password</label><input id="oa-pw" type="password" minlength="6" required>
<p class="small" id="oa-legal" style="margin:12px 0 0">By creating an account you agree to our <a href="../terms.html">terms</a> and <a href="../privacy.html">privacy policy</a>.</p>
<p class="oerr" id="oa-err" role="alert"></p><p style="margin:14px 0 0"><button class="btn go" id="oa-go">Create account</button></p>
<button class="olink" type="button" id="oa-sw">I already have an account</button> &nbsp; <button class="olink" type="button" data-back>Choose another place</button></form>
<form class="obox" id="oform" novalidate hidden><h2 id="of-h">Your place</h2><button class="olink" type="button" data-back>Choose another place</button>
<p class="note" id="of-taken" hidden>Another account already manages this place. You can still send your details, and we will check who runs it.</p>
<label for="of-n">Name</label><input id="of-n" name="name" maxlength="80" autocomplete="off">
<label for="of-t">Type of place</label><select id="of-t" name="type">{opts}</select>
<fieldset><legend>Where is it?</legend><p class="small" id="o-pin" role="status" style="margin:0 0 8px"></p><div id="o-mapbox" hidden><div id="o-map"></div><button class="btn" type="button" id="o-here">I'm at my place now</button></div><button class="olink" type="button" id="o-move" hidden>Move the pin</button></fieldset>
<fieldset><legend>Price per night in rupees <small>Leave empty if you don't want to show one.</small></legend><div class="oprice"><label for="of-pf">Lowest<input id="of-pf" name="price_from" inputmode="numeric" placeholder="8500" maxlength="10"></label><label for="of-pt">Highest<input id="of-pt" name="price_to" inputmode="numeric" placeholder="12000" maxlength="10"></label><label for="of-pu">This price is<select id="of-pu" name="price_unit">{units}</select></label></div></fieldset>
<fieldset><legend>Facilities</legend><div class="schips">{"".join(chip("f", k, n) for k, n in {**FAC, **OWNER_FAC}.items())}</div></fieldset>
<label for="of-p">Phone number for guests <small>Travellers will see this number.</small></label><input id="of-p" name="phone" type="tel" autocomplete="off" placeholder="077 123 4567" maxlength="24">
<label for="of-w">Website or Facebook page</label><input id="of-w" name="website" inputmode="url" autocapitalize="off" autocomplete="off" placeholder="www.example.lk" maxlength="200">
<label for="of-a">About your place</label><textarea id="of-a" name="about" maxlength="500" placeholder="What guests like, meals, parking, how to get there"></textarea><span class="small" id="o-left"></span>
<fieldset><legend>Photos <small>Up to 5. Use photos you took or may use. The first one shows first.</small></legend><div id="o-photos"></div><label class="btn" id="o-addph" for="o-file" style="display:inline-flex;margin:0">Add photos</label><input id="o-file" type="file" accept="image/*" multiple class="ovis"><p class="oerr" id="o-pherr" role="status"></p></fieldset>
<label for="of-pr">How can we check that this is your place? <small>Only our moderators see this.</small></label><textarea id="of-pr" name="proof" maxlength="500" placeholder="For example: call the number on our sign, or our tourist board registration number"></textarea>
<label class="osure"><input type="checkbox" name="sure"><span>I own or manage this place, the details are true, and I may use these photos.</span></label>
<p class="oerr" id="o-err" role="alert"></p><button class="btn go" id="o-send">Send for review</button></form>
<section class="obox" id="odone" tabindex="-1" hidden><h2>Thank you, we have your details</h2><p>We will check them before they show on the site. We don't send emails about this yet, so come back to this page to see if your listing is approved.</p><button class="btn" type="button" data-back>Add another place</button></section>
</div>
<script defer src="../supabase.js"></script><script defer src="../assets/owner.js?v={ver('assets/owner.js')}"></script>
<h2>Common questions</h2>{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p></article>"""
    write("stays/owner.html", layout("List your hotel, villa or homestay in Sri Lanka for free", "Own a hotel, guesthouse, villa, homestay or campsite in Sri Lanka? Add your prices, facilities and photos to our free accommodation finder.",
        "stays/owner.html", body, 1, None, [cr_ld, faq_ld(faq)], head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n<link rel="stylesheet" href="../assets/owner.css?v={ver("assets/owner.css")}">\n'))
    pages.append(("stays/owner.html", None))
