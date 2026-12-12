import re, math, unicodedata
GENERIC = set("""falls fall waterfall waterfalls ella oya beach beaches bay temple viharaya vihara viharaya rajamaha raja maha purana
lake tank wewa reservoir peak mountain mountains mount rock rocks cave caves lena viewpoint view point points camp camping campsite site
national park sri lanka the of and at in on new old ruins ruin archaeological ancient forest reserve sanctuary kanda kande hill hills
island islands river ganga stupa dagoba dagaba devalaya kovil kovilu church fort lighthouse light house garden gardens estate nature trail
trek hiking hike end worlds world top summit bridge spring springs hot well wells pool pools natural small big great
""".split())
def strip(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", " ", s)
def tokens(name):
    t = [w for w in strip(name).split() if len(w) >= 4 and w not in GENERIC]
    return t
def flat(s): return re.sub(r"[^a-z0-9]", "", strip(s))
def tok_hit(tok, text):
    f = flat(text)
    if tok in f: return True
    if len(tok) >= 7 and tok[:len(tok)-2] in f: return True  # kande/kanda, ella/elle endings
    return False
def score(name, text):
    """fraction of distinctive name tokens found in text; None if name has none"""
    t = tokens(name)
    if not t: return None
    return sum(tok_hit(x, text) for x in t) / len(t)
def km(a, b, c, d):
    r = math.pi/180; x = (d-b)*r*math.cos((a+c)/2*r); y = (c-a)*r; return math.hypot(x, y)*6371
BADFILE = re.compile(r"\bmap\b|locator|location|logo|flag|stamp|coat of arms|diagram|plan\b|\.svg$|\.png$|\.gif$|\.tif|\.pdf$|\.webm|\.ogv|\.djvu|sign ?board|signboard|notice|banknote|coin\b|postcard|selfie", re.I)

GROUPS = {
 "falls": "falls fall waterfall waterfalls ella elle cascade",
 "beach": "beach beaches coast shore surf bay sea",
 "lake": "lake tank wewa weva reservoir dam lagoon",
 "temple": "temple vihara viharaya vihare viharaya kovil koil devalaya devale stupa dagoba dagaba chaitya cetiya seya buddha shrine amman church mosque monastery hermitage",
 "peak": "peak mountain mount kanda kande hill summit gala rock range",
 "cave": "cave caves lena",
 "fort": "fort fortress rampart",
 "park": "national park sanctuary reserve forest wildlife",
 "island": "island",
 "spring": "spring springs hot well",
 "view": "viewpoint view point seat lookout end",
 "bridge": "bridge",
 "light": "lighthouse",
}
GW = {k: set(v.split()) for k, v in GROUPS.items()}
def groups(s):
    w = set(strip(s).split()); f = flat(s)
    g = {k for k, v in GW.items() if w & v}
    for suf, k in (("ella","falls"),("wewa","lake"),("kanda","peak"),("kande","peak"),("gala","peak"),("lena","cave"),("vehera","temple"),("viharaya","temple")):
        if any(x.endswith(suf) and len(x) > len(suf) for x in w): g.add(k)
    return g
def ok(name, text):
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", name)
    if m: return any(_ok(n, text) for n in (m.group(1), m.group(2)) if tokens(n))
    return _ok(name, text)
def _ok(name, text):
    s = score(name, text)
    if s is None or s < 1: return False
    gn = groups(name)
    if gn and not (gn & groups(text)): return False
    return True
