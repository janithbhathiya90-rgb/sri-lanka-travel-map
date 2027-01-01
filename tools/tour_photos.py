"""Lists Viator's photos of every tour in tours_data.py, to choose tour_photos.json from. Run it from the Actions tab: Check Viator tours > Run workflow > "List photos".
Prints one JSON line per photo with its sizes, and a small copy (base64) of the first ones to look at. Needs VIATOR_API_KEY; never print the key."""
import base64, json, os, time, urllib.request
from check_tours import product
from tours_data import TOURS, PHOTOS, photo

if __name__ == "__main__":
    key = os.environ["VIATOR_API_KEY"].strip()
    for L in TOURS.values():
        for *_, path in L:
            code = path.rsplit("-", 1)[1]
            # The photo in use, asked for the way a visitor's browser does.
            if code in PHOTOS:
                for size in ("200x200", "360x240", "720x480"):
                    rq = urllib.request.Request(photo(code, size), headers={"Referer": "https://srilankatravelmap.com/", "User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(rq, timeout=30) as r: b = r.read(); print("IN USE", code, size, r.status, r.headers.get("content-type"), len(b), base64.b64encode(b).decode() if size == "360x240" else "")
            im = sorted(product(code, key).get("images") or [], key=lambda i: not i.get("isCover"))
            for n, i in enumerate(im[:5]):
                V = sorted(i["variants"], key=lambda v: v["width"])
                b = ""
                small = next((v for v in V if v["width"] >= 200), V[-1])
                try: b = base64.b64encode(urllib.request.urlopen(small["url"], timeout=30).read()).decode()
                except OSError as x: print("no copy", code, n, x)
                print("PHOTO " + json.dumps(dict(code=code, n=n, of=len(im), source=i.get("imageSource"), cover=i.get("isCover"), caption=i.get("caption"), variants=[[v["width"], v["height"], v["url"]] for v in V], b64=b if len(b) < 60000 else "")))
            time.sleep(.5)
