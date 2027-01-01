"""Builds /ticket-prices/, /trains/ (hub and one page per route) and /buses/ from fees.py and transport.py.
Called by build_pages.py with its helpers, so these pages share the site layout."""
import datetime, html, re
from fees import FEES, SOURCES, UNSURE, FREE, CHECKED as FEES_CHECKED
import transport as T

e = lambda s: html.escape(str(s if s is not None else ""), quote=True)
def nice(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"
def source(f): return SOURCES[f["src"]][0], f.get("url") or SOURCES[f["src"]][1]

# Tells the reader when a page has not been re-checked for a while (runs in the browser, so it works between rebuilds).
def stale(iso, days, msg):
    return (f'<p class="note" id="stale" hidden>{e(msg)}</p><script>(function(){{var d=(Date.now()-Date.parse("{iso}"))/864e5;'
            f'if(d>{days})document.getElementById("stale").hidden=false}})()</script>')
NONE = '<span aria-label="none">–</span>'
def tbl(caption, head, rows):
    """Cells are HTML; escape before calling. Times and prices are kept on one line so they read well on phones."""
    keep = lambda c: re.sub(r"(\d) (am|pm)\b", "\\1\u00a0\\2", re.sub(r"\bRs (\d)", "Rs\u00a0\\1", c))
    rows = [[keep(c) for c in r] for r in rows]
    return ('<div class="tblwrap"><table class="tbl"><caption>' + e(caption) + '</caption><thead><tr>' + "".join(f'<th scope="col">{e(h)}</th>' for h in head)
            + '</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + '</tbody></table></div>')
def ext(url, text): return f'<a href="{e(url)}" rel="noopener">{e(text)}</a>'

def fee_section(p, depth=1):
    """Ticket block on a place page."""
    f = FEES[p["id"]]; name, url = source(f)
    rows = [("Sri Lankans", e(f["local"])), ("Foreign visitors", e(f["foreign"]))] + ([("Opening hours", e(f["hours"]))] if f["hours"] else [])
    how = f'Checked on {nice(f["checked"])}. Source: {ext(url, name)}.' if f["official"] else f'Reported price, checked on {nice(f["checked"])}. We could not read an official price list. Source: {ext(url, name)}.'
    return (f'<h2 id="tickets">{e(p["name"])} ticket price{" and opening hours" if f["hours"] else ""}</h2>' + tbl("Adult prices", ["", "Price or time"], rows)
            + f'<p>{e(f["more"])}</p><p class="small">{how} Prices can change without notice. <a href="{"../"*depth}ticket-prices/">Compare ticket prices for all places</a></p>')

def fee_faq(p):
    f = FEES[p["id"]]; nm = p["name"]
    out = [(f"How much is the ticket for {nm}?", f'For Sri Lankans: {f["local"]}. For foreign adults: {f["foreign"]}. {f["more"]} Checked on {nice(f["checked"])}.')]
    if f["hours"]: out.append((f"What are the opening hours of {nm}?", f'{f["hours"][0].upper()+f["hours"][1:]}. Checked on {nice(f["checked"])}.'))
    return out

def build(c):
    by, crumbs, faq_html, faq_ld, BASE, SITE, TODAY = (c[k] for k in ("by", "crumbs", "faq_html", "faq_ld", "BASE", "SITE", "TODAY"))
    place = lambda i, up="../": f'<a href="{up}place/{by[i]["slug"]}.html">{e(by[i]["name"])}</a>'
    out = []
    def add(path, title, desc, body, faq, trail, img=None, kicker="Travel facts", sub=""):
        cr, crld = crumbs(trail, 1)
        page = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": BASE + path, "description": desc, "dateModified": "%%UPDATED%%", "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE}}
        out.append(dict(path=path, title=title, desc=desc, img=img, body=f'<article class="wrap post">\n{cr}\n{body}\n</article>', ld=[page, crld, faq_ld(faq)], card={"title": title, "kicker": kicker, "sub": sub, "color": "#1a56a0", "icon": ""}))

    # ---------- ticket prices ----------
    groups = {}
    for i, f in FEES.items():
        if f["group"]: groups.setdefault(f["group"], []).append((i, f))
    order = ["Ancient cities, temples and museums", "National parks: main parks", "National parks: other parks", "Gardens and zoos", "Viewpoints and towers"]
    secs = []
    for g in order:
        L = sorted(groups[g], key=lambda t: by[t[0]]["name"])
        park = g.startswith("National parks")
        under = lambda f: "" if park else "<br><small>" + (f'Open {e(f["hours"][0].lower() + f["hours"][1:])}' if f["hours"] else "Opening hours not confirmed") + "</small>"
        rows = [(place(i) + ("" if f["official"] else " *") + under(f), e(f["local"]), e(f["foreign"])) for i, f in L]
        head = ["Place" if park else "Place and opening hours", "Sri Lankans", "Foreign visitors"]
        note = ""
        if park:
            f = L[0][1]
            note = f'<p>{e(f["more"])} Parks open from 6 am to 6 pm.' + (' Yala usually closes from noon to 2 pm.' if "main" in g else '') + '</p>'
        secs.append(f'<h2>{e(g)}</h2>' + tbl(f"{g}: adult prices", head, rows) + note)
    n = sum(1 for f in FEES.values() if f["group"])
    # worked examples, all from the gazette figures: (entries + service charge + vehicle) + 18% VAT
    fam = round((2*150 + 2*100 + 400 + 150) * 1.18); usd = (2*25 + 10) * 1.18; jeep = 300 * 1.18
    faq = [("How much is the Sigiriya entrance fee?", f'{FEES["HE-001"]["foreign"]} for foreign adults, and US$20 for SAARC visitors and children aged 6 to 12. Sri Lankan adults pay about Rs 120, and Sri Lankans under 18 enter free. The ticket counter is open from 7 am to 5 pm.'),
           ("How much is the Yala National Park ticket for Sri Lankans?", "Rs 120 to 150 for an adult and Rs 80 to 100 for a child aged 6 to 12, before tax. A service charge of Rs 400 for each vehicle, a vehicle fee and 18% VAT are added. Jeep hire is separate."),
           ("How much is the entrance fee for Peradeniya Botanical Gardens?", "Rs 200 for Sri Lankan adults and Rs 3,540 for foreign adults. The garden is open every day from 7:30 am to 6 pm, and tickets are sold until 5 pm."),
           ("How much is the Dehiwala Zoo ticket?", "Rs 295 for Sri Lankan adults and Rs 118 for children under 12. Foreign adults pay US$17.70. The zoo is open every day from 8:30 am to 5 pm."),
           ("Do Sri Lankans pay to enter the Temple of the Tooth?", "No. Tickets are only for foreign visitors, who pay Rs 3,000, or Rs 2,500 from SAARC countries, Thailand and Myanmar.")]
    srcs = []
    for f in FEES.values():
        s = SOURCES[f["src"]]
        if s not in srcs: srcs.append(s)
    body = f"""<h1>Sri Lanka ticket prices: entrance fees and opening hours</h1>
<p class="byline">Prices checked on {nice(FEES_CHECKED)} by the <a href="../about.html">{SITE} team</a></p>
{stale(FEES_CHECKED, 60, "It has been more than two months since we checked these prices. Please confirm them before you travel.")}
<div class="quick"><strong>Quick answer</strong><p>Sri Lankans pay little or nothing at most places: about Rs 120 at Sigiriya, Rs 200 at Peradeniya Botanical Gardens, Rs 295 at Dehiwala Zoo and Pinnawala, and nothing at the Temple of the Tooth. Foreign adults pay US$35 at Sigiriya, US$30 each at Anuradhapura and Polonnaruwa, and Rs 3,000 at the Temple of the Tooth.</p></div>
<p>Adult ticket prices for {n} places, for Sri Lankans and foreign visitors. Tap a place for child prices and directions. Prices marked * are what recent visitors and travel guides report, because we could not read an official price list.</p>
{''.join(secs)}
%%BOOK%%
<h2>What a park visit really costs</h2>
<p>The entry ticket is only part of the bill at a national park. These examples use the higher tourist season price.</p>
<ul><li><b>Sri Lankan family at Horton Plains</b>, two adults and two children in their own car: about Rs {fam:,}, with the service charge, car fee and VAT.</li>
<li><b>Two foreign adults at Yala</b>, one jeep: about US${usd:.0f} plus Rs {jeep:.0f}, with VAT. Jeep hire is on top.</li></ul>
<h2>Free places to visit</h2>
<p>These popular places are open to everyone without a ticket: {', '.join(place(i) for i in FREE)}.</p>
<h2>Prices we could not confirm</h2>
<p>These places charge an entry fee, but the sources we found disagree or are old, so we don't show a number: {', '.join(place(i) for i in UNSURE)}. Carry cash and ask at the gate. If you went recently, <a href="mailto:info@srilankatravelmap.com">tell us what you paid</a>.</p>
<h2>Before you go</h2>
<ul><li>Bring your NIC. Sri Lankan prices are for citizens, and staff may ask for it.</li>
<li>Prices in US dollars are usually paid in rupees at the day's rate.</li>
<li>Carry cash. Card machines in parks and small temples often don't work.</li>
<li>Arrive well before closing time, as ticket counters close earlier than the site.</li></ul>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<h2>Where these prices come from</h2>
<ul class="more">{''.join(f'<li>{ext(u, n_)}</li>' for n_, u in srcs)}</ul>
<p class="small">The Central Cultural Fund's list was read through travel guides that quote it, because its page did not open for us. Last updated %%UPDATED%%.</p>
<p><a href="../trains/">Train times</a> · <a href="../buses/">Bus fares</a> · <a href="../">Open the map</a></p>"""
    add("ticket-prices/", "Sri Lanka ticket prices: entrance fees and opening hours", "Ticket prices in Sri Lanka for locals and foreigners: Sigiriya, Yala, Peradeniya, Dehiwala Zoo, Pinnawala and more, with opening hours and date checked.",
        body, faq, [("Ticket prices", None)], by["HE-001"].get("img"), sub="For Sri Lankans and foreign visitors")

    # ---------- trains ----------
    CHK = f'Line status of {nice(T.STATUS_DATE)}, timetable of {nice(T.TIMES_DATE)}, checked by us on {nice(T.CHECKED)}.'
    WARN = stale(T.CHECKED, 21, "It has been more than three weeks since we checked these times. Call Sri Lanka Railways on 1971 before you travel.")
    BOOKING = f"""<h2>How to book a train seat</h2>
<ol><li>Open the {ext(T.BOOK, "Sri Lanka Railways seat reservation website")} and make an account. You can also book at larger stations.</li>
<li>Choose your stations and date. Seats open 30 days ahead, and online booking closes 2 hours before the train leaves.</li>
<li>Enter the NIC or passport number of every passenger, up to 5 seats in one booking.</li>
<li>Pay by card or LANKAQR. A 5% fee is added. Bring the same NIC or passport on the train.</li></ol>
<p>You get back 75% of the ticket price if you cancel more than 7 days before, 50% from 7 days to 48 hours before, and nothing after that. Unreserved second and third class tickets are sold at the station on the day.</p>"""
    state = lambda s: f'<b>{"✓ Running" if s == "Running" else "✕ Closed"}</b>'
    stat = tbl("Sri Lanka railway lines: what is running", ["Line", "Now", "Good to know"], [(e(a), state(b), e(d)) for a, b, d in T.STATUS])
    def fares(rows): return tbl("Unreserved adult fares, one way", ["Journey", "2nd class", "3rd class"], [tuple(e(x) for x in r) for r in rows])
    seen, allf = set(), []
    for r in T.ROUTES:
        for x in r["fares"]:
            if x[0] not in seen: seen.add(x[0]); allf.append(x)
    faq = [("Are trains running in Sri Lanka now?", "Most lines are running: Colombo to Galle and Matara, Anuradhapura, Jaffna, Trincomalee, Polonnaruwa and Batticaloa. The hill line is only partly open. No trains reach Kandy, but trains run between Nanu Oya, Ella and Badulla. " + CHK),
           ("When will trains to Kandy start again?", "There is no confirmed date. The November 2026 budget speech set a target of January to March 2027 for Kandy. In December, railway officials told Parliament that services to Badulla should resume by 15 January 2027."),
           ("What is the railway phone number in Sri Lanka?", "Call 1971, the Sri Lanka Railways hotline, for running times and delays."),
           ("How early can I book a train ticket?", "Reserved seats open 30 days before the journey, and online booking closes 2 hours before departure.")]
    body = f"""<h1>Sri Lanka train timetable: what is running now</h1>
<p class="byline">{CHK}</p>
{WARN}
<div class="quick"><strong>Quick answer</strong><p>Trains run from Colombo to Galle, Matara, Anuradhapura, Jaffna, Trincomalee, Polonnaruwa and Batticaloa. No trains reach Kandy, because the line is closed beyond Rambukkana. The scenic Nanu Oya to Ella and Badulla section is open, with two trains each way a day.</p></div>
{stat}
<h2>Train timetables by route</h2>
<ul class="more">{''.join(f'<li><a href="{r["slug"]}.html">{e(r["title"])}</a>' + (' (no trains now)' if r["state"] == "closed" else '') + '</li>' for r in T.ROUTES)}</ul>
<h2>Train fares</h2>
{fares(allf)}
<p>Children pay half. Intercity trains and reserved seats cost more.</p>
%%BOOK%%
{BOOKING}
<h2>When will the hill line reopen?</h2>
<p>Cyclone Ditwah damaged the line in late 2025, and a landslide closed it again on 25 October 2026. The November 2026 budget speech set a target of January to March 2027 for trains to Kandy, and mid-2027 for the full line. In December, railway officials told Parliament that {ext("https://www.ft.lk/news/Badulla-rail-services-to-resume-by-15-January/56-801075", "services to Badulla should resume by 15 January 2027")}. These are targets and may slip.</p>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Sources: {ext("https://www.slrailwayforum.com/guides/train-status", "line status")} and {ext("https://www.slrailwayforum.com/timetable", "timetable")} from SL Railway Forum, an independent passenger site that follows the railway's published schedule; {ext(T.BOOK + "faq", "Sri Lanka Railways booking rules")}. Last updated %%UPDATED%%.</p>
<p><a href="../buses/">Bus fares</a> · <a href="../ticket-prices/">Ticket prices</a> · <a href="../blog/kandy-to-ella-train.html">Kandy to Ella train guide</a></p>"""
    add("trains/", "Sri Lanka train timetable: what is running now", "Sri Lanka train timetable and line status: Colombo to Galle, Jaffna, Kandy, Ella, Trincomalee and Batticaloa, with fares and how to book seats.",
        body, faq, [("Trains", None)], by["H-030"].get("img"), sub="Timetables, fares and booking")
    for r in T.ROUTES:
        tabs = []
        for (cap, dests, rows), dep in zip(r["tables"], r["heads"] if r["tables"] else ()):
            rows = [x for x in rows if not x[-1] or x[-1] >= TODAY]
            tabs.append(f"<h2>{e(cap)}</h2>" + tbl(f"{cap}: direct trains", [dep] + dests + ["Days and train"],
                [tuple(e(v) or NONE for v in x[2:-2]) + (f"{e(x[-2])}<br><small>{e(x[0])}, no. {e(x[1])}</small>",) for x in rows]))
        f0 = r["fares"][0]
        rfaq = [(f"Is the train from {r['a']} to {r['b']} running?", ("Yes. " if r["state"] == "running" else "") + (r["quick"] if r["state"] == "closed" else "This line was running when we last checked. " + CHK)),
                (f"How much is the train ticket from {r['a']} to {r['b']}?", f"An unreserved adult ticket is {f0[1]} in second class and {f0[2]} in third class. Children pay half. Intercity trains and reserved seats cost more." + (" No trains run on this route now." if r["state"] == "closed" else "")),
                (f"Is there a bus from {r['a'].replace(' Fort', '')} to {r['b']}?", r["bus"])]
        others = [x for x in T.ROUTES if x is not r]
        body = f"""<h1>{e(r['h1'])}</h1>
<p class="byline">{CHK}</p>
{WARN}
<div class="quick"><strong>Quick answer</strong><p>{e(r['quick'])}</p></div>
{''.join(tabs)}
{'<p class="small">A dash means the train does not serve that station. Trains can be late or cancelled, and some run differently on Poya days and public holidays. Call 1971 on the day.</p>' if tabs else ''}
<h2>{'Fares' if tabs else 'Train fares, for when the line reopens'}</h2>
{fares(r['fares'])}
<p>Children pay half. Intercity trains and reserved seats cost more.</p>
<h2>Good to know</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in r['notes'])}</ul>
<h2>Going by bus instead</h2>
<p>{e(r['bus'])} See <a href="../buses/">all bus fares</a>.</p>
{BOOKING if tabs else ''}
<h2>Places to visit when you arrive</h2>
<div class="grid">{''.join(c['card'](by[i], 1) for i in r['places'])}</div>
%%BOOK%%
<h2>Frequently asked questions</h2>
{faq_html(rfaq)}
<h2>More train timetables</h2>
<ul class="more"><li><a href="./">All lines: what is running now</a></li>{''.join(f'<li><a href="{x["slug"]}.html">{e(x["title"])}</a></li>' for x in others)}{f'<li><a href="../blog/{r["guide"][0]}.html">{e(r["guide"][1])}</a></li>' if r.get("guide") else ''}</ul>
<p class="small">Timetable from SL Railway Forum, which follows the published Sri Lanka Railways schedule: {', '.join(ext(T.FORUM + s, s.replace("-", " ").title().replace(" To ", " to ").replace("Nanuoya", "Nanu Oya")) for s in r['src'])}. Bus fares from the {ext("https://www.ntc.gov.lk/bus_fare/2026/July/Inter%20Provincial%20Full%20Bus%20Fare.pdf", "National Transport Commission, 6 July 2026")}. Last updated %%UPDATED%%.</p>"""
        img = next((by[i]["img"] for i in r["places"] if by[i].get("img")), None)
        d = f"{r['a']} to {r['b']} train timetable in both directions, with fares, how to book seats and bus options. We show the date we checked the times." if tabs else "Is the Colombo to Kandy train running? Current line status, expected reopening, and the bus times and fares to use instead."
        add(f"trains/{r['slug']}.html", r["title"], d, body, rfaq, [("Trains", "trains/"), (r["title"], None)], img, "Train times", "Timetable, fares and booking")

    # ---------- buses ----------
    rs = lambda x: x or NONE
    faq = [("How much is the bus from Colombo to Kandy?", "Rs 521 on a normal bus, Rs 1,018 on an AC bus and Rs 1,230 on the highway bus from Colombo. From Makumbura the highway bus is Rs 1,210."),
           ("How much is the highway bus from Makumbura to Galle?", "Rs 930. Buses leave about every 30 minutes from 5:30 am to 8 pm and take about 1 hour 20 minutes."),
           ("What is the lowest bus fare in Sri Lanka?", "Rs 34 on a normal bus, since 6 July 2026."),
           ("How much is the bus from Colombo to Jaffna?", "Rs 1,701 on a normal bus, Rs 2,552 on a semi-luxury bus and Rs 3,256 on an AC bus. Some AC buses take a longer route and charge Rs 3,320.")]
    body = f"""<h1>Highway bus timetable and bus fares in Sri Lanka</h1>
<p class="byline">Fares in force since {nice(T.BUS_DATE)}, checked by us on {nice(T.CHECKED)}</p>
{stale(T.CHECKED, 60, "It has been more than two months since we checked these fares. Ask at the bus stand before you travel.")}
<div class="quick"><strong>Quick answer</strong><p>A normal bus from Colombo costs Rs 521 to Kandy, Rs 496 to Galle, Rs 844 to Nuwara Eliya and Rs 1,701 to Jaffna. AC buses cost about twice as much. Highway buses from Makumbura cost Rs 930 to Galle, Rs 1,170 to Matara and Rs 1,210 to Kandy.</p></div>
<h2>Fares by route</h2>
{tbl("Full fares between cities, one way, in rupees", ["Route", "Normal", "Semi-luxury", "AC"], [(f"{e(a)} to {e(b)}<br><small>Bus {e(n)}</small>", rs(x), rs(y), rs(z)) for a, b, n, x, y, z in T.BUSES])}
<p class="small">A dash means the official list has no bus of that type on the route.</p>
<h2>Highway bus fares</h2>
{tbl("Expressway bus fares, one way, in rupees", ["Route", "Fare"], [(f"{e(a)} to {e(b)}<br><small>Bus {e(n)}</small>", rs(x)) for a, b, n, x in T.HIGHWAY])}
<p>Makumbura is the bus and train hub in Kottawa, at the start of the Southern Expressway.</p>
<h2>Bus timetable: first and last buses</h2>
{tbl("Bus times on popular routes", ["Route", "First", "Last", "How often", "Trip time"], [(f"{e(a)}<br><small>{e(b)}</small>", e(x), e(y), e(z), e(w)) for a, b, x, y, z, w in T.BUS_TIMES])}
<p>These times come from published timetables, and very early or late buses may not run every day. For other routes, ask at the bus stand. We only list times we could find a source for.</p>
%%BOOK%%
<h2>Which bus to take</h2>
<ul><li><b>Normal:</b> the cheapest. No reserved seats, and it stops often.</li><li><b>Semi-luxury:</b> softer seats, no AC.</li><li><b>AC:</b> fewer stops, and usually a seat for everyone.</li><li><b>Highway:</b> AC buses that use the expressway. The fastest choice for Galle and Matara.</li></ul>
<p>If you get off before the last stop, you may pay less on normal buses. The fare chart inside the bus is the official one.</p>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Sources: National Transport Commission {ext("https://www.ntc.gov.lk/bus_fare/2026/July/Inter%20Provincial%20Full%20Bus%20Fare.pdf", "city to city fares")} and {ext("https://ntc.gov.lk/bus_fare/2026/July/EXPRESS%20WAY%20FARE.pdf", "highway fares")}, with normal bus fares from {ext("https://induwara.lk/tools/sri-lanka-bus-fare-calculator", "a copy of the same list")}. Bus times from {ext("https://wonderofceylon.com/highway-bus-timetable", "Wonder of Ceylon, November 2026")}. Last updated %%UPDATED%%.</p>
<p><a href="../trains/">Train times</a> · <a href="../ticket-prices/">Ticket prices</a> · <a href="../">Open the map</a></p>"""
    add("buses/", "Highway bus timetable and bus fares in Sri Lanka", "Highway bus timetable for Galle, Matara, Kandy and the airport, with first and last buses, plus normal and AC bus fares from Colombo since July 2026.",
        body, faq, [("Buses", None)], by["HC-019"].get("img"), sub="Normal, AC and highway buses")
    return out
