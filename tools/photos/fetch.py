# input: /tmp/ph/chosen.json {place_id: "File:..."}; output: meta + downloaded thumbs in /tmp/ph/dl/
import json, os, sys, re, html, hashlib
sys.path.insert(0, "/tmp/phs"); from wm import get, API
CH = json.load(open("/tmp/ph/chosen.json"))
mf = "/tmp/ph/meta.json"; M = json.load(open(mf)) if os.path.exists(mf) else {}
need = sorted({f for f in CH.values() if f not in M})
for i in range(0, len(need), 40):
    r = get(API, dict(action="query", titles="|".join(need[i:i+40]), prop="imageinfo", iiprop="extmetadata|url|size|mime", iiurlwidth=500, format="json", redirects=1))
    q = r["query"]; norm = {x["to"]: x["from"] for x in q.get("normalized", [])}
    red = {x["to"]: x["from"] for x in q.get("redirects", [])}
    for pg in q["pages"].values():
        t = pg["title"]; t0 = red.get(t, t); t0 = norm.get(t0, t0)
        ii = (pg.get("imageinfo") or [None])[0]
        if not ii: M[t0] = None; continue
        em = ii.get("extmetadata", {})
        def g(k): return html.unescape(re.sub(r"<[^>]+>", "", em.get(k, {}).get("value", ""))).strip()
        M[t0] = dict(title=t, thumb=ii.get("thumburl"), w=ii.get("width"), h=ii.get("height"), mime=ii.get("mime"), page=ii.get("descriptionurl"),
                     artist=re.sub(r"\s+", " ", g("Artist"))[:120], license=g("LicenseShortName"), nonfree=g("NonFree"), credit=g("Credit")[:120])
    json.dump(M, open(mf, "w"), indent=0); print("meta", i, len(need), flush=True)
os.makedirs("/tmp/ph/dl", exist_ok=True)
for pid, f in sorted(CH.items()):
    m = M.get(f)
    if not m or not m["thumb"]: continue
    name = hashlib.md5(m["title"][5:].replace(" ", "_").encode()).hexdigest()[:12] + ".jpg"
    out = "/tmp/ph/dl/" + name
    if os.path.exists(out): continue
    try: b = get(m["thumb"].split("?")[0].replace("thumb.wikimedia.org", "upload.wikimedia.org"), binary=True, gap=2)
    except Exception as ex: print("fail", pid, ex, flush=True); continue
    if b[:2] != b"\xff\xd8": print("notjpeg", pid, flush=True); continue
    open(out, "wb").write(b); print("dl", pid, name, len(b), flush=True)
print("done")
