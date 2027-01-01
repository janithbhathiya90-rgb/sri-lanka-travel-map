"""Builds the ready-made routes (routes/): one page per route in routes.json, plus the hub.
Called from build_pages.py with its helpers in `g`.

routes.json (repo root) is the source for the route text and is also read by other features, such as the trip quiz.
After changing a day's stops or base, run tools/route_legs.py to refresh distances and the lines in routes/geo/."""
import thumbs, tour_blocks, hotel_blocks
import base64, json, os

# Places reached on foot, by boat or by jeep: directions go to the trailhead, jetty or park gate instead.
JETTY = (9.6236, 79.8193)
DRIVE_TO = {"X-001": JETTY, "HE-044": JETTY, "X-007": JETTY, "H-001": (6.8270, 80.5210), "H-007": (6.8667, 81.0466), "WL-034": (6.1395, 80.1030),
            "WL-007": (8.3340, 80.1650), "WL-001": (6.2810, 81.4040), "WL-002": (6.4745, 80.8786),
            "H-005": (6.8020, 80.8070), "W-013": (6.8020, 80.8070), "WL-014": (6.8020, 80.8070)}
# <title> and meta description per page (60 and 155 characters at most).
SEO = {
 "sri-lanka-3-day-itinerary": ("Sri Lanka 3-Day Itinerary: Sigiriya, Dambulla and Kandy", "Sri Lanka in 3 days: a day-by-day route from Colombo to Dambulla, Sigiriya and Kandy, with a map, driving times and tips."),
 "sri-lanka-5-day-itinerary": ("Sri Lanka 5-Day Itinerary: Sigiriya, Kandy and Ella", "Sri Lanka in 5 days: Sigiriya, Kandy, Nuwara Eliya, World's End and Ella, day by day, with a map, driving times and tips."),
 "sri-lanka-7-day-itinerary": ("Sri Lanka 7-Day Itinerary: One-Week Route and Map", "One week in Sri Lanka: Sigiriya, Polonnaruwa, Kandy, the tea hills, Ella and Galle, day by day, with a map and driving times."),
 "sri-lanka-10-day-itinerary": ("Sri Lanka 10-Day Itinerary: Culture, Hills and Beach", "Sri Lanka in 10 days: ancient cities, Kandy, Ella, a Yala safari and the south coast, day by day, with a map and driving times."),
 "sri-lanka-14-day-itinerary": ("Sri Lanka 2-Week Itinerary: 14 Days, Day by Day", "Two weeks in Sri Lanka: Anuradhapura, Sigiriya, Kandy, Ella, Yala, Mirissa and Galle, day by day, with a map and driving times."),
 "sri-lanka-21-day-itinerary": ("Sri Lanka 3-Week Itinerary: 21 Days Around the Island", "Three weeks in Sri Lanka: a loop through Jaffna, Trincomalee, Sigiriya, Kandy, Ella, Yala and the south coast, with a map and driving times."),
 "cultural-triangle-route": ("Cultural Triangle Itinerary: 5-Day Route and Map", "A 5-day Cultural Triangle route: Anuradhapura, Mihintale, Dambulla, Sigiriya, Polonnaruwa and Kandy, with a map and driving times."),
 "hill-country-route": ("Sri Lanka Hill Country Itinerary: 6 Days, Kandy to Ella", "A 6-day hill country route: Kandy, Nuwara Eliya, Horton Plains, Haputale and Ella, with a map, driving times and train notes."),
 "southern-coast-route": ("Sri Lanka South Coast Itinerary: 5-Day Route and Map", "A 5-day south coast route: Hikkaduwa, Galle Fort, Unawatuna, Weligama, Mirissa and Tangalle, with a map and driving times."),
 "northern-sri-lanka-route": ("Northern Sri Lanka Itinerary: 6 Days to Jaffna and Delft", "A 6-day route to Jaffna, Delft Island, Nainativu and Point Pedro by way of Anuradhapura, with a map, ferry notes and driving times."),
 "wildlife-and-nature-route": ("Sri Lanka Wildlife Itinerary: 7 Days of Safaris", "A 7-day wildlife route: Wilpattu, Kaudulla, Horton Plains, Udawalawe, Bundala, Yala and whales at Mirissa, with a map and driving times."),
 "adventure-route": ("Sri Lanka Adventure Itinerary: 8 Days of Hiking and Surf", "An 8-day adventure route: Kitulgala rafting, Adam's Peak, Horton Plains, Ella Rock, Diyaluma pools and Weligama surf, with a map."),
}
# Things that are true now and will change. Re-check, edit and move the date when they do.
CHECKED = "25 December 2026"
GOV = "https://www.gov.uk/foreign-travel-advice/sri-lanka/natural-disasters"
ZIPP = "https://zipptours.com/guides/sri-lanka-weather-december-2026-cyclone-ditwah"
NOW = [  # (test on the route's bases and stops, html)
 (lambda b, s: b & {"Kandy", "Nuwara Eliya", "Ella", "Haputale"}, f'Trains are running between Nanu Oya (for Nuwara Eliya), Ella and Badulla, but the line between Kandy and Nanu Oya was <a href="{ZIPP}" rel="noopener">still closed</a>. Travel that part by road. See our <a href="../blog/kandy-to-ella-train.html">train guide</a>.'),
 (lambda b, s: "WL-005" in s, f'Minneriya National Park was <a href="{ZIPP}" rel="noopener">reported closed</a> after the December rain. Kaudulla was open.'),
 (lambda b, s: "WL-001" in s, f'Yala\'s main area (Block 1) was <a href="{ZIPP}" rel="noopener">reported open</a>. Block 2 and the park campsites were closed.'),
 (lambda b, s: "Jaffna" in b, 'The Yal Devi train between Colombo and Jaffna <a href="https://adaderana.lk/news/252909" rel="noopener">runs every day</a> since 8 December 2026.'),
 (lambda b, s: "Trincomalee" in b, f'Roads around Muttur and Seruwila, south of Trincomalee, were <a href="{ZIPP}" rel="noopener">flooded in mid-December</a>. Ask locally before you go that way.'),
 (lambda b, s: True, f'Fuel is <a href="{GOV}" rel="noopener">limited to a weekly quota per vehicle</a>. If you drive yourself, plan fuel stops for the longer days. If you hire a driver, ask how they manage it.'),
]
BASE_WHY = {"culture": "Heritage", "mountains": "Mountains", "wildlife": "Wildlife", "beach": "Beach"}

def hm(m):
    h, r = divmod(m, 60)
    return (f"{h} h" if h else "") + (f" {r} min" if r and h else f"{r} min" if r else "")
def join_and(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]

# ---------- small map drawing (no JavaScript needed; the live map loads over it) ----------
ISLAND = json.load(open("tools/island.json"))
X0, Y1, K, W, H = 79.45, 9.95, 100, 262, 412
def xy(lon, lat): return round((lon - X0)*K*.99, 1), round((Y1 - lat)*K, 1)
def pathd(c): return "M" + "L".join(f"{x:g} {y:g}" for x, y in (xy(*p) for p in c))
LAND = "".join(pathd(r) + "Z" for r in ISLAND)
def thin_line(c, tol=.012):
    out = [c[0]]
    for p in c[1:-1]:
        if abs(p[0]-out[-1][0]) + abs(p[1]-out[-1][1]) > tol: out.append(p)
    return out + [c[-1]]
def nights(r):
    """[(base, first day, last day, [lat, lon])] for each place you sleep, in order; the last day is the way home."""
    L = []
    for d in r["plan"][:-1]:
        if L and L[-1][0] == d["base"]: L[-1][2] = d["day"]
        else: L.append([d["base"], d["day"], d["day"], d["base_ll"]])
    return L
def svg(r, geo, label, pins=True, cls="rmap"):
    lines = "".join(f'<path d="{pathd(thin_line(c))}"/>' for c in geo["days"] if len(c) > 1)
    dots = ""
    if pins:
        for i, (b, _, _, ll) in enumerate(nights(r), 1):
            x, y = xy(ll[1], ll[0]); dots += f'<g transform="translate({x:g} {y:g})"><circle r="8.5"/><text y="3.6">{i}</text></g>'
    return f'<svg class="{cls}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}"><path class="land" d="{LAND}"/><g class="ln">{lines}</g><g class="pn">{dots}</g></svg>'

def on_routes(routes):
    """place id -> routes that stop there (used for links on place pages)."""
    M = {}
    for r in routes:
        for d in r["plan"]:
            for s in d["stops"]:
                if r not in M.setdefault(s, []): M[s].append(r)
    return M

def load(): return json.load(open("routes.json", encoding="utf-8"))

def build(g):
    e, by, card, crumbs, faq_html, faq_ld = (g[k] for k in ("e", "by", "card", "crumbs", "faq_html", "faq_ld"))
    layout, write, linkify, pages = (g[k] for k in ("layout", "write", "linkify", "pages"))
    img_size, photo_caption, BASE, SITE, SHARE, COL = (g[k] for k in ("img_size", "photo_caption", "BASE", "SITE", "SHARE", "COL"))
    R = load(); RB = {r["slug"]: r for r in R}
    HEAD = '<link rel="stylesheet" href="../assets/routes.css">\n'
    for f in os.listdir("routes"):
        if f.endswith(".html"): os.remove(f"routes/{f}")
    GEO = {}
    for r in R:
        GEO[r["slug"]] = json.load(open(f"routes/geo/{r['slug']}.json"))
        if len(GEO[r["slug"]]["days"]) != r["days"] or any("km" not in d for d in r["plan"]): raise SystemExit(f"{r['slug']}: run tools/route_legs.py")
        for d in r["plan"]:
            for s in d["stops"]:
                if s not in by: raise SystemExit(f"{r['slug']} day {d['day']}: unknown place {s}")
    def pt(i): return DRIVE_TO.get(i) or (by[i]["lat"], by[i]["lon"])
    def gmaps(r, n):
        d = r["plan"][n]; a = r["plan"][n-1]["base_ll"] if n else r["start_ll"]; way = []
        for i in d["stops"]:
            if pt(i) not in way: way.append(pt(i))
        ll = lambda p: f"{p[0]},{p[1]}"
        return f"https://www.google.com/maps/dir/?api=1&amp;origin={ll(a)}&amp;destination={ll(d['base_ll'])}&amp;waypoints={'%7C'.join(ll(p) for p in way)}&amp;travelmode=driving"
    TRIPS = os.path.exists("trips.js")  # the map app's "Save to My Trips" (opens /#trip=...)
    def trip_link(r):
        t = {"title": r["h1"][:120], "source": "route", "days": [{"title": d["title"], "base": d["base"], "stops": d["stops"], "note": d["text"] if len(d["text"]) <= 400 else d["text"][:397].rsplit(" ", 1)[0] + "..."} for d in r["plan"]]}
        return "../#trip=" + base64.urlsafe_b64encode(json.dumps(t, ensure_ascii=False, separators=(",", ":")).encode()).decode().rstrip("=")
    def night(r, d): return f"Night in {d['base']}" if d["day"] < r["days"] else f"Finish in {d['base']}"
    def rcard(r, up=""):
        p = by[r["cover"]]
        return (f'<a class="rcard" href="{up}{r["slug"]}.html"><span class="rph" style="background-image:url(../{e(thumbs.small(p["img"]))})"><em>{r["days"]} days</em></span>'
                f'<span class="rtx"><b>{e(r["title"])}</b><small>{e(join_and([x[0] for x in nights(r)]))}</small><small>{r["km"]:,} km · {e(r["pace"])} pace</small></span>{svg(r, GEO[r["slug"]], "", False, "rmini").replace(chr(39), "&#39;").replace("role=" + chr(34) + "img" + chr(34) + " aria-label=" + chr(34) + chr(34), "aria-hidden=" + chr(34) + "true" + chr(34))}</a>')

    for r in R:
        slug = r["slug"]; path = f"routes/{slug}.html"; geo = GEO[slug]; ng = nights(r)
        cr_html, cr_ld = crumbs([("Routes", "routes/"), (r["title"].split(":")[0], None)], 1)
        cv = by[r["cover"]]; sz = img_size(cv["img"]) or (500, 375)
        bases = {d["base"] for d in r["plan"]}; stops = [s for d in r["plan"] for s in d["stops"]]; sset = set(stops)
        places = list(dict.fromkeys(stops))
        stay = join_and([f"{b} ({y-x+1} night{'s' if y > x else ''})" for b, x, y, _ in ng])
        longest = max(r["plan"], key=lambda d: d["drive_min"])
        rows = "".join(f'<tr><td><a href="#day-{d["day"]}">{d["day"]}</a></td><td>{e(d["title"])}</td><td>{d["km"]} km, {hm(d["drive_min"])}</td><td>{e(d["base"]) if d["day"] < r["days"] else "Home" if d["base"] == r["start"] else "Finish in " + e(d["base"])}</td></tr>' for d in r["plan"])
        seen = set(); secs = []
        for n, d in enumerate(r["plan"]):
            secs.append(f"""<section class="rday" id="day-{d['day']}"><h2><span>Day {d['day']}</span> {e(d['title'])}</h2>
<p class="meta">{d['km']} km · about {hm(d['drive_min'])} on the road · {e(night(r, d))}</p>
<p>{linkify(d['text'], limit=400, seen=seen)}</p>
{f'<p class="note"><b>Tip:</b> {e(d["tip"])}</p>' if d.get('tip') else ''}
<div class="grid">{''.join(card(by[s], 1) for s in d['stops'])}</div>
<p class="links"><a href="{gmaps(r, n)}" rel="noopener">Day {d['day']} in Google Maps</a></p></section>""")
        now = [h for test, h in NOW if test(bases, sset)]
        faq = [(x["q"], x["a"]) for x in r["faq"]]
        same = [x for x in R if x is not r and x["kind"] == r["kind"]]
        if r["kind"] == "days": same = sorted(same, key=lambda x: abs(x["days"]-r["days"]))[:2] + sorted((x for x in R if x["kind"] == "theme"), key=lambda x: -len(sset & {s for d in x["plan"] for s in d["stops"]}))[:2]
        else: same = sorted((x for x in R if x is not r), key=lambda x: -len(sset & {s for d in x["plan"] for s in d["stops"]})/x["days"]**.5)[:4]
        gl = []
        for s in places:
            for q in g["MENTION"].get(s, []): gl.append(q["slug"])
        gl = sorted(dict.fromkeys(gl), key=lambda s: -gl.count(s))[:3] + ["best-time-to-visit-sri-lanka"]
        gl = [g["PBY"][s] for s in dict.fromkeys(gl)]
        data = {"geo": f"geo/{slug}.json", "days": r["days"], "nights": [[i, b, ll] for i, (b, _, _, ll) in enumerate(ng, 1)],
                "stops": [[d["day"], by[s]["name"], round(by[s]["lat"], 5), round(by[s]["lon"], 5), by[s]["slug"], COL[by[s]["category"]]] for d in r["plan"] for s in d["stops"]]}
        chips = '<button type="button" data-d="0" aria-pressed="true">Whole route</button>' + "".join(f'<button type="button" data-d="{d["day"]}" aria-pressed="false">Day {d["day"]}</button>' for d in r["plan"])
        body = f"""<article class="wrap post route">
{cr_html}
<h1>{e(r['h1'])}</h1>
<p class="lead">{e(r['summary'])}</p>
<dl class="facts"><div><dt>Length</dt><dd>{r['days']} days, {r['days']-1} nights</dd></div><div><dt>Driving</dt><dd>about {r['km']:,} km in total</dd></div><div><dt>Best time</dt><dd>{e(r['best_time'].split(';')[0])}</dd></div><div><dt>Pace</dt><dd>{e(r['pace'])}</dd></div></dl>
<div class="btns"><a class="btn go" href="#plan">See the day-by-day plan</a>{f'<a class="btn" href="{trip_link(r)}">Save to My Trips</a>' if TRIPS else ''}{SHARE}</div>
<h2 id="map">Route map</h2>
<div class="rbox" id="rbox">{svg(r, geo, e(f"Map of Sri Lanka showing the route: {join_and([b for b, *_ in ng])}"))}</div>
<div class="rchips" id="rchips" role="group" aria-label="Show a day on the map" hidden>{chips}</div>
<ol class="rnights">{''.join(f'<li><b>{e(b)}</b> {"night" if x == y else "nights"} {x if x == y else f"{x} to {y}"}</li>' for b, x, y, _ in ng)}</ol>
<figure class="hero"><img src="../{e(cv['img'])}" alt="{e(cv['name'])}, {e(cv['district'])} District, Sri Lanka" loading="lazy" width="{sz[0]}" height="{sz[1]}"><figcaption><a href="{e(cv['photo_page'])}" rel="noopener">{e(cv['name'])}. {e(photo_caption(cv))}</a></figcaption></figure>
<h2 id="plan">The plan at a glance</h2>
<div class="tblwrap"><table class="tbl"><caption>{e(r['title'].split(':')[0])}: day by day</caption><thead><tr><th scope="col">Day</th><th scope="col">Plan</th><th scope="col">Driving</th><th scope="col">Night</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">Distances and times are our estimates for normal daytime traffic, without stops. Add time for rain, long weekends and hill roads.</p>
{tour_blocks.for_route(r)}
{hotel_blocks.for_route(r, ng)}
{''.join(secs)}
<h2>When to do this route</h2>
<p><b>Best time: {e(r['best_time'])}.</b> {linkify(r['notes']['season'], limit=400, seen=seen)}</p>
<h2>How to change it</h2>
<p>{linkify(r['notes']['change'], limit=400, seen=seen)}</p>
<h2>Getting around</h2>
<p>The driving times are for a car or van. A car with a driver is the simplest choice for a route like this one, because you sleep in {len(ng)} different place{'s' if len(ng) > 1 else ''} and visit sights on the way. The longest day is day {longest['day']}, with about {hm(longest['drive_min'])} on the road. Buses link all the main towns and cost far less, but allow up to twice as long and leave out one stop a day.</p>
<p>Work out the cost: <a href="../ticket-prices/">ticket prices and opening hours</a> · <a href="../trains/">train times</a> · <a href="../buses/">bus fares</a> · <a href="../budget/">travel budget calculator</a></p>
<div class="quick"><strong>Check before you go</strong><ul>{''.join(f'<li>{x}</li>' for x in now)}</ul><p class="small">Checked on {CHECKED}. These things change, so confirm them before you travel. Sri Lanka Tourism answers questions on its 24-hour hotline, 1912.</p></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<div class="cta"><strong>Make it your own trip</strong><span>Open any stop on the map, save the ones you like and get directions from where you are.</span><a class="btn go" href="../">Open the map</a></div>
<h2>More routes</h2>
<div class="rcards">{''.join(rcard(x) for x in same)}</div>
<p><a href="./">All ready-made routes</a></p>
<h2>Guides for this trip</h2><ul class="more">{''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in gl)}</ul>
<p class="small">Written by the <a href="../about.html">{SITE} team</a> · Last updated %%UPDATED%% · Route lines and distances based on OpenStreetMap data.</p>
</article>
<script type="application/json" id="rdata">{json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', chr(92) + 'u003c')}</script>
<script defer src="../assets/routes.js"></script>"""
        title, desc = SEO[slug]
        assert len(title) <= 60 and len(desc) <= 155, (slug, len(title), len(desc))
        trip = {"@context": "https://schema.org", "@type": "TouristTrip", "name": r["h1"], "description": r["summary"], "url": BASE + path, "image": BASE + cv["img"], "touristType": [BASE_WHY[i] for i in r["interests"]],
                "provider": g["ORG"], "itinerary": {"@type": "ItemList", "numberOfItems": len(places), "itemListElement": [{"@type": "ListItem", "position": i, "item": {"@type": "TouristAttraction", "name": by[s]["name"], "url": BASE + f"place/{by[s]['slug']}.html"}} for i, s in enumerate(places, 1)]}}
        write(path, layout(title, desc, path, body, 1, cv["img"], [trip, cr_ld, faq_ld(faq)], "article", None, r["title"],
              card={"title": r["title"].split(":")[0], "kicker": f"{r['days']}-day route", "sub": join_and([b for b, *_ in ng][:4]) + (" and more" if len(ng) > 4 else ""), "color": "#1a56a0", "icon": ""}, head=HEAD))
        pages.append((path, cv["img"]))

    # ---------- hub ----------
    days = [r for r in R if r["kind"] == "days"]; themes = [r for r in R if r["kind"] == "theme"]
    cr_html, cr_ld = crumbs([("Routes", None)], 1)
    faq = [("How many days do you need in Sri Lanka?", "Seven days is enough for the ancient cities, Kandy and the hill country. Ten days lets you add a safari and the south coast. Two weeks gives you a relaxed pace, and three weeks lets you include Jaffna and the east coast."),
           ("What is the best route for a first trip to Sri Lanka?", "Colombo or the airport to Sigiriya, then Kandy, Nuwara Eliya, Ella, Yala and the south coast, ending in Galle or Colombo. Our 10-day route follows it, and the 7-day route is a shorter version."),
           ("How do you get around Sri Lanka?", "Most visitors hire a car with a driver, which saves a lot of time. Trains are slow and scenic, and buses are cheap and frequent. Tuk-tuks are good for short trips."),
           ("Which direction should I travel in?", "Start in the Cultural Triangle and finish on the coast. The southern expressway makes the last drive back to Colombo or the airport an easy one."),
           ("Which route suits the rainy season?", "From May to September choose the Cultural Triangle or Northern Sri Lanka routes, which are in the drier half of the island. From December to April the hill country and south coast are at their best.")]
    cmp_ = "".join(f'<tr><td><a href="{r["slug"]}.html">{e(r["title"].split(":")[0])}</a></td><td>{r["days"]}</td><td>{e(", ".join(BASE_WHY[i] for i in r["interests"]))}</td><td>{e(r["best_time"].split(";")[0])}</td><td>{r["km"]:,} km</td></tr>' for r in R)
    body = f"""<section class="wrap route">
{cr_html}
<h1>Sri Lanka itineraries: {len(R)} ready-made routes</h1>
<p class="lead">Pick a route by how long you have or by what you like. Each one has a map, a plan for every day, driving times, where to sleep and what to change if the weather turns.</p>
<nav class="jump" aria-label="Jump to"><a href="#days">By number of days</a><a href="#themes">By theme</a><a href="#compare">Compare all</a></nav>
<h2 id="days">By number of days</h2>
<div class="rcards">{''.join(rcard(r) for r in days)}</div>
<h2 id="themes">By theme</h2>
<div class="rcards">{''.join(rcard(r) for r in themes)}</div>
<h2 id="compare">Compare the routes</h2>
<div class="tblwrap"><table class="tbl"><caption>All routes at a glance</caption><thead><tr><th scope="col">Route</th><th scope="col">Days</th><th scope="col">Good for</th><th scope="col">Best time</th><th scope="col">Driving</th></tr></thead><tbody>{cmp_}</tbody></table></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<h2>Before you choose</h2><ul class="more"><li><a href="../blog/best-time-to-visit-sri-lanka.html">Best time to visit Sri Lanka, month by month</a></li><li><a href="../blog/places-to-visit-in-sri-lanka.html">25 best places to visit in Sri Lanka</a></li><li><a href="../blog/kandy-to-ella-train.html">Kandy to Ella train: route, stops and status</a></li></ul>
<p class="small">All routes start in Colombo, about 45 minutes from the airport, and end there too, except the Cultural Triangle route, which ends in Kandy. Last updated %%UPDATED%%</p>
</section>"""
    img = by["H-030"]["img"]
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "Sri Lanka itineraries", "itemListElement": [{"@type": "ListItem", "position": i, "url": BASE + r["url"], "name": r["title"]} for i, r in enumerate(R, 1)]}
    write("routes/index.html", layout("Sri Lanka Itinerary: 12 Ready-Made Routes, 3 to 21 Days", "Sri Lanka itineraries for 3, 5, 7, 10, 14 and 21 days, plus culture, hill country, coast, north, wildlife and adventure routes, with maps.", "routes/", body, 1, img, [il, cr_ld, faq_ld(faq)],
          card={"title": "Sri Lanka itineraries", "kicker": "Ready-made routes", "sub": "12 routes from 3 to 21 days, with maps", "color": "#1a56a0", "icon": ""}, head=HEAD))
    g["LMK"]["routes/"] = "routes/index.html"; pages.append(("routes/", img))
    # The old combined guide for 7, 10 and 14 days now lives here.
    u = BASE + "routes/"
    write("blog/sri-lanka-itinerary-7-10-14-days.html", f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Sri Lanka itineraries</title><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url={u}"></head><body><p>This guide has moved to <a href="{u}">Sri Lanka itineraries</a>.</p></body></html>')
