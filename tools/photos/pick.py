import json, sys, re
sys.path.insert(0, "/tmp/phs"); from match import *
P = json.load(open("/home/user/repo/places.json"))
used = {p["photo_page"].split("File:")[-1].replace("_"," ") for p in P if p["img"]}
G = json.load(open("/tmp/ph/grid.json"))
files = {}
for lst in G.values():
    for t, la, lo in lst: files[t] = (la, lo)
WD = json.load(open("/tmp/ph/wd2.json"))["results"]["bindings"]
wd = []
for b in WD:
    lon, lat = map(float, b["c"]["value"].split("(")[1].rstrip(")").split())
    import urllib.parse
    wd.append((b["names"]["value"].split("|"), lat, lon, "File:" + urllib.parse.unquote(b["img"]["value"].rsplit("/",1)[1]), b["i"]["value"].rsplit("/",1)[1], b["prop"]["value"].rsplit("/",1)[1]))
cands = {}
for p in P:
    if p["img"]: continue
    big = p["category"] in ("Wildlife",) or re.search(r"national park|reservoir|samudra|range|forest|island|lagoon", p["name"], re.I)
    R = 8 if big else 3
    c = []
    for names, la, lo, f, q, prop in wd:
        d = km(p["lat"], p["lon"], la, lo)
        if d > R + 2 or BADFILE.search(f): continue
        if any(ok(p["name"], n) and ok(n, p["name"]) for n in names) or any(flat(n) == flat(p["name"]) for n in names):
            c.append((0 if prop == "P18" else 1, d, f, "wd " + q + " " + names[0]))
    for f, (la, lo) in files.items():
        d = km(p["lat"], p["lon"], la, lo)
        if d > R or BADFILE.search(f): continue
        t = f[5:].rsplit(".", 1)[0]
        if ok(p["name"], t): c.append((2, d, f, "geo"))
    c = [x for x in c if x[2][5:] not in used]
    c.sort()
    if c: cands[p["id"]] = c[:6]
json.dump(cands, open("/tmp/ph/cands.json", "w"), indent=0)
nm = {p["id"]: p["name"] for p in P}
for k, v in cands.items(): print(k, nm[k], "=>", v[0][2][5:70], round(v[0][1],1), v[0][3][:40])
print(len(cands), "with candidates")
