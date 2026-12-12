import json, hashlib, os, sys
from PIL import Image, ImageDraw
P = {p["id"]: p["name"] for p in json.load(open("/home/user/repo/places.json"))}
CH = json.load(open("/tmp/ph/chosen.json")); M = json.load(open("/tmp/ph/meta.json"))
items = []
for k, f in sorted(CH.items()):
    n = hashlib.md5(M[f]["title"][5:].replace(" ", "_").encode()).hexdigest()[:12] + ".jpg"
    if os.path.exists("/tmp/ph/dl/" + n): items.append((k, n))
start, cnt = int(sys.argv[1]), int(sys.argv[2]); items = items[start:start+cnt]
W, H, cols = 260, 200, 5
rows = (len(items) + cols - 1) // cols
sh = Image.new("RGB", (W*cols, H*rows), "white"); d = ImageDraw.Draw(sh)
for i, (k, n) in enumerate(items):
    im = Image.open("/tmp/ph/dl/" + n).convert("RGB"); im.thumbnail((W-6, H-30))
    x, y = (i % cols)*W, (i//cols)*H
    sh.paste(im, (x+3, y+3)); d.text((x+3, y+H-25), f"{k} {P[k]}"[:42], fill="black")
sh.save(sys.argv[3], quality=80); print(len(items))
