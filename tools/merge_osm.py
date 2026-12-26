"""Merge extra places found in OpenStreetMap (via Nominatim grid search) into places.json."""
import json, math, re, sys
P = json.load(open("places.json", encoding="utf-8"))
def km(a,b,c,d):
    r=math.pi/180;x=(d-b)*r*math.cos((a+c)/2*r);y=(c-a)*r;return math.hypot(x,y)*6371
def norm(n): return re.sub(r"[^a-z]","",n.lower())
BAD = re.compile(r"hotel|resort|villa|\binn\b|restaurant|cafe|café|bungalow|cottage|lodge|guest ?house|homestay|cabana|chalet|hostel|apartment|room|spa\b|shop|bar\b|kitchen|tours?\b|travels?\b|pvt|ltd|\(pvt|parking|toilet|school|office", re.I)
SRC = {  # file: (filter fn, category, subcategory, prefix, template)
 "n_viewpoint.json": (lambda x: x["type"]=="viewpoint", "Hikes & viewpoints", "Viewpoint", "V",
    "A viewpoint near {town} in {district} District, mapped by OpenStreetMap contributors. Go early for the clearest views before clouds build up in the afternoon."),
 "n_camp_site.json": (lambda x: x["type"] in ("camp_site","caravan_site"), "Camping", "Campsite", "CS",
    "A campsite near {town} in {district} District, listed in OpenStreetMap. Facilities and booking rules vary, so contact the site before you go."),
 "n_cave.json": (lambda x: x["type"]=="cave_entrance", "Hikes & viewpoints", "Cave", "CV",
    "A cave near {town} in {district} District, mapped in OpenStreetMap. Caves can be slippery and dark: bring a torch, go with a local guide and respect any temple rules."),
 "n_archaeological_site.json": (lambda x: x["type"] in ("archaeological_site","ruins"), "Heritage", "Archaeological site", "AR",
    "An archaeological site near {town} in {district} District, recorded in OpenStreetMap. Many ancient sites are still places of worship, so dress modestly and remove shoes where asked."),
 "n_ruins.json": (lambda x: x["type"] in ("archaeological_site","ruins"), "Heritage", "Ruins", "AR",
    "Historic ruins near {town} in {district} District, recorded in OpenStreetMap. Many ancient sites are still places of worship, so dress modestly and remove shoes where asked."),
 "n_peak.json": (lambda x: x["type"]=="peak" and float(re.sub(r"[^\d.]","",(x.get("extratags") or {}).get("ele","0") or "0") or 0)>=900, "Hikes & viewpoints", "Peak", "PK",
    "A mountain peak near {town} in {district} District, mapped in OpenStreetMap. Trails may be unmarked: hire a local guide, start early and carry water and rain gear."),
}
SKIP = {"Tent House","Madam","Camping Area","Hut with a roof","Camping spot @hitchtothesun","Monaragala","Viewpoint of tea plants below","View to Fields","Opalgala Transmission Station","Chill Ramboda","Mukzith Lake View Point","Laggala Old Town","Viewpoint over the hills","Secret Viewpoint","Castlereagh Reservoir viewpoint","Stentry Box","Stone bridge 01","Ruined Stupa","Monastic Ruins","Massive tree with ruins around","Ruined Kittu Park","Destroyed Water Tower","Buduruwagala Rock Carvings","Mihinthalaya Acheaological site","Lotus Pond","Siva Devalaya","Terrrorist Bulldozer"}
added=[]; counters={}
for f,(ok,cat,sub,pre,tpl) in SRC.items():
    for x in json.load(open("/tmp/osm/"+f)):
        try:
            if not ok(x): continue
        except Exception: continue
        nd = x.get("namedetails") or {}
        name = nd.get("name:en") or x.get("name") or ""
        if name.strip() in SKIP: continue
        if not name or BAD.search(name) or not re.search(r"[A-Za-z]", name): continue
        if re.search(r"\d{3,}|home|complex|street|road|bulldozer|beer|terror|^view ?point$|^viewpoint$|^waterfall$|^nice|^beach views?$|^river view$|tea plantations? view|plantation de|piantagion|^lake viewpoint$|station$|^[a-z]", name, re.I) and not name[:1].isupper(): continue
        if re.search(r"\d{3,}|home|complex|street|road|bulldozer|beer|terror|^view ?point$|^viewpoint$|^waterfall$|^nice |^beach views?$|^river view$|tea plantations? view|plantation de|piantagion|^lake viewpoint$|railway station|^railway viewpoint$", name, re.I): continue
        if sub=="Viewpoint" and not re.search(r"view|point|peak|rock|gala|kanda|kande|hill|end|seat|bend|curve|bridge|tunnel|cliff|lookout|panorama|mountain|cape|top|summit|tower|fort|lighthouse|gap|pass|ridge|konda|pilgrim|rama|sri pada", name, re.I): continue
        lat, lon = float(x["lat"]), float(x["lon"])
        if any(km(lat,lon,p["lat"],p["lon"])<0.5 or (norm(p["name"])==norm(name) and km(lat,lon,p["lat"],p["lon"])<8) or (len(norm(name))>5 and (norm(name) in norm(p["name"]) or norm(p["name"]) in norm(name)) and km(lat,lon,p["lat"],p["lon"])<3) for p in P+added): continue
        a = x.get("address", {})
        district = (a.get("state_district") or a.get("county") or "").replace(" District","").replace("Kurunǣgala","Kurunegala").replace("Moṇarāgala","Monaragala")
        province = (a.get("state") or "").replace(" Province","")
        town = a.get("village") or a.get("town") or a.get("suburb") or a.get("hamlet") or a.get("city") or district
        if not district or not province:
            n = min(P, key=lambda p: km(lat,lon,p["lat"],p["lon"])); district, province = n["district"], n["province"]
        ele = (x.get("extratags") or {}).get("ele")
        try: ele = int(float(re.sub(r"[^\d.]","",ele))) if ele else None
        except Exception: ele = None
        counters[pre] = counters.get(pre, 0) + 1
        added.append(dict(id=f"{pre}-{counters[pre]:03d}", name=name.strip(), category=cat, subcategory=sub, lat=round(lat,5), lon=round(lon,5),
            district=district, province=province, nearest_town=town, description=tpl.format(town=town, district=district),
            best_time="", access="", entry_fee="", height_m=ele if sub=="Peak" else None, img="", photo_page="", photo_credit="", photo_license="",
            needs_check="Location from OpenStreetMap; details not yet confirmed"))
# keep IDs unique against existing
ids = {p["id"] for p in P}
for a in added:
    while a["id"] in ids:
        pre, n = a["id"].rsplit("-",1); a["id"] = f"{pre}-{int(n)+500:03d}"
    ids.add(a["id"])
from collections import Counter
print(Counter(a["category"]+"/"+a["subcategory"] for a in added))
if "--write" in sys.argv:
    json.dump(P+added, open("places.json","w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
    print("total", len(P)+len(added))
else:
    for a in added: print(a["id"], a["name"], "|", a["district"])
