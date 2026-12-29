"""Writes map-style.json: OpenFreeMap's free "liberty" map style, redrawn pale so our own places stand out.
Zoomed out it shows only land, sea, parks, main roads and towns. Small roads, railways, villages and place names come in as you zoom.
Run `python3 tools/map_style.py` to refresh it, or after changing a colour below."""
import json, re, urllib.request

LAND, SEA, GREEN, ROAD, MINOR, RAIL, BUILDING, LINE, TEXT, WATER_TEXT = "#f8f8f7", "#c5e6f7", "#dfeada", "#dfe3e6", "#e6e9eb", "#cfd6dc", "#eef0f1", "#b9c4c8", "#50627a", "#2f6f9f"
DROP = {"natural_earth", "building-3d", "label_state", "label_country_1", "label_country_2", "label_country_3", "waterway_tunnel", "road_area_pattern", "park_outline",
        "highway-shield-us-interstate", "road_shield_us", "boundary_disputed", "tunnel_major_rail_hatching", "road_major_rail_hatching", "bridge_major_rail_hatching"}

def pale(style):
    layers = []
    for l in style["layers"]:
        i, src, kind = l["id"], l.get("source-layer"), l["type"]
        if i in DROP or i.endswith("_casing"): continue
        near = lambda z: l.__setitem__("minzoom", max(z, l.get("minzoom", 0)))
        if kind == "background": l["paint"] = {"background-color": LAND}
        elif src == "water": l["paint"] = {"fill-color": SEA}
        elif src == "waterway" and kind == "line": l["paint"]["line-color"] = SEA; near(9)
        elif src in ("park", "landcover") and kind == "fill": l["paint"] = {"fill-color": GREEN, "fill-opacity": .9 if src == "park" else .4, "fill-antialias": False}
        elif src == "landuse": l["paint"] = {"fill-color": "#f1f2f2", "fill-antialias": False}; near(11)
        elif src == "building": l["paint"] = {"fill-color": BUILDING}; l.pop("maxzoom", None)
        elif src == "aeroway": l["paint"].update({"fill-color" if kind == "fill" else "line-color": MINOR})
        elif src == "boundary": l["paint"] = {"line-color": LINE, "line-width": .8, "line-dasharray": [2, 2], "line-opacity": .6}
        elif src == "transportation" and kind == "line":
            if "rail" in i: l["paint"]["line-color"] = RAIL; near(9)
            elif re.search("motorway|trunk_primary", i) and "link" not in i:
                l["paint"] = {"line-color": ROAD, "line-width": ["interpolate", ["exponential", 1.3], ["zoom"], 6, 1.2, 10, 2, 14, 7, 18, 22]}
            else: l["paint"]["line-color"] = MINOR if "secondary" not in i else ROAD; near(9 if "secondary" in i else 11)
        elif kind == "symbol" and "text-field" in l.get("layout", {}):
            blue = src in ("waterway", "water_name")
            l["paint"] = {"text-color": WATER_TEXT if blue else TEXT, "text-halo-color": SEA if blue else "#ffffff", "text-halo-width": 1.4}
            if i in ("label_city", "label_city_capital", "label_town"):
                l["layout"].pop("icon-image", None); l["layout"]["text-size"] = ["interpolate", ["linear"], ["zoom"], 7, 12, 12, 16]
            elif src == "place": near(10)
            elif blue: near(9)
            elif src == "transportation_name" and "shield" in i: near(11)
            elif src == "poi": near(15)
        layers.append(l)
    style["layers"] = layers
    style["sources"].pop("ne2_shaded", None)
    style["name"] = "Sri Lanka Travel Map (from OpenFreeMap liberty)"
    return style

def app_copy():
    """The map app's copy has no sprite (117 KB of icons that only show close up): index.html adds it on the first zoom in."""
    s = json.load(open("map-style.json", encoding="utf-8")); s.pop("sprite")
    json.dump(s, open("map-style-app.json", "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)

if __name__ == "__main__":
    req = urllib.request.Request("https://tiles.openfreemap.org/styles/liberty", headers={"User-Agent": "Mozilla/5.0"})
    out = pale(json.load(urllib.request.urlopen(req, timeout=60)))
    json.dump(out, open("map-style.json", "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    app_copy()
    print(len(out["layers"]), "layers")
