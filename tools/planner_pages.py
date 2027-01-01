"""Builds the long weekend planner (long-weekends/), its calendar files and the festival calendar (events/).
Called from build_pages.py with its helpers in `g`. Content lives in planner_data.py."""
import book_blocks, hotel_blocks, tour_blocks, thumbs
import datetime as dt, json, os, shutil
from urllib.parse import quote
from planner_data import *

D = dt.date.fromisoformat
CITIES = ["Colombo", "Kandy", "Galle", "Negombo", "Kurunegala", "Jaffna", "Anuradhapura", "Trincomalee", "Batticaloa", "Badulla", "Matara", "Ratnapura"]
HNAME = {d: n for d, n, _ in HOLIDAYS}
HPRIV = {d: p for d, _, p in HOLIDAYS}

def day(d, year=False): return f"{d.day} {d:%B}" + (f" {d.year}" if year else "")
def span(a, b): return f"{a.day} to {b.day} {b:%B}" if a.month == b.month else f"{day(a)} to {day(b)}"
def wd(d): return f"{d:%A} {day(d)}"
def leave(w):
    """Holidays that make the weekend, with their weekday."""
    return [(D(d), n) for d, n, _ in HOLIDAYS if w["start"] <= d <= w["end"]]

def ics(events, name):
    """events: (uid, start, end inclusive, title, description, url)."""
    esc = lambda s: s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    def fold(line):
        out, cur = [], ""
        for ch in line:
            if len((cur + ch).encode()) > 73: out.append(cur); cur = " " + ch
            else: cur += ch
        return "\r\n".join(out + [cur])
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Sri Lanka Travel Map//Long weekends//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:" + esc(name)]
    for uid, a, b, title, text, url in events:
        L += ["BEGIN:VEVENT", f"UID:{uid}@srilankatravelmap.com", "DTSTAMP:20261225T000000Z", f"DTSTART;VALUE=DATE:{a:%Y%m%d}", f"DTEND;VALUE=DATE:{b + dt.timedelta(1):%Y%m%d}",
              "SUMMARY:" + esc(title), "DESCRIPTION:" + esc(text + "\n" + url), "URL:" + url, "TRANSP:TRANSPARENT",
              "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-P21D", "DESCRIPTION:" + esc("Three weeks to go: " + title), "END:VALARM", "END:VEVENT"]
    return "\r\n".join(fold(x) for x in L + ["END:VCALENDAR"]) + "\r\n"

def build(g):
    e, by, card, crumbs, faq_html, faq_ld = (g[k] for k in ("e", "by", "card", "crumbs", "faq_html", "faq_ld"))
    layout, write, linkify, fit_title, trim, pages = (g[k] for k in ("layout", "write", "linkify", "fit_title", "trim", "pages"))
    img_size, photo_caption, thin, km, BASE, SITE, SHARE = (g[k] for k in ("img_size", "photo_caption", "thin", "km", "BASE", "SITE", "SHARE"))
    town = {t[0]: t for t in g["TOWNS"]}
    HEAD = '<link rel="stylesheet" href="../assets/planner.css"><script defer src="../assets/planner.js"></script>\n'
    def sleep(k): return [(n, *(SLEEP_AT.get(n) or town[n][1:3]), x) for n, x in SLEEP[k]]
    assert all(sum(x[1] for x in SLEEP[k]) == 2 for k in TRIPS)
    for d in ("long-weekends", "events"):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for k, t in TRIPS.items():
        for i in t["ids"]:
            if i not in by: raise SystemExit(f"planner trip {k}: unknown place {i}")
            if thin(by[i]): print(f"planner trip {k}: {by[i]['name']} has no real details yet")

    def hero(pid, up="../"):
        p = by[pid]; sz = img_size(p["img"]) or (500, 375)
        return (f'<figure class="hero"><img src="{up}{e(p["img"])}" alt="{e(p["name"])}, {e(p["district"])} District, Sri Lanka" width="{sz[0]}" height="{sz[1]}" fetchpriority="high">'
                f'<figcaption><a href="{e(p["photo_page"])}" rel="noopener">{e(p["name"])}. {e(photo_caption(p))}</a></figcaption></figure>')
    def url(w): return f"{BASE}long-weekends/{w['slug']}.html"
    def gcal(w):
        a, b = D(w["start"]), D(w["end"]) + dt.timedelta(1)
        return ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + quote(f"Long weekend: {w['name']}") + f"&dates={a:%Y%m%d}/{b:%Y%m%d}&details=" + quote("Trip ideas: " + url(w)))
    def ev(w): return (w["slug"], D(w["start"]), D(w["end"]), "Long weekend: " + w["name"], "Trip ideas, weather and what is on for this long weekend.", url(w))
    def private(w): return any(HPRIV[f"{d:%Y-%m-%d}"] for d, _ in leave(w) if d.weekday() < 5)
    byslug = {w["slug"]: w for w in WEEKENDS}

    # ---------- one page per long weekend ----------
    for i, w in enumerate(WEEKENDS):
        a, b = D(w["start"]), D(w["end"]); hol = D(w["holiday"]); when = span(a, b); yr = a.year
        cr_html, cr_ld = crumbs([("Long weekends 2027", "long-weekends/"), (w["name"], None)], 1)
        seats = a - dt.timedelta(30)
        secs = []
        for key, why in w["trips"]:
            t = TRIPS[key]; seen = set()
            secs.append(f"""<section class="item trip" id="{key}"><h3>{e(t["title"])} <span class="tag t-{t["tag"]}">{TAGS[t["tag"]]}</span></h3>
<p>{e(why)}</p>
<ol class="days">{''.join(f'<li><b>{d:%A}</b><span>{linkify(x, limit=9, seen=seen)}</span></li>' for d, x in zip((a + dt.timedelta(n) for n in range(3)), t["days"]))}</ol>
<div class="grid">{''.join(card(by[x], 1) for x in t["ids"])}</div>
{hotel_blocks.for_weekend(sleep(key), a, w['slug'], tour_blocks.rows([t for t in (tour_blocks.CODE[c] for c in TRIP_TOURS.get(key, [])) if book_blocks.in_season(t, a.month)], f"weekend-{w['slug']}"[:60], small=True))}</section>""")
        titles = [TRIPS[k]["title"] for k, _ in w["trips"]]
        who = ("Shops and private offices normally get this day too, but shift work and tourism jobs differ, so check with your employer." if private(w) else
               "It is a public and bank holiday but not a mercantile holiday, so many private companies stay open. Check with your employer.")
        poya = "Poya" in HNAME[w["holiday"]]
        faq = [(f"When is the {w['name']} in {yr}?", f"It runs from {wd(a)} to {wd(b)} {yr}. The holiday is {HNAME[w['holiday']]} on {wd(hol)}."),
               (f"Is {day(hol)} {yr} a holiday for everyone?", who),
               (f"Where can I go for the {when} long weekend?", f"Good choices for this weekend are {', '.join(titles[:-1])} and {titles[-1]}. {w['weather']}")]
        prev, nxt = (WEEKENDS[i-1] if i else None), (WEEKENDS[i+1] if i + 1 < len(WEEKENDS) else None)
        body = f"""<article class="wrap post plan">
{cr_html}
<h1>{e(w["name"])}, {when} {yr}: where to go</h1>
<p class="when" data-start="{w["start"]}" data-end="{w["end"]}"><b>{a:%A} to {b:%A}</b> <span class="left"></span></p>
{hero(w["cover"])}
<div class="btns"><a class="btn go" href="{e(gcal(w))}" rel="noopener">Add to Google Calendar</a><a class="btn" href="{w["slug"]}.ics">Apple or Outlook calendar</a>{SHARE}</div>
<p class="lead">{e(w["intro"])}</p>
<dl class="facts"><div><dt>Holiday</dt><dd>{e(HNAME[w["holiday"]])}</dd></div><div><dt>Date</dt><dd>{wd(hol)}</dd></div><div><dt>Private sector</dt><dd>{"Usually off" if private(w) else "Check with employer"}</dd></div><div><dt>Days off</dt><dd>3, no leave needed</dd></div></dl>
<h2>Weather this weekend</h2><p>{e(w["weather"])} This is what is usual for the season, so check the forecast a few days before you leave.</p>
<h2>What is on</h2><ul class="more">{''.join(f'<li>{e(x)}</li>' for x in w["on"])}</ul>
<h2>Four trip ideas</h2>
<p class="affnote">The yellow boxes are affiliate links to hotels through Stay22 (<a href="../terms.html#hotels">how this works</a>) and tours on Viator (<a href="../terms.html#tours">how this works</a>): if you book, we may earn a commission, at no extra cost to you. We have not taken the tours ourselves, so read the recent reviews first. Tour photos: the operators, through Viator.</p>
{''.join(secs)}
<h2>Before you go</h2>
<ul class="more"><li>Book rooms as early as you can. Hill country and beach towns fill up first on long weekends.</li>
<li>Reserved train seats usually open 30 days ahead, so from about {day(seats, True)}. See our <a href="../blog/kandy-to-ella-train.html">hill country train guide</a> for which lines are running.</li>
<li>Leave before 6 am or after the evening rush on {(a if hol == a else a - dt.timedelta(1)):%A}, and keep spare time for the drive home on {b:%A}.</li>
{'<li>Alcohol is not sold on poya days, and many bars and meat shops close.</li>' if poya else ''}<li>{e(who)}</li></ul>
<h2>Questions about this long weekend</h2>
{faq_html(faq)}
<nav class="pn" aria-label="Other long weekends">{f'<a href="{prev["slug"]}.html"><small>Before</small>{e(prev["name"])}</a>' if prev else ''}{f'<a href="{nxt["slug"]}.html"><small>Next</small>{e(nxt["name"])}</a>' if nxt else ''}</nav>
<p><a href="./">All 2027 long weekends</a> · <a href="../events/">Festivals and events 2027</a></p>
<p class="small">Holiday from {GAZETTE}, checked {CHECKED}. Last updated %%UPDATED%%</p>
</article>"""
        path = f"long-weekends/{w['slug']}.html"; img = by[w["cover"]]["img"]
        art = {"@context": "https://schema.org", "@type": "Article", "headline": f"{w['name']}, {when} {yr}: where to go", "description": trim(w["intro"]), "datePublished": "2026-12-25", "dateModified": "%%UPDATED%%",
               "author": {"@type": "Organization", "name": f"{SITE} team", "url": BASE + "about.html"}, "publisher": g["ORG"], "mainEntityOfPage": BASE + path, "image": BASE + img, "inLanguage": "en"}
        t = f"{when} {yr} long weekend in Sri Lanka: 4 trip ideas"
        write(path, layout(fit_title(f"{t} | {SITE}", t, f"{when} {yr} long weekend: 4 trip ideas"), trim(f"{w['name']}, {when} {yr}: {', '.join(titles[:2])} and more, with day-by-day plans, usual weather and what is on."), path, body, 1, img, [art, cr_ld, faq_ld(faq)], "article",
            card={"title": f"{w['name']}: where to go", "kicker": "Long weekend", "sub": f"{when} {yr}", "color": "#1a56a0", "icon": ""}, head=HEAD))
        open(f"long-weekends/{w['slug']}.ics", "w", encoding="utf-8", newline="").write(ics([ev(w)], w["name"]))
        pages.append((path, img))
    open("long-weekends/sri-lanka-long-weekends-2027.ics", "w", encoding="utf-8", newline="").write(ics([ev(w) for w in WEEKENDS], "Sri Lanka long weekends 2027"))

    # ---------- planner hub ----------
    cr_html, cr_ld = crumbs([("Long weekends 2027", None)], 1)
    def tripcard(w, key):
        t = TRIPS[key]; p = by[t["ids"][0]]; ph = next((by[x] for x in t["ids"] if by[x].get("img")), p)
        return (f'<a class="card tcard" href="{w["slug"]}.html#{key}" data-tag="{t["tag"]}" data-at="{p["lat"]:.4f},{p["lon"]:.4f}"><img class="th" src="../{e(thumbs.small(ph["img"]))}" alt="" loading="lazy" decoding="async" width="84" height="66">'
                f'<span><b>{e(t["title"])}</b><small>{TAGS[t["tag"]]}<span class="far"></span></small></span></a>')
    wk = "".join(f"""<section class="wk" data-start="{w["start"]}" data-end="{w["end"]}">
<div class="wkh"><p class="dt"><b>{D(w["start"]).day}–{D(w["end"]).day}</b>{D(w["end"]):%b}</p><div><h2><a href="{w["slug"]}.html">{e(w["name"])}</a></h2>
<p class="small">{D(w["start"]):%A} to {D(w["end"]):%A} · {e(HNAME[w["holiday"]])}{"" if private(w) else " · not a mercantile holiday"} <span class="left"></span></p></div></div>
<div class="grid">{''.join(tripcard(w, k) for k, _ in w["trips"])}</div><p class="none" hidden>Nothing of this kind suits this weekend. <a href="{w["slug"]}.html">See the other ideas</a>.</p></section>""" for w in WEEKENDS)
    n = len(WEEKENDS)
    faq = [("How many long weekends are there in Sri Lanka in 2027?", f"There are {n} three-day weekends that need no leave: " + ", ".join(f"{span(D(w['start']), D(w['end']))}" for w in WEEKENDS) + "."),
           ("When is the first long weekend of 2027 in Sri Lanka?", "15 to 17 January 2027. Tamil Thai Pongal Day falls on Friday 15 January."),
           ("What is the best day to take leave in 2027?", "Tuesday 18 May. It joins the Hadji holiday on Monday 17 May to Vesak on 19 and 20 May, so one day of leave gives you six days off, from 15 to 20 May."),
           ("Do private companies get every long weekend off?", "Not always. Good Friday and Hadji are public and bank holidays but not mercantile holidays, so the 26 to 28 March and 15 to 17 May weekends depend on your employer."),
           ("Can the 2027 holiday dates change?", "Yes. Festivals such as Ramazan, Hadji and Milad-Un-Nabi depend on the moon, and the government can amend the list by gazette. In 2026 it moved one holiday that way.")]
    hrows = "".join(f'<tr><td>{D(d):%a} {day(D(d))}</td><td>{e(nm)}</td><td>{"Yes" if pv else "No"}</td></tr>' for d, nm, pv in HOLIDAYS)
    brows = "".join(f'<tr><td>{e(x[0])}</td><td>{x[2]}</td><td>{e(x[1])}</td><td><b>{e(x[3])}.</b> {e(x[4])}<br>{e(x[5])}</td></tr>' for x in BRIDGES)
    body = f"""<section class="wrap plan">
{cr_html}
<h1>Sri Lanka long weekends 2027</h1>
<p class="lead">2027 has {n} three-day weekends that need no leave. Here is where to go on each one, chosen for the weather and the festivals of that week.</p>
<div class="nextwk" id="nextwk" hidden></div>
<div class="btns"><a class="btn go" href="sri-lanka-long-weekends-2027.ics">Add all {n} to my calendar</a>{SHARE}</div>
<form class="pick" id="pick" hidden><label>Starting from<select id="city"><option value="">Choose your town</option>{''.join(f'<option value="{town[c][1]},{town[c][2]}">{c}</option>' for c in CITIES)}</select></label>
<div role="group" aria-label="Kind of trip" class="pills"><button type="button" data-t="" aria-pressed="true">All</button>{''.join(f'<button type="button" data-t="{k}" aria-pressed="false">{v}</button>' for k, v in TAGS.items())}</div>
<p class="small" id="pickn" role="status"></p></form>
{wk}
<h2>Turn one or two days of leave into a longer break</h2>
<div class="tblwrap"><table class="tbl"><caption>Longer breaks in 2027</caption><thead><tr><th scope="col">Dates</th><th scope="col">Days off</th><th scope="col">Take leave on</th><th scope="col">Good to know, and where to go</th></tr></thead><tbody>{brows}</tbody></table></div>
<h2 id="holidays">All 2027 public holidays in Sri Lanka</h2>
<p>All 25 are public and bank holidays. The last column shows whether shops and private offices normally get the day too, either as a mercantile holiday or as a poya day.</p>
<div class="tblwrap"><table class="tbl"><caption>Sri Lanka public holidays 2027</caption><thead><tr><th scope="col">Date</th><th scope="col">Holiday</th><th scope="col">Private sector</th></tr></thead><tbody>{hrows}</tbody></table></div>
<p>See also: <a href="../events/">Sri Lanka festivals and events 2027</a> and the <a href="../blog/best-time-to-visit-sri-lanka.html">best time to visit each region</a>.</p>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Dates from {GAZETTE} (<a href="{GAZETTE_URL}" rel="noopener">copy of the gazette</a>), checked {CHECKED}. Last updated %%UPDATED%%</p>
</section>"""
    img = by["H-030"]["img"]
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "Sri Lanka long weekends 2027", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url(w), "name": f"{w['name']}, {span(D(w['start']), D(w['end']))} 2027"} for i, w in enumerate(WEEKENDS)]}
    write("long-weekends/index.html", layout("Sri Lanka Long Weekends 2027: Dates and Trip Ideas", trim(f"All {n} long weekends in Sri Lanka in 2027 with dates, trip ideas for each one, the best days to take leave and the full public holiday list."), "long-weekends/", body, 1, img, [il, cr_ld, faq_ld(faq)],
        card={"title": "Sri Lanka long weekends 2027", "kicker": "Trip planner", "sub": f"{n} breaks, with ideas for each one", "color": "#1a56a0", "icon": ""}, head=HEAD))
    g["LMK"]["long-weekends/"] = "long-weekends/index.html"; pages.append(("long-weekends/", img))

    # ---------- festivals and events ----------
    cr_html, cr_ld = crumbs([("Festivals and events 2027", None)], 1)
    months = []
    for x in EVENTS:
        if x[0] not in months: months.append(x[0])
    def evcard(x):
        m, dates, name, where, st, text, pid, wslug = x
        link = []
        if pid: link.append(f'<a href="../place/{by[pid]["slug"]}.html">{e(by[pid]["name"])}</a>')
        if wslug: link.append(f'<a href="../long-weekends/{wslug}.html">Plan the {e(byslug[wslug]["name"])}</a>')
        return (f'<section class="ev"><p class="evd">{e(dates)} {"" if st == "ok" else "<span class=exp>Expected, not announced</span>"}</p><h3>{e(name)}</h3><p class="where">{e(where)}</p><p>{e(text)}</p>'
                + (f'<p class="links">{" · ".join(link)}</p>' if link else "") + '</section>')
    faq = [("When is the Kandy Esala Perahera in 2027?", "The dates have not been announced. In 2025 and 2026 it ended around Nikini Poya, which is 16 August in 2027, so about 6 to 17 August is likely. The Temple of the Tooth usually announces the dates by June or July."),
           ("When is Vesak in 2027?", "Vesak Full Moon Poya Day is Wednesday 19 May 2027, and Thursday 20 May is also a holiday."),
           ("When is Poson in 2027?", "Poson Full Moon Poya Day is Friday 18 June 2027, which makes a long weekend. The main gatherings are at Mihintale and Anuradhapura."),
           ("When is the Navam Perahera in Colombo in 2027?", "Gangaramaya Temple lists the Navam Maha Perahera for 19 and 20 February 2027."),
           ("When is the Galle Literary Festival in 2027?", "The organisers list 17 to 21 March 2027 at Galle Fort.")]
    body = f"""<section class="wrap plan">
{cr_html}
<h1>Sri Lanka festivals and events 2027</h1>
<p class="lead">Peraheras, poya days, festivals and wildlife seasons for 2027, month by month. Where the organiser has not announced dates yet, we say so and give our best estimate from past years.</p>
<nav class="jump" aria-label="Jump to month">{''.join(f'<a href="#{m.lower()}">{m}</a>' for m in months)}</nav>
{''.join(f'<h2 id="{m.lower()}">{m}</h2><div class="evs">' + ''.join(evcard(x) for x in EVENTS if x[0] == m) + '</div>' for m in months)}
<div class="cta"><strong>Plan the days off around them</strong><span>2027 has {n} long weekends. See trip ideas for each one and add them to your calendar.</span><a class="btn go" href="../long-weekends/">Long weekends 2027</a></div>
%%BOOK%%
<h2>Good manners at religious festivals</h2>
<p>Cover shoulders and knees, take off shoes and hats where asked, and do not walk in front of a procession. Ask before photographing people at prayer. Elephants in peraheras are working in noise and crowds, so keep well back and never use a flash.</p>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Holidays from {GAZETTE}. Navam Perahera dates from <a href="https://gangaramaya.com/" rel="noopener">Gangaramaya Temple</a>, literary festival dates from <a href="https://galleliteraryfestival.com/" rel="noopener">its organisers</a>, past Kandy dates from <a href="https://sridaladamaligawa.lk/kandy-esala-perahera/" rel="noopener">Sri Dalada Maligawa</a>. Checked {CHECKED}. Last updated %%UPDATED%%</p>
</section>"""
    img = by["HE-013"]["img"]
    write("events/index.html", layout("Sri Lanka Festivals and Events 2027: Month by Month", trim("Sri Lanka festival calendar 2027: Kandy Esala Perahera, Vesak, Poson, Navam Perahera, Thai Pongal and wildlife seasons, with dates and places."), "events/", body, 1, img, [cr_ld, faq_ld(faq)],
        card={"title": "Sri Lanka festivals and events 2027", "kicker": "Calendar", "sub": "Peraheras, poya days and seasons", "color": "#1a56a0", "icon": ""}, head=HEAD))
    g["LMK"]["events/"] = "events/index.html"; pages.append(("events/", img))

    # Short list for the "next long weekend" card in the map app: [slug, start, end, name, dates, photo]
    return [[w["slug"], w["start"], w["end"], w["name"], span(D(w["start"]), D(w["end"])), by[w["cover"]]["img"]] for w in WEEKENDS]
