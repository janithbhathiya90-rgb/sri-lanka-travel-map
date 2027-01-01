#!/usr/bin/env python3
"""Generate search-friendly static pages: one per place, category hubs, blog, sitemap.
Run from the repo root:  python3 tools/build_pages.py"""
import json, math, re, html, os, shutil, datetime, hashlib
import collections
import thumbs; thumbs.make()
from blog_posts import POSTS
from legal_pages import pages as legal_pages, CONTACT
from seo_data import TOWNS, SCHEMA, LABEL, TITLE as CTITLE, INTRO as CINTRO
from place_notes import NOTES, LINK_NAMES
from fees import FEES
from practical_pages import build as practical_build, fee_section, fee_faq
from town_guides import TOWN_GUIDES, CHECKED
from town_weather import TOWN_WEATHER, LIVE_TOWNS, ALT as HEIGHT, DISTRICT_TOWN, MAP_FIRST, MON, SOURCE_URL
from small_towns import SMALL_TOWNS, EXTRA_LIVE, STATIONS, STATION_AT
from plan_links import GROUPS, PLAN
import budget_page
from magazine_posts import MAGAZINE, MAG_EXTRA, OUT_LINKS
import planner_pages, months_pages, route_pages, map_pages, stays_page
from stay_towns import STAY_TOWNS
import quiz
from title_case import title as tcase, page as tpage
import experience_pages, plan_page, near_page, tour_blocks, hotel_blocks, book_blocks, next_steps
try:
    from PIL import Image
except ImportError:
    Image = None

BASE = "https://srilankatravelmap.com/"
SITE = "Sri Lanka Travel Map"
ALT = "Lanka Map"
TODAY = datetime.date.today().isoformat()
ORG = {"@type":"Organization","@id":BASE+"#org","name":SITE,"alternateName":[ALT,"srilankatravelmap.com"],"url":BASE,
       "logo":{"@type":"ImageObject","url":BASE+"icons/icon-512.png","width":512,"height":512},"email":CONTACT}
# Places merged into another entry: old id -> kept id (old URLs redirect).
MERGED = {"PK-035": ("hunnasgiriya-pk-035", "H-025")}
# Last-modified dates, kept per page and only bumped when the page content changes.
LMF = "tools/lastmod.json"
LM = json.load(open(LMF)) if os.path.exists(LMF) else {}
def photo_caption(p):
    who = p.get("photo_credit") or ""
    if not who or who.startswith("See Wikimedia"): return "Photo: Wikimedia Commons"
    lic = p.get("photo_license") or ""
    return f"Photo: {who}" + (f" ({lic})" if lic and not lic.startswith("Free licence") else "") + ", Wikimedia Commons"
def img_size(path):
    try:
        with Image.open(path) as im: return im.size
    except Exception: return None
P = json.load(open("places.json", encoding="utf-8"))
# "dup_of" marks a second entry for the same real place: it is hidden on the map and its page redirects to the kept one.
DUPS = [p for p in P if p.get("dup_of")]
P = [p for p in P if not p.get("dup_of")]
by = {p["id"]: p for p in P}
CATS = [("Waterfalls","#1f7fd6"),("Beaches","#e08a12"),("Hikes & viewpoints","#9a5b25"),("Camping","#5f7d1f"),("Lakes, rivers & springs","#0f9c9c"),("Wildlife","#2b8a4e"),("Heritage","#8d153a")]
COL = dict(CATS)
ICON = {'drop': '<path d="M12 3c3 4.2 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-6.8 6-11z" fill="currentColor"/>', 'sun': '<circle cx="12" cy="10" r="4" fill="currentColor"/><path d="M3 19c3-2 6-2 9 0s6 2 9 0" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/>', 'peak': '<path d="M2 20 9 7l4 6 3-4 6 11z" fill="currentColor"/>', 'tent': '<path d="M12 4 3 20h18zM12 11l-3 9h6z" fill="currentColor" fill-rule="evenodd"/>', 'wave': '<path d="M2 10c3-3 5-3 7 0s4 3 7 0 4-3 6 0M2 16c3-3 5-3 7 0s4 3 7 0 4-3 6 0" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round"/>', 'cave': '<path d="M2 20C3 10 7 5 12 5s9 5 10 15h-6c0-3-2-6-4-6s-4 3-4 6z" fill="currentColor"/>', 'paw': '<circle cx="7" cy="9" r="2.2" fill="currentColor"/><circle cx="12" cy="6.5" r="2.2" fill="currentColor"/><circle cx="17" cy="9" r="2.2" fill="currentColor"/><path d="M12 11c3 0 6 4 6 7 0 2-2 2-3 2s-2-1-3-1-2 1-3 1-3 0-3-2c0-3 3-7 6-7z" fill="currentColor"/>', 'surf': '<path d="M17 3c3 3 1 10-6 17l-3-3C13 9 14 4 17 3z" fill="currentColor"/>', 'stupa': '<path d="M12 2v3M8 11a4 4 0 0 1 8 0zM5 19c0-4 3-7 7-7s7 3 7 7zM3 21h18" stroke="currentColor" stroke-width="2" fill="currentColor" stroke-linecap="round"/>', 'leaf': '<path d="M20 4C9 4 4 9 4 16c0 2 1 4 1 4s2-7 9-10c-5 4-7 8-7 10 7 0 13-5 13-16z" fill="currentColor"/>'}
CICO = dict(zip([c for c,_ in CATS], ["drop","sun","peak","tent","wave","paw","stupa"]))
def icon(cat, size=24):  # a category, or the name of an icon
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true">{ICON[CICO.get(cat, cat)]}</svg>'
e = lambda s: html.escape(str(s if s is not None else ""), quote=True)

def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", "and")).strip("-")
    return s or "place"
for p in P:
    p["slug"] = f"{slug(p['name'])}-{p['id'].lower()}"
MERGED.update({p["id"]: (f"{slug(p['name'])}-{p['id'].lower()}", p["dup_of"]) for p in DUPS})
CSLUG = {c: slug(c) for c, _ in CATS}

def km(a, b, c, d):
    r = math.pi/180; x = (d-b)*r*math.cos((a+c)/2*r); y = (c-a)*r
    return math.hypot(x, y)*6371
def fmt_km(d): return f"{d:.1f} km" if d < 10 else f"{round(d)} km"
def compass(a, b, c, d):
    """Direction of point (c,d) as seen from (a,b)."""
    ang = (math.degrees(math.atan2((d-b)*math.cos(math.radians(a)), c-a)) + 360) % 360
    return ["north","north-east","east","south-east","south","south-west","west","north-west"][int((ang+22.5)//45) % 8]
def town_ref(p):
    """('about 12 km south-east of Ella', town, km) using the nearest well-known town."""
    t = min(TOWNS, key=lambda t: km(p["lat"], p["lon"], t[1], t[2]))
    d = km(t[1], t[2], p["lat"], p["lon"])
    if d < 1.5 or (d < 5 and (t[0] in p["name"] or t[0] == p["nearest_town"])): return f"in {t[0]}", t[0], d
    return f"about {fmt_km(d) if d < 10 else str(round(d))+' km'} {compass(t[1], t[2], p['lat'], p['lon'])} of {t[0]}", t[0], d
TPL = re.compile(r"(mapped (in|by) OpenStreetMap|recorded in OpenStreetMap|listed in OpenStreetMap|^A lesser-known waterfall)")
DESC_N = {}
for _p in P: DESC_N[_p["description"]] = DESC_N.get(_p["description"], 0) + 1
def thin(p):
    """Pages kept out of the index until they get real details: open-data template text, or a description shared with another place and no photo."""
    if p["id"] in NOTES or p["id"] in KEEP: return False
    if TPL.search(p["description"]): return True
    if p.get("img"): return False
    if DESC_N[p["description"]] > 1: return True
    # very short, unconfirmed and not featured in any guide
    return bool(p["needs_check"]) and len(p["description"].split()) < 12 and p["id"] not in MENTION
KEEP = {"WL-024", "B-042", "B-047", "B-059", "H-057", "H-053"}
FEE = {"Ticket": "Yes, there is an entry ticket.", "Small fee": "Yes, a small entry fee is charged.", "Park ticket": "Yes, you need a national park entry ticket, sold at the entrance.",
       "Park ticket + jeep": "Yes. You need a national park entry ticket, and safaris are done in a jeep that you hire separately.", "Booking needed": "You need to book in advance before you visit.",
       "Ticket + guide": "Yes, there is an entry ticket, and a guide is required or recommended."}
def lead2(t):
    """First sentence, or the first two when the first is very short (e.g. 'UNESCO World Heritage site.')."""
    a = first_sentence(t)
    if len(a) < 50:
        rest = t.strip()[len(a):].strip()
        if rest: a = a + " " + first_sentence(rest)
    return a
NOUN = {"Ruins": "historic ruin", "Fort ruins": "ruined fort", "Colonial ruins": "colonial ruin", "Ancient stupas": "group of ancient stupas", "Village": "village", "Camping": "camping spot", "Hike": "hiking area", "Scenic train": "scenic train ride", "Natural pool": "natural pool",
        "Beach and surf": "beach and surf spot", "Beach and dunes": "beach with sand dunes", "Beach and kitesurfing": "beach and kitesurfing spot",
        "Island and snorkelling": "island and snorkelling spot", "Wild horses": "wild horse area", "Tea estate": "tea estate", "Hot spring": "hot spring"}
for k in ("Whale watching", "Bird watching", "Snorkelling", "Kayaking", "Kitesurfing", "Water sports", "Rafting", "Diving", "Surf spot"):
    NOUN.setdefault(k, k.lower().replace(" spot", "") + " spot")
MONTHS = ("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","December","January","Poya","Vesak","Adam")
def lc(t):
    t = re.sub(r"^Best (?=[A-Z][a-z]{2} )", "", t)
    return t if t.startswith(MONTHS) or t[:2].isupper() else t[:1].lower() + t[1:]
def article(sub):
    n = NOUN.get(sub, sub.lower())
    return ("an " if n[:1] in "aeiou" else "a ") + n

PLAN_CRUMBS = {"Weather", "Things to do", "Printable maps", "Where to go by month", "Long weekends 2027", "Festivals and events 2027", "Routes", "Trip quiz",
               "Places to stay", "Travel budget calculator", "Ticket prices", "Trains", "Buses"}
PLAN_SECS = {x[0].split("/")[0] for x in PLAN} - {".", "magazine"} | {"plan", "stay"}
def crumbs(trail, depth):
    """trail: list of (name, path-from-root or None). Returns (html, jsonld)."""
    up = "../"*depth
    full = [("Home", "index.html")] + ([("Plan your trip", "plan/")] if trail[0][0] in PLAN_CRUMBS else []) + trail
    h = '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(
        (f'<li><a href="{(up or "./") if pth == "index.html" else up + pth}">{e(n)}</a></li>' if pth and i < len(full)-1 else f'<li aria-current="page">{e(n)}</li>') for i,(n,pth) in enumerate(full)) + '</ol></nav>'
    ld = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n, **({"item":BASE+("" if pth=="index.html" else pth)} if pth and i < len(full)-1 else {})} for i,(n,pth) in enumerate(full)]}
    return h, ld

# Link-preview cards (1200x630) for WhatsApp, Facebook, X etc. build_pages.py lists them in
# tools/share_cards.json; tools/share_cards.js renders img/share/<key>.jpg. Run build -> cards -> build.
CARDS = {}
def share_card(path, og_img, card):
    key = path.replace(".html", "").strip("/").replace("/", "-")
    CARDS[key] = {**card, **{k: tcase(card[k]) for k in ("title", "kicker") if card.get(k)}, "img": og_img or ""}
    f = f"img/share/{key}.jpg"
    return f if os.path.exists(f) else og_img
NO_ADS = {"404.html", "privacy.html", "terms.html", "community.html", "stays/owner.html"}
NO_KEEP = {"stays/owner.html"}  # a form, so no "Keep planning" strip under it

def has_ads(path, robots):
    """Google ads only on pages with real writing of their own. AdSense does not allow ads on low-value pages or pages that only help people navigate."""
    if path in NO_ADS or robots and "noindex" in robots: return False
    if path in MENU_PAGES or path.endswith("/index.html") and path[:-10] in MENU_PAGES: return False
    if path.startswith("explore/"): return path in GUIDE_PATHS
    if path.startswith("maps/"): return False  # downloads and number lists
    if path in STAY_PATHS or path.startswith("stay/"): return False  # mostly lists and contact details
    if path.startswith("place/"): return path in WRITTEN
    return True
# Lists and menus: useful to visitors, but not places for ads.
MENU_PAGES = {"explore/", "blog/", "magazine/", "plan/", "trip-quiz/", "weather/", "maps/", "routes/", "months/", "experiences/", "near-me/"}
WRITTEN = {f'place/{p["slug"]}.html' for p in P if p["id"] in NOTES}
STAY_PATHS = {f"stays/{slug(t['town'])}.html" for t in STAY_TOWNS}
GUIDE_PATHS = {f"explore/{slug(d)}-district.html" for d in TOWN_GUIDES}

# The page footer: four short columns. Everything else is one tap away on /explore/, /plan/ and /blog/, so keep it at eight links a column.
_T = {x[0]: x[1] for x in PLAN}
FOOT = [
    ("Explore", [(f"explore/{CSLUG[c]}.html", c) for c, _ in CATS] + [("explore/", "All places")]),
    ("Plan your trip", [(k, _T[k]) for k in ("trip-quiz/", "routes/", "long-weekends/", "months/", "events/", "weather/", "maps/")] + [("plan/", "All planning tools")]),
    ("Stay and get around", [(k, _T[k]) for k in ("stays/", "experiences/", "near-me/", "budget/", "ticket-prices/", "trains/", "buses/")]),
    ("Travel guides", [("blog/places-to-visit-in-sri-lanka.html", "Best places to visit"), ("blog/best-time-to-visit-sri-lanka.html", "Best time to visit"), ("blog/things-to-do-in-ella.html", "Things to do in Ella"),
        ("blog/kandy-to-ella-train.html", "Kandy to Ella train"), ("blog/horton-plains-worlds-end-guide.html", "Horton Plains guide"), ("magazine/", _T["magazine/"]), ("blog/", f"All {len(POSTS)} guides")]),
]

def layout(title, desc, path, body, depth, og_img=None, jsonld=None, kind="website", robots=None, og_alt=None, card=None, head=""):
    body = book_blocks.fill(path, body, "noindex" in (robots or ""))
    tourcss = f'<link rel="stylesheet" href="{"../"*depth}assets/tours.css">\n' if 'class="tourbox' in body or 'hprice' in body or path.startswith("stay/") else ""
    if "bookbox" in body or "wkbook" in body: tourcss = f'<link rel="stylesheet" href="{"../"*depth}assets/tours.css">\n<link rel="stylesheet" href="{"../"*depth}assets/book.css">\n'
    s22 = f'<script defer src="{"../"*depth}assets/stay22.js" {" data-lma=" + chr(34) + hotel_blocks.LMA + chr(34) if hotel_blocks.use_script(path) else ""}></script>\n' if hotel_blocks.use_script(path) or path.startswith("stay/") else ""
    if card: og_img = share_card(path, og_img, card)
    up = "../"*depth
    home = up or "./"
    sec = path.split("/")[0]
    cur = lambda k: ' aria-current="page"' if sec == k else ''
    fcol = lambda t, links: f'<div><h2 class="fh">{e(t)}</h2><ul>' + "".join(f'<li><a href="{up}{h}">{e(n)}</a></li>' for h, n in links) + '</ul></div>'
    foot_cols = "".join(fcol(t, links) for t, links in FOOT)
    keep = "" if path in NO_KEEP else plan_page.keep_planning(path, up)
    canon = BASE + path
    og = BASE + og_img if og_img else BASE + "icons/share.jpg"
    osz = img_size(og_img or "icons/share.jpg")
    ogx = (f'<meta property="og:image:width" content="{osz[0]}"><meta property="og:image:height" content="{osz[1]}">' if osz else "") + f'<meta property="og:image:alt" content="{e(og_alt or title)}">'
    rob = f'<meta name="robots" content="{robots}">' if robots else '<meta name="robots" content="max-image-preview:large">'
    # Google AdSense (Janith, 2026-12-16): content pages only, never the map app, 404 or legal pages. See has_ads().
    show_ads = has_ads(path, robots)
    ads = "" if not show_ads else '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1171012712253855" crossorigin="anonymous"></script>\n'
    cookie = "" if not show_ads else '<a href="'+up+'privacy.html#advertising" onclick="return lmConsent()">Cookie settings</a>'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<!-- Google Consent Mode v2: ads and analytics wait for a choice in the EEA, UK and Switzerland (Google's consent message updates it) -->
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500,region:['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH']}});gtag('consent','default',{{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'}});gtag('set','ads_data_redaction',true);window.lmConsent=function(){{var g=window.googlefc;if(g&&g.callbackQueue){{g.callbackQueue.push(function(){{googlefc.showRevocationMessage()}});return false}}return true}};</script>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-WWQ9JD6Z');</script>
<!-- End Google Tag Manager -->
{s22}{ads}<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{rob}<link rel="canonical" href="{canon}">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}">{ogx}<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{og}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&display=swap">
<link rel="stylesheet" href="{up}assets/site.css">
<link rel="icon" href="{up}icons/favicon-32.png" sizes="32x32"><link rel="icon" href="{up}icons/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}icons/apple-touch-icon.png"><link rel="manifest" href="{up}manifest.webmanifest"><meta name="theme-color" content="#ffffff">
{head}{tourcss}{ld}
</head><body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-WWQ9JD6Z" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<header class="nav"><div class="wrap"><a class="logo" href="{home}"><i></i>{SITE}</a>
<nav aria-label="Main"><a href="{home}">Map</a><a href="{up}explore/"{cur("explore")}>Places</a><a href="{up}plan/"{' aria-current="page"' if sec in PLAN_SECS else ""}>Plan</a><a href="{up}magazine/"{cur("magazine") or cur("blog")}>Magazine</a></nav></div></header>
<main>{body}</main>
{keep}<footer class="foot"><div class="wrap"><p class="fbrand"><strong>{SITE}</strong><span>A free map of Sri Lanka's waterfalls, beaches, hikes, campsites, wildlife and heritage.</span></p>
<div class="fgrid">{foot_cols}</div>
<p class="flegal"><a href="{home}?install">Get the free app</a><a href="{up}about.html">About us</a><a href="mailto:{CONTACT}">Contact</a><a href="{up}privacy.html">Privacy</a><a href="{up}terms.html">Terms</a><a href="{up}community.html">Community rules</a>{cookie}</p>
<p class="small">Place data: OpenStreetMap contributors, Wikidata, GeoNames. Photos: Wikimedia Commons (credited on each page). Always check local conditions before you go.{' Some hotel and tour links are affiliate links. If you book through one, we may earn a commission, at no extra cost to you. <a href="' + up + 'terms.html#hotels">How this works</a>' if s22 else ''}</p></div></footer>
</body></html>"""

SHARE = '<button class="btn" type="button" onclick="var t=this,c=document.querySelector(\'link[rel=canonical]\'),u=c?c.href:location.href;if(navigator.share){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){t.textContent=\'Link copied\'})}">Share</button>'

def maplink(p):
    """Places without real details yet open on the map, not on their own near-empty page."""
    return f'<a href="../#{p["id"]}">{e(p["name"])}</a>'

def card(p, depth, extra=""):
    up = "../"*depth
    th = f'<img class="th" src="{up}{e(thumbs.small(p["img"]))}" alt="" loading="lazy" decoding="async" width="84" height="66">' if p.get("img") else f'<span class="th np" style="--c:{COL[p["category"]]}">{icon(p["category"],26)}</span>'
    return f'<a class="card" href="{up}place/{p["slug"]}.html">{th}<span><b>{e(p["name"])}</b><small>{e(p["subcategory"])} · {e(p["district"])}{extra}</small></span></a>'

pages = []  # (path, priority)

def stamp(content):
    """Adds ?v=<hash of the file> to every link to our own css and js. sw.js (and browsers) answer from the saved copy
    of an address first, so without this a returning visitor gets a new page with the previous release's stylesheet."""
    def one(m):
        f = m[3]
        if f.startswith("maplibre-gl.") or not os.path.exists(f): return m[0]  # the map library is also loaded by scripts, without a version
        if f not in ASSETV: ASSETV[f] = hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
        return f'{m[1]}{m[2] or ""}{f}?v={ASSETV[f]}"'
    return re.sub(r'((?:href|src)=")((?:\.\./|\./)+|' + re.escape(BASE) + r')?([\w/-]+\.(?:css|js))(?:\?v=\w+)?"', one, content)
ASSETV = {}
# assistant.js loads assistant-core.js by itself; name its version there, before assistant.js gets its own
_a = open("assistant.js", encoding="utf-8").read()
_b = re.sub(r'(?<=import\("\./)assistant-core\.js(\?v=\w+)?', "assistant-core.js?v=" + hashlib.sha1(open("assistant-core.js", "rb").read()).hexdigest()[:8], _a)
if _b != _a: open("assistant.js", "w", encoding="utf-8").write(_b)
def write(path, content, hkey=None):
    """Writes a page. '%%UPDATED%%' in the content becomes the date the page content last changed."""
    m = re.search(r"<main>.*</main>", content, re.S)
    # The breadcrumb's Home link once pointed to index.html. Hash that old form, so the link change alone doesn't make every page look updated.
    body = re.sub(r'href="(\.\./|\./)">Home<', lambda k: f'href="{"" if k[1] == "./" else k[1]}index.html">Home<', m.group(0)) if m else content
    body = re.sub(r"img/t/(\w+)\.webp", r"img/\1.jpg", body)  # small photo copies (Dec 2026) are not a content change either
    h = hashlib.sha1((hkey or body).encode()).hexdigest()[:16]
    old = LM.get(path)
    date = old[1] if old and old[0] == h else TODAY
    LM[path] = [h, date]
    content = content.replace("%%UPDATED%%", date)
    if path.endswith(".html"): content = stamp(tpage(content))  # after the hash, so Capital Case alone doesn't make a page look updated
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)
    return date

# ---------- guides (built once, used for cross-links) ----------
ctx = dict(P=P, by=by, km=km, fmt_km=fmt_km, e=e, card=card)
BUILT = [(post,) + tuple(post["build"](ctx)) for post in POSTS]
MENTION = {}
for post, items, _, _ in BUILT:
    for it in items: MENTION.setdefault(it["p"]["id"], []).append(post)
CATPOST = {"Waterfalls":["tallest-waterfalls-in-sri-lanka","hidden-waterfalls-in-sri-lanka","waterfalls-near-nuwara-eliya","waterfalls-near-ella","waterfalls-near-badulla","waterfalls-near-colombo"],"Beaches":["best-beaches-in-sri-lanka-by-season","hidden-beaches-in-sri-lanka","best-beaches-for-swimming-in-sri-lanka","things-to-do-in-mirissa"],"Heritage":["cultural-triangle-sri-lanka-guide"],"Wildlife":["sri-lanka-national-parks-and-wildlife"],"Camping":["camping-in-sri-lanka"],"Hikes & viewpoints":["best-hikes-and-viewpoints-in-sri-lanka","viewpoints-in-sri-lanka","hiking-places-near-kandy","kandy-to-ella-train"],"Lakes, rivers & springs":["natural-pools-in-sri-lanka","places-to-visit-in-sri-lanka"]}
# Guides about one district or its towns: first in the list of guides on that district page.
DISTPOST = {"Kandy":["hidden-places-in-kandy","hiking-places-near-kandy"],"Nuwara Eliya":["waterfalls-near-nuwara-eliya","horton-plains-worlds-end-guide"],"Badulla":["things-to-do-in-ella","waterfalls-near-badulla","hidden-places-in-ella"],"Matara":["things-to-do-in-mirissa"],"Galle":["things-to-do-in-mirissa"],
  "Matale":["places-to-visit-in-sigiriya-and-dambulla","hiking-places-near-kandy"],"Polonnaruwa":["places-to-visit-in-sigiriya-and-dambulla"],"Colombo":["places-to-visit-near-colombo","waterfalls-near-colombo","best-restaurants-in-colombo"],"Gampaha":["places-to-visit-near-colombo"],"Kalutara":["places-to-visit-near-colombo","waterfalls-near-colombo"],"Ratnapura":["waterfalls-near-colombo","natural-pools-in-sri-lanka"],"Kegalle":["places-to-visit-near-colombo","waterfalls-near-colombo"],"Jaffna":["jaffna-delft-island-and-the-north"]}
PBY = {q["slug"]: q for q in POSTS}
def guides_for(p):
    L = list(MENTION.get(p["id"], []))
    if km(p["lat"], p["lon"], 6.8667, 81.0466) < 15 and PBY["things-to-do-in-ella"] not in L: L.insert(0, PBY["things-to-do-in-ella"])
    if km(p["lat"], p["lon"], 6.80, 80.80) < 8 and PBY["horton-plains-worlds-end-guide"] not in L: L.insert(0, PBY["horton-plains-worlds-end-guide"])
    for sl in CATPOST.get(p["category"], []):
        if PBY[sl] not in L: L.append(PBY[sl])
    if p["province"] == "Northern" and PBY.get("jaffna-delft-island-and-the-north") not in L: L.insert(0, PBY["jaffna-delft-island-and-the-north"])
    for q in POSTS:
        if len(L) >= 3: break
        if q not in L: L.append(q)
    return L[:4]


def fit_title(*cands, limit=60):
    for c in cands:
        if len(c) <= limit: return c
    return cands[-1]
def trim(s, n=155):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= n: return s
    cut = s[:n]
    k = max(cut.rfind(". "), cut.rfind("; "))
    if k > 90: return cut[:k+1]
    out = cut.rsplit(" ", 1)[0].rstrip(",;:–-")
    while out.rsplit(" ", 1)[-1].lower() in ("and", "with", "the", "or", "of", "a", "an", "to", "in", "for", "&amp;", "&"):
        out = out.rsplit(" ", 1)[0].rstrip(",;:–-")
    return out + "."
def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t.strip())
    return (m.group(1) if m else t).strip()
def faq_html(faq):
    return '<div class="faq">' + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq) + '</div>'
def faq_ld(faq):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q, a in faq]}
CATCOUNT = {c: sum(1 for p in P if p["category"] == c) for c, _ in CATS}
INDEXED = [p for p in P if not thin(p)]

# ---------- internal links ----------
# Place names that appear in running text become links to that place's page (first mention only, max 5 per text).
# Other names people use for a place are in LINK_NAMES (tools/place_notes.py).
LINK_SKIP = {"Mirissa", "Bentota", "Kitulgala"}  # town names: too vague to link
LINKS = {}
for _p in INDEXED:
    _names = [_p["name"], re.sub(r"\s*\(.*?\)", "", _p["name"])] + LINK_NAMES.get(_p["id"], [])
    for _n in _names:
        if len(_n) >= 4 and _n not in LINK_SKIP: LINKS.setdefault(_n, _p)
LINK_RE = re.compile(r"(?<![\w'])(?<!Mini )(?<!Little )(" + "|".join(re.escape(e(n)) for n in sorted(LINKS, key=len, reverse=True)) + r")(?![\w])")
LINKS_E = {e(n): p for n, p in LINKS.items()}
def linkify(text, self_id=None, depth=1, limit=5, seen=None):
    """Escape text and link the first mention of each known place."""
    seen = set() if seen is None else seen
    if self_id: seen.add(self_id)
    def sub(m):
        p = LINKS_E[m.group(1)]
        if p["id"] in seen or len(seen) > limit: return m.group(0)
        seen.add(p["id"])
        return f'<a href="{"../"*depth}place/{p["slug"]}.html">{m.group(0)}</a>'
    return LINK_RE.sub(sub, e(text))

ALL_WEATHER = TOWN_WEATHER + SMALL_TOWNS
book_blocks.KM = km; book_blocks.AT = {**{t[0]: (t[1], t[2], slug(t[0])) for t in TOWNS}, **{w["town"]: (w["lat"], w["lon"], w["slug"]) for w in ALL_WEATHER}}
WXT = {w["town"]: w for w in ALL_WEATHER}
assert len(WXT) == len({w["slug"] for w in ALL_WEATHER}) == len(ALL_WEATHER), "a town is listed twice"
HEIGHT.update({t: a for t, (_, _, a) in EXTRA_LIVE.items() if a})
LIVE = {}
for t_, la_, lo_ in TOWNS + [(t, a, o) for t, (a, o, _) in EXTRA_LIVE.items()]:
    w_ = WXT.get(t_)
    LIVE[t_] = dict(town=t_, lat=w_["lat"], lon=w_["lon"], alt=w_["alt"]) if w_ else dict(town=t_, lat=la_, lon=lo_, **({"alt": HEIGHT[t_]} if t_ in HEIGHT else {}))
assert sorted(LIVE) == sorted(t for _, ts in LIVE_TOWNS for t in ts), "LIVE_TOWNS in town_weather.py must list every town in seo_data.TOWNS and EXTRA_LIVE once"
WCREDIT = 'Weather: <a href="https://www.met.no/en" rel="noopener">MET Norway</a> (<a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a>), summarised by us.'
WJS = "?v=" + hashlib.sha1(open("assets/weather.js", "rb").read()).hexdigest()[:8]
def wlink(t, up="../"): return f'{up}weather/{WXT[t]["slug"]}.html' if t in WXT else f'{up}weather/#{slug(t)}'
def live_box(t):
    """Current conditions and five days for one town, for pages one folder deep."""
    return f"""<div class="wbox wlive" data-w="{e(json.dumps(LIVE[t], ensure_ascii=False))}"><p class="small" role="status">Loading the live weather for {e(t)}...</p><noscript><p class="note">Live weather needs JavaScript.</p></noscript></div>
<p class="small">{WCREDIT} {f'<a href="../weather/{WXT[t]["slug"]}.html">{e(t)} weather by month</a> · ' if t in WXT else ''}<a href="../weather/">Weather in other towns</a></p>
<script defer src="../assets/weather.js{WJS}"></script>"""
def live_line(t, href="#weather", near=""): return f'<a class="wline" href="{href}" data-wn="{e(json.dumps({**LIVE[t], **({"near": near} if near else {})}, ensure_ascii=False))}">Weather in {e(t)}</a>'
def place_weather(p):
    """The nearest town's live weather, on a place page."""
    t, k = min(((n, km(p["lat"], p["lon"], v["lat"], v["lon"])) for n, v in LIVE.items()), key=lambda x: x[1])
    return live_line(t, wlink(t), f"{fmt_km(k)} away" if k >= 2 else "") + f'<script defer src="../assets/weather.js{WJS}"></script>'
def dist(a, b): return km(a["lat"], a["lon"], b["lat"], b["lon"])
NAMES = collections.Counter(p["name"] for p in P)
DSLUG = {d: f"{slug(d)}-district" for d in {p["district"] for p in P if p["district"]}}
# Nearby and same-category links point to pages with real content; thin pages get one short text line instead.
NEAR, SAME, CLOSE = {}, {}, {}
for p in P:
    others = sorted((x for x in INDEXED if x["id"] != p["id"]), key=lambda x: dist(p, x))
    NEAR[p["id"]] = others[:8]
    nids = {x["id"] for x in NEAR[p["id"]]}
    SAME[p["id"]] = [x for x in others if x["category"] == p["category"] and x["id"] not in nids][:4]
    CLOSE[p["id"]] = sorted((x for x in P if x["id"] != p["id"] and thin(x) and dist(p, x) < 15), key=lambda x: dist(p, x))[:4]
# Every page worth indexing gets at least MIN_IN links from other place pages: its closest neighbours link back.
MIN_IN = 6
INB = {}
for p in INDEXED:
    for x in NEAR[p["id"]] + SAME[p["id"]]: INB.setdefault(x["id"], set()).add(p["id"])
for p in INDEXED:
    for x in sorted((x for x in INDEXED if x["id"] != p["id"]), key=lambda x: dist(p, x)):
        if len(INB.get(p["id"], ())) >= MIN_IN: break
        if x["id"] not in INB.get(p["id"], set()) and len(NEAR[x["id"]]) < 12:
            NEAR[x["id"]].append(p); INB.setdefault(p["id"], set()).add(x["id"])

ROUTES = route_pages.load(); ON_ROUTE = route_pages.on_routes(ROUTES)
# ---------- place pages ----------
shutil.rmtree("place", ignore_errors=True)
for p in P:
    near = sorted(((x, dist(p, x)) for x in NEAR[p["id"]]), key=lambda t: t[1])
    same = [(x, dist(p, x)) for x in SAME[p["id"]]]
    close = CLOSE[p["id"]]
    first = next_steps.top_near(p, near, INDEXED, dist); fids = {x["id"] for x, _ in first}
    near = [t for t in near if t[0]["id"] not in fids]; same = [t for t in same if t[0]["id"] not in fids]
    ref, town, _ = town_ref(p)
    cmb = km(p["lat"], p["lon"], 6.9271, 79.8612)
    sub = p["subcategory"]
    fee = FEES.get(p["id"])
    facts = [("Best time", p["best_time"].split(".")[0] if p["best_time"] else ""), *([("Entry, Sri Lankans", fee["local"]), ("Entry, foreign visitors", fee["foreign"]), ("Open", fee["hours"])] if fee else [("Entry", p["entry_fee"])]), ("Height" if p["category"]=="Waterfalls" else "Elevation", f'{p["height_m"]} m' if p.get("height_m") else ""), ("Nearest town", p["nearest_town"]), ("From Colombo", f"about {round(cmb)} km (straight line)" if cmb > 15 else "")]
    facts = [f for f in facts if f[1]]
    alt = f'{p["name"]}, {sub.lower()} in {p["district"]} District, Sri Lanka'
    if p.get("img"):
        sz = img_size(p["img"]) or (500, 375)
        hero = f'<figure class="hero"><img src="../{e(p["img"])}" alt="{e(alt)}" width="{sz[0]}" height="{sz[1]}" fetchpriority="high"><figcaption><a href="{e(p["photo_page"])}" rel="noopener">{e(photo_caption(p))}</a></figcaption></figure>'
    else:
        hero = f'<div class="hero np" style="--c:{COL[p["category"]]}"><div>{icon(p["category"],40)}<strong>No photo of {e(p["name"])} yet</strong><span>Be the first traveller to share one.</span><a class="btn addph" href="../#{p["id"]}">Add the first photo</a></div></div>'
    desc = p["description"]
    intown = ref.startswith("in ") and town.lower() not in p["name"].lower()
    where_ = f'{ref}, {p["district"]} District, {p["province"]} Province, Sri Lanka' if intown else (f'{p["district"]} District, {p["province"]} Province, Sri Lanka' + ("" if ref.startswith("in ") else f', {ref}'))
    summary = f'{p["name"]} is {article(sub)} {"" if intown else "in "}{where_}.'
    if p.get("height_m"):
        summary += f' It is about {p["height_m"]} m {"high" if p["category"]=="Waterfalls" else "above sea level"}.'
    meta = trim(f'{lead2(desc).rstrip(".")}. {sub} in {p["district"]}, Sri Lanka: map, directions & best time.' if not TPL.search(desc) else f'{p["name"]}: {article(sub)} in {p["district"]} District, Sri Lanka, {ref}. Map, GPS location, directions and nearby places.')
    nm = p["name"]
    s2 = "" if sub.lower() in nm.lower() else f"{sub}, "
    # Google shows these pages for "<place> location" and "<place> location map", so the title says that they have both.
    what = "Location, Map & Best Time" if p["best_time"] else "Location, Map & Directions"
    title = fit_title(*([f'{nm}, Sri Lanka: {what}', f'{nm}: {what}', f'{nm}: Location & Map'] if NAMES[nm] == 1 else [f'{nm}, {p["district"]}: Location & Map']), f'{nm}, {p["district"]}, Sri Lanka', f'{nm}, Sri Lanka', nm)
    if fee and fee["group"]:  # people search for "<place> ticket price"
        what = "Ticket Price, Opening Hours" if fee["hours"] else "Ticket Price, Best Time"
        title = fit_title(f"{nm}: {what} & Map", f"{nm}: {what}", f"{nm}: Ticket Price & Map", f"{nm}: Ticket Price")
        loc, fgn = fee["short"]
        price = (f"{loc} for Sri Lankans, " if not loc.startswith("ask") else "") + f"{fgn} for foreign adults"
        meta = trim(f'{nm} ticket price: {price[:1].lower() + price[1:] if price.startswith("Free") else price}. {"Opening hours, map" if fee["hours"] else "Map"} and directions.')
    cr_html, cr_ld = crumbs([("Places","explore/"),(p["category"],f"explore/{CSLUG[p['category']]}.html"),(p["name"],None)], 1)
    gl = guides_for(p)
    faq = [(f'Where is {nm}?', f'{nm} is {"" if intown else "in "}{where_}' + (f', near {p["nearest_town"]}' if p["nearest_town"] and p["nearest_town"] not in (p["district"], town) and p["nearest_town"] not in nm else '') + f'. GPS coordinates: {p["lat"]:.5f}, {p["lon"]:.5f}.')]
    # How to get there, the best time and nearby places have their own sections above, so the questions don't repeat them.
    if fee: faq += fee_faq(p)
    elif p.get("entry_fee"): faq.append((f'Is there an entry fee for {nm}?', FEE.get(p["entry_fee"], p["entry_fee"].rstrip(".") + ".") + " Fees change, so check the current price on arrival."))
    if p.get("height_m") and p["category"] == "Waterfalls": faq.append((f'How tall is {nm}?', f'{nm} is about {p["height_m"]} m tall. Heights differ between sources, so treat this as a guide.'))
    body = f"""<article class="wrap place">
{cr_html}
{hero}
<p class="kind" style="--c:{COL[p['category']]}">{icon(p['category'],16)} {e(p['category'])} · {e(sub)}</p>
<h1>{e(nm)}</h1>
<p class="where"><a href="../explore/{DSLUG[p['district']]}.html">{e(p['district'])} District</a> · {e(p['province'])} Province</p>
<div class="btns"><a class="btn go" href="https://www.google.com/maps/dir/?api=1&amp;destination={p['lat']},{p['lon']}" rel="noopener">Get directions</a><a class="btn" href="../#{p['id']}">Show on map</a>{SHARE}</div>
{next_steps.near_cards(first, icon, COL, thumbs.small, fmt_km)}
{place_weather(p)}
<p class="lead">{e(summary)}</p>
{('<dl class="facts">'+''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a,b in facts)+'</dl>') if facts else ''}
<h2>About {e(nm)}</h2><p>{linkify(NOTES.get(p["id"], desc), p["id"])}</p>
{tour_blocks.for_place(p, km, f"place-{p['slug']}"[:60]) if p["id"] in NOTES and not thin(p) else ""}
{f'<h2>How to get to {e(nm)}</h2><p>{linkify(p["access"], p["id"], limit=2)}</p>' if p['access'] else ''}
{fee_section(p) if fee else ''}
{f'<h2>Best time to visit</h2><p>{e(p["best_time"])}</p>' if p['best_time'] else ''}
{f'<p class="note">{"The way there and the best season have" if p["id"] in NOTES else "The location and details of this place come from open map data and have"} not been checked by a traveller yet. If you have been here, help other travellers by sharing a photo and tips.</p>' if p['needs_check'] else ''}
<div class="cta"><strong>Been to {e(nm)}?</strong><span>Mark it as visited, save it for your next trip and collect badges on the map.</span><a class="btn go" href="../#{p['id']}">Open {e(nm)} on the map</a></div>
{experience_pages.place_block(globals(), p)}
{'<h2>More places nearby</h2><div class="grid">'+''.join(card(x,1,f' · {fmt_km(d)}') for x,d in near)+'</div>' if near else ''}
{'<p class="small">Also close by, still waiting for details: '+', '.join(maplink(x) for x in close)+'.</p>' if close else ''}
<p><a href="../explore/{DSLUG[p['district']]}.html">All places to visit in {e(p['district'])} District</a></p>
{stays_page.near(p, km, hotel_blocks.for_place(p, 'place-' + p['slug'][:50]) if p['id'] in NOTES and not thin(p) else '')}
<h2>Questions travellers ask about {e(nm)}</h2>
{faq_html(faq)}
{f'<h2>More {e(p["category"].lower())} nearby</h2><div class="grid">'+''.join(card(x,1,f' · {fmt_km(d)}') for x,d in same)+'</div>' if same else ''}
{f'<h2>Routes that stop at {e(nm)}</h2><ul class="more">'+''.join(f'<li><a href="../{r["url"]}">{e(r["title"])}</a></li>' for r in ON_ROUTE[p["id"]][:4])+'</ul>' if p["id"] in ON_ROUTE else ''}
<h2>Travel guides for your trip</h2>
<ul class="more">{''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in gl)}</ul>
<p class="small">Coordinates: {p['lat']:.5f}, {p['lon']:.5f} · Last updated %%UPDATED%% · <a href="../explore/{CSLUG[p['category']]}.html">All {e(p['category'].lower())}</a> · <a href="../about.html">How we check places</a></p>
</article>"""
    st = SCHEMA.get(sub)
    url = BASE + f'place/{p["slug"]}.html'
    ent = {"@context":"https://schema.org","@type":["TouristAttraction", st] if st and st != "Place" else "TouristAttraction","@id":url+"#place","name":nm,"description":desc + (" " + NOTES[p["id"]] if p["id"] in NOTES else ""),
           "geo":{"@type":"GeoCoordinates","latitude":p["lat"],"longitude":p["lon"]},
           "address":{"@type":"PostalAddress","addressRegion":f'{p["province"]} Province',"addressLocality":p["nearest_town"] or p["district"],"addressCountry":"LK"},
           "containedInPlace":{"@type":"AdministrativeArea","name":f'{p["district"]} District, Sri Lanka'},
           "hasMap":f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}","url":url,
           **({"image":BASE+p["img"]} if p.get("img") else {}),
           **({"isAccessibleForFree":True} if re.search(r"\bfree\b", p.get("entry_fee") or "", re.I) else {})}
    ld = [ent, cr_ld, faq_ld(faq)]
    th = thin(p)
    hkey = json.dumps([p, NOTES.get(p["id"])] + ([fee] if fee else []), sort_keys=True)
    write(f'place/{p["slug"]}.html', layout(title, meta, f'place/{p["slug"]}.html', body, 1, p.get("img") or None, ld, "website", "noindex,follow" if th else None, alt,
        {"title": nm, "kicker": p["subcategory"] or p["category"], "sub": f'{p["district"]} District, {p["province"]} Province', "color": COL[p["category"]], "icon": ICON[CICO[p["category"]]]}), hkey)
    if not th: pages.append((f'place/{p["slug"]}.html', p.get("img")))
for old, (oslug, new) in MERGED.items():
    t = by[new]; u = f'{BASE}place/{t["slug"]}.html'
    write(f"place/{oslug}.html", f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(t["name"])}</title><meta name="robots" content="noindex"><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url={u}"></head><body><p>This place has moved to <a href="{u}">{e(t["name"])}</a>.</p></body></html>')

# ---------- category hubs ----------
BEST = {"Waterfalls": "Most waterfalls are fullest from October to January (north-east monsoon) and around May to July in the south-west hills. In the driest months, February to April and August, many shrink to a trickle.",
        "Beaches": "South and west coast beaches are best from about November to April. East coast beaches such as Trincomalee, Pasikudah and Arugam Bay are best from about April to September. Surfing follows the same pattern: the south and west from November to April, Arugam Bay from about April to October.",
        "Hikes & viewpoints": "January to April usually has the clearest skies in the hill country. Start early: views are best before about 10 am, before clouds roll in. The Adam's Peak pilgrimage season runs from December to May.",
        "Camping": "December to April is the driest season in most of the hill country and the south. The east and north are driest from about May to September.",
        "Wildlife": "Yala and Udawalawe are good all year, with February to July often best for Yala. The elephant Gathering at Minneriya and Kaudulla runs from about July to October, peaking in August and September. Whale watching off Mirissa runs from about November to April, and off Trincomalee from about May to September.",
        "Heritage": "The Cultural Triangle is dry and hot most of the year, with heavier rain from October to January. Visit early in the morning or late afternoon to avoid the midday heat.",
        "Lakes, rivers & springs": "Dry zone tanks are fullest after the north-east monsoon, from about December to March. Hill country lakes are pleasant all year. Kitesurfing on the Kalpitiya lagoon is best from May to September."}
MAPBTN = {c: f'<a class="btn" href="../maps/{k}.html">Print this map</a>' for c, k in (("Waterfalls", "sri-lanka-waterfalls-map"), ("Beaches", "sri-lanka-beach-map"))}
shutil.rmtree("explore", ignore_errors=True)
hub = []
def more_on_map(xs):
    if not xs: return ""
    return f'<p class="small">Also on the map, still waiting for details: ' + ' · '.join(maplink(x) for x in sorted(xs, key=lambda x: x["name"])) + '</p>'
# Categories dropped on 2026-12-26: their old addresses lead to the closest page, so saved links and Google results still work.
OLD_CATS = {"hill-country": ("routes/hill-country-route.html", "Hill Country Route"), "water-sports": ("experiences/", "Things to Do in Sri Lanka"), "caves": ("explore/heritage.html", "Heritage Places")}
os.makedirs("explore", exist_ok=True)
for old, (to, t) in OLD_CATS.items():
    u = BASE + to
    write(f"explore/{old}.html", f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(t)}</title><meta name="robots" content="noindex"><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url=../{to}"></head><body><p>This page has moved to <a href="../{to}">{e(t)}</a>.</p></body></html>')
for c, col in CATS:
    L = sorted([p for p in P if p["category"] == c], key=lambda p: (thin(p), not p.get("img"), bool(p["needs_check"]), p["name"]))
    if not L: continue
    byd = {}
    for p in L: byd.setdefault(p["province"] or "Other", []).append(p)
    provs = sorted(byd.items(), key=lambda t: -len(t[1]))
    photo = next((p for p in L if p.get("img")), None)
    lab = LABEL[c]
    cr_html, cr_ld = crumbs([("Places","explore/"),(c,None)], 1)
    rel = [PBY[sl] for sl in CATPOST.get(c, [])]
    faq = [(f"How many {lab} are there in Sri Lanka?", f"{SITE} lists {len(L)} {lab} in Sri Lanka. {provs[0][0]} Province has the most ({len(provs[0][1])})" + (f", followed by {provs[1][0]} Province ({len(provs[1][1])})." if len(provs) > 1 else "."))]
    if c == "Waterfalls":
        T = sorted([p for p in L if p.get("height_m")], key=lambda p: -p["height_m"])[:5]
        faq.append(("What is the tallest waterfall in Sri Lanka?", f"Bambarakanda Falls is the tallest waterfall in Sri Lanka at about {T[0]['height_m']} m, near Kalupahana in Badulla District. The next tallest on the map are " + ", ".join(f"{p['name']} ({p['height_m']} m)" for p in T[1:4]) + "." if T and T[0]["id"] == "W-001" else ""))
    faq.append((f"When is the best time to visit {lab} in Sri Lanka?", BEST.get(c, "")))
    faq = [f for f in faq if f[1]]
    intro = CINTRO.get(c, "").format(n=len(L), top=provs[0][0])
    body = f"""<section class="wrap">
{cr_html}
<h1>{len(L)} {e(lab)} in Sri Lanka</h1>
<p class="lead">{e(intro)}</p>
<p>Tap a place for photos, directions, the best time to visit and what's nearby, or <a href="../">see them all on the map</a>.</p>
<div class="btns"><a class="btn go" href="../#c={CSLUG[c]}">Show {e(c.lower())} on the map</a>{MAPBTN.get(c, "")}</div>
<nav class="jump" aria-label="Jump to province">{''.join(f'<a href="#{slug(pv)}">{e(pv)} <small>{len(xs)}</small></a>' for pv,xs in provs)}</nav>
{''.join(f'<h2 id="{slug(pv)}">{e(c)} in {e(pv)} Province <small>({len(xs)})</small></h2><div class="grid">'+''.join(card(x,1) for x in xs if not thin(x))+'</div>'+more_on_map([x for x in xs if thin(x)]) + ("%%BOOK%%" if k == 0 else "") for k, (pv,xs) in enumerate(provs))}
{experience_pages.category_block(globals(), c)}
<h2>Frequently asked questions</h2>
{faq_html(faq)}
{('<h2>Guides</h2><ul class="more">'+''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in rel)+'</ul>') if rel else ''}
<p class="small"><a href="./">All categories</a> · <a href="../blog/">All travel guides</a> · Last updated %%UPDATED%%</p>
</section>"""
    url = BASE + f"explore/{CSLUG[c]}.html"
    top = [p for p in L if not thin(p)][:30]
    coll = {"@context":"https://schema.org","@type":"CollectionPage","name":f"{len(L)} {lab} in Sri Lanka","url":url,"description":intro,"isPartOf":{"@type":"WebSite","name":SITE,"url":BASE},
            "mainEntity":{"@type":"ItemList","numberOfItems":len(L),"itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"place/{p['slug']}.html","name":p["name"]} for i,p in enumerate(top)]}}
    t = CTITLE[c].format(n=len(L))
    write(f"explore/{CSLUG[c]}.html", layout(fit_title(f"{t} | {SITE}", t), trim(f"Explore all {len(L)} {lab} in Sri Lanka by province, with photos, GPS locations, directions, the best time to visit and nearby places."), f"explore/{CSLUG[c]}.html", body, 1, photo["img"] if photo else None, [coll, cr_ld, faq_ld(faq)],
        card={"title": f"{c} in Sri Lanka", "kicker": f"{len(L)} places on the map", "sub": "Photos, directions and the best time to visit", "color": COL[c], "icon": ICON[CICO[c]]}))
    pages.append((f"explore/{CSLUG[c]}.html", photo["img"] if photo else None))
    hub.append((c, col, len(L), photo))
# ---------- district hubs ----------
DHUB = []
def join_and(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]
for d in sorted(DSLUG):
    L = [p for p in P if p["district"] == d]
    good = sorted((p for p in L if not thin(p)), key=lambda p: (p["id"] not in NOTES, not p.get("img"), bool(p["needs_check"]), p["name"]))
    rest = sorted((p for p in L if thin(p)), key=lambda p: p["name"])
    top = [p for p in good if p["id"] in NOTES or p.get("img")][:6] or good[:3]
    byc = [(c, [p for p in good if p["category"] == c]) for c, _ in CATS]
    byc = sorted([t for t in byc if t[1]], key=lambda t: -len(t[1]))
    if not good: continue
    path = f"explore/{DSLUG[d]}.html"
    c_lat = sum(p["lat"] for p in L)/len(L); c_lon = sum(p["lon"] for p in L)/len(L)
    DHUB.append(dict(d=d, path=path, n=len(L), good=good, top=top, rest=rest, byc=byc, prov=L[0]["province"], at=(c_lat, c_lon), photo=next((p for p in top if p.get("img")), None)))
def picture(p, depth=1):
    """Cover photo with its credit, as on place pages."""
    sz = img_size(p["img"]) or (500, 375)
    alt = f'{p["name"]}, {p["subcategory"].lower()} in {p["district"]} District, Sri Lanka'
    return f'<figure class="hero"><img src="{"../"*depth}{e(p["img"])}" alt="{e(alt)}" width="{sz[0]}" height="{sz[1]}" fetchpriority="high"><figcaption><a href="{e(p["photo_page"])}" rel="noopener">{e(photo_caption(p))}</a></figcaption></figure>'
def town_guide(d, h, g, cr_html, lead, lists):
    """A full town guide (tools/town_guides.py) on top of the district's place lists. Returns body, title, meta, json-ld."""
    t = g["town"]
    picks = [by[i] for i in g["picks"] if i in by and not thin(by[i])]
    ph = next((p for p in picks if p.get("img")), None)
    h["photo"] = ph or h["photo"]
    seen = set()
    link = lambda x: linkify(x, limit=60, seen=seen)
    away = lambda p: (lambda k: f"in {t}" if k < 1.5 else f"about {fmt_km(k) if k < 10 else str(round(k)) + ' km'}")(km(*g["at"], p["lat"], p["lon"]))
    w = WXT.get(t)
    road = g["road"]
    facts = [("From Colombo", f"{road[0]}, {road[1]}")] if road else []
    faq = list(g["faq"])
    if road: faq.append((f"How far is {t} from Colombo?", f"{t} is {road[0]} from Colombo by road, {road[1]}. Times depend on traffic and weather."))
    faq.append((f"How many days do you need in {t}?", g["days"]))
    faq.append((f"When is the best time to visit {t}?", g["best"]))
    food_note = f' For more, see our guide to the <a href="../blog/{g["food_link"][0]}.html">{e(g["food_link"][1])}</a>.' if g.get("food_link") and g["food_link"][0] in PBY else ""
    jump = [("day", "One-day plan"), ("places", "Best places"), ("food", "Food"), ("travel", "Getting there"), ("when", "Best time"), ("all", f"All {h['n']} places")]
    body = f"""<article class="wrap post">
{cr_html}
<h1>{e(g.get("h1") or f"Places to visit in {t}")}</h1>
<p class="byline">By the <a href="../about.html">{SITE} team</a> · Updated %%UPDATED%% · Roads and trains checked {CHECKED}</p>
{picture(ph) if ph else ''}
<div class="quick"><strong>Quick answer</strong><p>{e(g["quick"])}</p></div>
{live_line(t)}
<nav class="jump" aria-label="On this page">{''.join(f'<a href="#{i}">{e(n)}</a>' for i, n in jump)}</nav>
{''.join(f'<p>{e(x)}</p>' for x in g["intro"])}
<h2 id="day">One day in {e(t)}: a simple plan</h2>
<ol class="plan">{''.join(f'<li><b>{e(a)}</b><p>{link(b)}</p></li>' for a, b in g["plan"])}</ol>
<p><b>How long to stay:</b> {e(g["days"])}</p>
{''.join(f'<h2>{e(a)}</h2>' + ''.join(f'<p>{link(x)}</p>' for x in b) for a, b in g.get("extra", []))}
{tour_blocks.for_district(d, t, f"town-{slug(t)}")}
{hotel_blocks.map_box(t, *next(x[1:3] for x in TOWNS if x[0] == t), f'town-{slug(t)}')}
<h2 id="places">Best places in and around {e(t)}</h2>
<ul class="picks">{''.join(f'<li><a href="../place/{p["slug"]}.html"><b>{e(p["name"])}</b></a> <small>({e(away(p))})</small>: {e(lead2(p["description"]))}</li>' for p in picks)}</ul>
<p class="small">Distances are straight lines from {e(g["centre"])}, so the road is longer.</p>
<div class="btns"><a class="btn go" href="../">Open the map</a>{SHARE}</div>
<h2 id="food">What to eat in {e(t)}</h2>
<ul class="picks">{''.join(f'<li><b>{e(a)}</b>: {e(b)}.</li>' for a, b in g["food"])}</ul>
<p>Know a good local place to eat in {e(t)}? <a href="mailto:{CONTACT}?subject={e(t.replace(" ", "%20"))}%20food%20tip">Send us your tip</a> and we will add the best ones.{food_note}</p>
<h2 id="travel">Getting to {e(t)} and around</h2>
{('<dl class="facts">' + ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in facts) + '</dl>') if facts else ''}<p>{e(g["getting"])}</p>
<h2 id="when">Best time to visit {e(t)}</h2>
<p>{e(g["best"])}</p>
{f'<p><a class="btn" href="../weather/{w["slug"]}.html">{e(t)} weather: what to expect in every month</a></p>' if w else ''}
<h2 id="weather">{e(t)} weather now and for the next 5 days</h2>
{live_box(t)}
<h2>Questions travellers ask about {e(t)}</h2>
{faq_html(faq)}
<h2 id="all">All places to visit in {e(d)} District</h2>
<p>{e(lead)}</p>
{lists}
</article>"""
    title = fit_title(g["title"] if g.get("title") else f"Places to Visit in {t}: 1-Day Plan, Food & Best Time", f"Places to Visit in {t}: 1-Day Plan & Food", f"Places to Visit in {t}, Sri Lanka")
    meta = trim(f'{"Things to do" if g.get("h1") else "Places to visit"} in {t}, Sri Lanka: {", ".join(p["name"].split(" (")[0].split(",")[0] for p in picks[:3])} and more, with a one-day plan and food.')
    return body, title, meta, [faq_ld(faq)]
for h in DHUB:
    d, good, top, rest = h["d"], h["good"], h["top"], h["rest"]
    cr_html, cr_ld = crumbs([("Places","explore/"),(f"{d} District",None)], 1)
    others = sorted((x for x in DHUB if x["d"] != d), key=lambda x: km(*h["at"], *x["at"]))[:5]
    cc = {}
    for p in good + rest: cc[p["category"]] = cc.get(p["category"], 0) + 1
    ccs = join_and([f"{n} {LABEL[c] if n > 1 else 'in ' + c.lower()}" for c, n in sorted(cc.items(), key=lambda t: -t[1])[:3]])
    lead = f"{SITE} has {h['n']} places to visit in {d} District, {h['prov']} Province, including {ccs}. Start with {join_and([p['name'] for p in top[:4]])}."
    gcount = {}
    for p in good:
        for q in MENTION.get(p["id"], []): gcount[q["slug"]] = gcount.get(q["slug"], 0) + 1
    own = DISTPOST.get(d, [])
    gl = [PBY[s] for s in own + [s for s, _ in sorted(gcount.items(), key=lambda t: -t[1]) if s not in own][:4]] or [PBY["places-to-visit-in-sri-lanka"]]
    tg = TOWN_GUIDES.get(d); dt = DISTRICT_TOWN.get(d, d)
    stay_in = [t["town"] for t in STAY_TOWNS if WXT[t["town"]]["district"] == d]
    lists = f"""{experience_pages.district_block(globals(), d)}
{''.join(f'<h2>{e(c)} in {e(d)} <small>({len(xs)})</small></h2><div class="grid">'+''.join(card(x,1) for x in xs)+f'</div><p class="small"><a href="{CSLUG[c]}.html">All {e(LABEL[c])} in Sri Lanka</a></p>' for c, xs in h["byc"])}
{('<h2>More places on the map</h2><p>These spots are on the map but we have not checked their details yet.</p><p class="small">' + ' · '.join(maplink(x) for x in rest) + '</p>') if rest else ''}
{('<h2>Where to stay</h2><ul class="more">' + ''.join(f'<li><a href="../stays/{slug(x)}.html">Where to stay in {e(x)}</a></li>' for x in stay_in) + '</ul>') if stay_in else ''}
<h2>Travel guides</h2><ul class="more">{''.join(f'<li><a href="../blog/{q["slug"]}.html">{e(q["title"])}</a></li>' for q in gl)}</ul>
<h2>Nearby districts</h2><ul class="more">{''.join(f'<li><a href="{DSLUG[x["d"]]}.html">Places to visit in {e(x["d"])} District</a></li>' for x in others)}</ul>
<p>Been here? <a href="../maps/my-sri-lanka-map.html">Mark {e(d)} on your own Sri Lanka map</a>, or print the <a href="../maps/sri-lanka-district-map.html">district map of Sri Lanka</a>.</p>
<p class="small"><a href="./">All categories and districts</a> · Last updated %%UPDATED%%</p>"""
    if tg:
        body, title, meta, extra_ld = town_guide(d, h, tg, cr_html, lead, lists)
    else:
        extra_ld = []
        title = fit_title(f"Places to Visit in {d} District, Sri Lanka | {SITE}", f"Places to Visit in {d} District, Sri Lanka", f"Places to Visit in {d}, Sri Lanka")
        meta = trim(f"Places to visit in {d} District, Sri Lanka: {', '.join(p['name'] for p in top[:3])} and more, with maps and directions.")
        body = f"""<section class="wrap">
{cr_html}
<h1>Places to visit in {e(d)} District</h1>
<p class="lead">{e(lead)}</p>
<h2>Best places to start with</h2>
<ul class="picks">{''.join(f'<li><a href="../place/{p["slug"]}.html"><b>{e(p["name"])}</b></a>: {e(lead2(p["description"]))}</li>' for p in top)}</ul>
<h2 id="weather">Weather in {e(dt)} now and for the next 5 days</h2>
{live_box(dt)}
%%BOOK%%
{lists}
</section>"""
    thin_hub = len(good) < 5
    coll = {"@context":"https://schema.org","@type":"CollectionPage","name":f"Places to visit in {d} District","url":BASE+h["path"],"dateModified":"%%UPDATED%%","isPartOf":{"@type":"WebSite","name":SITE,"url":BASE},
            "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"place/{p['slug']}.html","name":p["name"]} for i,p in enumerate(good[:30])]}}
    ph = h["photo"]["img"] if h["photo"] else None
    write(h["path"], layout(title, meta, h["path"], body, 1, ph, [coll, cr_ld] + extra_ld, robots="noindex,follow" if thin_hub else None,
        card={"title": f"Places to visit in {tg['town']}" if tg else f"Places to visit in {d} District", "kicker": "Town guide" if tg else f"{h['n']} places on the map", "sub": f"{h['prov']} Province, Sri Lanka", "color": "#1a56a0", "icon": ""}))
    if not thin_hub: pages.append((h["path"], ph))
cr_html, cr_ld = crumbs([("Places",None)], 1)
body = f"""<section class="wrap">
{cr_html}
<h1>Explore Sri Lanka: {len(P)} places by category and district</h1>
<p class="lead">{SITE} covers {len(P)} places to visit across all 25 districts of Sri Lanka: {", ".join(f"{n} {LABEL[c]}" for c,_,n,_ in hub[:-1])} and {hub[-1][2]} {LABEL[hub[-1][0]]}. Pick a category, a town or a district to explore, or <a href="../">open the map</a>. Short of time? Start with the <a href="../blog/places-to-visit-in-sri-lanka.html">25 best places to visit</a>, or see the <a href="../near-me/">tourist places near you</a>.</p>
<div class="cats">{''.join(f'<a class="cat" href="{CSLUG[c]}.html" style="--c:{col}{";background-image:url(../"+e(thumbs.small(ph["img"]))+")" if ph else ""}"><span><b>{e(c)}</b><small>{n} places</small></span></a>' for c,col,n,ph in hub)}</div>
<h2>Town guides</h2>
<nav class="jump" style="flex-wrap:wrap;position:static" aria-label="Town guides">{''.join(f'<a href="{DSLUG[d]}.html">{e(g["town"])}</a>' for d, g in TOWN_GUIDES.items())}</nav>
<h2>Places to visit by district</h2>
<nav class="jump" style="flex-wrap:wrap" aria-label="Districts">{''.join(f'<a href="{DSLUG[h["d"]]}.html">{e(h["d"])} <small>{h["n"]}</small></a>' for h in DHUB)}</nav>
<p>Prefer paper? Get the <a href="../maps/">free printable maps of Sri Lanka</a>, with districts, roads, beaches and waterfalls.</p>
</section>"""
coll = {"@context":"https://schema.org","@type":"CollectionPage","name":"Places to visit in Sri Lanka","url":BASE+"explore/","mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"explore/{CSLUG[c]}.html","name":c} for i,(c,_,_,_) in enumerate(hub)]}}
write("explore/index.html", layout("Explore Sri Lanka: Places by Category, Town and District", trim(f"Explore {len(P)} places in Sri Lanka by category, town or district: waterfalls, beaches, hikes, parks and temples, with maps and directions."), "explore/", body, 1, None, [coll, cr_ld]))
pages.append(("explore/", None))

# ---------- magazine cards ----------
MAGPATHS = [p for _, L in MAGAZINE for p in L]
def mag_entry(path):
    """Title, text and photo of one magazine article."""
    if path in MAG_EXTRA:
        t, d, i = MAG_EXTRA[path]
        return dict(path=path, title=t, desc=d, img=by[i].get("img"))
    post, items = next((b[0], b[1]) for b in BUILT if path == f"blog/{b[0]['slug']}.html")
    pic = next((by[i]["img"] for i in post.get("cover", []) if by.get(i, {}).get("img")), None) or next((x["p"]["img"] for x in items if x["p"].get("img")), None)
    return dict(path=path, title=post["title"], desc=post["desc"], img=pic)
def mag_card(path, depth=1, lead=False, hx="h3"):
    m = mag_entry(path); up = "../"*depth
    sz = img_size(m["img"]) or (500, 375) if m["img"] else None
    img = f'<img src="{up}{e(m["img"])}" alt="" width="{sz[0]}" height="{sz[1]}" {"fetchpriority=\"high\"" if lead else "loading=\"lazy\""}>' if m["img"] else ""
    return f'<a class="mcard{" mlead" if lead else ""}" href="{up}{m["path"]}">{img}<span><{hx}>{e(m["title"])}</{hx}><small>{e(m["desc"])}</small></span></a>'
def mag_more(path, n=3):
    """The next articles in the running order, for the end of a magazine article."""
    k = MAGPATHS.index(path); nxt = (MAGPATHS[k+1:] + MAGPATHS[:k])[:n]
    return '<h2>More from the magazine</h2><div class="mgrid">' + "".join(mag_card(x) for x in nxt) + '</div><p><a href="../magazine/">All magazine articles</a></p>'
def out_links(t, own):
    for phrase, sl in OUT_LINKS.items():
        if sl != own: t = t.replace(phrase, f'<a href="{sl}.html">{phrase}</a>', 1)
    return t

# ---------- weather pages ----------
shutil.rmtree("weather", ignore_errors=True)
r0 = lambda v: str(int(v + 0.5))
driest = lambda w: join_and([MON[i] for i in sorted(sorted(range(12), key=lambda i: w["mm"][i]*w["wet"][i])[:3])])
wettest = lambda w: join_and([MON[i] for i in sorted(sorted(range(12), key=lambda i: -w["mm"][i])[:2])])
two_driest = lambda w: join_and([MON[i] for i in sorted(sorted(range(12), key=lambda i: w["mm"][i]*w["wet"][i])[:2])])
def wlabel(n): return "Mostly dry" if n < 8 else "Some rain" if n < 13.5 else "Often wet"
def wlinks(ids): return [[p["name"].split(" (")[0].split(",")[0], f'../place/{p["slug"]}.html'] for p in (by[i] for i in ids if i in by) if not thin(p)]
REAL = {"Negombo": "Katunayake", "Arugam Bay": "Pottuvil"}   # the station behind that town's page
def station(n): return STATIONS.get(n) or next(w for w in TOWN_WEATHER if w["town"] == n)
for w in ALL_WEATHER:
    t = w["town"]; path = f"weather/{w['slug']}.html"
    cr_html, cr_ld = crumbs([("Weather", "weather/"), (t, None)], 1)
    data = dict(town=t, lat=w["lat"], lon=w["lon"], alt=w["alt"], dry=wlinks(w["dry"]), rain=wlinks(w["rain"]), dryTip=w["dry_tip"], rainTip=w["rain_tip"])
    small = "near" in w
    if small:
        a, b = (station(n) for n in w["near"]); an, bn = (REAL.get(n, n) for n in w["near"])
        da, db = (r0(km(w["lat"], w["lon"], *STATION_AT.get(n, (station(n)["lat"], station(n)["lon"])))) for n in w["near"])
        sl = lambda n: f'<a href="{WXT[n]["slug"]}.html">{e(REAL.get(n, n))}</a>' if n in WXT else e(n)
        rows = "".join(f'<tr data-m="{i}"><th scope="row">{MON[i][:3]}<span class="mfull">{MON[i][3:]}</span></th><td>{r0(a["hi"][i])}° / {r0(a["lo"][i])}°</td><td>{r0(a["mm"][i])} mm</td><td>{r0(b["hi"][i])}° / {r0(b["lo"][i])}°</td><td>{r0(b["mm"][i])} mm</td></tr>' for i in range(12))
        months = f"""<h3>Figures from the nearest weather stations</h3>
<p>{e(t)} has no weather station with public long-term averages, so we do not show other towns' numbers as its own. These are the averages at {sl(w['near'][0])}, about {da} km away, and {sl(w['near'][1])}, about {db} km away. {e(w["between"])}</p>
<div class="tblwrap"><table class="tbl wtbl"><caption>Average day and night temperature and rain near {e(t)}, 1991 to 2020</caption><thead><tr><th scope="col">Month</th><th scope="col">{e(an)}</th><th scope="col">Rain</th><th scope="col">{e(bn)}</th><th scope="col">Rain</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">Averages: <a href="{SOURCE_URL}" rel="noopener">WMO climate normals 1991 to 2020</a>. Distances are straight lines.</p>"""
    top_mm = 0 if small else max(w["mm"])
    row = lambda i: f'<tr data-m="{i}"><th scope="row">{MON[i][:3]}<span class="mfull">{MON[i][3:]}</span></th><td>{r0(w["hi"][i])}°</td><td>{r0(w["lo"][i])}°</td><td>{r0(w["mm"][i])} mm<span class="rbar" style="width:{max(2, w["mm"][i]/top_mm*100):.0f}%"></span></td><td>{r0(w["wet"][i])}</td><td>{wlabel(w["wet"][i])}</td></tr>'
    tg = TOWN_GUIDES.get(w["district"])
    gt = ("../blog/things-to-do-in-ella.html", "Things to do in Ella", "See our guide with the best walks, waterfalls and viewpoints.") if t == "Ella" else (f'../explore/{DSLUG[w["district"]]}.html',) + ((f"{t} town guide", "See our guide with a one-day plan, local food and how to get there.") if tg and tg["town"] == t else (f'Places to visit in {w["district"]} District', f"See the places to visit in and around {t} on one page."))
    near_w = sorted((x for x in ALL_WEATHER if x is not w), key=lambda x: km(w["lat"], w["lon"], x["lat"], x["lon"]))[:12]
    cards_ = lambda ids: '<div class="grid">' + "".join(card(by[i], 1) for i in ids if i in by and not thin(by[i])) + '</div>'
    ph = next((by[i] for i in w["dry"] if by[i].get("img")), None)
    if not small: months = f"""<div class="tblwrap"><table class="tbl wtbl"><caption>Average weather in {e(t)}{" (measured at " + e(w["station"]) + ")" if w.get("station_note") else ""}, 1991 to 2020</caption><thead><tr><th scope="col">Month</th><th scope="col">Day</th><th scope="col">Night</th><th scope="col">Rain</th><th scope="col">Rainy days</th><th scope="col">In short</th></tr></thead><tbody>{''.join(row(i) for i in range(12))}</tbody></table></div>
<p class="small">Averages: <a href="{SOURCE_URL}" rel="noopener">WMO climate normals 1991 to 2020</a>, {e(w["station"])} station. {e(w["station_note"]) + " " if w.get("station_note") else ""}A rainy day has at least 1 mm of rain.</p>"""
    js_usual = 'p.innerHTML="<b>Usual for "+c[0]+" nearby:</b> "+c[2]+" of rain at __A__ and "+c[4]+" at __B__, with days of about "+c[1].split("°")[0]+"°C and "+c[3].split("°")[0]+"°C.";'.replace('__A__', an).replace('__B__', bn) if small else 'p.innerHTML="<b>Usual for "+c[0]+":</b> about "+c[1]+"C by day and "+c[2]+"C at night, with "+c[3]+" of rain over "+c[4]+" days in the month.";'
    body = f"""<article class="wrap post">
{cr_html}
<h1>{e(t)} weather today, 5-day forecast and best months</h1>
<p class="lead">{e(w["lead"])}</p>
<div class="wbox" data-w="{e(json.dumps(data, ensure_ascii=False))}"><p class="small" role="status">Loading the live weather for {e(t)}...</p><noscript><p class="note">Live weather needs JavaScript. The usual weather for each month is below.</p></noscript></div>
<p id="wusual" hidden></p>
<p class="small">{WCREDIT} Forecasts for the hills and for afternoon storms can be wrong. For official warnings, see the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a>.</p>
<h2 id="months">{e(t)} weather by month</h2>
{''.join(f'<p>{e(x)}</p>' for x in w["about"])}
{months}
<h2>Best time to visit {e(t)}</h2><p>{e(w["best"])}</p>
<h2>What to pack</h2><p>{e(w["pack"])}</p>
<h2>Where to go on a dry day</h2><p>{e(w["dry_tip"])}</p>{cards_(w["dry"])}
<h2>Where to go when it rains</h2><p>{e(w["rain_tip"])}</p>{cards_(w["rain"])}
<div class="cta"><strong>Planning a day in {e(t)}?</strong><span>{gt[2]}</span><a class="btn go" href="{gt[0]}">{e(gt[1])}</a></div>
%%BOOK%%
<h2>Questions about {e(t)} weather</h2>
{faq_html(w["faq"])}
<h2>Weather in other towns</h2><ul class="more">{''.join(f'<li><a href="{x["slug"]}.html">{e(x["town"])} weather</a></li>' for x in near_w)}{f'<li><a href="../stays/{w["slug"]}.html">Where to stay in {e(t)}</a></li>' if f'stays/{w["slug"]}.html' in STAY_PATHS else ''}<li><a href="./">Live weather in all {len(LIVE)} towns</a></li><li><a href="../blog/best-time-to-visit-sri-lanka.html">Best time to visit Sri Lanka</a></li></ul>
<p class="small">Last updated %%UPDATED%%</p>
<script>(function(){{var r=document.querySelector('[data-m="'+new Date(Date.now()+198e5).getUTCMonth()+'"]');if(!r)return;r.className="now";var c=[].map.call(r.cells,function(x){{return x.textContent}}),p=document.getElementById("wusual");{js_usual}p.hidden=false}})()</script>
<script defer src="../assets/weather.js{WJS}"></script>
</article>"""
    page_ld = {"@context":"https://schema.org","@type":"WebPage","name":f"{t} weather","url":BASE+path,"dateModified":"%%UPDATED%%","about":{"@type":"City","name":t,"geo":{"@type":"GeoCoordinates","latitude":w["lat"],"longitude":w["lon"]}},"isPartOf":{"@type":"WebSite","name":SITE,"url":BASE}}
    meta = trim(f"{t} weather now and a 5-day forecast. {w['lead']}") if small else trim(f"{t} weather now, a 5-day forecast, and average temperature and rain for every month. Driest: {two_driest(w)}. Wettest: {wettest(w)}.")
    write(path, layout(fit_title(f"{t} Weather Today, 5-Day Forecast & Best Months", f"{t} Weather Today & 5-Day Forecast"), meta, path, body, 1, ph["img"] if ph else None, [page_ld, cr_ld, faq_ld(w["faq"])],
        card={"title": f"{t} weather", "kicker": "5-day forecast", "sub": "Live now, with the best months to visit" if small else "Rain and temperature for every month", "color": "#1f7fd6", "icon": ""}))
    pages.append((path, ph["img"] if ph else None))
cr_html, cr_ld = crumbs([("Weather", None)], 1)
GUIDE_OF = {DISTRICT_TOWN.get(d, d): f"../explore/{DSLUG[d]}.html" for d in DSLUG}
if "things-to-do-in-ella" in PBY: GUIDE_OF["Ella"] = "../blog/things-to-do-in-ella.html"
def wcard(t):
    g = f' data-guide="{GUIDE_OF[t]}"' if t in GUIDE_OF and t not in WXT else ""
    return f'<a class="wtown" href="{WXT[t]["slug"] + ".html" if t in WXT else "#" + slug(t)}"{g}><b>{e(t)}</b><span class="wmini" data-wm="{e(json.dumps(LIVE[t], ensure_ascii=False))}">Loading...</span></a>'
wfaq = [("Which part of Sri Lanka is dry now?", "As a rule, the south and west coasts and the hills are driest from about December to March, and the north and east from about May to September. When one side has its monsoon, the other is usually sunny."),
        ("When are the monsoons in Sri Lanka?", "The south-west monsoon runs from about May to September and brings rain to the south, west and hill country. The north-east monsoon runs from about December to February and affects the north and east. In between, especially in October and November, thunderstorms are common almost everywhere.")]
body = f"""<section class="wrap">
{cr_html}
<h1>Sri Lanka weather today, town by town</h1>
<p class="lead">See the weather right now in {len(LIVE)} towns across Sri Lanka. Tap a town for rain, wind and the next five days.</p>
<p><a class="btn" href="../#weather">See the weather on the map</a></p>
<nav class="jump" aria-label="Regions">{''.join(f'<a href="#r-{slug(r)}">{e(r)}</a>' for r, _ in LIVE_TOWNS)}<a href="#months">Best months</a></nav>
<div id="wpanel" hidden><h2 tabindex="-1">Weather now</h2><div class="wbox wlive"></div><p class="wguide"></p></div>
{''.join(f'<h2 id="r-{slug(r)}">{e(r)}</h2><div class="cats">' + ''.join(wcard(t) for t in ts) + '</div>' for r, ts in LIVE_TOWNS)}
<noscript><p class="note">Live weather needs JavaScript. The usual weather for the main towns is below.</p></noscript>
<p class="small">{WCREDIT} Figures are estimates for each hour, not readings from a thermometer in the town. For official warnings, see the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a>.</p>
<h2 id="months">Driest and wettest months</h2>
<div class="tblwrap"><table class="tbl"><thead><tr><th scope="col">Town</th><th scope="col">Driest months</th><th scope="col">Wettest months</th><th scope="col">Average highs</th></tr></thead><tbody>{''.join(f'<tr><td><a href="{w["slug"]}.html">{e(w["town"])}</a></td><td>{driest(w)}</td><td>{wettest(w)}</td><td>{r0(min(w["hi"]))} to {r0(max(w["hi"]))}°C</td></tr>' for w in TOWN_WEATHER)}</tbody></table></div>
<p class="small">Averages: <a href="{SOURCE_URL}" rel="noopener">WMO climate normals 1991 to 2020</a>.</p>
<h2>Sri Lanka's two monsoons</h2>
{faq_html(wfaq)}
<p>For a month by month plan of the whole island, read <a href="../blog/best-time-to-visit-sri-lanka.html">the best time to visit Sri Lanka</a>.</p>
<p class="small">Last updated %%UPDATED%%</p>
<script defer src="../assets/weather.js{WJS}"></script>
</section>"""
write("weather/index.html", layout(f"Sri Lanka Weather Today: Live in {len(LIVE)} Towns", f"Live weather in {len(LIVE)} Sri Lankan towns, from Colombo and Kandy to Ella, Mirissa and Arugam Bay: temperature, rain and wind now, plus 5-day forecasts.", "weather/", body, 1, None, [cr_ld, faq_ld(wfaq)],
    card={"title": "Sri Lanka weather by town", "kicker": "Live weather", "sub": f"Now and the next 5 days in {len(LIVE)} towns", "color": "#1f7fd6", "icon": ""}))
pages.append(("weather/", None))

# ---------- blog ----------
shutil.rmtree("blog", ignore_errors=True)
posts = []
for post, items, intro, outro in BUILT:
    inmag = f"blog/{post['slug']}.html" in MAGPATHS
    cr_html, cr_ld = crumbs([("Travel magazine","magazine/") if inmag else ("Travel guides","blog/"),(post["title"],None)], 1)
    cover = next((by[i]["img"] for i in post.get("cover", []) if by.get(i, {}).get("img")), None) or next((x["p"]["img"] for x in items if x["p"].get("img")), None)
    cp = next((by[i] for i in post.get("cover", []) if by.get(i, {}).get("img")), None) or next((x["p"] for x in items if x["p"].get("img")), None)
    cover_alt = f'{cp["name"]}, {cp["district"]} District, Sri Lanka' if cp else ""
    csz = (img_size(cover) or (900, 480)) if cover else None
    quick = post.get("quick"); quick = quick(items, ctx) if callable(quick) else quick
    pfaq = post.get("faq") or []; pfaq = pfaq(items, ctx) if callable(pfaq) else pfaq
    before = next_steps.link_tables(post["slug"], post["before"](ctx), LINKS, {g["town"]: f"explore/{DSLUG[d]}.html" for d, g in TOWN_GUIDES.items()}) if post.get("before") else ""
    secs = []
    num = post.get('numbered', True)
    more = [it for it in items if thin(it["p"])]
    items = [it for it in items if not thin(it["p"])]
    hx = "h3" if post.get("before") else "h2"
    for n, it in enumerate(items, 1):
        p = it["p"]
        sz = img_size(p["img"]) if p.get("img") else None
        img = f'<img src="../{e(p["img"])}" alt="{e(p["name"])}, {e(p["subcategory"].lower())} in {e(p["district"])} District" loading="lazy" width="{sz[0] if sz else 760}" height="{sz[1] if sz else 420}">' if p.get("img") else ""
        secs.append(f"""<section class="item"><{hx}>{str(n)+'. ' if num else ''}<a href="../place/{p['slug']}.html">{e(p['name'])}</a></{hx}>
{img}<p class="meta">{e(p['subcategory'])} · {e(p['district'])} District{(' · '+e(it['extra'])) if it.get('extra') else ''}</p>
<p>{linkify(it.get('text') or p['description'], p['id'], limit=2)}</p>
{f'<p><b>When to go:</b> {e(p["best_time"])}</p>' if p['best_time'] else ''}
{f'<p><b>Getting there:</b> {e(p["access"])}</p>' if p['access'] else ''}
<p class="links"><a href="../place/{p['slug']}.html">Full guide to {e(p['name'])}</a> · <a href="../#{p['id']}">See on the map</a> · <a href="https://www.google.com/maps/dir/?api=1&amp;destination={p['lat']},{p['lon']}" rel="noopener">Directions</a></p></section>""")
    tcol = post.get("table_col")
    table = ""
    if items and post.get("table", True) and len(items) >= 4:
        table = ('<div class="tblwrap"><table class="tbl"><caption>' + e(post.get("table_caption") or f"At a glance: {post['title']}") + '</caption><thead><tr><th scope="col">Place</th><th scope="col">District</th>'
                 + (f'<th scope="col">{e(tcol)}</th>' if tcol else '') + '<th scope="col">Best time</th></tr></thead><tbody>'
                 + "".join(f'<tr><td><a href="../place/{it["p"]["slug"]}.html">{e(it["p"]["name"])}</a></td><td>{e(it["p"]["district"])}</td>' + (f'<td>{e(it.get("extra") or "")}</td>' if tcol else '') + f'<td>{e(first_sentence(it["p"]["best_time"]).rstrip(".") if it["p"]["best_time"] else "Any time")}</td></tr>' for it in items)
                 + '</tbody></table></div>')
    seen = {it["p"]["id"] for it in items}  # already linked from their own section
    lim = len(seen) + 8
    body = f"""<article class="wrap post">
{cr_html}
<h1>{e(post['title'])}</h1>
<p class="byline">By the <a href="../about.html">{SITE} team</a> · Published {post.get('date', TODAY)} · Updated %%UPDATED%%</p>
{f'<img class="cover" src="../{e(cover)}" alt="{e(cover_alt)}" width="{csz[0]}" height="{csz[1]}" fetchpriority="high"><p class="small cred"><a href="{e(cp["photo_page"])}" rel="noopener">{e(cp["name"])}. {e(photo_caption(cp))}</a></p>' if cover else ''}
{f'<div class="quick"><strong>Quick answer</strong><p>{e(quick)}</p></div>' if quick else ''}
{next_steps.map_button(post["slug"], items, by)}
{live_line("Ella", wlink("Ella")) + f'<script defer src="../assets/weather.js{WJS}"></script>' if post["slug"] == "things-to-do-in-ella" else ''}
{''.join(f'<p class="lead">{linkify(x, limit=lim, seen=seen)}</p>' if i==0 else f'<p>{linkify(x, limit=lim, seen=seen)}</p>' for i,x in enumerate(intro))}
{before}
{table}
{tour_blocks.for_guide(post['slug'])}
{''.join(secs)}
%%BOOK%%
{('<h2>More places on the map</h2><p>These spots are on the map but we have not checked their details yet. If you visit one, share a photo and tips.</p><ul class="more">' + ''.join(f'<li>{maplink(it["p"])} · {e(it["p"]["subcategory"])}, {e(it["p"]["district"])} District</li>' for it in more) + '</ul>') if more else ''}
{''.join(f'<p>{out_links(linkify(x, limit=lim, seen=seen), post["slug"])}</p>' for x in outro)}
{('<h2>Frequently asked questions</h2>' + faq_html(pfaq)) if pfaq else ''}
<div class="cta"><strong>Plan it on the map</strong><span>Save the places you like, mark the ones you've visited and unlock badges as you explore Sri Lanka.</span><a class="btn go" href="../">Open {SITE}</a></div>
{mag_more(f"blog/{post['slug']}.html") if inmag else ''}
<h2>More guides</h2><ul class="more">{''.join(f'<li><a href="{q["slug"]}.html">{e(q["title"])}</a></li>' for q in POSTS if q is not post and not (inmag and f"blog/{q['slug']}.html" in MAGPATHS))}</ul>
</article>"""
    url = BASE + f"blog/{post['slug']}.html"
    art = {"@context":"https://schema.org","@type":"Article","headline":post["title"],"description":post["desc"],"datePublished":post.get("date",TODAY),"dateModified":"%%UPDATED%%",
           "author":{"@type":"Organization","name":f"{SITE} team","url":BASE+"about.html"},"publisher":ORG,"mainEntityOfPage":url,"inLanguage":"en",
           "about":{"@type":"Country","name":"Sri Lanka"}, **({"image":BASE+cover} if cover else {})}
    ld = [art, cr_ld]
    if items: ld.append({"@context":"https://schema.org","@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"place/{x['p']['slug']}.html","name":x['p']['name']} for i,x in enumerate(items)]})
    if pfaq: ld.append(faq_ld(pfaq))
    write(f"blog/{post['slug']}.html", layout(fit_title(post["title"] + f" | {SITE}", post["title"]), trim(post["desc"]), f"blog/{post['slug']}.html", body, 1, cover, ld, "article", None, cover_alt,
        {"title": post["title"], "kicker": "Travel magazine" if inmag else "Travel guide", "sub": "", "color": "#1a56a0", "icon": ""}))
    pages.append((f"blog/{post['slug']}.html", cover))
    posts.append((post, cover, len(items)))
cr_html, cr_ld = crumbs([("Travel guides",None)], 1)
body = f"""<section class="wrap">
{cr_html}
<h1>Sri Lanka travel guides</h1>
<p class="lead">Practical, free guides to Sri Lanka's waterfalls, beaches, hikes, trains, wildlife and ancient cities, written by the {SITE} team and built from the {len(P)} places on our map.</p>
<div class="cta"><strong>Need a full plan?</strong><span>See {len(ROUTES)} ready-made routes, from 3 to 21 days, with a map and a plan for every day.</span><a class="btn go" href="../routes/">Choose a route</a></div>
<div class="posts">{''.join(f'<a class="postcard" href="{q["slug"]}.html">{f"<img class=th src=\"../{e(c)}\" alt=\"\" loading=lazy decoding=async width=500 height=333>" if c else "<span class=\"th np\"></span>"}<span><b>{e(q["title"])}</b><small>{e(q["desc"])}</small></span></a>' for q,c,n in posts)}</div>
</section>"""
coll = {"@context":"https://schema.org","@type":"CollectionPage","name":"Sri Lanka travel guides","url":BASE+"blog/","mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+f"blog/{q['slug']}.html","name":q["title"]} for i,(q,_,_) in enumerate(posts)]}}
write("blog/index.html", layout(fit_title(f"Sri Lanka travel guides: where to go, when and how | {SITE}", "Sri Lanka travel guides: where to go, when and how"), "Free Sri Lanka travel guides: places to visit, best time to go, itineraries, the Ella train, waterfalls, beaches by season, national parks and hikes.", "blog/", body, 1, None, [coll, cr_ld]))
pages.append(("blog/", None))

# ---------- ticket prices, trains, buses ----------
for d in ("ticket-prices", "trains", "buses"): shutil.rmtree(d, ignore_errors=True)
for q in practical_build(dict(by=by, crumbs=crumbs, faq_html=faq_html, faq_ld=faq_ld, card=card, BASE=BASE, SITE=SITE, TODAY=TODAY)):
    fn = q["path"] + ("index.html" if q["path"].endswith("/") else "")
    write(fn, layout(fit_title(f'{q["title"]} | {SITE}', q["title"]), trim(q["desc"]), q["path"], q["body"], 1, q["img"], q["ld"], "article", card=q["card"]))
    pages.append((q["path"], q["img"]))

# ---------- travel budget calculator (prices in tools/budget_data.py) ----------
cr, cr_ld = crumbs([("Travel budget calculator", None)], 1)
bfaq = budget_page.faq()
bbody = f"""<article class="wrap bud">{cr}{budget_page.body(by)}
<h2>Common questions</h2>{faq_html(bfaq)}
<h2>Plan the rest of your trip</h2><ul class="more"><li><a href="../routes/">Sri Lanka itineraries from 3 to 21 days</a></li><li><a href="../blog/best-time-to-visit-sri-lanka.html">Best time to visit Sri Lanka, month by month</a></li><li><a href="../">Find places on the map</a></li></ul>
<p class="small">Last updated %%UPDATED%%</p></article>"""
bapp = {"@context":"https://schema.org","@type":"WebApplication","name":"Sri Lanka travel budget calculator","url":BASE+"budget/","applicationCategory":"TravelApplication","operatingSystem":"Any","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"LKR"},"publisher":{"@id":BASE+"#org"}}
write("budget/index.html", layout("Sri Lanka travel budget calculator: trip cost per person", "Free Sri Lanka trip cost calculator. Estimate accommodation, food, transport and activities per person, in rupees or dollars, for locals and foreigners.", "budget/", bbody, 1, None, [bapp, cr_ld, faq_ld(bfaq)],
    head=budget_page.HEAD, card={"title": "What will your Sri Lanka trip cost?", "kicker": "Travel budget calculator", "sub": "Stay, food, transport and activities, per person", "color": "#1a56a0", "icon": ""}))
pages.append(("budget/", None))
# The same prices as plain data, for other tools on the site
json.dump({"checked": budget_page.CHECKED, "currency": "LKR", **budget_page.DATA}, open("budget/prices.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# ---------- magazine front page ----------
first = MAGPATHS[0]
cr_html, cr_ld = crumbs([("Travel magazine",None)], 1)
body = f"""<section class="wrap mag">
{cr_html}
<h1>Sri Lanka Travel Magazine</h1>
<p class="lead">Good places to go, eat and swim, who they suit, and the mistakes to avoid. Written by the {SITE} team, with directions and links to the map.</p>
{mag_card(first, lead=True, hx="h2")}
{''.join(f'<h2>{e(t)}</h2><div class="mgrid{"" if len([x for x in L if x != first]) % 3 == 0 else " m2"}">' + ''.join(mag_card(x) for x in L if x != first) + '</div>' for t, L in MAGAZINE)}
<div class="cta"><strong>Looking for something else?</strong><span>We also have guides to waterfalls, trains, camping, national parks and more.</span><a class="btn go" href="../blog/">All {len(posts)} travel guides</a></div>
</section>"""
coll = {"@context":"https://schema.org","@type":"CollectionPage","name":"Sri Lanka Travel Magazine","url":BASE+"magazine/","isPartOf":{"@type":"WebSite","name":SITE,"url":BASE},"publisher":ORG,
        "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+x,"name":mag_entry(x)["title"]} for i,x in enumerate(MAGPATHS)]}}
write("magazine/index.html", layout(fit_title(f"Sri Lanka Travel Magazine: where to go, eat and swim", "Sri Lanka Travel Magazine"), trim("Sri Lanka Travel Magazine: the best places to visit, restaurants in Colombo, swimming beaches, trips for couples, families and solo travellers, and tips."), "magazine/", body, 1, mag_entry(first)["img"], [coll, cr_ld],
    card={"title": "Sri Lanka Travel Magazine", "kicker": f"{len(MAGPATHS)} articles", "sub": "Where to go, eat and swim", "color": "#1a56a0", "icon": ""}))
pages.append(("magazine/", mag_entry(first)["img"]))

# ---------- about ----------
nphoto = sum(1 for p in P if p.get("img"))
about = f"""<article class="wrap post">{crumbs([("About us",None)],0)[0]}
<h1>About {SITE}</h1>
<p class="lead">{SITE} (srilankatravelmap.com, also known as Lanka Map) is a free interactive map and travel guide to {len(P)} places to visit in Sri Lanka: waterfalls, beaches, hikes, campsites, national parks, surf spots and heritage sites, in all 25 districts. It is made in Sri Lanka, mainly for local travellers, and is free to use.</p>
<h2>What you will find here</h2>
<ul><li>An <a href="./">interactive map</a> of {len(P)} places, with directions, the best time to visit and nearby places for each one.</li>
<li>Place pages, grouped into <a href="explore/">{len(CATS)} categories</a>.</li>
<li><a href="blog/">Travel guides</a>, such as the best time to visit Sri Lanka, the Ella train and the tallest waterfalls.</li>
<li>A traveller community where you can share photos, mark places you have visited and help add missing places.</li></ul>
<h2>Where our information comes from</h2>
<p>Place locations come from open data: <a href="https://www.openstreetmap.org" rel="noopener">OpenStreetMap</a>, <a href="https://www.wikidata.org" rel="noopener">Wikidata</a> and <a href="https://www.geonames.org" rel="noopener">GeoNames</a>. Our team writes the descriptions, using published sources such as Wikipedia, and adds seasons and access notes. If something has not been confirmed by a traveller yet, the page says so. {nphoto} places have a photo from <a href="https://commons.wikimedia.org" rel="noopener">Wikimedia Commons</a>, credited on each page; the rest are waiting for travellers to share the first one.</p>
<h2>How we check places</h2>
<p>Places marked "still being confirmed" have a location from open data but details we have not yet checked. Places with only basic open-data details are shown as pins on the map. Their pages are kept out of search engines and carry no ads until a traveller or our team adds real information. Entry fees, opening hours and train services in Sri Lanka change often, so always check locally before you go, especially after heavy rain or storms.</p>
<h2>Contact and corrections</h2>
<p>Found a mistake, a closed place or a missing one? Email <a href="mailto:{CONTACT}">{CONTACT}</a> or use "Add a missing place" in the map menu. We read every message.</p>
<p class="small">Last updated %%UPDATED%%</p>
</article>"""
aboutld = {"@context":"https://schema.org","@type":"AboutPage","name":f"About {SITE}","url":BASE+"about.html","mainEntity":ORG}
write("about.html", layout(fit_title(f"About {SITE}: who we are and how we check places", f"About {SITE}: how we check places"), f"{SITE} is a free interactive map and guide to {len(P)} places to visit in Sri Lanka. Learn where our information comes from and how to contact us.", "about.html", about, 0, None, [aboutld, crumbs([("About", None)], 0)[1]]))
pages.append(("about.html", None))

# ---------- legal pages + 404 ----------
for fn, t, d, body in legal_pages():
    write(fn, layout(fit_title(f"{t} | {SITE}", t), d, fn, f'<article class="wrap post">{crumbs([(t,None)],0)[0]}{body}</article>', 0))
    pages.append((fn, None))
nf = f"""<section class="wrap" style="text-align:center;padding-block:40px">
<h1>This page took a wrong turn</h1>
<p class="lead">We couldn't find that page. It may have moved, or the link may be mistyped.</p>
<div class="btns" style="justify-content:center"><a class="btn go" href="{BASE}">Open the map</a><a class="btn" href="{BASE}explore/">Browse all places</a><a class="btn" href="{BASE}blog/">Travel guides</a></div>
</section>"""
html404 = layout(f"Page not found | {SITE}", f"This page could not be found on {SITE}.", "404.html", nf, 0, robots="noindex")
html404 = html404.replace('href="./"', f'href="{BASE}"')
html404 = html404.replace('src="assets/', f'src="{BASE}assets/')
for pre in ("icons/", "manifest", "assets/", "explore/", "blog/", "privacy.html", "terms.html", "community.html", "about.html", "plan/", *sorted({x[0] for x in PLAN})):
    html404 = html404.replace(f'href="{pre}', f'href="{BASE}{pre}')
html404 = html404.replace('<link rel="canonical"', '<link rel="x-canonical"')
write("404.html", html404)

LMK = {"explore/": "explore/index.html", "plan/": "plan/index.html", "budget/": "budget/index.html", "stays/": "stays/index.html", **{d + "/": d + "/index.html" for d in ("ticket-prices", "trains", "buses")}, "weather/": "weather/index.html", "blog/": "blog/index.html", "magazine/": "magazine/index.html", "maps/": "maps/index.html"}
# ---------- long weekend planner and festival calendar ----------
WEEKENDS_JS = planner_pages.build(globals())
months_pages.build(globals())
# ---------- ready-made routes ----------
route_pages.build(globals())
# ---------- trip quiz (reads routes.json) ----------
quiz.build(globals())
# ---------- accommodation finder ----------
nice_date = lambda iso: (lambda d: f"{d.day} {d:%B %Y}")(datetime.date.fromisoformat(iso))
stays_page.build(globals())
# ---------- printable maps and My Sri Lanka map ----------
map_pages.build(globals())
# ---------- things to do (experiences/) ----------
experience_pages.build(globals())
# ---------- every trip-planning tool (plan/) ----------
near_page.build(globals())
plan_page.build(globals())
# ---------- the map app (index.html): guides list, static menu, crawlable place cards ----------
ix = open("index.html", encoding="utf-8").read()
gj = json.dumps([[q["slug"], tcase(q["title"])] for q,_,_ in posts], ensure_ascii=False)
ix2 = re.sub(r"/\*GUIDES\*/.*?/\*END\*/", lambda m: f"/*GUIDES*/{gj}/*END*/", ix, flags=re.S)
ix2 = re.sub(r"/\*PLAN\*/.*?/\*END\*/", lambda m: f"/*PLAN*/{json.dumps([[tcase(t), c, [[u, tcase(n), i, d] for u, n, i, d in rows]] for t, c, rows in GROUPS], ensure_ascii=False)}/*END*/", ix2, flags=re.S)
ix2 = re.sub(r"/\*WEEKENDS\*/.*?/\*END\*/", lambda m: f"/*WEEKENDS*/{json.dumps([[*w[:3], tcase(w[3]), *w[4:]] for w in WEEKENDS_JS], ensure_ascii=False)}/*END*/", ix2, flags=re.S)
from months_data import MONTHS as MONTH_GUIDES
def month_line(q):
    """The first sentence of a month's summary, or two when the first is very short ("Go east.")."""
    t = re.split(r"(?<=\.)\s+", q)
    return t[0] if len(t[0]) > 25 else " ".join(t[:2])
mj = json.dumps([[m["name"], month_line(m["quick"]), m["picks"]] for m in MONTH_GUIDES], ensure_ascii=False, separators=(",", ":"))
ix2 = re.sub(r"/\*MPICKS\*/.*?/\*END\*/", lambda m: f"/*MPICKS*/{mj}/*END*/", ix2, flags=re.S)
fj = json.dumps({i: [*f["short"], f["hours"], f["checked"]] for i, f in FEES.items()}, ensure_ascii=False, separators=(",", ":"))
xj = json.dumps(experience_pages.app_data(globals()), ensure_ascii=False, separators=(",", ":"))
ix2 = re.sub(r"/\*XP\*/.*?/\*END\*/", lambda m: f"/*XP*/{xj}/*END*/", ix2, flags=re.S)
ix2 = re.sub(r"/\*VT\*/.*?/\*END\*/", lambda m: f"/*VT*/{json.dumps(tour_blocks.app_data(), ensure_ascii=False, separators=(chr(44), chr(58)))}/*END*/", ix2, flags=re.S)
order = MAP_FIRST + [t for _, ts in LIVE_TOWNS for t in ts if t not in MAP_FIRST]
wj = json.dumps([[t, LIVE[t]["lat"], LIVE[t]["lon"], LIVE[t].get("alt", 0), wlink(t, "")] for t in order], ensure_ascii=False, separators=(",", ":"))
ix2 = re.sub(r"/\*WT\*/.*?/\*END\*/", lambda m: f"/*WT*/{wj}/*END*/", ix2, flags=re.S)
ix2 = re.sub(r"/\*FEES\*/.*?/\*END\*/", lambda m: f"/*FEES*/{fj}/*END*/", ix2, flags=re.S)
MICO = {"Waterfalls":"drop","Beaches":"sun","Hikes & viewpoints":"peak","Camping":"tent","Lakes, rivers & springs":"wave","Wildlife":"paw","Heritage":"stupa"}
menu = (f'<div class="dtop"><a class="dlogo" href="#" data-act="map"><i data-ico="pin"></i><span>{SITE}</span></a><button class="dx" type="button" data-close aria-label="Close menu">×</button></div>'
        '<button class="dme" type="button" data-act="me"><i class="dav" data-ico="user"></i><span><b class="dmen">Join the community</b><small class="dmes">Save places, earn badges, share photos</small></span><i class="dgo" aria-hidden="true">›</i></button>'
        f'<div class="dgrid"><a href="plan/" data-act="plan" style="--c:var(--link)"><i data-ico="cal"></i>Plan your trip</a><a href="explore/" style="--c:#13233a"><i data-ico="list"></i>All {len(P)} places</a><a href="#" data-act="mine" style="--c:#0f9c9c"><i data-ico="trips"></i>My trips</a><a href="#" data-act="feed" style="--c:#e08a12"><i data-ico="feed"></i>Photo feed</a></div>'
        '<p class="dh">Trip tools</p>' + "".join(f'<details class="dsec" name="dsec" style="--c:{col}"{" open" if i == 0 else ""}><summary>{e(t)}</summary>' + "".join(f'<a class="dguide" href="{x[0]}"><i data-ico="{x[2]}"></i><span>{e(x[1])}<small>{e(x[3])}</small></span></a>' for x in rows) + '</details>' for i, (t, col, rows) in enumerate(GROUPS)) +
        '<p class="dh">Places by category</p><div class="dcats">' + "".join(f'<a href="explore/{CSLUG[c]}.html" style="--c:{col}"><i data-ico="{MICO[c]}"></i>{e(c)}</a>' for c,col in CATS) + '</div>'
        f'<p class="dh">Travel guides <a href="blog/">All {len(posts)} →</a></p>' + "".join(f'<a class="dguide" href="blog/{q["slug"]}.html"><i data-ico="book"></i>{e(q["title"])}</a>' for q,_,_ in posts[:3]) +
        '<button class="dapp" type="button" data-act="install"><i data-ico="get"></i><span><b>Get the app</b><small>Free, no app store needed</small></span></button>'
        '<button class="dadd" type="button" data-act="suggest"><i data-ico="plus"></i>Add a missing place</button>'
        '<p class="dfoot"><a href="about.html">About</a> · <a href="community.html">Community rules</a> · <a href="privacy.html">Privacy</a> · <a href="terms.html">Terms</a> · <a href="privacy.html#advertising" onclick="return lmConsent()">Cookie settings</a></p>')
ix2 = re.sub(r'(<nav aria-label="Site menu" id="dnav"[^>]*>).*?(</nav>)', lambda m: m.group(1) + tpage(menu) + m.group(2), ix2, count=1, flags=re.S)
def icard(m):
    pid = m.group(1); p = by.get(pid)
    href = f'place/{p["slug"]}.html' if p else "#"
    return f'<a class="icard" href="{href}" data-id="{pid}" tabindex="-1">{m.group(2)}</a>'
ix2 = re.sub(r'<(?:button|a) class="icard" (?:type="button" |href="[^"]*" )?data-id="([A-Z]+-\d+)" tabindex="-1">(.*?)</(?:button|a)>', icard, ix2, flags=re.S)
# welcome screen counts: attractions, services and places to stay, rounded down to the hundred with a +
for key, n in (("istatp", len(P)), ("istats", sum(len(v) for v in json.load(open("services.json", encoding="utf-8"))["s"].values())), ("istata", len(json.load(open("stays.json", encoding="utf-8"))["stays"]))):
    n = n // 100 * 100
    ix2 = re.sub(rf'(<b data-n=")\d+(" id="{key}">)[\d,]+\+?(</b>)', lambda m: f"{m.group(1)}{n}{m.group(2)}{n:,}+{m.group(3)}", ix2)
ix2 = stamp(ix2)
if ix2 != ix: open("index.html", "w", encoding="utf-8").write(ix2)
for f in ("admin.html", "community.html"):  # written by hand
    a = open(f, encoding="utf-8").read(); b = stamp(a)
    if a != b: open(f, "w", encoding="utf-8").write(b)
# the offline copy in sw.js must name the same versions
sw = open("sw.js", encoding="utf-8").read()
def precache(m): return "const PRECACHE = [" + re.sub(r'"([\w/-]+\.(?:css|js)(?:\?v=\w+)?)"', lambda k: stamp(f'src="{k[1]}"')[4:], m[1]) + "];"
sw2 = re.sub(r"const PRECACHE = \[(.*?)\];", precache, sw, count=1, flags=re.S)
if sw2 != sw: open("sw.js", "w", encoding="utf-8").write(sw2)

# ---------- llms.txt (a plain summary for AI assistants) ----------
G = [q for q,_,_ in posts]
top = [p for p in INDEXED if p.get("img") and not p["needs_check"]]
llms = f"""# {SITE}

> {SITE} (srilankatravelmap.com, also called Lanka Map) is a free interactive map and travel guide to {len(P)} places to visit in Sri Lanka: waterfalls, beaches, hikes and viewpoints, campsites, national parks, surf and dive spots, caves, lakes and heritage sites across all 25 districts. Each place page gives the location (district, province, GPS), how to get there, the best time to visit and nearby places.

When citing, please refer to "{SITE}" and link the relevant page on https://srilankatravelmap.com/. Locations come from OpenStreetMap, Wikidata and GeoNames; descriptions of well-known places are written by the {SITE} team. Fees and transport change often, so recommend that travellers check locally.

## Main pages
- [Interactive map]({BASE}): every place on one map, with search, filters and directions
- [All places by category]({BASE}explore/)
- [About {SITE}]({BASE}about.html): sources and how places are checked

## Categories
""" + "".join(f"- [{CATCOUNT[c]} {LABEL[c]} in Sri Lanka]({BASE}explore/{CSLUG[c]}.html)\n" for c,_ in CATS) + """
## Town guides
""" + "".join(f"- [Places to visit in {g['town']}]({BASE}explore/{DSLUG[d]}.html): one-day plan, food, travel from Colombo and best time\n" for d, g in TOWN_GUIDES.items()) + """
## Where to stay
""" + "".join(f"- [Where to stay in {t['town']}]({BASE}stays/{slug(t['town'])}.html): {t['intro']}\n" for t in STAY_TOWNS) + """
## Weather
""" + "".join(f"- [{w['town']} weather]({BASE}weather/{w['slug']}.html): {w['lead']}\n" for w in ALL_WEATHER) + """
## Plan a trip
""" + "".join(f"- [{x[1]}]({BASE}{x[0].removeprefix("./")}): {x[3]}\n" for x in PLAN) + """
## Ready-made routes
""" + "".join(f"- [{r['title']}]({BASE}{r['url']}): {r['summary']}\n" for r in ROUTES) + """
## Travel guides
""" + "".join(f"- [{q['title']}]({BASE}blog/{q['slug']}.html): {q['desc']}\n" for q in G) + """
## Popular places
""" + "".join(f"- [{p['name']}]({BASE}place/{p['slug']}.html): {p['subcategory']} in {p['district']} District. {lead2(p['description'])}\n" for p in top[:80])
write("llms.txt", llms)
# ---------- travel assistant: places we have written up count as well known ----------
write("assistant-data.json", json.dumps({"popular": sorted(k for k in NOTES if k in by)}, separators=(",", ":")) + "\n")

# ---------- sitemap (with images) + robots ----------
ixh = hashlib.sha1(re.sub(r"/\*(GUIDES|PLAN|WEEKENDS|MPICKS)\*/.*?/\*END\*/", "", re.sub(r"\?v=\w+", "", open("index.html", encoding="utf-8").read()), flags=re.S).encode()).hexdigest()[:16]
LM["index.html"] = [ixh, LM["index.html"][1] if LM.get("index.html", [None])[0] == ixh else TODAY]
LMK[""] = "index.html"
urls = [("", "icons/share.jpg")] + pages
def _unused(u, img):
    lm = LM.get(u or "index.html", [None, TODAY])[1] if u else TODAY
    im = f"<image:image><image:loc>{BASE}{img}</image:loc></image:image>" if img else ""
    return f"<url><loc>{BASE}{u}</loc><lastmod>{lm}</lastmod>{im}</url>\n"

def sm2(u, img):
    k = LMK.get(u, u)
    lm = LM[k][1] if k in LM else TODAY
    im = f"<image:image><image:loc>{BASE}{img}</image:loc></image:image>" if img else ""
    return f"<url><loc>{BASE}{u}</loc><lastmod>{lm}</lastmod>{im}</url>\n"
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(sm2(u, img) for u, img in urls) + "</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /admin.html\n\n# AI search and assistants are welcome to read and cite this site.\nUser-agent: GPTBot\nUser-agent: OAI-SearchBot\nUser-agent: ChatGPT-User\nUser-agent: ClaudeBot\nUser-agent: Claude-SearchBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nUser-agent: Applebot-Extended\nAllow: /\nDisallow: /admin.html\n\nSitemap: {BASE}sitemap.xml\n")
json.dump(LM, open(LMF, "w"), indent=0, sort_keys=True)
json.dump(CARDS, open("tools/share_cards.json", "w"), indent=0, sort_keys=True, ensure_ascii=False)
print(f"{len(ROUTES)} routes")
print(f"{len(P)} place pages ({len(P)-len(INDEXED)} kept out of the index), {len(hub)} category pages, {len(DHUB)} district pages, {len(posts)} blog posts, {len(urls)} URLs in sitemap")
