"""Capital Case for titles, headings, buttons, menus, tabs, tables and labels. Normal sentences stay as they are.
build_pages.py passes every page through page(), so titles can be typed either way in the data files.
title() has a twin in index.html (tc) for text the map app builds itself: keep the two in step."""
import re

SMALL = set("a an the and or but nor of in on at to by for as vs via per de".split())
UNITS = set("km m cm mm kg g ft h min am pm x".split())
_WORD = re.compile(r"(?:&(?:#x27|#39|rsquo);|&amp;|[^\W_]|['’])+")

def title(s, first=True, last=True):
    """'Best time to visit' -> 'Best Time to Visit'. Words that already hold a capital are left alone."""
    ws = list(_WORD.finditer(s)); out, at = [], 0
    for i, m in enumerate(ws):
        w, a, b = m[0], m.start(), m.end()
        before, after = s[:a], s[b:]
        out.append(s[at:a]); at = b
        starts = (first and i == 0) or bool(re.search(r"[:?!.|·–—(“\"›]\s*$", before)) and not re.search(r"\d[.:–]$", before)
        ends = (last and i == len(ws) - 1) or bool(re.match(r"\s*[:?!|·—)]", after))
        glued = before[-1:] in "@/." and before[-1:] and not before[-1:].isspace() or re.match(r"[@/]\w|\.[a-z]", after)
        if w == "&amp;" or not w[0].isalpha() or re.search(r"[A-Z]", re.sub(r"&#x27;", "", w)) or (glued and not re.match(r"/\w", after) and before[-1:] != "/"): pass
        elif w in UNITS and re.search(r"\d[\s\u00a0-]*$", before): pass
        elif w in SMALL and not starts and not ends: pass
        else: w = w[0].upper() + w[1:]
        out.append(w)
    return "".join(out) + s[at:]

_TOK = re.compile(r"""(<!--.*?-->|<(?:script|style|svg|noscript|textarea)\b.*?</(?:script|style|svg|noscript|textarea)>|<(?:[^<>"']|"[^"]*"|'[^']*')*>)""", re.S | re.I)
VOID = set("br img input meta link hr source wbr area col".split())
LABEL = set("title h1 h2 h3 h4 h5 h6 button summary label legend th dt option caption".split())
PROSE = set("p li dd td small em i figcaption blockquote time code".split())
_SEP = "·|›→"

def _find_end(tk, i, tag):
    d = 0
    for j in range(i, len(tk)):
        t = tk[j]
        if re.match(rf"<{tag}\b", t, re.I): d += 1
        elif re.match(rf"</{tag}\b", t, re.I):
            d -= 1
            if not d: return j
    return None

def _text(tk): return "".join(t for t in tk if not t.startswith("<"))

def _line(tk, i, tag):
    """Bold text on a line of its own at the start of a paragraph or list item is a small heading."""
    j = _find_end(tk, i, tag)
    return bool(j and j + 1 < len(tk) and re.match(r"<(br|small|span|a)\b", tk[j + 1]) and re.match(r"<(p|li|td|dd)\b", tk[i - 1]))

def _is_label(tk, i, j, tag):
    """tk[i]..tk[j] is one element. Sentences are left alone, and so are links in the middle of a sentence."""
    if tag == "label":  # not the choices of a list inside the label
        j = next((k for k in range(i, j) if tk[k].startswith("<select")), j)
    t = re.sub(r"\s+", " ", _text(tk[i:j])).strip()
    if not t: return False
    if t.endswith((".", "…")) and len(t.split()) > 3 and tag != "title": return False
    if tag == "label" and len(t) > 60: return False
    if tag == "a":
        if "@" in t: return False
        a, b = "", ""
        for k in range(i - 1, -1, -1):
            if tk[k].startswith("<svg"): continue
            if tk[k].startswith("<"): break
            a = tk[k] + a
        for k in range(j + 1, len(tk)):
            if tk[k].startswith("<"): break
            b += tk[k]
        a, b = a.strip(), b.strip()
        return (not a or a[-1] in _SEP) and (not b or b[0] in _SEP)
    return True

def page(h):
    """Capital Case for the titles and labels in a page or a piece of HTML."""
    h = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")([^"]*)', lambda m: m[1] + title(m[2]), h)
    h = re.sub(r'("headline": ?")((?:[^"\\]|\\.)*)', lambda m: m[1] + title(m[2]), h)
    tk = [t for t in _TOK.split(h) if t]
    stack = []  # open tags: [name, source, None or False or [end token, no words seen yet, last text ended in the middle of a word]]
    for i, t in enumerate(tk):
        if t.startswith("<"):
            m = re.match(r"<(/?)([a-z][\w-]*)", t, re.I)
            if not m or re.match(r"<(script|style|svg|noscript|textarea)\b", t, re.I): continue
            tag = m[2].lower()
            if m[1]:
                for k in range(len(stack) - 1, -1, -1):
                    if stack[k][0] == tag: del stack[k:]; break
            elif tag not in VOID and not t.endswith("/>"):
                up = [x[0] for x in stack]
                lab, j = None, None
                if any(x[2] for x in stack): pass  # part of a title already
                elif tag in LABEL or tag == "li" and "aria-current" in t or tag == "a" or tag in ("b", "strong") and (not PROSE & set(up) or _line(tk, i, tag)):
                    j = _find_end(tk, i, tag)
                    if j and tag in ("a", "button") and any(re.match(r"<(b|strong|h\d)\b", x) for x in tk[i:j]): pass  # a card: only its bold name is a title
                    elif j and _is_label(tk, i, j, tag) and not {"figcaption"} & set(up): lab = [j, True, False]
                    elif tag in LABEL: lab = False
                stack.append((tag, t, lab))
            continue
        if not t.strip(): continue
        for k in range(len(stack) - 1, -1, -1):
            tag, src, lab = stack[k]
            if lab:
                tail = not _text(tk[i + 1:lab[0]]).strip()
                m = re.match(r"\w+", t) if lab[2] and tk[i - 1].startswith("<span") else None  # Mar<span>ch</span> is one word
                cut = m.end() if m else 0
                tk[i] = t[:cut] + title(t[cut:], lab[1], tail); lab[1] = False; lab[2] = t[-1].isalnum()
                break
            if lab is False: break
            if tag == "small":  # a heading's small print is part of it; "Scenic train · Badulla" on a card is a label
                if any(x[0] in ("h1", "h2", "h3") for x in stack[:k]): continue
                if any(x[0] == "a" and 'class="card' in x[1] for x in stack[:k]) and "·" in t and not re.search(r"\d", t.split("·")[0]):
                    a, b = t.split("·", 1); tk[i] = title(a) + "·" + b
                break
            if tag in PROSE: break
            if tag in ("div", "section", "main", "article", "nav", "body"): break
    return "".join(tk)

if __name__ == "__main__":
    for a, b in {"Best time to visit": "Best Time to Visit", "how to get to Ella": "How to Get to Ella", "5-day forecast": "5-Day Forecast",
                 "Step-by-step directions": "Step-by-Step Directions", "Sign in": "Sign In", "Within 10 km": "Within 10 km", "I've been here": "I've Been Here",
                 "Hikes &amp; viewpoints": "Hikes &amp; Viewpoints", "World&#x27;s end: a guide": "World&#x27;s End: A Guide", "ATM or bank": "ATM or Bank",
                 "7 am to 5 pm": "7 am to 5 pm", "What is it for?": "What Is It For?", "Opens at 6.30 am": "Opens at 6.30 am"}.items():
        assert title(a) == b, (a, title(a))
    P = page
    assert P("<p>See <a href='x'>the map</a> first.</p>") == "<p>See <a href='x'>the map</a> first.</p>"
    assert P('<p><a href="x">all places</a> · <a href="y">about us</a></p>') == '<p><a href="x">All Places</a> · <a href="y">About Us</a></p>'
    assert P("<h2>About <b>the hill</b> top</h2><p><b>keep this</b></p>") == "<h2>About <b>the Hill</b> Top</h2><p><b>keep this</b></p>"
    assert P('<th>Mar<span class="x">ch</span></th>') == '<th>Mar<span class="x">ch</span></th>'
    print("title case ok")
