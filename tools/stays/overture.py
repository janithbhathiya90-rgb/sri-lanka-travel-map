"""Phone numbers, websites and addresses from Overture Maps Places for stays whose map entry has none.

    pip install pyarrow requests
    python3 tools/stays/overture.py          downloads Sri Lanka (about 60 MB, 15 seconds), matches it, writes tools/stays/overture.json and fills the blanks in stays.json
Run it after tools/stays/build.py, then build the site.

Overture Maps Foundation, overturemaps.org. Licences: CDLA Permissive 2.0 (Meta, Microsoft and others), Apache 2.0 (Foursquare), CC0 (AllThePlaces). None ask for a share-alike.
A wrong phone number is worse than none, so a match needs both a close position and the same distinctive words in the name: see match().
overture.json: {stay id: {"tel", "web", "addr" (only what we use), "sure": 1 when Overture is confident that the place exists today, "fill": what was blank in the map data}}"""
import collections, difflib, io, json, math, os, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools")
from seo_data import TOWNS
BUCKET, CACHE, OUT = "https://overturemaps-us-west-2.s3.amazonaws.com/", "/tmp/stays/overture.json", "tools/stays/overture.json"
W, E, S, N = 79.5, 82, 5.8, 9.95
I = re.I

def download():
    import pyarrow.compute as pc, pyarrow.parquet as pq, requests
    text = lambda q: requests.get(BUCKET + "?list-type=2&" + q, timeout=60).text
    release = re.findall(r"<Prefix>(release/20[^<]+)", text("prefix=release/&delimiter=/"))[-1]
    files = re.findall(r"<Key>([^<]+\.parquet)</Key>.*?<Size>(\d+)", text(f"prefix={release}theme=places/type=place/"), re.S)
    class Remote(io.RawIOBase):
        """A parquet file read in pieces, so only the part with Sri Lanka is downloaded."""
        def __init__(self, k, n): self.u, self.n, self.p, self.s = BUCKET + k, int(n), 0, requests.Session()
        def seekable(self): return True
        def readable(self): return True
        def tell(self): return self.p
        def seek(self, o, w=0): self.p = o + (0, self.p, self.n)[w]; return self.p
        def read(self, n=-1):
            n = self.n - self.p if n < 0 else n
            if not n: return b""
            for _ in range(4):
                r = self.s.get(self.u, headers={"Range": f"bytes={self.p}-{self.p + n - 1}"}, timeout=60)
                if r.status_code == 206: self.p += len(r.content); return r.content
            r.raise_for_status(); raise OSError("no partial download")
    def one(f):
        p = pq.ParquetFile(Remote(*f)); m = p.metadata; ix = {m.schema.column(i).path: i for i in range(m.num_columns)}; out = []
        for i in range(m.num_row_groups):
            x, y = (m.row_group(i).column(ix[c]).statistics for c in ("bbox.xmin", "bbox.ymin"))
            if x.max < W or x.min > E or y.max < S or y.min > N: continue
            t = p.read_row_group(i, columns=["names", "basic_category", "confidence", "websites", "socials", "phones", "addresses", "bbox", "operating_status"]); b = t.column("bbox").combine_chunks()
            ok = pc.and_(pc.and_(pc.greater(b.field("xmin"), W), pc.less(b.field("xmin"), E)), pc.and_(pc.greater(b.field("ymin"), S), pc.less(b.field("ymin"), N)))
            out += t.filter(ok).to_pylist()
        return out
    with ThreadPoolExecutor(8) as pool: rows = sum(pool.map(one, files), [])
    os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump({"release": release.split("/")[1], "rows": rows}, open(CACHE, "w"), default=str)

def km(a, b, c, d): r = math.pi / 180; return math.hypot((d - b) * r * math.cos((a + c) / 2 * r), (c - a) * r) * 6371
def words(n): return re.findall(r"[a-z0-9]+", re.sub(r"['’`]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()))
COMMON = set("hotel hotels resort resorts villa villas guest house guesthouse guests rest inn home stay stays homestay hostel lodge lodges cabana cabanas the and by sri lanka ceylon restaurant cafe bungalow bungalows holiday apartment apartments room rooms residence residencies pvt ltd private limited spa boutique of in at on beach cottage cottages place family tourist tourism camp camping".split())
PLACES = {w for n in [t[0] for t in TOWNS] + [p.get("nearest_town") or "" for p in json.load(open("places.json", encoding="utf-8"))] + [x[2] for x in json.load(open("tools/stays/extra.json", encoding="utf-8"))["rail"]] for w in words(n)}
own = lambda n: [w for w in words(n) if w not in COMMON and w not in PLACES]  # the words that tell one stay from the next
LODGING = {"hotel", "lodging", "resort", "private_lodging", "bed_and_breakfast", "campground", "inn"}
STAY = re.compile(r"hotel|villa|guest|resort|hostel|lodge|home ?stay|cabana|bungalow|\binn\b|\brest\b", I)

def match(s, r, d):
    """How well an Overture place fits a stay d km away: 0 = not the same place."""
    a, b = own(s[2]), r["own"]; A, B = "".join(a), "".join(b)
    if words(s[2]) == words(r["n"]): return 3 - d if d <= (.6 if len(A) >= 4 else .15) else 0
    if len(A) < 3 or not B: return 0
    if sorted(a) == sorted(b) or A == B: return 2 - d if d <= (.4 if len(A) >= 5 else .1) else 0
    if len(A) >= 6 and difflib.SequenceMatcher(None, A, B).ratio() >= .9 and re.findall(r"\d+", A) == re.findall(r"\d+", B): return 1 - d if d <= .15 else 0
    return 0

def tel(L):
    for p in L or []:
        if re.fullmatch(r"\+94[1-9]\d{8}", p): return p
    return ""
def web(r, name):
    """The stay's own site when its address resembles the name, else its Facebook or Instagram page. Other links are often wrong."""
    key = "".join(own(name)) or "".join(words(name))
    for u in r["websites"] or []:
        m = re.match(r"(https?)://(?:www\.)?([^/?#]+)([^?#]*)", u, I)
        if not m or re.search(r"[\s\"'<>\\]", u): continue
        host = re.sub(r"[^a-z0-9]", "", m[2].lower().rsplit(".", 1)[0])
        if any(len(w) >= 4 and w in host for w in own(name)) or len(key) >= 4 and difflib.SequenceMatcher(None, key, host).find_longest_match().size >= max(4, .7 * min(len(key), len(host))): return f"{m[1].lower()}://{u.split('//', 1)[1].split('?')[0].split('#')[0]}".rstrip("/")
    return next((re.sub(r"[?#].*", "", u) for u in r["socials"] or [] if re.match(r"https?://(www\.)?(facebook|instagram)\.com/[\w./-]+$", u, I)), "")
def address(r):
    a = re.sub(r"\s+", " ", ((r["addresses"] or [{}])[0].get("freeform") or "")).strip(" ,.")
    a = re.sub(r"(, ?(sri lanka|\d{5}))+$", "", a, flags=I)
    a = re.sub(r",(?=\S)", ", ", a).lstrip("# ").replace(" ,", ",")
    return a if 8 <= len(a) <= 70 and re.search(r"\b(road|rd|street|str?|mawatha|mw|lane|avenue|place|watta)\b", a, I) and not re.search(r"[^\x20-\x7e]|\+|@|http|\d{7}", a) else ""

def main():
    if not os.path.exists(CACHE): download()
    d = json.load(open(CACHE)); D = json.load(open("stays.json", encoding="utf-8")); cell = collections.defaultdict(list)
    old = json.load(open(OUT, encoding="utf-8"))["stays"] if os.path.exists(OUT) else {}
    for s in D["stays"]:  # start from the map data, also on a second run
        o = old.get(s[10], {})
        if "tel" in o.get("fill", []) and s[7] == o["tel"]: s[7] = ""
        if "web" in o.get("fill", []) and s[8] == o["web"]: s[8] = ""
    for r in d["rows"]:
        n = (r["names"] or {}).get("primary") or ""
        if not n or r["operating_status"] not in (None, "open") or not (r["basic_category"] in LODGING or STAY.search(n)) or float(r["confidence"] or 0) < .5: continue
        r["n"], r["la"], r["lo"], r["own"] = n, r["bbox"]["ymin"], r["bbox"]["xmin"], own(n); cell[int(r["la"] * 100), int(r["lo"] * 100)].append(r)
    pairs = []
    for s in D["stays"]:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for r in cell[int(s[0] * 100) + i, int(s[1] * 100) + j]:
                    q = match(s, r, km(s[0], s[1], r["la"], r["lo"]))
                    if q: pairs.append((q + .1 * float(r["confidence"]), s[10], id(r), s, r))
    out, taken = {}, set()
    for q, i, k, s, r in sorted(pairs, key=lambda p: (-p[0], p[1])):  # each place is used once, by the stay it fits best
        if k in taken: continue
        taken.add(k); o = out.setdefault(i, {}); one = {"tel": tel(r["phones"]), "web": web(r, s[2]), "addr": address(r)}
        for f, v in one.items():
            if v and f not in o: o[f] = v
        if float(r["confidence"]) >= .75: o["sure"] = 1
    for s in D["stays"]:
        o = out.get(s[10])
        if not o: continue
        o["fill"] = [f for f, c in (("tel", 7), ("web", 8)) if o.get(f) and not s[c]]
        for f, c in (("tel", 7), ("web", 8)):
            if f in o["fill"]: s[c] = o[f]
    out = {k: v for k, v in sorted(out.items()) if v.get("fill") or v.get("addr") or v.get("sure")}
    json.dump({"release": d["release"], "source": "Overture Maps Foundation, overturemaps.org", "stays": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(D, open("stays.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    c = collections.Counter(f for v in out.values() for f in v["fill"]); print(len(out), "stays matched; filled in:", dict(c), "addresses", sum("addr" in v for v in out.values()))

if __name__ == "__main__": main()
