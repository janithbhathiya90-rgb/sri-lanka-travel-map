import json, time, urllib.request, urllib.parse, urllib.error, sys
UA = "SriLankaTravelMapBot/1.0 (https://srilankatravelmap.com; info@srilankatravelmap.com)"
_last = [0]
def get(url, params=None, gap=3, binary=False):
    if params: url += "?" + urllib.parse.urlencode(params)
    for attempt in range(12):
        w = gap - (time.time() - _last[0])
        if w > 0: time.sleep(w)
        _last[0] = time.time()
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60)
            b = r.read()
            if binary: return b
            if b.startswith(b"You are making too many"): raise IOError("ratelimit")
            return json.loads(b)
        except urllib.error.HTTPError as ex:
            if ex.code == 404: raise
            d = int(ex.headers.get("retry-after") or 10) + 1
            print("wait", d, ex.code, file=sys.stderr); time.sleep(d)
        except Exception as ex:
            print("err", str(ex)[:80], file=sys.stderr); time.sleep(10)
    raise IOError("gave up " + url)
API = "https://commons.wikimedia.org/w/api.php"
