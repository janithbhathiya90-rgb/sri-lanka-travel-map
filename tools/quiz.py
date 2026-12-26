"""The "find your perfect Sri Lanka trip" quiz: page text and the data file it reads.
build() writes trip-quiz/index.html and trip-quiz/data.json; the page logic is in assets/quiz.js.
The itineraries are put together in tools/quiz_plans.py from routes.json (the ready-made travel routes)."""
import json, os
from quiz_plans import expand, TILT
from title_case import title

HEAD = '<link rel="stylesheet" href="../assets/quiz.css">\n'
PHOTOS = {"beach": "B-025", "mountains": "H-006", "wildlife": "WL-002", "culture": "HE-001", "adventure": "H-007", "relax": "B-017"}

# Recommended destinations: id -> (interests, style, good for, budget fit)
# interests: b beach, m mountains, w wildlife, c culture (first letter = main one)
# style: a adventure, r relaxing, ar both. good for: s alone, f friends, k family. budget fit: b budget, l luxury, bl both.
PICKS = {
 "B-025": ("bw", "r", "sfk", "bl"), "B-017": ("b", "r", "sfk", "bl"), "B-024": ("b", "a", "sf", "b"),
 "B-014": ("bw", "ar", "sfk", "b"), "B-008": ("b", "ar", "fk", "l"), "B-040": ("b", "a", "sf", "b"),
 "B-052": ("b", "r", "fk", "bl"), "B-046": ("b", "r", "k", "l"), "WS-009": ("bw", "a", "fk", "bl"),
 "B-063": ("b", "a", "sf", "bl"), "B-019": ("b", "r", "sfk", "bl"), "B-018": ("b", "ar", "sf", "b"),
 "B-032": ("b", "r", "k", "l"), "B-057": ("b", "r", "k", "b"),
 "H-006": ("m", "ar", "sfk", "b"), "H-007": ("m", "a", "sf", "b"), "H-008": ("m", "ar", "sfk", "bl"),
 "H-030": ("mc", "r", "sfk", "b"), "W-002": ("m", "a", "sf", "b"), "W-003": ("m", "a", "sf", "b"),
 "H-011": ("m", "ar", "fk", "b"), "H-012": ("m", "ar", "fk", "b"), "H-015": ("mc", "a", "f", "b"),
 "H-019": ("m", "a", "sf", "b"), "HC-019": ("m", "r", "fk", "l"), "HC-020": ("m", "r", "s", "bl"),
 "HC-007": ("m", "r", "sfk", "l"), "HC-015": ("m", "r", "k", "bl"), "W-006": ("m", "r", "k", "bl"),
 "W-011": ("m", "ar", "sfk", "b"), "WL-014": ("mw", "a", "sfk", "bl"), "C-007": ("m", "a", "f", "b"),
 "WL-001": ("w", "a", "sfk", "l"), "WL-002": ("w", "ar", "fk", "bl"), "WL-004": ("w", "ar", "fk", "bl"),
 "WL-005": ("w", "ar", "sfk", "b"), "WL-007": ("w", "a", "sf", "l"), "WL-009": ("w", "r", "sk", "b"),
 "WL-011": ("w", "a", "f", "b"), "WL-013": ("w", "a", "f", "b"), "C-005": ("mw", "a", "f", "b"),
 "HE-001": ("c", "a", "sfk", "bl"), "H-020": ("cm", "a", "sf", "b"), "HE-012": ("c", "r", "sfk", "bl"),
 "HE-010": ("c", "ar", "sfk", "bl"), "HE-013": ("c", "r", "sfk", "bl"), "HE-056": ("cb", "r", "sfk", "l"),
 "HE-004": ("c", "r", "sfk", "b"), "HE-008": ("c", "a", "sfk", "b"), "HE-058": ("c", "r", "sf", "b"),
 "HE-057": ("cb", "r", "fk", "b"), "HE-020": ("c", "a", "sf", "b"), "H-022": ("cm", "a", "sf", "b"),
 "HE-009": ("c", "r", "s", "b"), "HE-007": ("c", "r", "sk", "b"),
}

FAQ = [
 ("How does the Sri Lanka trip quiz work?", "You answer five questions: what you want to see, your pace, your budget, who you are travelling with and how many days you have. The quiz then picks destinations from our map and puts together a day-by-day itinerary, using days from our ready-made routes."),
 ("Is the quiz free?", "Yes. It is free, and you do not need an account to see your result."),
 ("How many days do you need in Sri Lanka?", "Seven days is enough for one or two regions, such as the Cultural Triangle and the hill country. With 10 to 14 days you can add a safari and the coast. With 3 to 5 days, stay in one region, because roads are slow."),
 ("Can I change my answers?", "Yes. Tap any answer at the top of your result to change just that one, and your trip updates straight away."),
]

def build(g):
    P, by, e, write, layout = g["P"], g["by"], g["e"], g["write"], g["layout"]
    BASE, SITE = g["BASE"], g["SITE"]
    routes = json.load(open("routes.json", encoding="utf-8"))
    routes = routes if isinstance(routes, list) else routes["routes"]
    days, plans = expand(routes, by)
    used = {d["r"] for d in days.values() if "r" in d}
    days = {k: {**d, "t": title(d["t"])} for k, d in days.items()}
    ids = sorted({s for d in days.values() for s in d["s"]} | {i for i in PICKS if i in by})
    missing = [i for i in PICKS if i not in by or not by[i].get("img")]
    if missing: raise SystemExit(f"quiz: recommended places without a page or photo: {missing}")
    data = {"places": {i: {"n": by[i]["name"], "s": by[i]["slug"], "d": by[i]["district"], **({"i": by[i]["img"]} if by[i].get("img") else {})} for i in ids},
            "picks": PICKS, "days": days, "plans": plans, "tilt": TILT,
            "routes": {r["slug"]: {"t": title(r.get("h1") or r["title"]), "n": r["days"], "season": r["notes"]["season"]} for r in routes if r["slug"] in used},
            "save": os.path.exists("trips.js")}  # the Save button needs the map app's My trips to accept #trip= links
    os.makedirs("trip-quiz", exist_ok=True)
    txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    open("trip-quiz/data.json", "w", encoding="utf-8").write(txt)
    ver = lambda t: g["hashlib"].sha1(t.encode()).hexdigest()[:8]
    js = ver(open("assets/quiz.js", encoding="utf-8").read())
    cr_html, cr_ld = g["crumbs"]([("Trip quiz", None)], 1)
    photos = {k: by[i]["img"] for k, i in PHOTOS.items()}
    body = f"""<section class="wrap quizpage">
{cr_html}
<h1>Find your perfect Sri Lanka trip</h1>
<p class="lead" id="qlead">Answer five quick questions and get places to visit and a ready-made, day-by-day itinerary.</p>
<div id="quiz" class="quiz" data-src="data.json?v={ver(txt)}" data-photos="{e(json.dumps(photos))}"><noscript><p class="note">The quiz needs JavaScript. You can still browse our <a href="../routes/">ready-made routes</a> and <a href="../explore/">all places</a>.</p></noscript></div>
<div id="qabout"><h2>Questions about the quiz</h2>
{g["faq_html"](FAQ)}
<p>Prefer to choose for yourself? See all our <a href="../routes/">ready-made travel routes</a>, check <a href="../months/">where to go this month</a> or <a href="../">open the map</a>.</p></div>
</section>
<script src="../assets/quiz.js?v={js}" defer></script>"""
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Find your perfect Sri Lanka trip quiz", "url": BASE + "trip-quiz/", "applicationCategory": "TravelApplication",
           "operatingSystem": "Any", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "LKR"}, "publisher": {"@id": BASE + "#org"}}
    img = by["H-006"]["img"]
    write("trip-quiz/index.html", layout("Sri Lanka Trip Quiz: Find Your Perfect Itinerary", "Take our free five-question quiz to find your perfect Sri Lanka trip. Get places to visit and a day-by-day itinerary for 3 to 21 days, on any budget.",
        "trip-quiz/", body, 1, img, [app, cr_ld, g["faq_ld"](FAQ)], card={"title": "Find your perfect Sri Lanka trip", "kicker": "5-question quiz", "sub": "Places to visit and a ready-made itinerary", "color": "#c8452a", "icon": ""}, head=HEAD))
    g["LMK"]["trip-quiz/"] = "trip-quiz/index.html"; g["pages"].append(("trip-quiz/", img))
