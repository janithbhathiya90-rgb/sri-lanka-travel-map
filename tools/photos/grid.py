import json, os, sys
sys.path.insert(0, "/tmp/phs"); from wm import get, API
C = json.load(open("/tmp/ph/centers.json"))
out = "/tmp/ph/grid.json"; G = json.load(open(out)) if os.path.exists(out) else {}
for i, (la, lo) in enumerate(C):
    k = f"{la},{lo}"
    if k in G: continue
    r = get(API, dict(action="query", list="geosearch", gsnamespace=6, gscoord=f"{la}|{lo}", gsradius=10000, gslimit=500, format="json"))
    G[k] = [(x["title"], x["lat"], x["lon"]) for x in r.get("query", {}).get("geosearch", [])]
    json.dump(G, open(out, "w")); print(i, len(C), len(G[k]), time.strftime("%X") if False else "", flush=True)
print("done")
