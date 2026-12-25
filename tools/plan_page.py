"""The /plan/ page (every trip-planning tool, grouped) and the "Keep planning" links under each tool.
The groups come from plan_links.py; the icons are the ones in index.html."""
import re
from html import escape as e
from plan_links import GROUPS, PLAN

_js = re.search(r"const ICON=\{(.*?)\n\};", open("index.html", encoding="utf-8").read(), re.S).group(1)
ICONS = dict(re.findall(r"(?m)^\s*(\w+):'(.*?)',?$", _js))

def tool(row, colour, up):
    path, title, ico, line = row
    svg = f'<svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true">{ICONS[ico].replace("var(--coral)", "var(--c)")}</svg>'
    return f'<a class="tool" href="{up}{path.removeprefix("./")}" style="--c:{colour}"><i>{svg}</i><span><b>{e(title)}</b><small>{e(line)}</small></span></a>'

def keep_planning(path, up):
    """The other tools of the same group, shown between the page and the footer."""
    sec = path.split("/")[0] + "/"
    for title, colour, rows in GROUPS:
        mine = [r for r in rows if r[0].split("/")[0] + "/" == sec and not r[0].startswith(".")]
        if not mine: continue
        here = path if any(r[0] == path for r in mine) else mine[0][0]
        others = [r for r in rows if r[0] != here]
        # a section with few neighbours also points back to the first steps
        others += [r for r in GROUPS[0][2] if r not in others and r[0] != here][:max(0, 3 - len(others))]
        return f'<aside class="wrap keep" aria-label="Keep planning"><div class="kh"><h2>Keep planning</h2><a href="{up}plan/">All trip tools</a></div><div class="tools">{"".join(tool(r, colour, up) for r in others)}</div></aside>\n'
    return ""

def build(c):
    crumbs, layout, write, BASE, SITE, P = (c[k] for k in ("crumbs", "layout", "write", "BASE", "SITE", "P"))
    cr_html, cr_ld = crumbs([("Plan your trip", None)], 1)
    body = f"""<section class="wrap planhub">
{cr_html}
<h1>Plan your Sri Lanka trip</h1>
<p class="lead">Free tools for every step, from choosing dates to checking bus fares. New here? Start with the quiz or a ready-made route.</p>
{"".join(f'<h2>{e(t)}</h2><div class="tools">{"".join(tool(r, col, "../") for r in rows)}</div>' for t, col, rows in GROUPS)}
<div class="cta"><strong>Already know where you want to go?</strong><span>Find it among {len(P)} places on the map, then save it to My trips.</span><a class="btn go" href="../">Open the map</a></div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Plan your Sri Lanka trip", "url": BASE + "plan/", "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + r[0].removeprefix("./"), "name": r[1]} for i, r in enumerate(PLAN)]}}
    write("plan/index.html", layout("Plan your Sri Lanka trip: free tools in one place", "Plan a Sri Lanka trip with free tools: itineraries, a trip quiz, weather, long weekends, places to stay, a budget calculator, ticket prices, trains and buses.", "plan/", body, 1, None, [ld, cr_ld],
        card={"title": "Plan your Sri Lanka trip", "kicker": "Free trip tools", "sub": "Routes, dates, stays, costs and transport", "color": "#c8452a", "icon": ""}))
    c["pages"].append(("plan/", None))
