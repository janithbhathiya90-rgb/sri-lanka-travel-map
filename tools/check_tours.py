"""Asks Viator's API whether every tour in tours_data.py can still be booked. Run weekly by .github/workflows/tours.yml.
Needs VIATOR_API_KEY (a GitHub Actions secret). Never print the key or put it in a page.
Writes a report for a GitHub issue to the file given as the first argument, only when something needs attention.
Exit code: 0 all fine, 1 tours or photos to replace, 2 the check itself did not work."""
import json, os, sys, time, urllib.error, urllib.request
from tours_data import TOURS, PHOTOS

API = "https://api.viator.com/partner/products/"

def product(code, key):
    """What Viator says about a tour, or {"status": "NOT FOUND"}. Raises when the check itself fails."""
    rq = urllib.request.Request(API + code, headers={"exp-api-key": key, "Accept": "application/json;version=2.0", "Accept-Language": "en-US"})
    for wait in (5, 20, None):
        try:
            with urllib.request.urlopen(rq, timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as x:
            if x.code == 404: return {"status": "NOT FOUND"}
            if wait is None or x.code not in (429, 500, 502, 503, 504): raise RuntimeError(f"Viator answered {x.code}: {x.read(300).decode(errors='replace').replace(key, '(key)')}")
        except OSError as x:
            if wait is None: raise RuntimeError(f"no answer from Viator ({type(x).__name__})")
        time.sleep(wait)

def main():
    key = os.environ.get("VIATOR_API_KEY", "").strip()
    bad, old, err, n = [], [], "" if key else "the secret VIATOR_API_KEY is missing", 0
    if key:
        try:
            for slug, L in TOURS.items():
                for t, where, _, path in L:
                    code = path.rsplit("-", 1)[1]; d = product(code, key); s = d.get("status") or "NO STATUS"; n += 1
                    print(s, code, slug, t)
                    if s != "ACTIVE": bad.append(f"- **{t}**, {where} (`{code}`, page `experiences/{slug}.html`): {s}")
                    elif PHOTOS.get(code, "-") not in json.dumps(d.get("images")): old.append(f"- **{t}**, {where} (`{code}`)")
                    time.sleep(.5)
        except RuntimeError as x: err = str(x)
    out = []
    if bad: out.append("These tours can no longer be booked on Viator. Replace them in `tools/tours_data.py` and rebuild the pages.\n\n" + "\n".join(bad))
    if old: out.append("Viator no longer lists the photo we show for these tours. Choose another one with `tools/tour_photos.py` and change `PHOTOS` in `tools/tours_data.py`.\n\n" + "\n".join(old))
    if err: out.append(f"The weekly tour check could not finish: {err}.")
    if out and len(sys.argv) > 1: open(sys.argv[1], "w").write("\n\n".join(out) + "\n")
    print(f"{n} tours checked, {len(bad)} to replace, {len(old)} photos to replace." + (f" Stopped: {err}" if err else ""))
    return 2 if err else 1 if bad or old else 0

if __name__ == "__main__": sys.exit(main())
