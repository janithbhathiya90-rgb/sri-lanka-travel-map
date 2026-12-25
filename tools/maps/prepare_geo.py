#!/usr/bin/env python3
"""Builds tools/maps/geo.json: the simplified shapes behind the printable maps and the "My Sri Lanka" map.
Only needed when the district borders, roads or rivers should be refreshed. Needs internet and:
    pip install shapely mapbox-vector-tile
    python3 tools/maps/prepare_geo.py [cache folder]
Sources: district borders from OpenStreetMap (Nominatim), everything else from OpenFreeMap vector tiles.
All of it is (c) OpenStreetMap contributors, ODbL. Every map made from it must keep that credit."""
import collections, concurrent.futures as cf, glob, gzip, json, math, os, re, sys, time, urllib.parse, urllib.request
import mapbox_vector_tile, shapely
from shapely.geometry import MultiPolygon, Polygon, box, shape
from shapely.ops import linemerge, unary_union

CACHE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/geo"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo.json")
UA = {"User-Agent": "static-map-builder/1.0"}
DISTRICTS = ["Ampara", "Anuradhapura", "Badulla", "Batticaloa", "Colombo", "Galle", "Gampaha", "Hambantota", "Jaffna", "Kalutara", "Kandy", "Kegalle", "Kilinochchi", "Kurunegala", "Mannar", "Matale", "Matara", "Monaragala", "Mullaitivu", "Nuwara Eliya", "Polonnaruwa", "Puttalam", "Ratnapura", "Trincomalee", "Vavuniya"]
Z, ZFINE = 10, 12  # rivers and railways are only complete from zoom 12
# Projection shared with print_maps.py: 400 units per degree of latitude, x squeezed for 7.85 N.
LON0, LAT0, K, KX = 79.35, 10.0, 400, math.cos(math.radians(7.85))

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()

def project(lon, lat): return (lon - LON0) * KX * K, (LAT0 - lat) * K

def tile_at(lon, lat, z):
    n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)

def lonlat(x, y, z):
    n = 2 ** z
    return x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))

def download():
    os.makedirs(f"{CACHE}/t", exist_ok=True)
    if not os.path.exists(f"{CACHE}/d.json"):
        found = {}
        for d in DISTRICTS:
            q = dict(q=f"{d} District, Sri Lanka", format="geojson", polygon_geojson=1, polygon_threshold=0.0008, countrycodes="lk", limit=5)
            r = json.loads(get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(q)))
            found[d] = next(f for f in r["features"] if f["properties"]["category"] == "boundary" and "Polygon" in f["geometry"]["type"])
            time.sleep(1.3)  # Nominatim allows one request a second
        json.dump(found, open(f"{CACHE}/d.json", "w"))
    area = shapely.union_all([shape(v["geometry"]) for v in json.load(open(f"{CACHE}/d.json")).values()])
    todo = []
    for z in (Z, ZFINE):
        (x0, y0), (x1, y1) = tile_at(79.45, 9.95, z), tile_at(82.0, 5.8, z)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if z == ZFINE and not area.intersects(box(*lonlat(x, y + 1, z), *lonlat(x + 1, y, z))): continue
                if not os.path.exists(f"{CACHE}/t/{z}_{x}_{y}.pbf"): todo.append((z, x, y))
    if todo:
        tpl = json.loads(get("https://tiles.openfreemap.org/planet"))["tiles"][0]
        def one(t):
            data = get(tpl.format(z=t[0], x=t[1], y=t[2]))
            open(f"{CACHE}/t/{t[0]}_{t[1]}_{t[2]}.pbf", "wb").write(data)
        with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))

def polygons(g): return [p for p in shapely.get_parts(g) if p.geom_type == "Polygon"]

def lines(g): return [p for p in shapely.get_parts(g) if p.geom_type == "LineString"]

def read_tiles():
    layers = collections.defaultdict(list)
    for f in glob.glob(f"{CACHE}/t/*.pbf"):
        z, x, y = map(int, os.path.basename(f)[:-4].split("_"))
        data = open(f, "rb").read()
        if data[:2] == b"\x1f\x8b": data = gzip.decompress(data)
        if not data: continue
        tile = mapbox_vector_tile.decode(data, default_options={"y_coord_down": True})
        for name in ("water", "waterway", "transportation", "transportation_name", "park"):
            if name not in tile or (z == ZFINE and name not in ("waterway", "transportation")): continue
            ext = tile[name]["extent"]
            def place(c):
                return [project(*lonlat(x + a / ext, y + b / ext, z)) for a, b in c]
            cell = Polygon(place([(0, 0), (ext, 0), (ext, ext), (0, ext)]))
            for ft in tile[name]["features"]:
                p = ft["properties"]; line = name == "waterway" or p.get("class") == "rail"
                if name in ("waterway", "transportation") and (z == ZFINE) != line: continue
                if p.get("class") == "rail" and p.get("service"): continue
                if name == "waterway" and p.get("class") != "river": continue
                g = shapely.make_valid(shapely.transform(shape(ft["geometry"]), place)).intersection(cell if z == ZFINE else cell.buffer(.02))
                if not g.is_empty: layers[name, p.get("class")].append((g, p.get("name:en") or p.get("name") or "", p.get("ref") or ""))
    return layers

def districts(ocean):
    """Clips the OSM areas to the coast and makes neighbours share exactly the same border."""
    raw = {k: shapely.make_valid(shapely.transform(shape(v["geometry"]), lambda c: [project(*p) for p in c])).difference(ocean) for k, v in json.load(open(f"{CACHE}/d.json")).items()}
    land = unary_union(list(raw.values())).buffer(1.2).buffer(-1.2)
    taken, clean = Polygon(), {}
    for k, g in raw.items():
        clean[k] = polygons(g.difference(taken)); taken = taken.union(g)
    near = {k: unary_union(ps).buffer(.05) for k, ps in clean.items()}
    for g in near.values(): shapely.prepare(g)
    for gap in polygons(land.difference(taken)):
        touching = [k for k in near if near[k].intersects(gap)]
        if not touching: continue
        best = max(touching, key=lambda k: near[k].intersection(gap).area)
        clean[best].append(gap)
    keep = {k: MultiPolygon([p for p in polygons(shapely.set_precision(unary_union(ps), .05)) if p.area > 1.5]) for k, ps in clean.items()}
    return keep

def ring(c, nd): return "M" + "L".join(f"{round(x, nd):g} {round(y, nd):g}" for x, y in c[:-1]) + "Z"

def area_path(g, nd=1): return "".join(ring(r.coords, nd) for p in polygons(g) for r in [p.exterior, *p.interiors])

def line_path(g, nd=1): return "".join("M" + "L".join(f"{round(x, nd):g} {round(y, nd):g}" for x, y in l.coords) for l in lines(g))

def merged(items, tol=.5, minlen=0, grid=0):
    """Joins pieces cut at tile edges. grid closes the tiny gaps between them (single lines only, not dual carriageways)."""
    g = unary_union([shapely.set_precision(shapely.simplify(i, .05), grid) if grid else shapely.simplify(i, .05) for i in items])
    g = linemerge(g) if g.geom_type == "MultiLineString" else g
    return shapely.multilinestrings([l for l in lines(shapely.simplify(g, tol)) if l.length >= minlen])

RIVERS = {"Mahaweli": "Mahaweli Ganga", "Mahaweli River": "Mahaweli Ganga", "Kelani River": "Kelani Ganga", "Kaluganga": "Kalu Ganga", "Walawe River": "Walawe Ganga", "Krindi Oya": "Kirindi Oya", "Nilwala River": "Nilwala Ganga", "Bentota": "Bentota Ganga", "Malwathu Oya": "Malwathu Oya", "Kanagarayan Aaru": "Kanagarayan Aru"}
PARKS = re.compile(r"^(Yala|Wilpattu|Maduru Oya|Galoya Valley|Somawatiya Chaithya|Wasgamuwa|Kumana|Udawalawe|Lunugam[vw]ehera|Flood Plains|Minneriya|Angamedilla|Kaudulla|Lahugala|Horton Plains)")

def main():
    download()
    L = read_tiles()
    ocean = unary_union([g for g, *_ in L["water", "ocean"]])
    D = districts(ocean)
    names = list(D)
    print_cov = dict(zip(names, shapely.coverage_simplify(list(D.values()), .7)))
    web_cov = dict(zip(names, shapely.coverage_simplify(list(D.values()), 1.6)))
    land = unary_union(list(D.values()))
    near = land.buffer(1)
    lakes = [p for p in polygons(shapely.simplify(unary_union([g for c in ("lake", "pond", "river") for g, *_ in L["water", c]]), .4).intersection(near)) if p.area > 2.5]
    river = collections.defaultdict(list)
    for g, name, _ in L["waterway", "river"]: river[RIVERS.get(name, name)].append(g)
    roads = lambda *cs: merged([g for c in cs for g, *_ in L["transportation", c]], .6, 1.5).intersection(near)
    parks = unary_union([g for g, n, _ in L["park", "national_park"] if PARKS.match(n)]).intersection(land)
    refs = collections.defaultdict(list)
    for (ln, c), items in L.items():
        if ln == "transportation_name":
            for g, _, ref in items:
                if re.fullmatch(r"A\d+|E0\d+", ref): refs[ref].append(g)
    info = {}
    for k, g in D.items():
        c = shapely.maximum_inscribed_circle(max(polygons(g), key=lambda p: p.area), 1).coords[0]
        info[k] = [round(c[0], 1), round(c[1], 1)]
    out = {"proj": [LON0, LAT0, K, KX],
           "districts": {k: area_path(g) for k, g in print_cov.items()},
           "web": {k: area_path(MultiPolygon([p for p in polygons(g) if p.area > 4]), 0) for k, g in web_cov.items()},
           "center": info,
           "land": area_path(shapely.simplify(unary_union(list(print_cov.values())), 0)),
           "lakes": area_path(MultiPolygon(lakes)), "parks": area_path(shapely.simplify(parks, .8)),
           "rivers": {k: line_path(merged(v, .4, grid=.2).intersection(near)) for k, v in sorted(river.items())},
           "motorway": line_path(roads("motorway")), "trunk": line_path(roads("trunk")), "primary": line_path(roads("primary")), "rail": line_path(merged([g for g, *_ in L["transportation", "rail"]], .5, grid=.2).intersection(near)),
           "refs": {k: [[round(l.interpolate(.5, normalized=True).x, 1), round(l.interpolate(.5, normalized=True).y, 1), round(l.length)] for l in lines(merged(v).intersection(near)) if l.length > 25] for k, v in sorted(refs.items())}}
    json.dump(out, open(OUT, "w"), separators=(",", ":"), ensure_ascii=False)
    print({k: len(json.dumps(v)) for k, v in out.items()}, os.path.getsize(OUT))
    print("land bounds", land.bounds)

main()
