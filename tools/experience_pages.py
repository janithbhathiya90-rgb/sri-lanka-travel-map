"""Builds /experiences/ (things to do): a hub and one page per activity in experiences_data.py.
Called from build_pages.py with its helpers in `g`. Also gives place pages, district pages, category pages and the map app their
"Things to do nearby" links."""
import json, os
from title_case import title
from urllib.parse import quote
from experiences_data import ACT, PHOTOS, CHECKED, ALL
from practical_pages import nice, stale
from tours_data import TOURS, ALL_TOURS, link as viator

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
POT = '<svg viewBox="0 0 24 24" width="60" height="60" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 11h16v4a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM2 11h20M9 7c0-1.500 1.500-1.500 1.500-3M13.500 7c0-1.500 1.500-1.500 1.500-3"/></svg>'
BY = {a["slug"]: a for a in ACT}

def mtext(m):
    """(11, 12, 1, 2) -> 'Nov to Feb'."""
    if len(m) == 12: return "Any month"
    s = set(m); runs = []
    for x in sorted(s):
        if (x - 2) % 12 + 1 in s: continue
        y = x
        while y % 12 + 1 in s: y = y % 12 + 1
        runs.append(MON[x-1] if x == y else f"{MON[x-1]} to {MON[y-1]}")
    return " and ".join(runs)
def months_of(a): return {m for s in a["spots"] for m in s["m"]}
def spot_ll(s, by): return s.get("ll") or (by[s["p"]]["lat"], by[s["p"]]["lon"])
def share_grid(a, by):
    """An activity with no photo of its own shows four of its places on the share card."""
    P = [by[i]["img"] for i in (s.get("img") or s.get("p") for s in a["spots"]) if i in by and by[i].get("img")]
    return {"grid": P[:4]} if not a.get("cover") and len(P) >= 4 else {}
def spot_name(s, by): return s.get("name") or by[s["p"]]["name"]

def nearby(lat, lon, by, km, limit=4):
    """[(activity, spot, km)]: the closest spot of each activity within its radius, nearest first."""
    out = []
    for a in ACT:
        s, d = min(((s, km(lat, lon, *spot_ll(s, by))) for s in a["spots"]), key=lambda t: t[1])
        if d <= a["radius"]: out.append((a, s, d))
    return sorted(out, key=lambda t: t[2])[:limit]

def link(g, a, sub, up):
    """Small card that links to an activity page."""
    e = g["e"]
    return f'<a class="xp" href="{up}experiences/{a["slug"]}.html" style="--c:{a["color"]}"><i>{g["icon"](a.get("ico", a["cat"]), 20)}</i><span><b>{e(a["name"])}</b><small>{e(sub)}</small></span></a>'

NOTE = '<p class="affnote">These are affiliate links to Viator. If you book through one, we may earn a commission, at no extra cost to you. <a href="../terms.html#tours">How this works</a></p>'
def tour_block(g, a):
    """Tours on Viator for one activity. rel="sponsored" tells search engines that these are paid links."""
    e = g["e"]
    L = "".join(f'<li><a class="tour" href="{e(viator(p, a["slug"]))}" rel="sponsored nofollow noopener" target="_blank" data-tour="{e(p.rsplit("-", 1)[1])}"><span><b>{e(title(t))}</b><small>{e(w)} · {e(d)}</small></span><span class="tgo">See on Viator</span></a></li>' for t, w, d, p in TOURS.get(a["slug"], []))
    return f"""<h2 id="tours">Tours you can book</h2>
{NOTE}
<ul class="tours">{L}</ul>
<p class="small">We have not taken these tours ourselves. Before you pay, read the recent reviews on Viator and check the price, what is included and the cancellation terms.</p>""" if L else ""

def place_block(g, p):
    L = nearby(p["lat"], p["lon"], g["by"], g["km"])
    if not L: return ""
    def sub(a, s, d):
        where = "Here" if s.get("p") == p["id"] or d < .3 else f'{spot_name(s, g["by"])}, {g["fmt_km"](d)}'
        return f'{where} · {mtext(s["m"])}'
    return ('<h2>Things to do nearby</h2><div class="xps">' + "".join(link(g, a, sub(a, s, d), "../") for a, s, d in L)
            + '</div><p class="small">Distances are straight lines. <a href="../experiences/">All things to do in Sri Lanka</a></p>')

def district_block(g, d):
    by = g["by"]; near = {p["nearest_town"] for p in by.values() if p["district"] == d}
    L = []
    for a in ACT:
        S = [s for s in a["spots"] if (s.get("p") and by[s["p"]]["district"] == d) or (not s.get("p") and (s["near"] == d or s["near"] in near))]
        if S: L.append((a, S))
    if not L: return ""
    return (f'<h2>Things to do in {g["e"](d)}</h2><div class="xps">' + "".join(link(g, a, f'{", ".join(spot_name(s, by) for s in S[:2])} · {mtext(sorted({m for s in S for m in s["m"]}))}', "../") for a, S in L) + '</div>')

def category_block(g, c):
    L = [a for a in ACT if a["cat"] == c]
    return f'<h2>Things to do</h2><div class="xps">{"".join(link(g, a, a["short"], "../") for a in L)}</div>' if L else ""

def app_data(g):
    """For the place panel of the map app: [slug, name, colour, category or icon name, radius, [[lat, lon, name, months, place id], ...]]."""
    by = g["by"]
    return [[a["slug"], a["name"], a["color"], a.get("ico", a["cat"]), a["radius"], [[round(x, 4) for x in spot_ll(s, by)] + [spot_name(s, by), mtext(s["m"]), s.get("p", "")] for s in a["spots"]]] for a in ACT]

def build(g):
    e, by, crumbs, faq_html, faq_ld = (g[k] for k in ("e", "by", "crumbs", "faq_html", "faq_ld"))
    layout, write, pages, linkify, thin = (g[k] for k in ("layout", "write", "pages", "linkify", "thin"))
    img_size, photo_caption, BASE, SITE, SHARE, PBY = (g[k] for k in ("img_size", "photo_caption", "BASE", "SITE", "SHARE", "PBY"))
    HEAD = '<link rel="stylesheet" href="../assets/experiences.css">\n'
    JS = '<script defer src="../assets/experiences.js"></script>'
    os.makedirs("experiences", exist_ok=True)
    for f in os.listdir("experiences"):
        if f.endswith(".html"): os.remove(f"experiences/{f}")

    def photo(k):
        """(file, page, caption, alt) for a place id or a key in PHOTOS."""
        if not k: return None, None, "", ""
        if k in PHOTOS:
            x = PHOTOS[k]; return x["img"], x["page"], f'Photo: {x["credit"]} ({x["license"]}), Wikimedia Commons', x["alt"]
        p = by[k]; return p["img"], p["photo_page"], photo_caption(p), f'{p["name"]}, {p["district"]} District, Sri Lanka'
    def bar(months, label):
        return (f'<ol class="mbar" aria-label="{e(label)}: {e(mtext(sorted(months)))}">' + "".join(f'<li data-m="{i}"{" class=y" if i in months else ""} aria-hidden="true">{n[0]}</li>' for i, n in enumerate(MON, 1)) + '</ol>')
    def spot(s):
        p = by.get(s.get("p")); nm = spot_name(s, by); la, lo = spot_ll(s, by)
        dest = f"{la},{lo}" if p else quote(s.get("find") or f"{nm}, Sri Lanka")
        k = s["img"] if "img" in s else (p["id"] if p and p.get("img") else None)
        th = f'<img class="sph" src="../{e(photo(k)[0])}" alt="" loading="lazy" decoding="async" width="150" height="112">' if k else f'<span class="sph np">{g["icon"](a.get("ico", a["cat"]), 34)}</span>'
        href = f'../place/{p["slug"]}.html' if p else f'../{s["href"]}' if s.get("href") else None
        ttl = f'<a href="{href}">{e(nm)}</a>' if href else e(nm)
        more = f'<a href="../#{p["id"]}">Show on map</a>' if p else ""
        return (f'<li class="spot" id="{g["slug"](nm)}">{th}<div><h3>{ttl}</h3><p class="smeta">{e(s["lvl"])} · {e(s["near"])}</p><p>{e(s["t"])}</p>'
                f'<div class="srow">{bar(s["m"], "Good months at " + nm)}<b class="smon">{e(mtext(s["m"]))}</b></div>'
                f'<p class="links">{more}<a href="https://www.google.com/maps/dir/?api=1&amp;destination={dest}" rel="noopener">Directions</a></p></div></li>')
    def acard(a, sub=None):
        im = photo(a["cover"])[0]; first = a is ACT[0]; ms = months_of(a)
        spots = json.dumps([[spot_name(s, by), list(s["m"])] for s in a["spots"]], ensure_ascii=False)
        pic = f'<img src="../{e(im)}" alt=""{"" if first else " loading=\"lazy\""} decoding="async" width="500" height="375">' if im else f'<span class="aph" style="--c:{a["color"]}">{POT}</span>'
        return (f'<a class="acard" href="{a["slug"]}.html" data-spots="{e(spots)}">{pic}<span class="atx"><b>{e(a["name"])}</b><small>{e(sub or a["short"])}</small>'
                f'<small class="when">{e("Any month" if len(ms) == 12 and all(len(s["m"]) == 12 for s in a["spots"]) else "Somewhere in season all year" if len(ms) == 12 else "In season " + mtext(sorted(ms)))}</small></span></a>')

    for a in ACT:
        slug = a["slug"]; path = f"experiences/{slug}.html"
        for s in a["spots"]:
            if s.get("p") and s["p"] not in by: raise SystemExit(f"{slug}: unknown place {s['p']}")
        im, pg, cap, alt = photo(a["cover"]); sz = (img_size(im) if im else None) or (500, 375)
        hero = f'<figure class="hero"><img src="../{e(im)}" alt="{e(alt)}" width="{sz[0]}" height="{sz[1]}" fetchpriority="high"><figcaption><a href="{e(pg)}" rel="noopener">{e(cap)}</a></figcaption></figure>' if im else ""
        cr_html, cr_ld = crumbs([("Things to do", "experiences/"), (a["name"], None)], 1)
        ul = lambda L: "".join(f"<li>{e(x)}</li>" for x in L)
        src = f'<p class="small">{"Sources" if len(a["safe_src"]) > 1 else "Source"}: {", ".join(f"""<a href="{e(u)}" rel="noopener">{e(t)}</a>""" for t, u in a["safe_src"])}.</p>' if a.get("safe_src") else ""
        now = (f'<div class="quick"><strong>Right now</strong><ul>{"".join(f"<li>{x}</li>" for x in a["now"])}</ul><p class="small">Checked on {nice(CHECKED)}. This can change quickly, so ask before you travel.</p></div>'
               + stale(CHECKED, 21, "It has been a while since we checked the updates above, so they may be out of date.")) if a.get("now") else ""
        extra = "".join(f'<li><a href="../{u}">{e(t)}</a></li>' for u, t in a.get("extra_links", []))
        cost = a.get("cost") or 'We do not list prices from tour companies, because they change by season and group size. Ask two or three places, and use our <a href="../budget/">travel budget calculator</a> to plan the whole trip.'
        body = f"""<article class="wrap post xpage" style="--c:{a['color']}">
{cr_html}
<h1>{e(a['h1'])}</h1>
<p class="byline">By the <a href="../about.html">{SITE} team</a> · Updated %%UPDATED%%</p>
{hero}
<div class="quick"><strong>Quick answer</strong><p>{e(a['quick'])}</p></div>
<dl class="facts">{''.join(f'<div><dt>{e(x)}</dt><dd>{e(y)}</dd></div>' for x, y in a['facts'])}</dl>
<nav class="jump" aria-label="On this page"><a href="#where">Where to go</a><a href="#how">What happens</a><a href="#book">Before you book</a>{"<a href=" + chr(34) + "#tours" + chr(34) + ">Tours</a>" if slug in TOURS else ""}<a href="#safe">Stay safe</a><a href="#faq">Questions</a></nav>
{''.join(f'<p>{e(x)}</p>' for x in a['intro'])}
{now}
<h2 id="where">Where to go</h2>
<p class="small">Coloured months are the good ones. The current month has an outline.</p>
<ul class="spots">{''.join(spot(s) for s in a['spots'])}</ul>
<h2 id="how">What happens</h2>
<ol class="plan">{''.join(f'<li><b>{e(x)}</b><p>{e(y)}</p></li>' for x, y in a['steps'])}</ol>
<h2 id="book">Before you book: questions to ask</h2>
<ul class="picks">{ul(a['ask'])}</ul>
<p>{cost}</p>
{tour_block(g, a)}
<h2 id="safe">Stay safe and be kind</h2>
<ul class="picks">{ul(a['safe'])}</ul>{src}
<p>In an emergency, call 1990 for an ambulance. Sri Lanka Tourism answers questions on 1912, day and night.</p>
<h2>What to bring</h2>
<ul class="picks">{ul(a['bring'])}</ul>
<h2 id="faq">Frequently asked questions</h2>
{faq_html(a['faq'])}
<div class="btns" style="margin-top:22px"><a class="btn go" href="../">Open the map</a>{SHARE}</div>
<h2>More things to do</h2>
<div class="acards">{''.join(acard(BY[x]) for x in a['related'])}</div>
<p><a href="./">All things to do in Sri Lanka</a></p>
<h2>Guides for your trip</h2><ul class="more">{extra}{''.join(f'<li><a href="../blog/{x}.html">{e(PBY[x]["title"])}</a></li>' for x in a['guides'])}</ul>
<p class="small">We are not a tour company. We choose the places and the advice on this page ourselves, and only the Viator links earn us a commission. Know a good local operator, or see a mistake? <a href="mailto:{g['CONTACT']}?subject={quote(a['name'])}">Tell us</a>.</p>
</article>
{JS}"""
        assert len(a["title"]) <= 60 and len(a["desc"]) <= 155, (slug, len(a["title"]), len(a["desc"]))
        il = {"@context": "https://schema.org", "@type": "ItemList", "name": a["h1"], "itemListElement": [{"@type": "ListItem", "position": i, "name": spot_name(s, by), **({"url": f'{BASE}place/{by[s["p"]]["slug"]}.html'} if s.get("p") else {"url": f"{BASE}{path}#{g['slug'](spot_name(s, by))}"})} for i, s in enumerate(a["spots"], 1)]}
        art = {"@context": "https://schema.org", "@type": "Article", "headline": a["h1"], "description": a["desc"], "url": BASE + path, "image": BASE + (im or "icons/share.jpg"), "dateModified": "%%UPDATED%%", "author": g["ORG"], "publisher": g["ORG"]}
        write(path, layout(a["title"], a["desc"], path, body, 1, im, [art, il, cr_ld, faq_ld(a["faq"])], "article", None, alt or a["h1"],
              card={"title": f'{a["name"]} in Sri Lanka', "kicker": "Things to do", "sub": a["short"], "color": a["color"], "icon": g["ICON"][a.get("ico") or g["CICO"][a["cat"]]], **share_grid(a, by)}, head=HEAD))
        pages.append((path, im))

    # ---------- hub ----------
    cr_html, cr_ld = crumbs([("Things to do", None)], 1)
    towns = {}
    for a in ACT:
        for s in a["spots"]:
            t = HUBS.get(s["near"])
            if t: towns.setdefault(t, {}).setdefault(a["slug"], set()).update(s["m"])
    order = sorted(((t, towns[t]) for t in towns if len(towns[t]) > 1), key=lambda x: (-len(x[1]), x[0]))
    trow = "".join(f'<tr><td><b>{e(t)}</b></td><td>{", ".join(f"""<a href="{s}.html">{e(BY[s]["name"])}</a>""" for s in A)}</td></tr>' for t, A in order)
    mrow = "".join(f'<tr><td><a href="{a["slug"]}.html">{e(a["name"])}</a></td><td>{bar(months_of(a), a["name"])}</td></tr>' for a in ACT)
    faq = [("What are the best things to do in Sri Lanka?", "Take a jeep safari in Udawalawe or Yala, watch blue whales from Mirissa or Trincomalee, learn to surf in Weligama, visit a tea factory near Nuwara Eliya or Ella, and watch a dance show in Kandy."),
           ("What can you do in Sri Lanka in the rainy season?", "Change coast. From May to September, surf, snorkel and dive on the east coast. From November to April, do the same on the south and west coasts. Cooking classes, tea factories and dance shows work in any weather."),
           ("Which activities are good for children?", "An elephant safari in Udawalawe, a village tour near Sigiriya, a calm snorkel at Polhena and a cooking class. Choose short trips and mornings."),
           ("Do you need to book activities in advance?", "Usually a day ahead is enough. Book earlier for the days around Christmas, New Year, the April holidays and long weekends.")]
    im = by["B-024"]["img"]
    body = f"""<section class="wrap xpage">
{cr_html}
<h1>Things to do in Sri Lanka: {len(ACT)} experiences</h1>
<p class="lead">Learn to surf, look for leopards, cook a curry or watch the drummers of Kandy. Each guide tells you where to go, in which months, what happens and what to ask before you pay.</p>
<div class="when-pick"><label for="xm">When are you going?</label><select id="xm"><option value="">Any month</option>{''.join(f'<option value="{i}">{n}</option>' for i, n in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"], 1))}</select><span id="xms" aria-live="polite"></span></div>
<div class="acards" id="acards">{''.join(acard(a) for a in ACT)}</div>
<h2>Best months for each activity</h2>
<p>A coloured month means at least one place on the island is in season. The south and east coasts take turns.</p>
<div class="tblwrap"><table class="tbl mt"><caption>When to go</caption><thead><tr><th scope="col">Activity</th><th scope="col">January to December</th></tr></thead><tbody>{mrow}</tbody></table></div>
<h2>Things to do by town</h2>
<div class="tblwrap"><table class="tbl"><caption>Where you are staying, and what is close</caption><thead><tr><th scope="col">Area</th><th scope="col">Things to do</th></tr></thead><tbody>{trow}</tbody></table></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<h2>Plan the rest</h2><ul class="more"><li><a href="../routes/">Ready-made routes, 3 to 21 days</a></li><li><a href="../months/">Where to go this month</a></li><li><a href="../ticket-prices/">Ticket prices and opening hours</a></li><li><a href="../budget/">Travel budget calculator</a></li></ul>
<h2>Book a tour</h2><p>Each guide above lists a few tours you can book online. You can also <a href="{e(viator(ALL_TOURS, "things-to-do"))}" rel="sponsored nofollow noopener" target="_blank" data-tour="all">see all Sri Lanka tours on Viator</a>.</p>{NOTE}
<p class="small">We are not a tour company. We choose the places and the advice on these pages ourselves, and only the Viator links earn us a commission. Last updated %%UPDATED%%</p>
</section>
{JS}"""
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "Things to do in Sri Lanka", "itemListElement": [{"@type": "ListItem", "position": i, "name": a["name"], "url": f'{BASE}experiences/{a["slug"]}.html'} for i, a in enumerate(ACT, 1)]}
    write("experiences/index.html", layout("Things to Do in Sri Lanka: 10 Best Experiences by Month", "Things to do in Sri Lanka: surfing, diving, snorkelling, whale watching, safaris, cooking classes, village tours, tea factories, treks and dance shows.", "experiences/", body, 1, im, [il, cr_ld, faq_ld(faq)],
          card={"title": "Things to do in Sri Lanka", "kicker": "Experiences", "sub": "Where to go, the best months and what to ask first", "color": "#1a56a0", "icon": ""}, head=HEAD))
    g["LMK"]["experiences/"] = "experiences/index.html"; pages.append(("experiences/", im))

# Town names on the hub: areas travellers stay in.
HUBS = {"Weligama": "Weligama and Mirissa", "Mirissa": "Weligama and Mirissa", "Midigama": "Weligama and Mirissa", "Matara": "Weligama and Mirissa", "Unawatuna": "Galle and Unawatuna", "Galle": "Galle and Unawatuna", "Koggala": "Galle and Unawatuna",
        "Hikkaduwa": "Hikkaduwa", "Ambalangoda": "Hikkaduwa", "Balapitiya": "Hikkaduwa", "Arugam Bay": "Arugam Bay", "Trincomalee": "Trincomalee and Nilaveli", "Nilaveli": "Trincomalee and Nilaveli", "Kalpitiya": "Kalpitiya",
        "Habarana": "Sigiriya and Habarana", "Sigiriya": "Sigiriya and Habarana", "Kandy": "Kandy", "Hunnasgiriya": "Kandy", "Ella": "Ella and Haputale", "Haputale": "Ella and Haputale", "Nuwara Eliya": "Nuwara Eliya", "Ramboda": "Nuwara Eliya",
        "Anuradhapura": "Anuradhapura"}
