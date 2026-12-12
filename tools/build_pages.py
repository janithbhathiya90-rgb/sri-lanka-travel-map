#!/usr/bin/env python3
"""Generate search-friendly static pages: one per place, category hubs, blog, sitemap.
Run from the repo root:  python3 tools/build_pages.py"""
import json, math, re, html, os, shutil, datetime
from blog_posts import POSTS
from legal_pages import pages as legal_pages

BASE = "https://srilankatravelmap.com/"
SITE = "Lanka Map"
TODAY = datetime.date.today().isoformat()
P = json.load(open("places.json", encoding="utf-8"))
by = {p["id"]: p for p in P}
CATS = [("Waterfalls","#1f7fd6"),("Beaches","#e08a12"),("Hikes & viewpoints","#9a5b25"),("Camping","#5f7d1f"),("Lakes, rivers & springs","#0f9c9c"),("Caves","#6e5a86"),("Wildlife","#2b8a4e"),("Water sports","#0a97c2"),("Heritage","#8d153a"),("Hill country","#3f8f2f")]
COL = dict(CATS)
ICON = {'drop': '<path d="M12 3c3 4.2 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-6.8 6-11z" fill="currentColor"/>', 'sun': '<circle cx="12" cy="10" r="4" fill="currentColor"/><path d="M3 19c3-2 6-2 9 0s6 2 9 0" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/>', 'peak': '<path d="M2 20 9 7l4 6 3-4 6 11z" fill="currentColor"/>', 'tent': '<path d="M12 4 3 20h18zM12 11l-3 9h6z" fill="currentColor" fill-rule="evenodd"/>', 'wave': '<path d="M2 10c3-3 5-3 7 0s4 3 7 0 4-3 6 0M2 16c3-3 5-3 7 0s4 3 7 0 4-3 6 0" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round"/>', 'cave': '<path d="M2 20C3 10 7 5 12 5s9 5 10 15h-6c0-3-2-6-4-6s-4 3-4 6z" fill="currentColor"/>', 'paw': '<circle cx="7" cy="9" r="2.2" fill="currentColor"/><circle cx="12" cy="6.5" r="2.2" fill="currentColor"/><circle cx="17" cy="9" r="2.2" fill="currentColor"/><path d="M12 11c3 0 6 4 6 7 0 2-2 2-3 2s-2-1-3-1-2 1-3 1-3 0-3-2c0-3 3-7 6-7z" fill="currentColor"/>', 'surf': '<path d="M17 3c3 3 1 10-6 17l-3-3C13 9 14 4 17 3z" fill="currentColor"/>', 'stupa': '<path d="M12 2v3M8 11a4 4 0 0 1 8 0zM5 19c0-4 3-7 7-7s7 3 7 7zM3 21h18" stroke="currentColor" stroke-width="2" fill="currentColor" stroke-linecap="round"/>', 'leaf': '<path d="M20 4C9 4 4 9 4 16c0 2 1 4 1 4s2-7 9-10c-5 4-7 8-7 10 7 0 13-5 13-16z" fill="currentColor"/>'}
CICO = dict(zip([c for c,_ in CATS], ["drop","sun","peak","tent","wave","cave","paw","surf","stupa","leaf"]))
def icon(cat, size=24): return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true">{ICON[CICO[cat]]}</svg>'
e = lambda s: html.escape(str(s if s is not None else ""), quote=True)

def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", "and")).strip("-")
    return s or "place"
for p in P:
    p["slug"] = f"{slug(p['name'])}-{p['id'].lower()}"
CSLUG = {c: slug(c) for c, _ in CATS}

def km(a, b, c, d):
    r = math.pi/180; x = (d-b)*r*math.cos((a+c)/2*r); y = (c-a)*r
    return math.hypot(x, y)*6371
def fmt_km(d): return f"{d:.1f} km" if d < 10 else f"{round(d)} km"

def crumbs(trail, depth):
    """trail: list of (name, path-from-root or None). Returns (html, jsonld)."""
    up = "../"*depth
    full = [("Home", "index.html")] + trail
    h = '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(
        (f'<li><a href="{up}{pth}">{e(n)}</a></li>' if pth and i < len(full)-1 else f'<li aria-current="page">{e(n)}</li>') for i,(n,pth) in enumerate(full)) + '</ol></nav>'
    ld = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n, **({"item":BASE+("" if pth=="index.html" else pth)} if pth and i < len(full)-1 else {})} for i,(n,pth) in enumerate(full)]}
    return h, ld

def layout(title, desc, path, body, depth, og_img=None, jsonld=None, kind="website"):
    up = "../"*depth
    sec = path.split("/")[0]
    cur = lambda k: ' aria-current="page"' if sec == k else ''
    foot_cats = " · ".join(f'<a href="{up}explore/{CSLUG[c]}.html">{e(c)}</a>' for c,_ in CATS)
    foot_posts = "".join(f'<li><a href="{up}blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in POSTS)
    canon = BASE + path
    og = BASE + og_img if og_img else BASE + "icons/share.jpg"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-WWQ9JD6Z');</script>
<!-- End Google Tag Manager -->
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{up}assets/site.css">
<link rel="icon" href="{up}icons/favicon-32.png" sizes="32x32"><link rel="icon" href="{up}icons/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}icons/apple-touch-icon.png"><link rel="manifest" href="{up}manifest.webmanifest"><meta name="theme-color" content="#0b3b4f">
{ld}
</head><body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-WWQ9JD6Z" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<header class="nav"><div class="wrap"><a class="logo" href="{up}index.html"><i></i>{SITE}</a>
<nav aria-label="Main"><a href="{up}index.html">Map</a><a href="{up}explore/"{cur("explore")}>Places</a><a href="{up}blog/"{cur("blog")}>Guides</a></nav></div></header>
<main>{body}</main>
<footer class="foot"><div class="wrap"><p><strong>{SITE}</strong> is a free map of Sri Lanka's waterfalls, beaches, hikes, campsites, wildlife and heritage, made for travellers.</p>
<div class="fcols"><div><h3>Explore</h3><p><a href="{up}index.html">Open the map</a> · <a href="{up}explore/">All places</a> · <a href="{up}blog/">All travel guides</a></p><p>{foot_cats}</p></div>
<div><h3>Travel guides</h3><ul>{foot_posts}</ul></div></div>
<p class="small"><a href="{up}privacy.html">Privacy</a> · <a href="{up}terms.html">Terms</a> · <a href="{up}community.html">Community rules</a></p>
<p class="small">Place data: OpenStreetMap contributors, Wikidata, GeoNames. Photos: Wikimedia Commons (credited on each page). Always check local conditions before you go.</p></div></footer>
</body></html>"""

SHARE = '<button class="btn" type="button" onclick="var t=this,u=location.href;if(navigator.share){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){t.textContent=\'Link copied\'})}">Share</button>'

def card(p, depth, extra=""):
    up = "../"*depth
    th = f'<img class="th" src="{up}{e(p["img"])}" alt="" loading="lazy" decoding="async" width="84" height="66">' if p.get("img") else f'<span class="th np" style="--c:{COL[p["category"]]}">{icon(p["category"],26)}</span>'
    return f'<a class="card" href="{up}place/{p["slug"]}.html">{th}<span><b>{e(p["name"])}</b><small>{e(p["subcategory"])} · {e(p["district"])}{extra}</small></span></a>'

pages = []  # (path, priority)

def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)

# ---------- guides (built once, used for cross-links) ----------
ctx = dict(P=P, by=by, km=km, fmt_km=fmt_km, e=e, card=card)
BUILT = [(post,) + tuple(post["build"](ctx)) for post in POSTS]
MENTION = {}
for post, items, _, _ in BUILT:
    for it in items: MENTION.setdefault(it["p"]["id"], []).append(post)
CATPOST = {"Waterfalls":["tallest-waterfalls-in-sri-lanka","waterfalls-near-ella"],"Beaches":["best-beaches-in-sri-lanka-by-season"],"Heritage":["cultural-triangle-sri-lanka-guide"],"Wildlife":["sri-lanka-national-parks-and-wildlife"],"Camping":["camping-in-sri-lanka"],"Hikes & viewpoints":["best-hikes-and-viewpoints-in-sri-lanka"],"Hill country":["best-hikes-and-viewpoints-in-sri-lanka","waterfalls-near-ella"]}
PBY = {q["slug"]: q for q in POSTS}
def guides_for(p):
    L = list(MENTION.get(p["id"], []))
    for sl in CATPOST.get(p["category"], []):
        if PBY[sl] not in L: L.append(PBY[sl])
    if p["province"] == "Northern" and PBY.get("jaffna-delft-island-and-the-north") not in L: L.insert(0, PBY["jaffna-delft-island-and-the-north"])
    for q in POSTS:
        if len(L) >= 3: break
        if q not in L: L.append(q)
    return L[:4]

# ---------- place pages ----------
shutil.rmtree("place", ignore_errors=True)
for p in P:
    near = sorted(((x, km(p["lat"], p["lon"], x["lat"], x["lon"])) for x in P if x["id"] != p["id"]), key=lambda t: t[1])[:8]
    nids = {x["id"] for x, _ in near}
    same = sorted(((x, km(p["lat"], p["lon"], x["lat"], x["lon"])) for x in P if x["id"] != p["id"] and x["category"] == p["category"] and x["id"] not in nids), key=lambda t: t[1])[:4]
    facts = [("Best time", p["best_time"].split(".")[0] if p["best_time"] else ""), ("Entry", p["entry_fee"]), ("Height" if p["category"]=="Waterfalls" else "Elevation", f'{p["height_m"]} m' if p.get("height_m") else ""), ("Nearest town", p["nearest_town"]), ("District", p["district"]), ("Province", p["province"])]
    facts = [f for f in facts if f[1]]
    hero = (f'<figure class="hero"><img src="../{e(p["img"])}" alt="{e(p["name"])}, {e(p["district"])}, Sri Lanka" width="1200" height="675" fetchpriority="high"><figcaption><a href="{e(p["photo_page"])}" rel="noopener">Photo: Wikimedia Commons</a></figcaption></figure>'
            if p.get("img") else
            f'<div class="hero np" style="--c:{COL[p["category"]]}"><div>{icon(p["category"],40)}<strong>No photo of {e(p["name"])} yet</strong><span>Be the first traveller to share one.</span><a class="btn addph" href="../index.html#{p["id"]}">Add the first photo</a></div></div>')
    desc = p["description"]
    meta = f'{p["name"]}: {desc[:120].rstrip(".")}. {p["subcategory"]} in {p["district"]} District, Sri Lanka, with map, directions and nearby places.'
    if len(meta) > 160: meta = meta[:157].rsplit(" ", 1)[0] + "…"
    title = f'{p["name"]} – {p["subcategory"]} in {p["district"]}, Sri Lanka | {SITE}'
    cr_html, cr_ld = crumbs([("Places","explore/"),(p["category"],f"explore/{CSLUG[p['category']]}.html"),(p["name"],None)], 1)
    gl = guides_for(p)
    faq = [(f'Where is {p["name"]}?', f'{p["name"]} is in {p["district"]} District, {p["province"]} Province, Sri Lanka' + (f', near {p["nearest_town"]}' if p["nearest_town"] and p["nearest_town"]!=p["district"] and p["nearest_town"] not in p["name"] else '') + f'. GPS coordinates: {p["lat"]:.5f}, {p["lon"]:.5f}.')]
    faq.append((f'How do I get to {p["name"]}?', (p["access"].rstrip(".") + ". " if p["access"] else "") + f'Use the "Get directions" button on this page to open Google Maps directions from wherever you are.'))
    if p["best_time"]: faq.append((f'When is the best time to visit {p["name"]}?', p["best_time"].rstrip(".") + "."))
    if p.get("entry_fee"): faq.append((f'Is there an entry fee for {p["name"]}?', p["entry_fee"].rstrip(".") + ". Fees change, so check on arrival."))
    faq.append((f'What is there to see near {p["name"]}?', "Nearby places include " + ", ".join(f'{x["name"]} ({fmt_km(d)})' for x,d in near[:4]) + "."))
    body = f"""<article class="wrap place">
{cr_html}
{hero}
<p class="kind" style="--c:{COL[p['category']]}">{icon(p['category'],16)} {e(p['category'])} · {e(p['subcategory'])}</p>
<h1>{e(p['name'])}</h1>
<p class="where">{e(p['district'])} District · {e(p['province'])} Province</p>
<div class="btns"><a class="btn go" href="https://www.google.com/maps/dir/?api=1&amp;destination={p['lat']},{p['lon']}" rel="noopener">Get directions</a><a class="btn" href="../index.html#{p['id']}">Open on the map</a>{SHARE}</div>
{('<dl class="facts">'+''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a,b in facts)+'</dl>') if facts else ''}
<p class="lead">{e(desc)}</p>
{f'<h2>Getting there</h2><p>{e(p["access"])}</p>' if p['access'] else ''}
{f'<h2>When to visit</h2><p>{e(p["best_time"])}</p>' if p['best_time'] else ''}
{f'<p class="note">The location and details of this place come from open map data and have not been checked by a traveller yet. If you have been here, help other travellers by sharing a photo and tips.</p>' if p['needs_check'] else ''}
<div class="cta"><strong>Been to {e(p['name'])}?</strong><span>Mark it as visited, save it for your next trip and collect badges on the map.</span><a class="btn go" href="../index.html#{p['id']}">Open {e(p['name'])} on Lanka Map</a></div>
<h2>Nearby places</h2>
<div class="grid">{''.join(card(x,1,f' · {fmt_km(d)}') for x,d in near)}</div>
<h2>Questions travellers ask</h2>
<div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(an)}</p></details>' for q,an in faq)}</div>
{f'<h2>More {e(p["category"].lower())} nearby</h2><div class="grid">'+''.join(card(x,1,f' · {fmt_km(d)}') for x,d in same)+'</div>' if same else ''}
<h2>Travel guides for your trip</h2>
<ul class="more">{''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in gl)}</ul>
<p class="small">Coordinates: {p['lat']:.5f}, {p['lon']:.5f} · <a href="../explore/{CSLUG[p['category']]}.html">All {e(p['category'].lower())}</a> · <a href="../blog/">All travel guides</a></p>
</article>"""
    ld = [{"@context":"https://schema.org","@type":"TouristAttraction","name":p["name"],"description":desc,
           "geo":{"@type":"GeoCoordinates","latitude":p["lat"],"longitude":p["lon"]},
           "address":{"@type":"PostalAddress","addressRegion":f'{p["province"]} Province',"addressLocality":p["nearest_town"] or p["district"],"addressCountry":"LK"},
           "url":BASE+f'place/{p["slug"]}.html', **({"image":BASE+p["img"]} if p.get("img") else {})},
          cr_ld,
          {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":an}} for q,an in faq]}]
    write(f'place/{p["slug"]}.html', layout(title, meta, f'place/{p["slug"]}.html', body, 1, p.get("img") or None, ld, "article"))
    pages.append((f'place/{p["slug"]}.html', "0.6"))

# ---------- category hubs ----------
shutil.rmtree("explore", ignore_errors=True)
hub = []
for c, col in CATS:
    L = sorted([p for p in P if p["category"] == c], key=lambda p: (not p.get("img"), bool(p["needs_check"]), p["name"]))
    if not L: continue
    byd = {}
    for p in L: byd.setdefault(p["province"] or "Other", []).append(p)
    photo = next((p for p in L if p.get("img")), None)
    cr_html, cr_ld = crumbs([("Places","explore/"),(c,None)], 1)
    rel = [PBY[sl] for sl in CATPOST.get(c, [])]
    body = f"""<section class="wrap">
{cr_html}
<h1>{len(L)} {e(c.lower())} in Sri Lanka</h1>
<p class="lead">Every {e(c.lower().rstrip('s') if c!='Hill country' else 'hill country spot')} on Lanka Map, grouped by province. Tap a place for photos, directions, the best time to visit and what's nearby, or <a href="../index.html">see them all on the map</a>.</p>
<div class="btns"><a class="btn go" href="../index.html#c={CSLUG[c]}">Show {e(c.lower())} on the map</a></div>
<nav class="jump" aria-label="Jump to province">{''.join(f'<a href="#{slug(pv)}">{e(pv)} <small>{len(xs)}</small></a>' for pv,xs in sorted(byd.items(), key=lambda t:-len(t[1])))}</nav>
{''.join(f'<h2 id="{slug(pv)}">{e(pv)} Province <small>({len(xs)})</small></h2><div class="grid">'+''.join(card(x,1) for x in xs)+'</div>' for pv,xs in sorted(byd.items(), key=lambda t:-len(t[1])))}
{('<h2>Guides</h2><ul class="more">'+''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in rel)+'</ul>') if rel else ''}
<p class="small"><a href="./">All categories</a> · <a href="../blog/">All travel guides</a></p>
</section>"""
    write(f"explore/{CSLUG[c]}.html", layout(f"{len(L)} {c} in Sri Lanka: map, photos and guide | {SITE}", f"Explore all {len(L)} {c.lower()} in Sri Lanka by province, with photos, directions, best time to visit and nearby places.", f"explore/{CSLUG[c]}.html", body, 1, photo["img"] if photo else None, [cr_ld]))
    pages.append((f"explore/{CSLUG[c]}.html", "0.8"))
    hub.append((c, col, len(L), photo))
cr_html, cr_ld = crumbs([("Places",None)], 1)
body = f"""<section class="wrap">
{cr_html}
<h1>Explore {len(P)} places in Sri Lanka</h1>
<p class="lead">Waterfalls, beaches, hikes, campsites, national parks and ancient cities, all on one free map. Pick a category to browse.</p>
<div class="cats">{''.join(f'<a class="cat" href="{CSLUG[c]}.html" style="--c:{col}{";background-image:url(../"+e(ph["img"])+")" if ph else ""}"><span><b>{e(c)}</b><small>{n} places</small></span></a>' for c,col,n,ph in hub)}</div>
</section>"""
write("explore/index.html", layout(f"Explore Sri Lanka: {len(P)} waterfalls, beaches, hikes and more | {SITE}", f"Browse {len(P)} places to visit in Sri Lanka by category: waterfalls, beaches, hikes, camping, wildlife and heritage sites.", "explore/", body, 1, None, [cr_ld]))
pages.append(("explore/", "0.9"))

# ---------- blog ----------
shutil.rmtree("blog", ignore_errors=True)
posts = []
for post, items, intro, outro in BUILT:
    cr_html, cr_ld = crumbs([("Travel guides","blog/"),(post["title"],None)], 1)
    cover = next((by[i]["img"] for i in post.get("cover", []) if by.get(i, {}).get("img")), None) or next((x["p"]["img"] for x in items if x["p"].get("img")), None)
    secs = []
    for n, it in enumerate(items, 1):
        p = it["p"]
        img = f'<img src="../{e(p["img"])}" alt="{e(p["name"])}" loading="lazy" width="760" height="420">' if p.get("img") else ""
        secs.append(f"""<section class="item"><h2>{n if post.get('numbered',True) else ''}{'. ' if post.get('numbered',True) else ''}<a href="../place/{p['slug']}.html">{e(p['name'])}</a></h2>
{img}<p class="meta">{e(p['subcategory'])} · {e(p['district'])} District{(' · '+e(it['extra'])) if it.get('extra') else ''}</p>
<p>{e(it.get('text') or p['description'])}</p>
{f'<p><b>When to go:</b> {e(p["best_time"])}</p>' if p['best_time'] else ''}
{f'<p><b>Getting there:</b> {e(p["access"])}</p>' if p['access'] else ''}
<p class="links"><a href="../place/{p['slug']}.html">Full guide</a> · <a href="../index.html#{p['id']}">See on the map</a> · <a href="https://www.google.com/maps/dir/?api=1&amp;destination={p['lat']},{p['lon']}" rel="noopener">Directions</a></p></section>""")
    body = f"""<article class="wrap post">
{cr_html}
<h1>{e(post['title'])}</h1>
<p class="byline">Lanka Map guides · Updated <time datetime="{TODAY}">{datetime.date.fromisoformat(TODAY).strftime("%-d %B %Y")}</time></p>
{f'<img class="cover" src="../{e(cover)}" alt="{e(post["title"])}" width="900" height="480">' if cover else ''}
{''.join(f'<p class="lead">{e(x)}</p>' if i==0 else f'<p>{e(x)}</p>' for i,x in enumerate(intro))}
{''.join(secs)}
{''.join(f'<p>{e(x)}</p>' for x in outro)}
<div class="cta"><strong>Plan it on the map</strong><span>Save the places you like, mark the ones you've visited and unlock badges as you explore Sri Lanka.</span><a class="btn go" href="../index.html">Open Lanka Map</a></div>
<h2>More guides</h2><ul class="more">{''.join(f'<li><a href="{q["slug"]}.html">{e(q["title"])}</a></li>' for q in POSTS if q is not post)}</ul>
</article>"""
    ld = [{"@context":"https://schema.org","@type":"Article","headline":post["title"],"description":post["desc"],"datePublished":post.get("date",TODAY),"dateModified":TODAY,
           "author":{"@type":"Organization","name":SITE},"publisher":{"@type":"Organization","name":SITE},"mainEntityOfPage":BASE+f"blog/{post['slug']}.html", **({"image":BASE+cover} if cover else {})},
          {"@context":"https://schema.org","@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"place/{x['p']['slug']}.html","name":x['p']['name']} for i,x in enumerate(items)]}, cr_ld]
    write(f"blog/{post['slug']}.html", layout(post["title"] + f" | {SITE}", post["desc"], f"blog/{post['slug']}.html", body, 1, cover, ld, "article"))
    pages.append((f"blog/{post['slug']}.html", "0.8"))
    posts.append((post, cover, len(items)))
cr_html, cr_ld = crumbs([("Travel guides",None)], 1)
body = f"""<section class="wrap">
{cr_html}
<h1>Sri Lanka travel guides</h1>
<p class="lead">Practical guides to Sri Lanka's waterfalls, beaches, hikes, wildlife and ancient cities, built from the places on our map.</p>
<div class="posts">{''.join(f'<a class="postcard" href="{q["slug"]}.html">{f"<span class=th style=\"background-image:url(../{e(c)})\"></span>" if c else "<span class=\"th np\"></span>"}<span><b>{e(q["title"])}</b><small>{e(q["desc"])}</small></span></a>' for q,c,n in posts)}</div>
</section>"""
write("blog/index.html", layout(f"Sri Lanka travel guides: waterfalls, beaches, hikes and more | {SITE}", "Free Sri Lanka travel guides: tallest waterfalls, best beaches by season, the Cultural Triangle, national parks, camping and hidden gems.", "blog/", body, 1, None, [cr_ld]))
pages.append(("blog/", "0.9"))

# ---------- legal pages + 404 ----------
for fn, t, d, body in legal_pages():
    write(fn, layout(f"{t} | {SITE}", d, fn, f'<article class="wrap post">{crumbs([(t,None)],0)[0]}{body}</article>', 0))
    pages.append((fn, "0.2"))
nf = f"""<section class="wrap" style="text-align:center;padding:40px 0">
<h1>This page took a wrong turn</h1>
<p class="lead">We couldn't find that page. It may have moved, or the link may be mistyped.</p>
<div class="btns" style="justify-content:center"><a class="btn go" href="{BASE}">Open the map</a><a class="btn" href="{BASE}explore/">Browse all places</a><a class="btn" href="{BASE}blog/">Travel guides</a></div>
</section>"""
html404 = layout(f"Page not found | {SITE}", "This page could not be found on Lanka Map.", "404.html", nf, 0)
html404 = html404.replace('href="icons/', f'href="{BASE}icons/').replace('href="manifest', f'href="{BASE}manifest').replace('href="assets/', f'href="{BASE}assets/').replace('href="index.html', f'href="{BASE}index.html').replace('href="explore/', f'href="{BASE}explore/').replace('href="blog/', f'href="{BASE}blog/').replace('href="privacy.html', f'href="{BASE}privacy.html').replace('href="terms.html', f'href="{BASE}terms.html').replace('href="community.html', f'href="{BASE}community.html').replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="x-canonical"')
write("404.html", html404)

# ---------- guides menu inside the map app ----------
ix = open("index.html", encoding="utf-8").read()
gj = json.dumps([[q["slug"], q["title"]] for q,_,_ in posts], ensure_ascii=False)
ix2 = re.sub(r"/\*GUIDES\*/.*?/\*END\*/", lambda m: f"/*GUIDES*/{gj}/*END*/", ix, flags=re.S)
if ix2 != ix: open("index.html", "w", encoding="utf-8").write(ix2)

# ---------- sitemap + robots ----------
urls = [("", "1.0")] + pages
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n" for u, pr in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin.html\nSitemap: {BASE}sitemap.xml\n")
print(f"{len(P)} place pages, {len(hub)} category pages, {len(posts)} blog posts, {len(urls)} URLs in sitemap")
