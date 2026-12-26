#!/usr/bin/env python3
"""Draws the printable maps (A4 PDF, large PNG and a small preview) into maps/files/.
Run from the repo root, then rebuild the pages:
    pip install pillow qrcode shapely && python3 tools/maps/print_maps.py [map ids...] && python3 tools/build_pages.py
Shapes come from tools/maps/geo.json (OpenStreetMap, ODbL): keep the credit line on every map."""
import base64, collections, html, json, math, os, re, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageFont
import qrcode
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from title_case import title as cap_title

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "maps", "files")
G = json.load(open(f"{HERE}/geo.json", encoding="utf-8"))
P = [p for p in json.load(open(f"{ROOT}/places.json", encoding="utf-8")) if not p.get("dup_of")]
BY = {p["id"]: p for p in P}
LON0, LAT0, K, KX = G["proj"]
INK, MUTE, BLUE, SEA, LAND, LINE, WATER = "#13233a", "#50627a", "#1a56a0", "#d6edf9", "#fafaf8", "#aab6c2", "#7fc0e6"
e = html.escape

# ---------- fonts ----------
CACHE = os.path.join(tempfile.gettempdir(), "slmap-fonts"); os.makedirs(CACHE, exist_ok=True)
def font_files():
    css = f"{CACHE}/fonts.css"
    if not os.path.exists(css):
        url = "https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,400;0,700;1,400"
        open(css, "wb").write(urllib.request.urlopen(url).read())
    faces = []
    for fam, sty, wt, src in re.findall(r"font-family: '([^']+)';\s*font-style: (\w+);\s*font-weight: (\d+);.*?url\((\S+?)\)", open(css).read(), re.S):
        f = f"{CACHE}/{fam.replace(' ', '')}-{wt}-{sty}.ttf"
        if not os.path.exists(f): open(f, "wb").write(urllib.request.urlopen(src).read())
        faces.append((fam, sty, wt, f))
    return faces
FACES = font_files()
FONT = {k: ImageFont.truetype(next(f for a, s, w, f in FACES if (a, s, w) == v), 100) for k, v in {"r": ("Lato", "normal", "400"), "b": ("Lato", "normal", "700"), "i": ("Lato", "italic", "400"), "t": ("Lato", "normal", "700")}.items()}
def width(t, size, f="b"): return FONT[f].getlength(t) * size / 100
CSS = "".join(f"@font-face{{font-family:'{a}';font-style:{s};font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode(open(f,'rb').read()).decode()})}}" for a, s, w, f in FACES)

# ---------- drawing helpers (millimetres on an A4 page) ----------
def text(x, y, t, size, f="b", fill=INK, anchor="start", halo=None, rot=None):
    fam = "Lato"
    st = f' stroke="{halo}" stroke-width="{size*.28:.2f}" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    r = f' transform="rotate({rot:.1f} {x:.2f} {y:.2f})"' if rot else ""
    return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{size}" font-weight="{ {"b": 700, "t": 700}.get(f, 400) }"{" font-style=\"italic\"" if f == "i" else ""} fill="{fill}" text-anchor="{anchor}"{st}{r}>{e(t)}</text>'

def wrap(t, size, w, f="r"):
    out, cur = [], ""
    for word in t.split():
        n = (cur + " " + word).strip()
        if cur and width(n, size, f) > w: out.append(cur); cur = word
        else: cur = n
    return out + [cur]

class Page:
    """An A4 portrait page: title on top, one map panel, credit and QR code at the bottom."""
    PX, PY, PW, PH = 8, 29, 194, 243
    def __init__(self, title, sub, live, crop=None, dx=0, sea=SEA):
        """crop = (lon0, lat0, lon1, lat1) shows a part of the island; dx shifts the island sideways in mm."""
        self.title, self.sub, self.live, self.sea = cap_title(title), sub, live, sea
        x0, y0, x1, y1 = (68, 65, 1002, 1633) if not crop else (*self.unit(crop[0], crop[3]), *self.unit(crop[2], crop[1]))
        m = 4 if not crop else 0
        self.s = min((self.PW - 2*m) / (x1 - x0), (self.PH - 2*m) / (y1 - y0))
        if crop: self.s = max((self.PW) / (x1 - x0), (self.PH) / (y1 - y0))
        self.ox = self.PX + self.PW/2 - self.s*(x0 + x1)/2 + dx
        self.oy = self.PY + self.PH/2 - self.s*(y0 + y1)/2
        self.map, self.top, self.pin, self.boxes, self.cards = [], [], [], [], []
    @staticmethod
    def unit(lon, lat): return (lon - LON0) * KX * K, (LAT0 - lat) * K
    def mm(self, u, v): return self.ox + u*self.s, self.oy + v*self.s
    def ll(self, lat, lon): return self.mm(*self.unit(lon, lat))
    def path(self, d, **a):
        """Widths are given in mm, so they do not depend on the map scale."""
        if "stroke_width" in a: a["stroke_width"] = round(a["stroke_width"]/self.s, 3)
        if "stroke_dasharray" in a: a["stroke_dasharray"] = " ".join(f"{x/self.s:.2f}" for x in a["stroke_dasharray"])
        a.setdefault("fill", "none")
        self.map.append(f'<path d="{d}" ' + " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items()) + "/>")
    def base(self, land=LAND, lakes=True, rivers=.18, borders=.18, parks=False):
        self.path(G["land"], fill=land, stroke="#8fb9d6", stroke_width=.3, stroke_linejoin="round")
        if parks: self.path(G["parks"], fill="#d6e8cb")
        if rivers: self.path("".join(G["rivers"].values()), stroke="#9fd0ea", stroke_width=rivers, stroke_linecap="round", stroke_linejoin="round")
        if lakes: self.path(G["lakes"], fill="#9fd0ea")
        if borders: self.path("".join(G["districts"].values()), stroke=LINE, stroke_width=borders, stroke_linejoin="round", stroke_dasharray=(1.1, .7))
    def free(self, b, pad=.3):
        x0, y0, x1, y1 = b
        if x0 < self.PX+1 or y0 < self.PY+1 or x1 > self.PX+self.PW-1 or y1 > self.PY+self.PH-1: return False
        return all(x1+pad <= a or x0-pad >= c or y1+pad <= b2 or y0-pad >= d for a, b2, c, d in self.boxes)
    def label(self, x, y, t, size, f="b", fill=INK, gap=1.4, halo="#ffffff", force=False, sides="reltb"):
        """Puts a label beside a point where it does not cover anything already placed."""
        w, h = width(t, size, f), size*.74
        spots = {"r": (x+gap, y+h/2, "start"), "e": (x-gap, y+h/2, "end"), "t": (x, y-gap, "middle"), "b": (x, y+gap+h, "middle"),
                 "l": (x+gap*.8, y-gap*.5, "start")}
        extra = [(x+gap*.8, y+gap*.5+h, "start"), (x-gap*.8, y-gap*.5, "end"), (x-gap*.8, y+gap*.5+h, "end")]
        for tx, ty, an in [spots[s] for s in sides] + extra:
            bx = tx - {"start": 0, "end": w, "middle": w/2}[an]
            b = (bx, ty-h, bx+w, ty+h*.25)
            if self.free(b):
                self.boxes.append(b); self.top.append(text(tx, ty, t, size, f, fill, an, halo)); return True
        if force:
            self.top.append(text(x+gap, y+h/2, t, size, f, fill, "start", halo)); print("  crowded label:", t)
        return False
    def inside(self, x, y):
        """On the map panel and not under a legend card."""
        return self.PX+2 < x < self.PX+self.PW-2 and self.PY+2 < y < self.PY+self.PH-2 and not any(a <= x <= c and b <= y <= d for a, b, c, d in self.cards)
    def dot(self, x, y, r=.8, fill=INK, stroke="#fff"):
        self.top.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width=".25"/>'); self.boxes.append((x-r, y-r, x+r, y+r))
    def cities(self, names, size=2.7):
        names = [n for n in names if self.inside(*self.ll(*CITY[n]))]
        at = {n: self.ll(*CITY[n]) for n in names}
        for x, y in at.values(): self.boxes.append((x-.65, y-.65, x+.65, y+.65))
        for n, (x, y) in at.items():
            if any(self.label(x, y, n, size, "r", "#3a4a60", gap=g) for g in (1.4, 2.8, 4)):
                self.top.append(f'<rect x="{x-.65:.2f}" y="{y-.65:.2f}" width="1.3" height="1.3" fill="{INK}" stroke="#fff" stroke-width=".25"/>')
            else: print("  no room for", n)
    def pins(self, items, r=2.15):
        """Numbered pins [(lat, lon, number, colour)], pushed apart with a thin line back to the real spot."""
        real = [self.ll(a, b) for a, b, *_ in items]; pos = [list(p) for p in real]
        for step in range(600):
            moved = False
            for i in range(len(pos)):
                for j in range(i):
                    dx, dy = pos[i][0]-pos[j][0], pos[i][1]-pos[j][1]; d = math.hypot(dx, dy) or .01; need = 2*r + .35
                    if d < need:
                        if d < .05: dx, dy, d = math.cos(i), math.sin(i), 1
                        k = (need-min(d, need))/2 + .02; moved = True
                        for q, sg in ((i, 1), (j, -1)): pos[q][0] += sg*k*dx/d; pos[q][1] += sg*k*dy/d
            if not moved: break
        for (x, y), (a, b) in zip(pos, real):
            if math.hypot(x-a, y-b) > .5: self.pin.append(f'<path d="M{a:.2f} {b:.2f}L{x:.2f} {y:.2f}" stroke="{INK}" stroke-width=".25"/><circle cx="{a:.2f}" cy="{b:.2f}" r=".45" fill="{INK}"/>')
        for (x, y), it in zip(pos, items):
            self.pin.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{it[3]}" stroke="#fff" stroke-width=".35"/>' + text(x, y+.86, str(it[2]), 2.4, "b", "#fff", "middle")); self.boxes.append((x-r, y-r, x+r, y+r))
    def seas(self, *names):
        spots = {"Bay of Bengal": (8.75, 81.72), "Laccadive Sea": (6.55, 79.62), "Gulf of Mannar": (8.45, 79.55), "Indian Ocean": (6.12, 79.62), "Palk Strait": (9.93, 80.45)}
        for n in names: self.label(*self.ll(*spots[n]), n, 3.4, "i", "#4f86ad", gap=0, halo=self.sea, sides="tbre")
    def scale(self, x, y, km=50):
        w = km / 111.2 * K * self.s
        self.top.append(f'<path d="M{x} {y}h{w:.2f}M{x} {y-1.2}v2.4M{x+w/2:.2f} {y-.8}v1.6M{x+w:.2f} {y-1.2}v2.4" stroke="{INK}" stroke-width=".35" fill="none"/>' + text(x+w/2, y-2, f"{km} km", 2.7, "r", INK, "middle") +
                        f'<path d="M{x+w+9:.2f} {y+1.4}l-2 0l2-6l2 6z" fill="{INK}"/>' + text(x+w+9, y-5.6, "N", 3, "b", INK, "middle"))
        self.boxes.append((x-1, y-6, x+w+12, y+2))
    def panel(self, x, y, w, h):
        self.top.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.2f}" rx="2.5" fill="#ffffff" fill-opacity=".94" stroke="#dce6ef" stroke-width=".2"/>'); self.boxes.append((x, y, x+w, y+h)); self.cards.append((x, y, x+w, y+h))
    def svg(self):
        qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M); qr.add_data(self.live); qr.make(fit=True); M = qr.get_matrix(); q = 15/len(M)
        qp = "".join(f"M{187+c*q:.3f} {277+r*q-1.5:.3f}h{q:.3f}v{q:.3f}h-{q:.3f}z" for r, row in enumerate(M) for c, on in enumerate(row) if on)
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 297"><defs><clipPath id="c"><rect x="{self.PX}" y="{self.PY}" width="{self.PW}" height="{self.PH}" rx="4"/></clipPath></defs>
<rect width="210" height="297" fill="#fff"/>{text(8, 17, self.title, 10.4, "t")}{text(8, 24.4, self.sub, 3.9, "r", MUTE)}
<g clip-path="url(#c)"><rect x="{self.PX}" y="{self.PY}" width="{self.PW}" height="{self.PH}" fill="{self.sea}"/><g transform="translate({self.ox:.3f} {self.oy:.3f}) scale({self.s:.5f})">{"".join(self.map)}</g>{"".join(self.top)}{"".join(self.pin)}</g>
<a href="{e(self.live)}"><rect x="8" y="275" width="194" height="17" fill="#fff" fill-opacity="0"/>{text(8, 281.4, "srilankatravelmap.com", 5.2, "t", BLUE)}{text(8, 286.4, "Scan the code for the live map: photos, directions and the best time to visit.", 3.1, "r", INK)}
{text(8, 291, "Map data © OpenStreetMap contributors (openstreetmap.org/copyright). Free to print and share with this credit.", 2.7, "r", MUTE)}<path d="{qp}" fill="{INK}"/></a></svg>'''

CITY = {"Colombo": (6.9344, 79.8528), "Kandy": (7.2906, 80.6337), "Galle": (6.0329, 80.2168), "Jaffna": (9.6684, 80.0074), "Trincomalee": (8.5776, 81.2289), "Anuradhapura": (8.3350, 80.4106), "Polonnaruwa": (7.9403, 81.0188), "Batticaloa": (7.7170, 81.7000),
        "Matara": (5.9485, 80.5353), "Badulla": (6.9934, 81.0550), "Ratnapura": (6.6828, 80.3992), "Kurunegala": (7.4863, 80.3647), "Dambulla": (7.8600, 80.6517), "Negombo": (7.2083, 79.8358), "Hambantota": (6.1241, 81.1185), "Nuwara Eliya": (6.9697, 80.7672), "Ella": (6.8750, 81.0463),
        "Mannar": (8.9810, 79.9044), "Vavuniya": (8.7514, 80.4971), "Puttalam": (8.0362, 79.8283), "Monaragala": (6.8728, 81.3507), "Ampara": (7.2975, 81.6820), "Kegalle": (7.2513, 80.3464), "Matale": (7.4675, 80.6234), "Kilinochchi": (9.3803, 80.3770), "Mullaitivu": (9.2671, 80.8142),
        "Chilaw": (7.5758, 79.7953), "Kalutara": (6.5854, 79.9607), "Gampaha": (7.0917, 79.9997), "Tissamaharama": (6.2783, 81.2875), "Pottuvil": (6.8760, 81.8290), "Kalpitiya": (8.2333, 79.7667), "Hatton": (6.8916, 80.5955), "Haputale": (6.7686, 80.9510), "Embilipitiya": (6.3439, 80.8490), "Mahiyanganaya": (7.3195, 81.0034),
        "Wellawaya": (6.7370, 81.1020), "Tangalle": (6.0243, 80.7941), "Hikkaduwa": (6.1395, 80.1063), "Habarana": (8.0350, 80.7490), "Point Pedro": (9.8167, 80.2333), "Avissawella": (6.9531, 80.2183), "Bandarawela": (6.8259, 80.9982), "Balangoda": (6.6470, 80.7000), "Kitulgala": (6.9890, 80.4170), "Medawachchiya": (8.5380, 80.4930), "Kalmunai": (7.4090, 81.8350), "Kataragama": (6.4135, 81.3326)}
CAPS = ["Colombo", "Kandy", "Galle", "Jaffna", "Trincomalee", "Anuradhapura", "Kurunegala", "Badulla", "Ratnapura"]

cnt = collections.defaultdict(collections.Counter)
for p in P: cnt[p["district"]][p["province"]] += 1
PROV = {d: c.most_common(1)[0][0] for d, c in cnt.items() if d}
TINT = {"Northern": "#fbe2a4", "North Central": "#cfe0b0", "Eastern": "#bfdce6", "North Western": "#f3c3ab", "Central": "#d9cbe8", "Western": "#f6e08e", "Sabaragamuwa": "#bfe0cf", "Uva": "#f4cdd6", "Southern": "#c9d3ee"}
CATCOL = {"Waterfalls": "#1f7fd6", "Beaches": "#c46f00", "Hikes & viewpoints": "#9a5b25", "Lakes, rivers & springs": "#0c8585", "Wildlife": "#2b8a4e", "Heritage": "#8d153a", "Camping": "#5f7d1f"}
BASE = "https://srilankatravelmap.com/"

def district_shapes(pg, stroke="#fff", sw=.5):
    for d, path in G["districts"].items(): pg.path(path, fill=TINT[PROV[d]], stroke=stroke, stroke_width=sw, stroke_linejoin="round")

def provinces():
    m = collections.defaultdict(list)
    for d in sorted(PROV): m[PROV[d]].append(d)
    return dict(sorted(m.items()))

NUMBERS = {}  # which place has which number, for the lists on the web pages (tools/maps/numbers.json)
def index_list(pg, items, x, y, w, head, size=2.75, cols=1):
    """A numbered list on a card: [(number, colour, name)]."""
    lines = [(n, c, wrap(t, size, w-9.5)) for n, c, t in items]
    lh = size*1.32; h = 9 + sum(len(l)*lh + .75 for *_, l in lines) + 1.5
    pg.panel(x, y, w, h); pg.top.append(text(x+3, y+6, cap_title(head), 3.6, "b")); yy = y+9
    for n, c, ls in lines:
        pg.top.append(f'<circle cx="{x+4.4}" cy="{yy+lh*.5:.2f}" r="1.6" fill="{c}"/>' + text(x+4.4, yy+lh*.5+.72, str(n), 2, "b", "#fff", "middle"))
        for l in ls: pg.top.append(text(x+7.4, yy+lh*.72, l, size, "r")); yy += lh
        yy += .75
    return y+h

def legend(pg, x, y, w, rows, head=None):
    h = len(rows)*5 + (9.6 if head else 4); pg.panel(x, y, w, h); yy = y + (10.6 if head else 4.6)
    if head: pg.top.append(text(x+3, y+5.4, cap_title(head), 3.4, "b"))
    for kind, col, label in rows:
        if kind == "line": g = f'<path d="M{x+3} {yy-.9}h7" stroke="{col[0]}" stroke-width="{col[1]}" fill="none"' + (f' stroke-dasharray="{col[2]}"' if len(col) > 2 else "") + "/>"
        elif kind == "area": g = f'<rect x="{x+3}" y="{yy-2.7}" width="7" height="3.6" rx=".8" fill="{col}" stroke="#aab6c2" stroke-width=".15"/>'
        elif kind == "sq": g = f'<rect x="{x+5.6}" y="{yy-1.8}" width="1.7" height="1.7" fill="{col}"/>'
        else: g = f'<circle cx="{x+6.5}" cy="{yy-.95}" r="{1.5 if kind == "dot" else .8}" fill="{col}"/>'
        pg.top.append(g + text(x+12, yy, label, 3, "r")); yy += 5

# ---------- the maps ----------
TOURIST = ["HE-001", "HE-012", "HE-010", "HE-002", "HE-008", "HE-013", "HE-056", "HE-058", "HE-042", "HE-027", "HE-020", "HE-009", "HE-070", "WL-031", "HC-014", "WL-001", "WL-002", "WL-004", "WL-007", "WL-008", "WL-009", "WL-011", "WL-015", "H-001", "H-005", "H-010", "H-008", "H-030", "H-047", "HC-019", "W-001", "W-002", "W-010", "W-006", "B-003", "B-008", "B-014", "B-017", "B-025", "B-034", "B-040", "B-046", "B-052", "WS-006", "X-001"]
SHORT = {"Adam's Peak (Sri Pada)": "Adam's Peak", "World's End (Horton Plains)": "Horton Plains and World's End", "Nine Arches Bridge": "Ella and Nine Arches Bridge", "Temple of the Sacred Tooth Relic": "Temple of the Tooth, Kandy", "Royal Botanic Gardens, Peradeniya": "Peradeniya Gardens", "Nuwara Eliya Town": "Nuwara Eliya", "Tangalle Beach (Medaketiya)": "Tangalle Beach", "Delft Island (Neduntheevu)": "Delft Island", "Galle Face Green": "Galle Face Green, Colombo", "Kalpitiya Kite Lagoon": "Kalpitiya", "Knuckles Peak": "Knuckles range", "Anuradhapura Sacred City": "Anuradhapura", "Polonnaruwa Ancient City": "Polonnaruwa", "Sigiriya Rock Fortress": "Sigiriya", "Pinnawala Elephant Orphanage": "Pinnawala Elephants", "Sinharaja Forest Reserve": "Sinharaja Rainforest", "Koneswaram Temple": "Koneswaram Temple", "Kataragama Sacred City": "Kataragama", "Ravana Falls (Ravana Ella)": "Ravana Falls", "Pundalu Oya Falls (Dunsinane Falls)": "Pundalu Oya Falls", "Kurundu Oya Falls (Maturata Ella)": "Kurundu Oya Falls"}
def km(a, b): return math.hypot(a["lat"]-b["lat"], (a["lon"]-b["lon"])*KX)*111.2
def short(p): return SHORT.get(p["name"], p["name"].replace(" National Park", " NP"))
def numbered(ids):
    """North to south, so a number is easy to find on the map."""
    L = sorted((BY[i] for i in ids), key=lambda p: -p["lat"])
    return [(p["lat"], p["lon"], n, CATCOL[p["category"]], p) for n, p in enumerate(L, 1)]

def tourist():
    pg = Page("Sri Lanka tourist map", f"{len(TOURIST)} famous places to visit, with the main cities, roads and national parks", BASE, dx=24)
    pg.base(parks=True, borders=0); pg.path(G["trunk"], stroke="#c9d1d8", stroke_width=.4); pg.path(G["motorway"], stroke="#eab23a", stroke_width=.6)
    it = numbered(TOURIST); NUMBERS["sri-lanka-tourist-map"] = [p["id"] for *_, p in it]
    index_list(pg, [(n, c, short(p)) for _, _, n, c, p in it], 10.5, 31.5, 47, "Places to visit", 2.7)
    pg.scale(152, 266); legend(pg, 163, 33, 36.5, [("dot", CATCOL["Heritage"], "Heritage"), ("dot", CATCOL["Wildlife"], "Wildlife"), ("dot", CATCOL["Beaches"], "Beach"), ("dot", CATCOL["Waterfalls"], "Waterfall"), ("dot", CATCOL["Hikes & viewpoints"], "Hike or view"), ("dot", CATCOL["Lakes, rivers & springs"], "Lake or lagoon"), ("area", "#d6e8cb", "National park"), ("sq", INK, "City or town")])
    pg.pins(it); pg.cities(["Colombo", "Kandy", "Galle", "Jaffna", "Trincomalee", "Batticaloa", "Kurunegala", "Vavuniya", "Mannar", "Puttalam", "Badulla", "Ratnapura", "Hambantota", "Matara", "Kilinochchi", "Mullaitivu", "Ampara", "Monaragala", "Matale", "Kalutara", "Chilaw"])
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

def district():
    pg = Page("Sri Lanka district map", "All 25 districts, coloured by their 9 provinces", BASE + "explore/", dx=22)
    district_shapes(pg); pg.path(G["lakes"], fill="#b5dcf1")
    y = 31.5; rows = provinces(); h = sum(5.2 + 3.9*len(ds) + 1.6 for ds in rows.values()) + 9
    pg.panel(10.5, y, 38, h); pg.top.append(text(13.5, y+6, "Provinces and Districts", 3.2, "b")); yy = y+11.5
    for pv, ds in rows.items():
        pg.top.append(f'<rect x="13.5" y="{yy-2.8:.2f}" width="4.4" height="3.4" rx=".7" fill="{TINT[pv]}" stroke="#9fb0c0" stroke-width=".15"/>' + text(19.4, yy, pv, 3.1, "b")); yy += 4.4
        for d in ds: pg.top.append(text(19.4, yy, d, 2.9, "r", MUTE)); yy += 3.9
        yy += 2.4
    pg.scale(150, 266)
    for d, (u, v) in G["center"].items():
        x, yy = pg.mm(u, v); size = {"Colombo": 2.7, "Kegalle": 3.1, "Kalutara": 3.1, "Matara": 3, "Gampaha": 3.1, "Kilinochchi": 3.1, "Nuwara Eliya": 3.1, "Mannar": 3.3, "Jaffna": 3.2}.get(d, 3.7)
        pg.top.append(text(x, yy+size*.35, d, size, "b", INK, "middle", TINT[PROV[d]]))
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

def province():
    pg = Page("Sri Lanka province map", "The 9 provinces and their capitals, with district borders", BASE + "explore/", dx=16)
    district_shapes(pg, "#ffffff", .25); pg.path(G["lakes"], fill="#b5dcf1")
    import shapely, shapely.wkt  # noqa: only this map needs merged shapes
    def poly(d): return shapely.make_valid(shapely.MultiPolygon([[[tuple(map(float, q.split())) for q in r.split("L")], []] for r in re.findall(r"M([^Z]+)Z", d)]))
    for pv, ds in provinces().items():
        g = shapely.union_all([poly(G["districts"][d]).buffer(.3) for d in ds])
        pg.path("".join("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in r.coords) + "Z" for p in shapely.get_parts(g) if p.geom_type == "Polygon" and p.area > 3 for r in [p.exterior]), stroke=INK, stroke_width=.4, stroke_linejoin="round")
    cap = {"Western": "Colombo", "Central": "Kandy", "Southern": "Galle", "Northern": "Jaffna", "Eastern": "Trincomalee", "North Western": "Kurunegala", "North Central": "Anuradhapura", "Uva": "Badulla", "Sabaragamuwa": "Ratnapura"}
    pg.panel(10.5, 31.5, 45, 76); pg.top.append(text(13.5, 37.5, "Province and Capital", 3.4, "b")); yy = 44
    for pv in provinces():
        pg.top.append(f'<rect x="13.5" y="{yy-3:.2f}" width="5" height="4" rx=".7" fill="{TINT[pv]}" stroke="#9fb0c0" stroke-width=".15"/>' + text(20.4, yy-.8, pv, 3.1, "b") + text(20.4, yy+2.1, cap[pv], 2.6, "r", MUTE)); yy += 7.1
    pg.scale(150, 266)
    at = {"Western": (6.80, 80.06), "Central": (7.12, 80.72), "Southern": (6.22, 80.62), "Northern": (9.02, 80.42), "Eastern": (7.42, 81.48), "North Western": (7.78, 80.10), "North Central": (8.13, 80.66), "Uva": (6.72, 81.25), "Sabaragamuwa": (6.60, 80.50)}
    for pv, c in cap.items():
        x, y = pg.ll(*CITY[c]); pg.dot(x, y, .9, BLUE)
    for pv, (la, lo) in at.items():
        x, y = pg.ll(la, lo); sz = {"Western": 3.8, "Sabaragamuwa": 3.9, "Central": 4.4}.get(pv, 5); ww = width(pv, sz)
        pg.boxes.append((x-ww/2, y-sz*.8, x+ww/2, y+1)); pg.top.append(text(x, y, pv, sz, "b", INK, "middle", TINT[pv]))
    for c in cap.values(): any(pg.label(*pg.ll(*CITY[c]), c, 2.9, "r", BLUE, gap=g) for g in (1.4, 2.4))
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

def road():
    pg = Page("Sri Lanka road map", "Expressways, A-grade main roads and railway lines", BASE, dx=14)
    pg.base(rivers=0, borders=.15)
    pg.path(G["primary"], stroke="#bfc9d2", stroke_width=.28)
    pg.path(G["trunk"], stroke="#fff", stroke_width=1.05); pg.path(G["trunk"], stroke="#eab23a", stroke_width=.7); pg.path(G["rail"], stroke="#fff", stroke_width=.6); pg.path(G["rail"], stroke="#3f4d60", stroke_width=.3); pg.path(G["rail"], stroke="#3f4d60", stroke_width=.95, stroke_dasharray=(.22, 1.3)); pg.path(G["motorway"], stroke="#fff", stroke_width=1.5); pg.path(G["motorway"], stroke=BLUE, stroke_width=1.1)
    legend(pg, 10.5, 31.5, 42, [("line", (BLUE, 1.1), "Expressway"), ("line", ("#eab23a", .8), "Main road (A road)"), ("line", ("#bfc9d2", .5), "Other main road"), ("line", ("#3f4d60", .9, ".25 1.2"), "Railway"), ("sq", INK, "City or town")], "Key")
    pg.scale(150, 266)
    names = [n for n in CITY if n not in ("Ella", "Kalpitiya", "Hatton", "Hikkaduwa", "Kitulgala", "Kataragama", "Bandarawela")]
    pg.cities(names, 2.8)
    seen = collections.Counter()
    for ref, spots in sorted(G["refs"].items(), key=lambda t: (t[0][0] != "E", int(t[0][1:]))):
        for u, v, ln in sorted(spots, key=lambda s: -s[2]):
            x, y = pg.mm(u, v); w = width(ref, 2.1)+1.3
            if seen[ref] >= (3 if ref in ("A9", "A4", "A2", "A5") else 1): break
            if any(math.hypot(x-a, y-b) < 26 for a, b in seen.get((ref, "at"), []) or []): continue
            if pg.free((x-w/2, y-1.4, x+w/2, y+1.4), .1):
                pg.boxes.append((x-w/2, y-1.4, x+w/2, y+1.4)); seen[ref] += 1; seen[(ref, "at")] = (seen.get((ref, "at")) or []) + [(x, y)]
                pg.top.append(f'<rect x="{x-w/2:.2f}" y="{y-1.4:.2f}" width="{w:.2f}" height="2.8" rx=".6" fill="{BLUE if ref[0] == "E" else "#13233a"}" stroke="#fff" stroke-width=".25"/>' + text(x, y+.76, ref.replace("E00", "E0"), 2.1, "b", "#fff", "middle"))
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

MAIN_RIVERS = ["Mahaweli Ganga", "Malwathu Oya", "Kala Oya", "Kelani Ganga", "Yan Oya", "Deduru Oya", "Walawe Ganga", "Maduru Oya", "Maha Oya", "Kalu Ganga", "Kirindi Oya", "Kumbukkan Oya", "Menik Ganga", "Mi Oya", "Gin Ganga", "Nilwala Ganga", "Gal Oya", "Amban Ganga", "Kanagarayan Aru", "Uma Oya", "Bentota Ganga", "Heda Oya", "Ma Oya", "Paali Aaru"]
def river():
    pg = Page("Sri Lanka river map", "The main rivers, with the largest lakes and reservoirs", BASE + "#c=lakes-rivers-and-springs", dx=14)
    pg.base(rivers=.28, borders=0)
    have = [r for r in MAIN_RIVERS if r in G["rivers"]]; print("  rivers without a line:", [r for r in MAIN_RIVERS if r not in have])
    pg.path("".join(G["rivers"][r] for r in have), stroke="#2f8fd0", stroke_width=.65, stroke_linecap="round", stroke_linejoin="round"); pg.path(G["rivers"]["Mahaweli Ganga"], stroke="#1a56a0", stroke_width=1.1, stroke_linecap="round", stroke_linejoin="round")
    pg.path(G["lakes"], fill="#6bb8e6")
    legend(pg, 10.5, 31.5, 42, [("line", ("#1a56a0", 1.1), "Mahaweli (longest)"), ("line", ("#2f8fd0", .65), "Main river"), ("line", ("#9fd0ea", .35), "Smaller river"), ("area", "#6bb8e6", "Lake, tank or lagoon"), ("sq", INK, "City or town")], "Key")
    pg.scale(150, 266)
    pg.cities(["Colombo", "Kandy", "Galle", "Jaffna", "Trincomalee", "Batticaloa", "Kurunegala", "Vavuniya", "Mannar", "Puttalam", "Badulla", "Ratnapura", "Hambantota", "Matara", "Anuradhapura", "Polonnaruwa", "Nuwara Eliya", "Ampara", "Monaragala", "Kalutara", "Chilaw"], 2.6)
    for r in have:
        size = 3.5 if r == "Mahaweli Ganga" else 2.8; w = width(r, size, "i"); best = None
        for seg in re.findall(r"M([^M]+)", G["rivers"][r]):
            pts = [pg.mm(*map(float, q.split())) for q in seg.split("L")]
            for i in range(0, len(pts), 2):
                j = i
                while j < len(pts)-1 and math.dist(pts[i], pts[j]) < w: j += 1
                chord = math.dist(pts[i], pts[j])
                if chord < w*.7: continue
                (ax, ay), (bx, by) = sorted((pts[i], pts[j])); ang = math.degrees(math.atan2(by-ay, bx-ax)); nx, ny = (by-ay)/chord, -(bx-ax)/chord
                off = max((q[0]-ax)*nx + (q[1]-ay)*ny for q in pts[i:j+1]) + .9
                mx, my = (ax+bx)/2 + nx*off, (ay+by)/2 + ny*off; c, s = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
                cells = [(mx+(bx-ax)/chord*t-1, my+(by-ay)/chord*t-1.6, mx+(bx-ax)/chord*t+1, my+(by-ay)/chord*t+.4) for t in [k*2-w/2 for k in range(int(w/2)+1)]]
                if all(pg.free(b, .1) for b in cells):
                    score = off + abs(ang)/25
                    if best is None or score < best[0]: best = (score, mx, my, ang, cells)
        if best: pg.boxes += best[4]; pg.top.append(text(best[1], best[2], r, size, "i", "#154680", "middle", "#fafaf8", best[3]))
        else: print("  no room for", r)
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

def blank(lines):
    def f():
        pg = Page("Sri Lanka blank map" if not lines else "Sri Lanka blank district map", "Outline map to colour in, label or use at school" if not lines else "The 25 districts without names, to colour in or label", BASE + "maps/", sea="#ffffff")
        pg.path(G["land"], fill="#fff", stroke="#222", stroke_width=.5, stroke_linejoin="round")
        if lines: pg.path("".join(G["districts"].values()), stroke="#222", stroke_width=.35, stroke_linejoin="round")
        pg.scale(150, 266); return pg
    return f

FALLS = [p["id"] for p in P if p["category"] == "Waterfalls" and (p.get("img") or (p.get("height_m") or 0) >= 60)]
def waterfalls():
    allf = [p for p in P if p["category"] == "Waterfalls"]; crop = (79.66, 5.99, 81.24, 7.95)
    inside = lambda p: crop[0] < p["lon"] < crop[2] and crop[1] < p["lat"] < crop[3]
    pg = Page("Sri Lanka waterfalls map", f"{len(FALLS)} waterfalls by number in the hill country, and {sum(map(inside, allf))-len(FALLS)} more as blue dots", BASE + "#c=waterfalls", crop, dx=0)
    print("  falls outside the crop:", [p["name"] for p in allf if not inside(p)])
    pg.base(rivers=.3, borders=.25); pg.path(G["trunk"], stroke="#ced6dc", stroke_width=.6)
    it = numbered(FALLS); NUMBERS["sri-lanka-waterfalls-map"] = [p["id"] for *_, p in it]
    index_list(pg, [(n, c, short(p).split(" (")[0] + (f", {p['height_m']} m" if p.get("height_m") else "")) for _, _, n, c, p in it], 10.5, 31.5, 46, "Waterfalls and heights", 2.65)
    x, y, k = 169.5, 32, .032; pg.panel(x-1.5, y-.5, 32.5, 52); a, b = pg.unit(crop[0], crop[3]); c, d = pg.unit(crop[2], crop[1])
    pg.top.append(f'<g transform="translate({x-2.4} {y-1}) scale({k})"><path d="{G["land"]}" fill="#e3e9ee"/><rect x="{a:.0f}" y="{b:.0f}" width="{c-a:.0f}" height="{d-b:.0f}" fill="{BLUE}" fill-opacity=".18" stroke="{BLUE}" stroke-width="14"/></g>')
    pg.scale(16, 264, 20); pg.pins(it, 2.3)
    for p in allf:
        if p["id"] not in FALLS and all(km(p, BY[i]) > .8 for i in FALLS): pg.dot(*pg.ll(p["lat"], p["lon"]), .8, "#4fa0e0")
    pg.cities([n for n, (la, lo) in CITY.items() if crop[0] < lo < crop[2] and crop[1] < la < crop[3]], 3); return pg

BEACH = ["B-001", "B-003", "B-005", "B-008", "B-010", "B-014", "B-017", "B-018", "B-019", "B-024", "B-025", "B-026", "B-030", "B-031", "B-032", "B-034", "B-040", "B-045", "B-046", "B-048", "B-052", "B-053", "B-055", "B-056", "B-057", "B-059", "B-060", "B-063", "X-014", "B-006", "B-038"]
def beaches():
    allb = [p for p in P if p["category"] == "Beaches" and p["subcategory"] not in ("Surf spot", "Snorkelling", "Diving")]
    pg = Page("Sri Lanka beach map", f"{len(BEACH)} beaches by number, and when each coast is at its best", BASE + "#c=beaches", dx=24)
    pg.base(borders=0); pg.path(G["trunk"], stroke="#ced6dc", stroke_width=.4)
    west, east = "#c46f00", "#1a56a0"
    side = lambda p: east if PROV[p["district"]] in ("Eastern", "Northern") else west
    # Numbered clockwise around the coast, starting in the north-west.
    turn = lambda p: (math.atan2(p["lon"]-80.7, p["lat"]-7.9) + .75) % (2*math.pi)
    it = [(p["lat"], p["lon"], n, side(p), p) for n, p in enumerate(sorted((BY[i] for i in BEACH), key=turn), 1)]
    NUMBERS["sri-lanka-beach-map"] = [p["id"] for *_, p in it]
    b = index_list(pg, [(n, c, short(p).split(" (")[0]) for _, _, n, c, p in it], 10.5, 31.5, 44, "Beaches", 2.75)
    legend(pg, 154, 33, 45.5, [("dot", west, "West, south: Nov to Apr"), ("dot", east, "East, north: Apr to Sep"), ("small", "#e2a75c", "Other beach"), ("sq", INK, "City or town")], "Best months")
    pg.scale(152, 266); pg.pins(it)
    for p in allb:
        if p["id"] not in BEACH and all(km(p, BY[i]) > 2.5 for i in BEACH): pg.dot(*pg.ll(p["lat"], p["lon"]), .75, "#e2a75c")
    pg.cities(["Colombo", "Kandy", "Galle", "Jaffna", "Trincomalee", "Batticaloa", "Anuradhapura", "Matara", "Hambantota", "Mannar", "Puttalam", "Mullaitivu", "Kurunegala", "Badulla", "Ampara", "Ratnapura", "Pottuvil", "Chilaw"])
    pg.seas("Bay of Bengal", "Indian Ocean"); return pg

MAPS = {"sri-lanka-tourist-map": tourist, "sri-lanka-district-map": district, "sri-lanka-province-map": province, "sri-lanka-road-map": road, "sri-lanka-river-map": river,
        "sri-lanka-waterfalls-map": waterfalls, "sri-lanka-beach-map": beaches, "sri-lanka-blank-map": blank(False), "sri-lanka-blank-district-map": blank(True)}

def main():
    os.makedirs(OUT, exist_ok=True); pick = sys.argv[1:] or list(MAPS); tmp = tempfile.mkdtemp(); jobs = []
    for k in pick:
        print(k); pg = MAPS[k](); f = f"{tmp}/{k}.html"
        open(f, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{e(pg.title)} | srilankatravelmap.com</title><style>{CSS}@page{{size:210mm 297mm;margin:0}}html,body{{margin:0}}svg{{display:block;width:210mm;height:296.9mm}}</style>{pg.svg()}</html>')
        jobs.append([f, f"{OUT}/{k}.pdf", f"{tmp}/{k}.png"])
    nf = f"{HERE}/numbers.json"; old = json.load(open(nf)) if os.path.exists(nf) else {}
    json.dump({**old, **NUMBERS}, open(nf, "w"), indent=0)
    subprocess.run(["node", f"{HERE}/render.js", json.dumps(jobs)], check=True)
    for (_, pdf, png), k in zip(jobs, pick):
        im = Image.open(png).convert("RGB")
        im.quantize(192, dither=Image.Dither.NONE).save(f"{OUT}/{k}.png")
        im.resize((900, round(900*im.height/im.width)), Image.LANCZOS).save(f"{OUT}/{k}-preview.jpg", quality=80, progressive=True)
        print(k, *(f"{os.path.getsize(f)//1024} KB" for f in (pdf, f"{OUT}/{k}.png", f"{OUT}/{k}-preview.jpg")))

if __name__ == "__main__": main()
