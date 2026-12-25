"""Builds the accommodation finder (stays/). The list is stays.json (tools/stays/build.py); the page logic is assets/stays.js.
Called from build_pages.py with its helpers in `g`. near(p) also writes the "Stays nearby" part of each place page."""
import hashlib, html, json, os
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
POPULAR = ["Ella", "Kandy", "Galle", "Nuwara Eliya", "Sigiriya", "Mirissa", "Unawatuna", "Hikkaduwa", "Weligama", "Arugam Bay", "Negombo", "Colombo", "Trincomalee", "Jaffna", "Anuradhapura", "Tissamaharama"]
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

def near(p, km):
    for r in (5, 10, 25):
        L = within(km, p["lat"], p["lon"], r)
        if len(L) >= 3: break
    if not L: return ""
    return (f'<h2>Stays nearby</h2><p>Our list has {len(L)} place{"s" if len(L) > 1 else ""} to stay within {r} km of {e(p["name"])}: {words(L)}.</p>'
            f'<div class="btns"><a class="btn" href="../stays/?place={p["id"]}&amp;km={r}" rel="nofollow">See stays near {e(p["name"])}</a></div>')

def build(g):
    P, km, crumbs, layout, write, pages, faq_html, faq_ld, BASE, TOWNS = (g[k] for k in ("P", "km", "crumbs", "layout", "write", "pages", "faq_html", "faq_ld", "BASE", "TOWNS"))
    os.makedirs("stays", exist_ok=True)
    # Towns and places the search box knows: [name, lat, lon, place id or ""]
    spots = [[t[0], t[1], t[2], ""] for t in sorted(TOWNS)] + [[p["name"], round(p["lat"], 4), round(p["lon"], 4), p["id"]] for p in sorted(P, key=lambda p: p["name"])]
    json.dump(spots, open("stays/spots.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tot = dict(counts(S))
    chip = lambda name, k, t, sub="": f'<label class="schip"><input type="checkbox" name="{name}" value="{k}"><span>{t}{f"<small>{sub}</small>" if sub else ""}</span></label>'
    T = {t[0]: t for t in TOWNS}
    town = "".join(f'<a class="wtown" href="./?near={e(n.lower().replace(" ", "-"))}" rel="nofollow"><b>{e(n)}</b><br><small>{len(L)} stays within 5 km: {words(L, 2)}</small></a>'
                   for n in POPULAR for L in [within(km, T[n][1], T[n][2], 5)] if L)
    faq = [("How do I find a place to stay near a waterfall, beach or hike?", "Type the name of the place in the Where box, or tap \"See stays near\" on any place page. The list then shows the nearest stays first."),
           ("Are the budget levels real prices?", "No. They show what that type of stay usually costs per room and night, based on the type and star rating, because room prices change every day. Tap \"Check prices\" or call the stay to get its real price."),
           ("Can I book a room here?", "Not on this site. You can call the stay, open its own website, or check prices on Google. We don't earn a commission from any of the stays listed."),
           ("Why is a facility missing from a stay?", "Facilities are only shown when somebody has recorded them, and many small stays have few details. If you need something, such as a pool or wheelchair access, ask the stay before you book."),
           ("How do I add or correct a stay?", "The list comes from OpenStreetMap, which anyone can edit for free. Fix the stay there, or email us and we will look at it.")]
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
<fieldset><legend>Budget level <small>per room and night</small></legend><div class="schips">{"".join(chip("b", k, n, t) for k, n, t in BUDGET)}</div><p class="small">A guide from the type and star rating, not the stay's own price.</p></fieldset>
<fieldset><legend>Facilities</legend><div class="schips">{"".join(chip("f", k, n) for k, n in FAC.items())}</div><p class="small">Many stays don't list their facilities, so these filters hide some that may have them.</p></fieldset>
</div></form>
<div class="sview" role="group" aria-label="View"><button type="button" data-v="list" aria-pressed="true">List</button><button type="button" data-v="map" aria-pressed="false">Map</button></div>
<div class="shead"><p id="s-count" role="status">Loading places to stay…</p><button type="button" id="s-clear" hidden>Clear all</button></div>
<div class="sgrid"><div id="s-list"></div><div id="s-mapbox"><div id="s-map"></div></div></div>
<p class="small">The list comes from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), downloaded on {g["nice_date"](D["updated"])}. We have not visited these stays and don't recommend one over another. Some may have closed or changed their name, so call before you travel.</p>
<script defer src="../assets/stays.js?v={ver('assets/stays.js')}"></script>
<h2>Stays in popular towns</h2><div class="grid">{town}</div>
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
        card={"title": "Find a place to stay in Sri Lanka", "kicker": "Accommodation finder", "sub": "Hotels, villas, guesthouses, homestays and campsites", "color": "#c8452a", "icon": ""}))
    pages.append(("stays/", None))
