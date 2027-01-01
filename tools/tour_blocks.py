"""The yellow "tours you can book" box (Viator affiliate links) and the rules for which tours a page shows. Data: tours_data.py.
Only for pages with real writing of their own: thin pages full of affiliate links are what Google calls low value."""
from html import escape as e
from title_case import title
from tours_data import TOURS, WHERE, SEASON, SEA, GUIDES, ROUTE_TOURS, ALL_TOURS, PHOTOS, link, photo

T = [dict(slug=s, title=t, where=w, time=d, path=p, code=p.rsplit("-", 1)[1], ll=WHERE[w][:2], district=WHERE[w][2], places=WHERE[w][3],
          season=SEASON.get(w) if s in SEA else None) for s, L in TOURS.items() for t, w, d, p in L]
CODE = {t["code"]: t for t in T}
assert len(CODE) == len(T) and set(CODE) == set(PHOTOS)

def attrs(path, code, campaign):
    """rel="sponsored" tells search engines that the link is paid. The click is counted as tour_click."""
    return (f'href="{e(link(path, campaign))}" rel="sponsored nofollow noopener" target="_blank" data-tour="{e(code)}" '
            f"""onclick="window.dataLayer&amp;&amp;dataLayer.push({{event:'tour_click',tour:'{code}',page:location.pathname}})\"""")

def pic(code, few):
    """Square on phones and in boxes of one or two tours, wide above the text otherwise. A photo that fails to load is taken out."""
    wide = "" if few else f'<source media="(min-width:761px)" srcset="{photo(code, "360x240")} 1x, {photo(code, "540x360")} 2x" width="360" height="240">'
    return f'<picture>{wide}<img src="{photo(code, "200x200")}" alt="" width="200" height="200" loading="lazy" decoding="async" onerror="this.parentNode.remove()"></picture>'

def rows(tours, campaign, notes=None, small=False):
    def row(t):
        sub = " · ".join(x for x in ((notes or {}).get(t["code"]), t["where"], t["time"], f'best {t["season"]}' if t["season"] else None) if x)
        return f'<a class="tour" {attrs(t["path"], t["code"], campaign)}>{pic(t["code"], small or len(tours) < 3)}<span class="tx"><b>{e(title(t["title"]))}</b><small>{e(sub)}</small><span class="tgo">Check Price</span></span></a>'
    if small: return "".join(row(t) for t in tours)
    return f'<ul class="tours n{len(tours)}">{"".join(f"<li>{row(t)}</li>" for t in tours)}</ul>'

def box(heading, tours, campaign, up, notes=None, all_link=False, tag="h2"):
    """notes: text per product code shown before the place, such as the day of a route."""
    if not tours and not all_link: return ""
    more = f'<a class="tour tall" {attrs(ALL_TOURS, "all", campaign)}><span><b>All Sri Lanka Tours on Viator</b><small>Search by place and date</small></span><span class="tgo">See Tours</span></a>' if all_link else ""
    return (f'<section class="tourbox" id="tours"><{tag}>{e(heading)}</{tag}>'
            f'<p class="affnote">Affiliate links to Viator: if you book, we may earn a commission, at no extra cost to you. <a href="{up}terms.html#tours">How this works</a></p>'
            + (rows(tours, campaign, notes) if tours else "") + more
            + f'<p class="affnote">We have not taken these tours ourselves. Read the recent reviews and the cancellation terms before you pay.{" Photos: the tour operators, through Viator." if tours else ""}</p></section>')

def vary(tours, limit):
    """At most one tour per activity first, so a page does not show three cooking classes."""
    first, rest, seen = [], [], set()
    for t in tours:
        (rest if t["slug"] in seen else first).append(t); seen.add(t["slug"])
    return first[:limit]

def for_place(p, km, campaign):
    L = [(0 if p["id"] in t["places"] else km(p["lat"], p["lon"], *t["ll"]), t) for t in T if "course" not in t["title"]]
    L = [t for d, t in sorted(((d, t) for d, t in L if d <= 12), key=lambda x: x[0])]
    return box("Tours near here", vary(L, 2), campaign, "../")

def app_data():
    """For the place panel of the map app (VT in index.html), which picks tours the way for_place() does."""
    return [[title(t["title"]), t["where"], t["time"], t["season"] or "", t["path"], t["code"], t["slug"], *t["ll"], sorted(t["places"])] for t in T if "course" not in t["title"]]

def for_district(d, town, campaign):
    return box(f"Tours around {town}", vary([t for t in T if t["district"] == d], 4), campaign, "../")

def for_guide(slug):
    if slug not in GUIDES: return ""
    h, codes = GUIDES[slug]
    return box(h, [CODE[c] for c in codes], f"guide-{slug}"[:60], "../")

def for_route(r):
    L = ROUTE_TOURS[r["slug"]]
    assert all(1 <= d <= r["days"] for d, _ in L), r["slug"]
    return box("Tours to book for this route", [CODE[c] for _, c in L], f'route-{r["slug"]}'[:60], "../", {c: f"Day {d}" for d, c in L})
