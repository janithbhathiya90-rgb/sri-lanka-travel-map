"""The next step near the top of a page (engagement report, 2027-01-01): nearby places on place pages, a map button on travel guides,
and links from the plan tables in the guides to our own pages. Hotel links stay apart, in their own "Where to stay" line."""
import html, re
from html import escape as e
import hotel_blocks

# ---------- place pages ----------
def top_near(p, near, pool, dist, n=4, far=15):
    """The closest places to show as cards: those with a photo within `far` km come first, and the closest others fill the row. near = [(place, km)]."""
    pics = sorted(((x, dist(p, x)) for x in pool if x["id"] != p["id"] and x.get("img")), key=lambda t: t[1])
    L = [t for t in pics if t[1] <= far][:n]
    have = {x["id"] for x, _ in L}
    return sorted(L + [t for t in near if t[0]["id"] not in have][:n - len(L)], key=lambda t: t[1])

def near_cards(L, icon, col, small, fmt_km):
    def one(x, d):
        pic = f'<img src="../{e(small(x["img"]))}" alt="" loading="lazy" decoding="async" width="180" height="120">' if x.get("img") else f'<span class="np" style="--c:{col[x["category"]]}">{icon(x["category"], 30)}</span>'
        return f'<a href="../place/{x["slug"]}.html">{pic}<b>{e(x["name"])}</b><small>{fmt_km(d)} away</small></a>'
    return f'<h2 class="nearh">Nearby places</h2>\n<div class="nearrow">{"".join(one(x, d) for x, d in L)}</div>' if L else ""

# ---------- travel guides ----------
# Guides that are one route: the places of each day, in the order of the day-by-day table, and the towns to sleep in.
ROUTE_GUIDES = {
 "sri-lanka-road-trip-itinerary": ([["B-003"], ["HE-012"], ["HE-001"], ["HE-019", "HE-018", "HE-013"], ["W-006", "HC-019"], ["H-005"], ["HC-015", "H-030"], ["W-011", "WL-002"], ["B-025"], ["HE-056"]],
    ["Negombo", "Sigiriya", "Kandy", "Nuwara Eliya", "Ella", "Udawalawe", "Mirissa"]),
 "best-places-for-solo-travellers-in-sri-lanka": ([["H-020"], ["HE-001"], ["HE-010"], ["HE-013"], ["HC-014"], ["H-030"], ["H-007"], ["B-024"], ["B-025"], ["HE-056"]],
    ["Sigiriya", "Polonnaruwa", "Kandy", "Ella", "Mirissa"]),
}
def map_button(slug, items, by):
    """Opens the map app with the places numbered (trips.js reads #route= and #places=)."""
    if slug in ROUTE_GUIDES:
        days = ROUTE_GUIDES[slug][0]
        for i in (i for d in days for i in d): assert i in by, f"{slug}: unknown place {i}"
        to, label = "route=" + "/".join(".".join(d) for d in days), "See this route on the map"
    elif len(items) >= 3 and slug != "best-restaurants-in-colombo": to, label = "places=" + ".".join(x["p"]["id"] for x in items), f"See these {len(items)} places on the map"
    else: return ""
    return f'<div class="btns"><a class="btn go" href="../#{to}">{label}</a></div>'

def stay_line(slug):
    if slug not in ROUTE_GUIDES: return ""
    L = " · ".join(f'<a {hotel_blocks.attrs(hotel_blocks.hotels(f"guide-{slug}"[:60], address=f"{t}, Sri Lanka"), "guide")}>{e(t)}</a>' for t in ROUTE_GUIDES[slug][1])
    return f'<p class="small"><b>Where to stay, hotel prices in:</b> {L}. Affiliate links through Stay22: if you book, we may earn a commission, at no extra cost to you. <a href="../terms.html#hotels">How this works</a></p>'

NAMES = {"Negombo": "B-003", "Negombo lagoon": "WS-013", "Weligama": "B-024", "Haputale": "HC-020", "Aluvihare": "HE-018", "Gadaladeniya": "HE-014", "Lankathilaka": "HE-015", "Embekke": "HE-016",
         "Pidurangala": "H-020", "Dodanduwa": "B-016", "Dalawella": "B-019", "Polhena": "B-027", "Bentota": "B-008", "Tangalle": "B-034", "Okanda": "B-045", "Kayankerni": "B-049", "Arisimale": "B-056",
         "Manalkadu": "B-060", "Mullaitivu": "B-062", "Marawila": "B-066", "Hanthana": "H-016", "Alagalla": "H-017", "Riverston": "H-012", "Meemure": "H-015", "Sembuwatta": "H-034", "Belihul Oya": "H-046",
         "Kitulgala": "H-047", "Pahanthudawa": "W-051", "Upper Diyaluma": "W-003", "St. Clair's": "W-008", "Devon": "W-007", "Devathura": "W-020", "Ramboda": "W-006", "Keerimalai": "H-052", "Yapahuwa": "HE-020",
         "Delft": "X-001", "Kelaniya temple": "HE-024", "Henarathgoda garden": "HC-016", "Hakgala garden": "HC-015", "Muthurajawela": "WL-022", "Star Fort": "HE-059", "Weherahena": "HE-033", "Dondra": "HE-034", "Lotus Tower": "X-034",
         "Mirissa": "blog/things-to-do-in-mirissa.html", "Ella": "blog/things-to-do-in-ella.html"}
SKIP = {"best-time-to-visit-sri-lanka", "best-restaurants-in-colombo"}   # tables about months and menus
def link_tables(slug, before, links, towns):
    """Links places and towns in the tables of a guide to our pages. links = name -> place, towns = name -> path of its town guide."""
    if slug in SKIP: return before
    T = {**{n: f'place/{p["slug"]}.html' for n, p in links.items()}, **towns}
    byid = {p["id"]: p for p in links.values()}
    for n, to in NAMES.items():
        if "/" in to: T[n] = to
        elif to in byid: T[n] = f'place/{byid[to]["slug"]}.html'
    T = {n: to for n, to in T.items() if to != f"blog/{slug}.html"}
    rx = re.compile(r"(?<![\w'])(" + "|".join(re.escape(n) for n in sorted(T, key=len, reverse=True)) + r")(?![\w])")
    town = {n for n in T if n in towns or n in ("Ella", "Mirissa", "Negombo", "Weligama", "Haputale", "Bentota", "Tangalle", "Kitulgala", "Mullaitivu")}
    def text(t):
        t = html.unescape(t)
        def one(m):
            # "Rawan Ella" is a waterfall and "Kandy Lake" a lake, not the town. "Mini" and "Little" places have their own names.
            if re.search(r"\b(Mini|Little|Upper) $", t[:m.start()]) or m[1] in town and (re.search(r"[A-Z][\w'.]+ $", t[:m.start()]) or re.match(r" [A-Z]", t[m.end():])): return m[0]
            return f"\0{m[1]}\1"
        return re.sub("\0(.*?)\1", lambda m: f'<a href="../{T[html.unescape(m[1])]}">{m[1]}</a>', e(rx.sub(one, t)))
    def cell(m): return m[0] if "<a " in m[0] else re.sub(r">([^<]+)<", lambda k: f">{text(k[1])}<", m[0])
    def table(m):
        if "From / to" in m[0]: return m[0]   # distances between towns
        return re.sub(r"<td>.*?</td>", cell, m[0], flags=re.S)
    out = re.sub(r"<table.*?</table>", table, before, flags=re.S)
    line = stay_line(slug)
    return out.replace("</table></div>", "</table></div>" + line, 1) if line else out
