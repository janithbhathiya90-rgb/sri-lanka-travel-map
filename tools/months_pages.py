"""Builds the "where to go this month" pages (months/).
Called from build_pages.py with its helpers in `g`. Content lives in months_data.py."""
import json, os, re, shutil
from months_data import *
from planner_data import EVENTS, WEEKENDS, TRIPS
from town_weather import TOWN_WEATHER, SOURCE_URL

MN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_M = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
RANGE = re.compile(_M + r"\s+to\s+(?:mid-)?" + _M)

def season(text):
    """Months (1-12) named as the best time. Reads only the first sentence, up to any ';', so "Rough May to Sep." never counts.
    Year-round places return an empty set: they are fine now, but not special to the month."""
    t = re.split(r";|\.(?:\s|$)", text or "")[0]
    out = set()
    for a, b in RANGE.findall(t):
        i, j = MN.index(a), MN.index(b)
        while True:
            out.add(i + 1)
            if i == j: break
            i = (i + 1) % 12
    return out

EMONTH = {n: i + 1 for i, n in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}
def event_months(x):
    ms = [EMONTH[w] for w in re.findall(r"[A-Z][a-z]+", x[1]) if w in EMONTH] or [EMONTH[x[0]]]
    if len(ms) == 1: return set(ms)
    a, b = ms[0], ms[-1]
    return set(range(a, b + 1)) if a <= b else set(range(a, 13)) | set(range(1, b + 1))

FULL = {m["name"] for m in MONTHS}
def build(g):
    e, card, crumbs, faq_html, faq_ld, layout, write, fit_title, trim, pages, img_size, photo_caption, thin, BASE, SITE, SHARE = (g[k] for k in
        ("e", "card", "crumbs", "faq_html", "faq_ld", "layout", "write", "fit_title", "trim", "pages", "img_size", "photo_caption", "thin", "BASE", "SITE", "SHARE"))
    P, by, CATS, LABEL = g["P"], g["by"], g["CATS"], g["LABEL"]
    HEAD = '<link rel="stylesheet" href="../assets/planner.css"><link rel="stylesheet" href="../assets/months.css">\n'
    shutil.rmtree("months", ignore_errors=True); os.makedirs("months")
    SEAS = {p["id"]: season(p["best_time"]) for p in P}
    keys = ["sw", "hills", "dry", "east"]
    def cell(v): return f'<td class="v v{v}">{WORD[v]}</td>'

    for i, m in enumerate(MONTHS):
        n = i + 1; nm = m["name"]; low = nm.lower()
        cr_html, cr_ld = crumbs([("Where to go by month", "months/"), (nm, None)], 1)
        cov = next(by[x] for x, _ in m["picks"] if by[x].get("img"))
        for x, _ in m["picks"]:
            if thin(by[x]): print(f"months {nm}: {by[x]['name']} has no real details yet")
        sz = img_size(cov["img"]) or (500, 375)
        rows = "".join(f'<tr><th scope="row">{CLIMATE[k][0]}<small>{CLIMATE[k][1]}</small></th>{cell(VERDICT[n][j])}<td>{CLIMATE[k][2][i]:.0f}°C<small>night {CLIMATE[k][3][i]:.0f}°C</small></td><td>{CLIMATE[k][4][i]:.0f} mm<small>{CLIMATE[k][5][i]:.0f} rainy days</small></td></tr>' for j, k in enumerate(keys))
        r0 = lambda v: int(v + .5)
        towns = "".join(f'<tr><th scope="row"><a href="../weather/{w["slug"]}.html">{e(w["town"])}</a></th><td>{r0(w["hi"][i])}°C</td><td>{r0(w["lo"][i])}°C</td><td>{r0(w["mm"][i])} mm</td><td>{r0(w["wet"][i])}</td></tr>' for w in sorted(TOWN_WEATHER, key=lambda w: w["mm"][i]))
        inn = [p for p in P if n in SEAS[p["id"]] and not thin(p)]
        used = {x for x, _ in m["picks"]}
        groups = []
        for c, _ in CATS:
            L = sorted((p for p in inn if p["category"] == c and p["id"] not in used), key=lambda p: (not p.get("img"), bool(p["needs_check"]), p["name"]))
            if len(L) < 3: continue
            top = [p for p in L if p.get("img")] or L
            k = (i * 5) % len(top); top = (top[k:] + top[:k])[:6]          # a different start each month, so the pages do not repeat each other
            if len(top) < 3: top = L[:6]
            total = sum(1 for p in P if p["category"] == c and n in SEAS[p["id"]])
            groups.append((c, total, top))
        evs = [x for x in EVENTS if n in event_months(x)]
        wks = [w for w in WEEKENDS if int(w["start"][5:7]) == n]
        when = lambda w: f"{int(w['start'][8:])} to {int(w['end'][8:])} {nm}"
        good = [CLIMATE[k][0] for j, k in enumerate(keys) if VERDICT[n][j] >= 3]
        best = max(range(4), key=lambda j: VERDICT[n][j]); wet = max(range(4), key=lambda j: CLIMATE[keys[j]][4][i]); dry = min(range(4), key=lambda j: CLIMATE[keys[j]][4][i])
        lc = lambda s: s if s.startswith("Cultural") else s[:1].lower() + s[1:]
        faq = [(f"Is {nm} a good time to visit Sri Lanka?", (f"Yes, for the {' and the '.join(lc(x) for x in good) if len(good) < 3 else ', the '.join(lc(x) for x in good[:-1]) + ' and the ' + lc(good[-1])}. " if good else "It is one of the harder months, but short trips still work. ") + m["quick"]),
               (f"What is the weather like in Sri Lanka in {nm}?", f"It depends on the region. Average rain ranges from {CLIMATE[keys[dry]][4][i]:.0f} mm at {CLIMATE[keys[dry]][1]} to {CLIMATE[keys[wet]][4][i]:.0f} mm at {CLIMATE[keys[wet]][1]}. Days reach about {CLIMATE['sw'][2][i]:.0f}°C on the south coast and {CLIMATE['hills'][2][i]:.0f}°C in Nuwara Eliya, where nights drop to about {CLIMATE['hills'][3][i]:.0f}°C."),
               (f"Where should I not go in {nm}?", m["avoid"]),
               (f"Are there long weekends in {nm} 2027?", ("Yes: " + " and ".join(f"{when(w)} ({w['name']})" for w in wks) + ".") if wks else f"No three-day weekend falls in {nm} 2027. See our long weekend planner for days worth taking as leave.")]
        prv, nxt = MONTHS[i - 1]["name"], MONTHS[(i + 1) % 12]["name"]
        body = f"""<article class="wrap post plan">
{cr_html}
<h1>Where to go in Sri Lanka in {nm}</h1>
<figure class="hero"><img src="../{e(cov["img"])}" alt="{e(cov["name"])}, {e(cov["district"])} District, Sri Lanka" width="{sz[0]}" height="{sz[1]}" fetchpriority="high"><figcaption><a href="{e(cov["photo_page"])}" rel="noopener">{e(cov["name"])}. {e(photo_caption(cov))}</a></figcaption></figure>
<div class="quick"><strong>Quick answer</strong><p>{e(m["quick"])}</p></div>
<div class="btns"><a class="btn go" href="../">Open the map</a>{SHARE}</div>
<p class="lead">{e(m["intro"])}</p>
<h2>Weather in {nm}, region by region</h2>
<div class="tblwrap"><table class="tbl clim"><caption>{nm} averages, 1991 to 2020</caption><thead><tr><th scope="col">Region</th><th scope="col">For a trip</th><th scope="col">Day</th><th scope="col">Rain</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>{nm} weather in {len(TOWN_WEATHER)} towns, driest first</h3>
<div class="tblwrap"><table class="tbl wtbl"><thead><tr><th scope="col">Town</th><th scope="col">Day</th><th scope="col">Night</th><th scope="col">Rain</th><th scope="col">Rainy days</th></tr></thead><tbody>{towns}</tbody></table></div>
<p class="small">Tap a town for its live weather and 5-day forecast. Averages: <a href="{SOURCE_URL}" rel="noopener">WMO climate normals 1991 to 2020</a>. Ella uses the Bandarawela station.</p>
<h2>Six places at their best in {nm}</h2>
<div class="mpicks">{''.join(f'<div>{card(by[x], 1)}<p>{e(why)}</p></div>' for x, why in m["picks"])}</div>
%%BOOK%%
<h2>What to leave for another month</h2><p>{e(m["avoid"])}</p>
{f'<h2>Festivals and seasons in {nm} 2027</h2><ul class="more">' + ''.join(f'<li><b>{e(x[2])}</b>, {e(x[1] if x[1].split()[0] in FULL else x[1][:1].lower() + x[1][1:])}: {e(x[3])}{"" if x[4] == "ok" else " (expected, not announced)"}</li>' for x in evs) + '</ul><p><a href="../events/">All festivals and events in 2027</a></p>' if evs else ''}
<h2>Crowds and long weekends</h2><p>{e(m["crowd"])}</p>
{'<ul class="more">' + ''.join(f'<li><a href="../long-weekends/{w["slug"]}.html">{e(w["name"])}, {when(w)}</a>: {e(", ".join(TRIPS[k]["title"] for k, _ in w["trips"][:2]))} and two more trip ideas</li>' for w in wks) + '</ul>' if wks else ''}
<h2>What to pack</h2><p>{e(m["pack"])}</p>
<h2>More places in season in {nm}</h2>
{''.join(f'<h3>{e(c)} <small>({t} in season)</small></h3><div class="grid">{"".join(card(p, 1) for p in L)}</div>' for c, t, L in groups)}
<h2>Questions about {nm}</h2>
{faq_html(faq)}
<nav class="pn" aria-label="Other months"><a href="{prv.lower()}.html"><small>Before</small>{prv}</a><a href="{nxt.lower()}.html"><small>Next</small>{nxt}</a></nav>
<p>Other months: {' · '.join(f'<a href="{x["name"].lower()}.html">{x["name"]}</a>' for x in MONTHS if x["name"] != nm)}</p>
<p><a href="./">All months compared</a> · <a href="../blog/best-time-to-visit-sri-lanka.html">Best time to visit Sri Lanka</a></p>
<p class="small">Averages for {', '.join(f'<a href="{u}" rel="noopener">{t}</a>' for t, u in CLIMATE_PAGES)} from the climate tables on Wikipedia (CC BY-SA). The "for a trip" rating is ours. Weather varies from year to year, so check the forecast. Last updated %%UPDATED%%</p>
</article>"""
        path = f"months/{low}.html"
        art = {"@context": "https://schema.org", "@type": "Article", "headline": f"Where to go in Sri Lanka in {nm}", "description": trim(m["quick"]), "datePublished": "2026-12-25", "dateModified": "%%UPDATED%%",
               "author": {"@type": "Organization", "name": f"{SITE} team", "url": BASE + "about.html"}, "publisher": g["ORG"], "mainEntityOfPage": BASE + path, "image": BASE + cov["img"], "inLanguage": "en"}
        write(path, layout(fit_title(f"Sri Lanka in {nm}: Weather, Where to Go and Events"), trim(f"Sri Lanka in {nm}: weather by region, six places at their best, festivals and long weekends in 2027, and what to leave for another month."), path, body, 1, cov["img"], [art, cr_ld, faq_ld(faq)], "article",
            card={"title": f"Where to go in Sri Lanka in {nm}", "kicker": "Month guide", "sub": "Weather, places in season and events", "color": "#1a56a0", "icon": ""}, head=HEAD))
        pages.append((path, cov["img"]))

    # ---------- all months compared ----------
    cr_html, cr_ld = crumbs([("Where to go by month", None)], 1)
    grid = "".join(f'<tr><th scope="row"><a href="{m["name"].lower()}.html">{m["name"]}</a></th>{"".join(cell(v) for v in VERDICT[i + 1])}</tr>' for i, m in enumerate(MONTHS))
    faq = [("What is the best month to visit Sri Lanka?", "February. It is dry on the south and west coasts, in the hills and in the Cultural Triangle at the same time, and the east coast is improving."),
           ("What is the worst month to visit Sri Lanka?", "October and November are the hardest, with heavy rain in most regions. Short trips to towns, forts and temples still work, and prices are low."),
           ("Which month is best for beaches?", "December to March for the south and west coasts, and May to August for the east coast.")]
    body = f"""<section class="wrap plan">
{cr_html}
<h1>Where to go in Sri Lanka, month by month</h1>
<p class="lead">Somewhere in Sri Lanka is always in season. Pick your month to see the weather in each region, the places at their best and the festivals of 2027.</p>
<nav class="mgrid" aria-label="Months">{''.join(f'<a href="{m["name"].lower()}.html" data-m="{i + 1}"><b>{m["name"]}</b><small>{e(re.split(r"[.,]", m["quick"])[0])}</small></a>' for i, m in enumerate(MONTHS))}</nav>
<h2>All months compared</h2>
<div class="tblwrap"><table class="tbl clim hub"><caption>How good each region is for a trip</caption><thead><tr><th scope="col">Month</th>{''.join(f'<th scope="col">{CLIMATE[k][0]}</th>' for k in keys)}</tr></thead><tbody>{grid}</tbody></table></div>
<p>The ratings are our own, based on 30-year rain averages and the sea conditions of each coast. For the reasons behind them, read our guide to the <a href="../blog/best-time-to-visit-sri-lanka.html">best time to visit Sri Lanka</a>, or plan around the <a href="../long-weekends/">long weekends of 2027</a>.</p>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p>
</section>
<script>(function(){{var m=new Date(Date.now()+330*6e4).getUTCMonth()+1,a=document.querySelector('[data-m="'+m+'"]');if(a)a.className="now"}})()</script>"""
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "Where to go in Sri Lanka by month", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}months/{m['name'].lower()}.html", "name": f"Sri Lanka in {m['name']}"} for i, m in enumerate(MONTHS)]}
    img = by["B-025"]["img"]
    write("months/index.html", layout("Where to Go in Sri Lanka by Month: 12 Month Guides", "Where to go in Sri Lanka each month: weather by region, places in season, festivals and long weekends for January to December 2027.", "months/", body, 1, img, [il, cr_ld, faq_ld(faq)],
        card={"title": "Where to go in Sri Lanka, month by month", "kicker": "Month guides", "sub": "Weather, places in season and events", "color": "#1a56a0", "icon": ""}, head=HEAD))
    g["LMK"]["months/"] = "months/index.html"; pages.append(("months/", img))
