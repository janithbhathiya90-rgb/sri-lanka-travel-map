#!/usr/bin/env python3
"""Adds driving distance, time and a map line to every day in routes.json.

Run after changing a day's base or stops, then rebuild the pages:
    pip install mapbox_vector_tile shapely networkx scipy
    python3 tools/route_legs.py && python3 tools/build_pages.py

It builds a small road graph (motorway to tertiary) from OpenFreeMap vector tiles, which hold OpenStreetMap data,
and drives each day in stop order: last night's base, the stops, tonight's base. Speeds are typical daytime
averages in Sri Lanka, not speed limits. Writes "km" and "drive_min" into routes.json and routes/geo/<slug>.json."""
import collections, concurrent.futures as cf, glob, json, math, os, re, sys, tempfile, urllib.request
import mapbox_vector_tile as mvt, networkx as nx, numpy as np, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, box
from shapely.strtree import STRtree

Z = 11; N = 2**Z; EXT = 4096
SPEED = {"motorway": 85, "ramp": 40, "trunk": 42, "primary": 40, "secondary": 35, "tertiary": 28}  # km/h
M = 40075016.7/N/EXT*math.cos(math.radians(7.6))  # metres per tile unit
CACHE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "lm-road-tiles")
# Places reached on foot or by boat: drive to the trailhead or jetty instead.
JETTY = (9.6236, 79.8193)
DRIVE_TO = {"X-001": JETTY, "HE-044": JETTY, "X-007": JETTY, "H-001": (6.8270, 80.5210), "H-007": (6.8667, 81.0466), "WL-034": (6.1395, 80.1030),
            "WL-007": (8.3340, 80.1650), "WL-001": (6.2810, 81.4040), "WL-002": (6.4745, 80.8786),  # park gates
            "H-005": (6.8020, 80.8070), "W-013": (6.8020, 80.8070), "WL-014": (6.8020, 80.8070)}

def pace(lon, lat):
    """Roads are slower in the hills and near Colombo, faster on the straight roads of the dry zone."""
    if 6.62 < lat < 7.45 and 80.42 < lon < 81.15: return .82
    if lat > 7.9 or (lon > 81.1 and lat < 6.7): return 1.25
    return .9 if lon < 80.15 else 1

def unit(lat, lon):
    return ((lon+180)/360*N*EXT, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*N*EXT)
def lonlat(x, y):
    return [round(x/EXT/N*360-180, 5), round(math.degrees(math.atan(math.sinh(math.pi*(1-2*y/EXT/N)))), 5)]

def fetch():
    os.makedirs(CACHE, exist_ok=True)
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
    (x0, y0), (x1, y1) = unit(9.86, 79.65), unit(5.9, 81.9)
    todo = [(x, y) for x in range(int(x0//EXT), int(x1//EXT)+1) for y in range(int(y0//EXT), int(y1//EXT)+1) if not os.path.exists(f"{CACHE}/{x}_{y}.pbf")]
    if not todo: return
    url = json.loads(get("https://tiles.openfreemap.org/planet"))["tiles"][0]
    def one(t):
        d = get(url.format(z=Z, x=t[0], y=t[1])); open(f"{CACHE}/{t[0]}_{t[1]}.pbf", "wb").write(d)
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))

def graph():
    lines = collections.defaultdict(list); tile = box(0, 0, EXT, EXT)
    for f in glob.glob(f"{CACHE}/*.pbf"):
        x, y = map(int, re.search(r"(\d+)_(\d+)\.pbf$", f).groups()); d = open(f, "rb").read()
        layer = mvt.decode(d, default_options={"y_coord_down": True}).get("transportation") if d else None
        for ft in (layer or {}).get("features", []):
            pr, g = ft["properties"], ft["geometry"]; c = pr.get("class")
            if c not in SPEED: continue
            if c == "motorway" and pr.get("ramp"): c = "ramp"
            for l in g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]] if g["type"] == "LineString" else []:
                s = LineString(l).intersection(tile)
                for q in getattr(s, "geoms", [s]):
                    if q.geom_type == "LineString" and q.length: lines[c].append(LineString([(round(x*EXT+a), round(y*EXT+b)) for a, b in q.coords]))
    G = nx.Graph()
    def noded(ls):
        u = shapely.unary_union(ls, grid_size=1); return getattr(u, "geoms", [u])
    def add(s, c, level):
        pts = [(round(a), round(b), level) for a, b in s.coords]
        for p, q in zip(pts, pts[1:]):
            if p != q:
                m = math.dist(p[:2], q[:2])*M; v = SPEED[c]*(1 if c == "motorway" else pace(*lonlat(*p[:2]))); G.add_edge(p, q, m=m, t=m/v*3.6)
    # Expressways are kept on their own level so that a road passing under one is not a junction; ramps join the two.
    low = [(c, s) for c in lines if c != "motorway" for s in lines[c]]
    tree = STRtree([s for _, s in low])
    for s in noded([s for _, s in low]):
        near = tree.query_nearest(s.interpolate(.5, normalized=True))
        add(s, max((low[i][0] for i in near), key=lambda c: 0 if c == "ramp" else SPEED[c]), 0)
    for s in noded(lines["motorway"]): add(s, "motorway", 1)
    P = list(G); xy = np.array([p[:2] for p in P]); tree = cKDTree(xy)
    def join(i, r, level):
        for j in tree.query_ball_point(xy[i], r/M):
            if j != i and P[j][2] == level and not G.has_edge(P[i], P[j]):
                m = math.dist(xy[i], xy[j])*M; G.add_edge(P[i], P[j], m=m, t=m/8)
    ramp_ends = {(round(a), round(b)) for s in lines["ramp"] for a, b in (s.coords[0], s.coords[-1])}
    for i, p in enumerate(P):
        if G.degree(p) == 1: join(i, 60, p[2])       # small gaps where tiles or simplified lines meet
        if p[2] == 0 and p[:2] in ramp_ends: join(i, 60, 1)
    parts = sorted(nx.connected_components(G), key=len, reverse=True)
    print("road graph:", len(P), "points, parts:", [len(c) for c in parts[:5]])
    return G.subgraph(parts[0]).copy()

def main():
    fetch(); G = graph()
    low = [p for p in G if p[2] == 0]; tree = cKDTree(np.array([p[:2] for p in low]))
    places = {p["id"]: p for p in json.load(open("places.json", encoding="utf-8"))}
    routes = json.load(open("routes.json", encoding="utf-8"))
    os.makedirs("routes/geo", exist_ok=True)
    memo = {}
    def leg(a, b):
        if (a, b) not in memo:
            (da, i), (db, j) = tree.query(unit(*a)), tree.query(unit(*b))
            path = nx.dijkstra_path(G, low[i], low[j], weight="t")
            m = sum(G[p][q]["m"] for p, q in zip(path, path[1:])); t = sum(G[p][q]["t"] for p, q in zip(path, path[1:]))
            gap = (da+db)*M*1.3  # last stretch on small roads
            line = LineString([unit(*a)] + [p[:2] for p in path] + [unit(*b)]).simplify(60/M)
            memo[a, b] = (m+gap, t+gap/5.5, [lonlat(*c) for c in line.coords], (da*M, db*M))
        return memo[a, b]
    for r in routes:
        at = tuple(r["start_ll"]); days = []
        for d in r["plan"]:
            pts = [at] + [DRIVE_TO.get(s) or (places[s]["lat"], places[s]["lon"]) for s in d["stops"]] + [tuple(d["base_ll"])]
            m = t = 0; line = []
            for a, b in zip(pts, pts[1:]):
                if a == b: continue
                x = leg(a, b); m += x[0]; t += x[1]; line += x[2][1 if line else 0:]
                if max(x[3]) > 2500: print("  far from a mapped road:", r["slug"], d["day"], a, b, [round(v) for v in x[3]])
            d["km"] = round(m/1000); d["drive_min"] = round(t/60/15)*15; days.append(line); at = tuple(d["base_ll"])
        r["km"] = sum(d["km"] for d in r["plan"])
        json.dump({"days": days}, open(f"routes/geo/{r['slug']}.json", "w"), separators=(",", ":"))
        print(r["slug"], r["km"], "km |", " ".join(f'{d["km"]}/{d["drive_min"]/60:g}h' for d in r["plan"]))
    json.dump(routes, open("routes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if __name__ == "__main__": main()
