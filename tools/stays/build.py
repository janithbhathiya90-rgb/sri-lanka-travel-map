"""Builds stays.json (the accommodation finder's list) from OpenStreetMap (ODbL).

    python3 tools/stays/build.py fetch   downloads into /tmp/stays from an Overpass server (busy at times: run it again)
    python3 tools/stays/build.py         cleans the download and writes stays.json

Row: [lat, lon, name, type, budget, facilities, stars, phone, website, year of the last map edit, OpenStreetMap id such as n123 or w123]
The id ties an owner's listing (table stay_public, supabase/stays.sql) to its stay, so keep it last and unchanged.
type = index in TYPES, facilities = one bit per FAC entry, budget = 1 to 3 (a guide from the type and stars, never the stay's own price)."""
import collections, json, math, os, re, sys, time, urllib.parse, urllib.request
SRC = "/tmp/stays/"
OSM_KINDS = "^(hotel|guest_house|hostel|motel|camp_site|chalet|apartment|resort)$"
BOX = "[bbox:5.8,79.5,9.95,82]"
QUERIES = {
    "stays": f'[out:json][timeout:120]{BOX};(nwr["tourism"~"{OSM_KINDS}"];nwr["leisure"="resort"];);out center tags meta;',
    "size": f'[out:json][timeout:60]{BOX};way["tourism"~"{OSM_KINDS}"];out bb qt;',
    "pools": f'[out:json][timeout:60]{BOX};nwr["leisure"="swimming_pool"];out center qt;',
    "beaches": f'[out:json][timeout:60]{BOX};way["natural"="beach"];out geom qt;'}
TYPES = ["hotel", "villa", "guest", "homestay", "hostel", "camp", "eco", "boutique"]
FAC = ["wifi", "pool", "ac", "food", "beach", "access"]
I = re.I

def fetch():
    os.makedirs(SRC, exist_ok=True)
    for k, q in QUERIES.items():
        for n in range(6):
            try:
                url = ("https://overpass-api.de", "https://overpass.kumi.systems")[n % 2] + "/api/interpreter"
                raw = urllib.request.urlopen(urllib.request.Request(url, urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "stays-build"}), timeout=130).read()
                json.loads(raw); open(SRC + k + ".json", "wb").write(raw); print(k, "ok"); break
            except Exception as x: print(k, x); time.sleep(10)
        else: sys.exit(f"could not download {k}, try again later")

# Not places a traveller can book: student and staff housing, offices, test entries
NOT_STAY = re.compile(r"quarters|quaters|\bstaff\b|college|universit|\bschool\b|\bboys\b|\bgirls\b|\bmen'?s\b|\bstudent|boarding|\barmy\b|\bnavy\b|air ?force|\bpolice\b|soldier|wedding|reception hall|head office|main office|convent\b|seminary|semi boy|retirement|training|traning|elders|welfare|temporar|^chinese$|\bschooling|tourist park|private house|\bwing\b|muslim hostel|hunder", I)
GOV = re.compile(r"\bceb\b|electric|irrigation|survey|telecom|\bslt\b|ministry|archa?eolog|cecb|development|railway|\bbank\b|board|aviation|authority|secretariat|\bccf\b|water supply|\brda\b", I)
GENERIC = re.compile(r"^(the |my |new )?(home|house|hotel|hotels|guest ?house|guest|rest|rest ?house|hostel|hostal|room|rooms|villa|apartment|apartments|resort|homestay|bungalow|circuit (bungalow|buncalow)|camp|camping|camp ?site|camping area|tourist accommodation|accommodation|motel|lodge|cabana|b&b|office|madam)( ?\d*)$", I)
STAYISH = re.compile(r"hotel|resort|villa|\binn\b|guest|rest\b|hostel|home|lodge|cabana|bungalow|bunglow|cottage|chalet|apartment|room|suite|residen|holiday|camp|beach|retreat|motel|bnb|b&b|house|nest|garden|tourist", I)

def km(a, b, c, d):
    r = math.pi / 180; x = (d - b) * r * math.cos((a + c) / 2 * r); y = (c - a) * r
    return math.hypot(x, y) * 6371

def kind(t, n):
    k = t.get("tourism") or "hotel"; g = t.get("guest_house", "")
    if re.search(r"home ?-?stay", n, I): return "homestay"
    if re.search(r"hostel|hostal|backpack", n, I): return "hostel"
    if re.search(r"boutique", n, I): return "boutique"
    if re.search(r"\beco\b|\beco-?(?=[a-z])(?!n)|tree ?house|(jungle|forest|nature|wild|knuckles|safari|river|mountain).{0,16}lodge", n, I): return "eco"
    if k == "camp_site" or re.search(r"\bcamp(s|ing|site)?\b|glamping|tented", n, I): return "camp"
    if re.search(r"\bvillas?\b|bungalow|bunglow|banglow|bangalow|apartment|holiday home|cottage|chalet", n, I): return "villa"
    if re.search(r"guest|\brest\b|rest ?house|\binn\b|b&b|\bbnb\b|cabana|cabanna|\brooms?\b", n, I): return "guest"
    if g == "self_catering" or k in ("apartment", "chalet"): return "villa"
    return {"guest_house": "guest", "motel": "guest", "hostel": "hostel"}.get(k, "hotel")

TOP = re.compile(r"shangri-?la\b|hilton(?! (cottage|guest))|hyatt|\briu\b|cinnamon (grand|lakeside|bey|wild|bentota|life)|anantara|heritance|\baman(galla|wella)|jetwing (lighthouse|vil uyana|yala|beach|blue|lagoon|kaduruketha|surf|saman)|marriott|\bitc\b|galle face hotel|taj |uga |cape weligama|resplendent|ceylon tea trails|wild coast|santani|kingsbury|radisson|mövenpick|movenpick", I)
def budget(k, stars, n):
    if stars: return 1 if stars < 3 else 2 if stars == 3 else 3
    if TOP.search(n) or k == "boutique": return 3
    return 1 if k in ("guest", "homestay", "hostel", "camp") else 2

def phone(t):
    s = re.split(r"[;,/]| or ", t.get("phone") or t.get("contact:phone") or t.get("mobile") or t.get("contact:mobile") or "")[0]
    d = re.sub(r"\D", "", s.replace("(0)", ""))
    d = re.sub(r"^(0094|94)0?", "", d) if re.match(r"(0094|94)", d) else re.sub(r"^0", "", d)
    return "+94" + d if len(d) == 9 else ""

def site(t):
    u = (t.get("website") or t.get("contact:website") or t.get("url") or "").split(";")[0].strip()
    if u and not re.match(r"https?://", u, I): u = "https://" + u
    p = urllib.parse.urlsplit(u) if re.fullmatch(r"https?://[^\s\"'<>\\]+\.[^\s\"'<>\\]+", u, I) else None
    if not p: return ""
    # Booking sites and tracked links: drop the query, which can carry somebody's partner id
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc, p.path, "" if re.search(r"booking\.|agoda\.|airbnb\.|hostelworld\.|expedia\.|tripadvisor\.|hotels\.", p.netloc, I) or re.search(r"utm_|gclid|fbclid|wt\.|aid=|ref=", p.query, I) else p.query, "")).rstrip("/")

def main():
    load = lambda k: json.load(open(SRC + k + ".json", encoding="utf-8"))["elements"]
    raw = json.load(open(SRC + "stays.json", encoding="utf-8")); size = {x["id"]: x["bounds"] for x in load("size") if "bounds" in x}
    drop = collections.Counter(); L = []
    for x in raw["elements"]:
        t = x["tags"]; n = t.get("name:en") or t.get("name") or ""
        if not re.search("[A-Za-z]{2}", n) and re.search("[A-Za-z]{2}", t.get("name", "")): n = t["name"]
        n = re.sub(r"\s+", " ", n.split(";")[0]).strip(" .,-\"")
        c = x.get("center", x)
        why = ("no name" if len(re.findall("[A-Za-z]", n)) < 4 or len(re.findall(r"[^\x00-\u024f\u2010-\u2030]", n)) > 0 else
               "generic" if GENERIC.match(n) else "not a stay" if NOT_STAY.search(n) or t.get("guest_house") in ("student_accommodation", "Convent") or t.get("access") in ("no", "private") else
               "government" if re.search("circuit|bung", n, I) and GOV.search(n) else
               "food or shop only" if re.search(r"restaurant|\bcafe\b|café|bakery|stores?\b|\bspa$|\bbar\b", n, I) and not STAYISH.search(re.sub("beach|garden|house", "", n, flags=I)) else
               "unclear flat or hostel" if t.get("tourism") in ("apartment", "hostel") and not (STAYISH.search(re.sub(r"\bhome\b", "", n, flags=I)) or phone(t) or site(t)) else
               "closed" if any(re.match("(disused|abandoned|demolished|was|construction):?", k) for k in t) or t.get("building") in ("construction", "ruins") else "")
        if why: drop[why] += 1; continue
        if n.isupper() and len(n) > 5 or n.islower(): n = n.title().replace("'S", "'s")
        s = re.match(r"[1-5]", t.get("stars", "")); s = int(s.group()) if s else 0
        k = kind(t, n)
        L.append(dict(id=x["type"][0] + str(x["id"]), lat=c["lat"], lon=c["lon"], n=n[:70], k=k, s=s, b=budget(k, s, n), tel=phone(t), web=site(t), y=int(x["timestamp"][:4]), box=size.get(x["id"]) if x["type"] == "way" else None,
            f={"wifi": t.get("internet_access", "no") != "no", "pool": t.get("swimming_pool", "no") != "no", "ac": t.get("air_conditioning", "no") != "no",
               "food": t.get("restaurant", "no") != "no" or t.get("amenity") == "restaurant" or "cuisine" in t or bool(re.search("restaurant", n, I)),
               "access": t.get("wheelchair") == "yes", "beach": False}))
    # The same stay drawn twice (a point and a building): keep the one with more details
    score = lambda h: sum(h["f"].values()) + 2 * bool(h["tel"]) + 2 * bool(h["web"]) + bool(h["s"])
    norm = lambda n: re.sub(r"[^a-z0-9]|hotel|the|resort|guest ?house|sri ?lanka", "", n.lower()) or n.lower()
    seen, out = {}, []
    for h in sorted(L, key=score, reverse=True):
        q = next((o for o in seen.get(norm(h["n"]), []) if km(o["lat"], o["lon"], h["lat"], h["lon"]) < .4), None)
        if q:
            drop["same stay twice"] += 1; q["f"] = {k: v or h["f"][k] for k, v in q["f"].items()}; q["box"] = q["box"] or h["box"]
            for k in ("tel", "web"): q[k] = q[k] or h[k]
            q["y"] = max(q["y"], h["y"]); continue
        seen.setdefault(norm(h["n"]), []).append(h); out.append(h)
    def off(h, la, lo):  # km from a point to the building's box, or to the pin
        b = h["box"]
        return km(h["lat"], h["lon"], la, lo) if not b else km(min(max(la, b["minlat"]), b["maxlat"]), min(max(lo, b["minlon"]), b["maxlon"]), la, lo)
    cell = collections.defaultdict(list)
    for h in out: cell[round(h["lat"], 2), round(h["lon"], 2)].append(h)
    around = lambda la, lo: [h for i in (-.01, 0, .01) for j in (-.01, 0, .01) for h in cell.get((round(round(la, 2) + i, 2), round(round(lo, 2) + j, 2)), [])]
    for p in load("pools"):
        c = p.get("center", p); near = min(((off(h, c["lat"], c["lon"]), i, h) for i, h in enumerate(around(c["lat"], c["lon"]))), default=None)
        if near and near[0] < .04 and p.get("tags", {}).get("access") != "private": near[2]["f"]["pool"] = True
    for w in load("beaches"):
        g = [(q["lat"], q["lon"]) for q in w["geometry"]]
        for a, b in zip(g, g[1:]):
            m = max(1, int(km(*a, *b) / .05))
            for i in range(m):
                la, lo = a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m
                for h in around(la, lo):
                    if not h["f"]["beach"] and km(h["lat"], h["lon"], la, lo) <= .3: h["f"]["beach"] = True
    out.sort(key=lambda h: (-score(h), h["n"]))
    rows = [[round(h["lat"], 5), round(h["lon"], 5), h["n"], TYPES.index(h["k"]), h["b"], sum(1 << i for i, f in enumerate(FAC) if h["f"][f]), h["s"], h["tel"], h["web"], h["y"], h["id"]] for h in out]
    json.dump({"updated": raw["osm3s"]["timestamp_osm_base"][:10], "source": "OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright", "types": TYPES, "facilities": FAC, "stays": rows},
              open("stays.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "stays; left out:", dict(drop))
    print({k: sum(h["k"] == k for h in out) for k in TYPES}, {f: sum(h["f"][f] for h in out) for f in FAC}, {b: sum(h["b"] == b for h in out) for b in (1, 2, 3)}, "phone", sum(bool(h["tel"]) for h in out), "site", sum(bool(h["web"]) for h in out))

if __name__ == "__main__": fetch() if sys.argv[1:] == ["fetch"] else main()
