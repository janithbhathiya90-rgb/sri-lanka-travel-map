"""Saves the forecast for every live town in forecast/<lat>_<lon>.json, so the site serves it itself (search engines may not read
api.met.no, and MET Norway prefers sites to keep a copy instead of asking from every browser).

Run by .github/workflows/forecast.yml every few hours; run by hand with `python3 tools/fetch_forecast.py`.
MET's terms: identify the site in User-Agent, at most 20 requests a second, credit CC BY 4.0 (shown on every weather page).
assets/weather.js reads these files and goes straight to MET when one is missing or more than 9 hours old."""
import concurrent.futures, datetime, json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "forecast")
API = "https://api.met.no/weatherapi/locationforecast/2.0/complete"
HEAD = {"User-Agent": "srilankatravelmap.com/1.0 https://srilankatravelmap.com/about.html"}
HOURS = 6.5 * 24
epoch = lambda s: int(datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())

def towns():
    """The list on weather/ is the one the pages use, so the file names always match."""
    page = open(os.path.join(ROOT, "weather", "index.html"), encoding="utf-8").read()
    out = [json.loads(x.replace("&quot;", '"').replace("&#x27;", "'").replace("&amp;", "&")) for x in re.findall(r'data-wm="([^"]+)"', page)]
    if len(out) < 40: sys.exit("weather/index.html lists too few towns, nothing saved")
    return out

def compact(raw, now):
    """One row per time: [unix hour, temp, cloud, wind, humidity, symbol 1 h, mm 1 h, symbol 6 h, mm 6 h, max 6 h, min 6 h]."""
    rows = []
    for x in raw["properties"]["timeseries"]:
        t = epoch(x["time"]); d = x["data"]
        if t > now + HOURS * 3600: break
        i = d["instant"]["details"]; one = d.get("next_1_hours"); six = d.get("next_6_hours")
        if one and (t // 3600) % 6: six = None          # hourly rows need the 6-hour block only every 6th hour
        g = lambda b, k: (b or {}).get("details", {}).get(k)
        rows.append([t // 3600, i.get("air_temperature"), i.get("cloud_area_fraction"), i.get("wind_speed"), i.get("relative_humidity"),
                     (one or {}).get("summary", {}).get("symbol_code"), g(one, "precipitation_amount"),
                     (six or {}).get("summary", {}).get("symbol_code"), g(six, "precipitation_amount"), g(six, "air_temperature_max"), g(six, "air_temperature_min")])
    if len(rows) < 40: raise ValueError("short forecast")
    return {"at": now, "up": raw["properties"]["meta"]["updated_at"], "rows": rows}

def one(t):
    url = f'{API}?lat={t["lat"]}&lon={t["lon"]}' + (f'&altitude={t["alt"]}' if t.get("alt") else "")
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=30) as r:
                data = compact(json.load(r), int(time.time()))
            with open(os.path.join(OUT, f'{t["lat"]}_{t["lon"]}.json'), "w") as f: json.dump(data, f, separators=(",", ":"))
            return None
        except Exception as e:
            err = f'{t["town"]}: {e}'; time.sleep(5 * (n + 1))
    return err

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T = towns()
    with concurrent.futures.ThreadPoolExecutor(4) as ex: bad = [x for x in ex.map(one, T) if x]
    keep = {f'{t["lat"]}_{t["lon"]}.json' for t in T}
    for f in os.listdir(OUT):
        if f not in keep: os.remove(os.path.join(OUT, f))
    print(f"{len(T) - len(bad)} of {len(T)} towns saved"); print("\n".join(bad))
    if len(bad) > len(T) / 4: sys.exit(1)
