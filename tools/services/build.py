#!/usr/bin/env python3
"""Builds services.json (ATMs, hospitals, fuel, toilets...) for the map's Services button.

  python3 tools/services/build.py --fetch   # download fresh OpenStreetMap data, then build
  python3 tools/services/build.py           # rebuild from the last download

Data (c) OpenStreetMap contributors, ODbL. The raw download is kept in the system temp folder, not in the repo.
"""
import json, math, os, re, sys, tempfile, time, urllib.parse, urllib.request
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(tempfile.gettempdir(), "lk-services-osm")
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
QUERIES = {
    "a": 'nwr["amenity"~"^(atm|bank)$"];',
    "b": 'nwr["amenity"~"^(hospital|clinic|doctors|pharmacy|police)$"];',
    "c": 'nwr["amenity"~"^(fuel|toilets|parking)$"];',
    "d": 'nwr["shop"~"^(supermarket|mobile_phone|telecommunication|chemist)$"];nwr["tourism"="information"];'
         'nwr["office"="telecommunication"];nwr["healthcare"];',
}


def fetch():
    os.makedirs(RAW, exist_ok=True)
    for name, q in QUERIES.items():
        body = urllib.parse.urlencode({"data": f"[out:json][timeout:120][bbox:5.8,79.4,9.95,82.0];({q});out center tags;"}).encode()
        for i in range(10):
            try:
                req = urllib.request.Request(OVERPASS[i % 2], body, {"User-Agent": "map-data-script/1.0"})
                d = json.load(urllib.request.urlopen(req, timeout=150))
                if d["elements"] and "remark" not in d:
                    break
            except Exception as e:
                print(name, "retry:", e)
            time.sleep(15)
        else:
            sys.exit(f"Could not download part {name}; the old services.json is unchanged.")
        json.dump(d, open(os.path.join(RAW, name + ".json"), "w"))
        print(name, len(d["elements"]))


OPERATOR = re.compile(r"dialog|mobitel|\bslt\b|telecom|hutch|airtel|lanka bell", re.I)
NOT_SIM = re.compile(r"bungalow|station|\btow|engineering|regional telecom|congratulations|^abans|repair|exchange|3g cell|training|quarters|wavenet", re.I)
NOT_MEDICAL = re.compile(r"veterinar|animal|\bpets?\b|dental|dentist|optic|\bspa\b|massage|beauty|quarters|nursing school", re.I)
INFO_OK = re.compile(r"touris[tm]|visitor|information cent|info cent|conservation cent|ticket office|park office|national park", re.I)
INFO_NO = re.compile(r"cell coverage|map of|trail info|transport|internet|safari|rafting|garden", re.I)
NOT_POLICE = re.compile(r"training|college|investigation|barrack|quarters|\bssp\b", re.I)
# Added by hand: useful to travellers but not tagged in a way the download finds. Same fields as services.json.
CURATED = {
    "info": [[6.91773, 79.84713, "Sri Lanka Tourism Development Authority", "", "80 Galle Road, Colombo 3", "1912"]],
    "sim": [[7.1752, 79.88579, "Colombo Airport (BIA), arrivals hall", "", "Tourist SIM counters"]],
}
CLOSED = {"private", "no", "permit", "staff", "staffs", "students", "staff;students", "student_&_staff", "employees"}


def kind(t):
    a, h, s = t.get("amenity"), t.get("healthcare"), t.get("shop")
    if a in ("atm", "bank", "fuel", "police"):
        return "bank" if a == "atm" else a
    if a in ("toilets", "parking"):
        return None if t.get("access") in CLOSED else {"toilets": "toilet"}.get(a, a)
    if a == "pharmacy" or h == "pharmacy" or s == "chemist":
        return "pharmacy"
    if a in ("hospital", "clinic", "doctors") or (not a and h in ("hospital", "clinic", "centre", "doctor")):
        return "hospital"
    if s == "supermarket":
        return "shop"
    if s in ("mobile_phone", "telecommunication") or t.get("office") == "telecommunication":
        return "sim"
    if t.get("tourism") == "information":
        return "info"


# One spelling per well-known brand. Only whole names are changed, so "BOC Omanthai" stays as mapped.
BRANDS = {
    "Ceypetco": ["ceypetco", "cypetco", "ceypecto", "cepetco", "ceptco", "cpc"],
    "Lanka IOC": ["ioc", "lankaioc", "lioc"],
    "Bank of Ceylon": ["boc", "bankofceylon", "bankofceylone"],
    "People's Bank": ["peoplesbank"],
    "Commercial Bank": ["commercial", "commercialbank", "commercialbankofceylon", "commercialbankofceylonplc"],
    "Hatton National Bank (HNB)": ["hnb", "hnbbank", "hattonnationalbank"],
    "National Savings Bank (NSB)": ["nsb", "nsbbank", "nationalsavingsbank", "nationalsavingbank"],
    "Sampath Bank": ["sampath", "sampathbank"],
    "Seylan Bank": ["seylan", "seylanbank"],
    "DFCC Bank": ["dfcc", "dfccbank"],
    "NDB Bank": ["ndb", "ndbbank", "nationaldevelopmentbank"],
    "Nations Trust Bank": ["ntb", "nationstrustbank"],
}
BRANDS = {spelling: name for name, spellings in BRANDS.items() for spelling in spellings}
FILLER = re.compile(r"\b(atm|filling station|fuel station|gas station|petrol station)s?\b", re.I)


def tidy(n):
    b = BRANDS.get(re.sub(r"[^a-z]", "", FILLER.sub("", n).lower()))
    return b or (n if n.lower() != "atm" else "")


def name_of(t):
    for k in ("name:en", "name", "int_name", "brand:en", "brand", "operator:en", "operator"):
        if t.get(k):
            return re.sub(r"\s+", " ", t[k]).strip()[:70]
    return ""


def label(k, t):
    """Short type label, shown under the name."""
    if k == "bank":
        return "ATM" if t.get("amenity") == "atm" else "Bank with ATM" if t.get("atm") == "yes" else "Bank"
    if k == "hospital":
        v = t.get("healthcare") or t.get("amenity")
        return "Hospital" if "hospital" in (v, t.get("amenity")) else "Doctor" if v in ("doctor", "doctors") else "Medical centre"
    return ""


def note(k, t):
    n = []
    if t.get("access") == "customers":
        n.append("Customers only")
    if k in ("toilet", "parking") and t.get("fee") in ("yes", "no"):
        n.append("Paid" if t["fee"] == "yes" else "Free")
    if k == "toilet" and t.get("wheelchair") == "yes":
        n.append("Wheelchair access")
    if k == "hospital" and t.get("emergency") == "yes":
        n.append("Emergency unit")
    h = t.get("opening_hours", "")
    if h == "24/7":
        n.append("Open 24 hours")
    elif h and len(h) <= 40 and re.fullmatch(r"[\w\s:,;\-+]+", h):
        n.append(h)
    return " · ".join(n)


def phone(t):
    p = re.split(r"[;,/]", t.get("phone") or t.get("contact:phone") or "")[0].strip()
    d = re.sub(r"[^\d+]", "", p)
    return d if re.fullmatch(r"\+94\d{9}|0\d{9}|1\d{2,3}", d) else ""


def dist(a, b):
    r = math.pi / 180
    return 6371000 * math.hypot((b["lon"] - a["lon"]) * r * math.cos(a["lat"] * r), (b["lat"] - a["lat"]) * r)


def main():
    if "--fetch" in sys.argv:
        fetch()
    seen, items, stamp = set(), [], ""
    for part in QUERIES:
        d = json.load(open(os.path.join(RAW, part + ".json")))
        stamp = max(stamp, d["osm3s"]["timestamp_osm_base"][:10])
        for e in d["elements"]:
            t, key = e["tags"], (e["type"], e["id"])
            c = e.get("center", e)
            if key in seen or "lat" not in c:
                continue
            seen.add(key)
            if c["lon"] < 79.55 and c["lat"] > 8.9:  # Dhanushkodi, India
                continue
            k, nm = kind(t), name_of(t)
            nm = tidy(nm) if k in ("bank", "fuel") else nm
            if not k or t.get("opening_hours") in ("closed", "off") or re.search(r"\bclosed\b", nm, re.I):
                continue
            if k == "hospital" and NOT_MEDICAL.search(nm):
                continue
            if k == "sim" and (NOT_SIM.search(nm) or (t.get("office") == "telecommunication" and not OPERATOR.search(nm))):
                continue
            if k == "info" and (INFO_NO.search(nm) or not INFO_OK.search(nm)):
                continue
            if k == "police" and NOT_POLICE.search(nm):
                continue
            if k in ("sim", "shop", "hospital") and not nm:  # nothing useful to show
                continue
            items.append({"k": k, "lat": c["lat"], "lon": c["lon"], "n": nm, "l": label(k, t), "x": note(k, t), "p": phone(t),
                          "w": 0 if e["type"] == "node" else 1})
    # Merge duplicates: the same service mapped twice (a point and a building), and an ATM at its own bank
    items.sort(key=lambda i: (i["k"], i["l"] == "ATM", not i["n"], -len(i["x"] + i["p"]), i["lat"], i["lon"]))
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("atm", ""))
    grid, out = {}, []
    for i in items:
        gx, gy = int(i["lat"] * 500), int(i["lon"] * 500)
        dup = None
        for x in range(gx - 1, gx + 2):
            for y in range(gy - 1, gy + 2):
                for o in grid.get((i["k"], x, y), []):
                    m, a, b = dist(i, o), norm(i["n"]), norm(o["n"])
                    same = a and b and (a in b or b in a)
                    if (same and m < 80) or (m < 40 and (not a or a == b)) or (i["k"] in ("toilet", "parking") and m < 15):
                        dup = o
        if dup:
            if i["l"] == "ATM" and dup["l"] == "Bank":
                dup["l"] = "Bank with ATM"
            dup["p"] = dup["p"] or i["p"]
            dup["x"] = dup["x"] or i["x"]
            continue
        grid.setdefault((i["k"], gx, gy), []).append(i)
        out.append(i)
    data = {"updated": stamp, "s": {}}
    for i in out:
        row = [round(i["lat"], 5), round(i["lon"], 5), i["n"], i["l"], i["x"], i["p"]]
        while row[-1] == "":
            row.pop()
        data["s"].setdefault(i["k"], []).append(row)
    for k, rows in CURATED.items():
        data["s"][k] += rows
    for v in data["s"].values():
        v.sort(key=lambda r: (r[0], r[1]))
    path = os.path.join(ROOT, "services.json")
    json.dump(data, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
    print(stamp, len(out), "services,", os.path.getsize(path) // 1024, "KB", Counter(i["k"] for i in out))


if __name__ == "__main__":
    main()
