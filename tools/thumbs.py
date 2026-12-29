"""Small WebP copies of the place photos, for lists and cards. build_pages.py calls make() so new photos get one too.
The full photo (img/x.jpg, 500 px) is used on a place's own page; img/t/x.webp is what a phone needs for a small card."""
import glob, os
from PIL import Image

def make():
    os.makedirs("img/t", exist_ok=True)
    for src in glob.glob("img/*.*"):
        dst = small(src)
        if os.path.exists(dst): continue
        im = Image.open(src).convert("RGB")
        im.thumbnail((360, 480))
        im.save(dst, "WEBP", quality=62, method=6)

def small(src):
    return "img/t/" + os.path.splitext(os.path.basename(src))[0] + ".webp" if src.startswith("img/") and src.count("/") == 1 else src

if __name__ == "__main__":
    make()
