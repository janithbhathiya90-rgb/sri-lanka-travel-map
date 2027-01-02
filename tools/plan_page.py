"""The /plan/ page (every trip-planning tool, grouped) and the "Keep planning" links under each tool.
The groups come from plan_links.py; the icons are the ones in index.html."""
import re
from html import escape as e
from plan_links import GROUPS, PLAN

_js = re.search(r"const ICON=\{(.*?)\n\};", open("index.html", encoding="utf-8").read(), re.S).group(1)
ICONS = dict(re.findall(r"(?m)^\s*(\w+):'(.*?)',?$", _js))

def tool(row, colour, up):
    path, title, ico, line = row
    svg = f'<svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true">{ICONS[ico].replace("var(--bg)", "var(--soft)")}</svg>'
    return f'<a class="tool" href="{up}{path.removeprefix("./")}" style="--c:{colour}"><i>{svg}</i><span><b>{e(title)}</b><small>{e(line)}</small></span></a>'

def keep_planning(path, up):
    """The other tools of the same group, shown between the page and the footer."""
    sec = path.split("/")[0] + "/"
    if sec == "blog/": return ""  # guides have their own links to related guides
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
    crumbs, layout, write, BASE, SITE, P, faq_html, faq_ld = (c[k] for k in ("crumbs", "layout", "write", "BASE", "SITE", "P", "faq_html", "faq_ld"))
    faq = [("How do I plan a trip to Sri Lanka?", "Choose your month first, because the best coast changes with the season. Then pick three to five bases, check the driving time between them, and book places to stay and safaris. The tools on this page follow the same order."),
           ("Is this Sri Lanka trip planner free?", "Yes. All tools are free, and you need an account only if you want to save places or trips."),
           ("How many days do I need in Sri Lanka?", "Seven days are enough for the ancient cities, Kandy and the hills. Ten days let you add a safari and the south coast. Two weeks give you time for the east or the north."),
           ("What is the best month to visit Sri Lanka?", "January to March for the south, west and hill country, and May to September for the east coast.")]
    cr_html, cr_ld = crumbs([("Plan your trip", None)], 1)
    body = f"""<section class="wrap planhub">
{cr_html}
<h1>Sri Lanka trip planner</h1>
<p class="lead">A free Sri Lanka travel planner with tools for every step, from choosing dates to checking bus fares. New here? Start with the quiz or a ready-made route.</p>
{"".join(f'<h2>{e(t)}</h2><div class="tools">{"".join(tool(r, col, "../") for r in rows)}</div>' for t, col, rows in GROUPS)}
<h2>How to plan a Sri Lanka trip in five steps</h2>
<ol class="plan"><li><b>Pick your month</b><p>The south and west coasts are best from about November to April, and the east coast from April to September. Check <a href="../months/">where to go this month</a>.</p></li><li><b>Choose a route</b><p>Copy one of the <a href="../routes/">ready-made itineraries</a>, or take the <a href="../trip-quiz/">trip quiz</a>.</p></li><li><b>Check the distances</b><p>Roads are slow in the hills. The <a href="../maps/sri-lanka-road-map.html">road map with distances</a> shows how far apart the towns are.</p></li><li><b>Set a budget</b><p>Use the <a href="../budget/">budget calculator</a> and look up <a href="../ticket-prices/">ticket prices</a>, as entry fees for foreign visitors can add up.</p></li><li><b>Book the few things that fill up</b><p>Rooms at long weekends, whale watching and train seats go first. Leave the rest open.</p></li></ol>
<div class="cta"><strong>Already know where you want to go?</strong><span>Find it among {len(P)} places on the map, then save it to My Trips.</span><a class="btn go" href="../">Open the map</a></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
</section>"""
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Plan your Sri Lanka trip", "url": BASE + "plan/", "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + r[0].removeprefix("./"), "name": r[1]} for i, r in enumerate(PLAN)]}}
    write("plan/index.html", layout("Sri Lanka trip planner: free travel planning tools", "Free Sri Lanka trip planner: itineraries, a trip quiz, weather, long weekends, places to stay, a budget calculator, ticket prices, trains and buses.", "plan/", body, 1, None, [ld, cr_ld, faq_ld(faq)],
        card={"title": "Plan your Sri Lanka trip", "kicker": "Free trip tools", "sub": "Routes, dates, stays, costs and transport", "color": "#1a56a0", "icon": ""}))
    c["pages"].append(("plan/", None))
