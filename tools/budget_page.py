"""Builds the travel budget calculator page. Prices live in tools/budget_data.py."""
import html, json, hashlib
from budget_data import DATA, STAY, FOOD, MOVE, PACE, ACTS, USD, CHECKED, total
e = html.escape
rs = lambda n: f"Rs {round(n):,}"
r100 = lambda n: f"Rs {round(n/100)*100:,}"
usd = lambda n: f"${round(n/USD):,}"

ver = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
HEAD = f'<link rel="stylesheet" href="../assets/budget.css?v={ver("assets/budget.css")}">\n'

EXAMPLES = [
    ("Weekend for two by bus, guesthouse", "Sri Lankan", ("lk", 2, 2, "guest", "low", "bus", "some", ["tooth"])),
    ("3 days for four in your own car, guesthouse", "Sri Lankan", ("lk", 3, 4, "guest", "mid", "own", "some", ["horton"])),
    ("5 days for four in your own car, mid-range hotel", "Sri Lankan", ("lk", 5, 4, "mid", "mid", "own", "some", ["sigiriya", "tooth", "udawalawe"])),
    ("7 days for two by bus and train, guesthouse", "Foreign", ("fx", 7, 2, "guest", "low", "bus", "some", ["sigiriya", "tooth", "udawalawe"])),
    ("10 days for two by AC bus and train, mid-range hotel", "Foreign", ("fx", 10, 2, "mid", "mid", "ac", "some", ["sigiriya", "tooth", "dambulla", "yala"])),
    ("14 days for two with a driver, comfort hotel", "Foreign", ("fx", 14, 2, "comfort", "high", "driver", "some", ["sigiriya", "polonnaruwa", "tooth", "horton", "yala", "whales"])),
]

def opts(name, L, on, two=False):
    return f'<div class="bopts{" two" if two else ""}">' + "".join(
        f'<label class="bopt"><input type="radio" name="{name}" value="{x["k"]}"{" checked" if x["k"]==on else ""}><span><b>{e(x["name"])}</b><small>{e(x["note"])}</small></span></label>' for x in L) + "</div>"

def stepper(name, label, v, mx):
    return (f'<div class="bnum"><label for="f-{name}">{label}</label><div class="bstep"><button type="button" data-step="-1" data-for="{name}" aria-label="Fewer {name}">−</button>'
            f'<input id="f-{name}" name="{name}" type="number" inputmode="numeric" min="1" max="{mx}" value="{v}"><button type="button" data-step="1" data-for="{name}" aria-label="More {name}">+</button></div></div>')

def move_price(m):
    if m["k"] == "driver": return f'{rs(m["veh_day"])} a day for a car (up to {m["seats"]} people), {rs(m["big_day"])} for a van (up to {m["big_seats"]})'
    if "pp_km" in m: return f'{rs(m["pp_km"])} per person per km, plus {rs(m["tuk"])} a day for short tuk-tuk rides'
    t = f'{rs(m["veh_km"])} per km for fuel'
    if m["k"] == "rent": return f'{rs(m["veh_day"])} a day, {t}, and {rs(m["over_km"])} for each km over {m["free_km"]} a day'
    return t + (f', plus {rs(m["veh_day"])} a day for parking and tolls' if m.get("veh_day") else "")

def act_price(x, a):
    if a == "l" and x.get("ln"): return x["ln"]
    g = x.get(a+"g")
    t = r100(x[a]) if x[a] >= 1000 else rs(x[a]) if x[a] else "Free"
    return t + (f' + {r100(g)} {"per jeep" if "safari" in x["name"] else "per group"}' if g else "")

def faq():
    w = total(*EXAMPLES[0][2]); c = total(*EXAMPLES[4][2]); b = total(*EXAMPLES[3][2])
    return [
        ("How much does a trip in Sri Lanka cost per day?",
         f"A Sri Lankan couple on a two-day trip by bus, staying in a guesthouse and eating at local places, needs about {r100(w['pp'])} each for the whole trip. A foreign couple spending seven days the same way, with Sigiriya, the Temple of the Tooth and one safari, needs about {r100(b['pp']/7)} ({usd(b['pp']/7)}) each per day. Hotels and a private driver raise that quickly."),
        ("How much money do I need for 10 days in Sri Lanka?",
         f"For two foreign visitors in mid-range hotels, travelling by air-conditioned bus and reserved train, with Sigiriya, Dambulla, the Temple of the Tooth and a Yala safari, our estimate is about {r100(c['pp'])} ({usd(c['pp'])}) per person, without flights or visa."),
        ("Why do foreigners pay more for some activities?",
         "Sri Lanka's main heritage sites and national parks have separate ticket prices for Sri Lankan citizens and foreign visitors. Sri Lankans need to show a national identity card. Visitors from SAARC countries often pay less than the full foreign price."),
        ("What is not included in the estimate?",
         "International flights, visas, travel insurance, alcohol and shopping are not included. Use the \"Other spending\" box to add them. Prices also rise in peak season, on long weekends and around the April new year."),
        ("What is the cheapest way to travel around Sri Lanka?",
         "Normal buses and unreserved trains are the cheapest. A motorbike or a full car of your own can cost even less per person if you count fuel only."),
    ]

def body(P_by, up="../"):
    link = lambda x: f'<a href="{up}place/{P_by[x["id"]]["slug"]}.html">{e(x["name"])}</a>' if x["id"] in P_by else e(x["name"])
    ex = "".join(f'<tr><td>{e(n)}</td><td>{w}</td><td>{r100(t["pp"])} ({usd(t["pp"])})</td><td>{r100(t["total"])}</td></tr>' for n, w, a in EXAMPLES for t in [total(*a)])
    rate = lambda x: "Free" if not x["rate"] else f'{rs(x["rate"])} per {"bed" if x["per"]=="bed" else "room"} per night'
    row = lambda k, l: f'<div class="brow" id="row-{k}"><p><span>{l}</span><span id="v-{k}"></span></p><small id="n-{k}"></small><span class="bmeter"><i id="m-{k}"></i></span></div>'
    guest, mix = next(x for x in STAY if x["k"] == "guest"), next(x for x in FOOD if x["k"] == "mid")
    return f"""<h1>Sri Lanka travel budget calculator</h1>
<p class="lead">Choose your days, travellers and travel style to see what your trip could cost per person.</p>
<noscript><p class="note">The calculator needs JavaScript. The example budgets and prices below work without it.</p></noscript>
<div class="bgrid"><form id="bform" autocomplete="off">
<div class="bnums">{stepper("days","Days",3,60)}{stepper("people","Travellers",2,30)}</div>
<fieldset><legend>Ticket prices for</legend>{opts("who",[dict(k="lk",name="Sri Lankans",note="Local ticket prices"),dict(k="fx",name="Foreign visitors",note="Foreign ticket prices")],"lk",True)}</fieldset>
<fieldset><legend>Where will you stay?</legend>{opts("stay",STAY,"guest")}
<label class="bown" id="raterow"><span id="ratelab">Price per room, per night (Rs)</span><input name="rate" type="number" inputmode="numeric" min="0" max="1000000" value="{guest["rate"]}"></label></fieldset>
<fieldset><legend>What will you eat?</legend>{opts("food",FOOD,"mid")}
<label class="bown"><span>Food per person, per day (Rs)</span><input name="meal" type="number" inputmode="numeric" min="0" max="100000" value="{mix["rate"]}"></label></fieldset>
<fieldset><legend>How will you travel?</legend>{opts("move",MOVE,"bus")}</fieldset>
<fieldset><legend>How far will you go?</legend>{opts("pace",PACE,"some")}</fieldset>
<fieldset><legend>Which activities?</legend>{"".join(f'<label class="bact"><input type="checkbox" name="acts" value="{x["k"]}"><span>{e(x["name"])}</span><small id="p-{x["k"]}">{act_price(x,"l")}</small></label>' for x in ACTS)}
<p class="small">Most beaches, waterfalls and hikes are free or have a small fee.</p>
<label class="bown"><span>Other spending per person, whole trip (Rs)</span><input name="extra" type="number" inputmode="numeric" min="0" max="10000000" placeholder="0"></label></fieldset>
</form>
<section class="bres" id="bres" aria-label="Your estimate"><div class="bhead"><h2>Your estimate</h2><div class="bcur" role="group" aria-label="Currency"><button type="button" value="LKR" aria-pressed="true">LKR</button><button type="button" value="USD" aria-pressed="false">USD</button></div></div>
<p class="bpp"><span id="rpp"></span> <small>per person</small></p><p class="brange" id="rrange"></p>
{row("stay","Accommodation")}{row("food","Food")}{row("move","Transport")}{row("acts","Activities")}{row("extra","Other spending")}
<p class="btot"><span>Total <span id="rfor"></span></span><b id="rtot"></b></p>
<button class="btn go" type="button" id="bshare">Share this budget</button></section></div>
<div class="bbar" id="bbar"><span><b id="bpp"></b><br>per person</span><a class="btn go" href="#bres">Breakdown</a></div>
<script type="application/json" id="bdata">{json.dumps(DATA, ensure_ascii=False).replace("<", chr(92)+"u003c")}</script>
<script defer src="{up}assets/budget.js?v={ver('assets/budget.js')}"></script>
<h2>Example Sri Lanka trip budgets</h2>
<div class="tblwrap"><table class="tbl"><thead><tr><th>Trip</th><th>Ticket prices</th><th>Per person</th><th>Whole group</th></tr></thead><tbody>{ex}</tbody></table></div>
%%BOOK%%
<h2>Prices behind the calculator</h2>
<p>These are typical prices, last checked on {CHECKED}, at about Rs {USD} to one US dollar. Real prices change with the season, the town and how early you book, so allow 20 to 25 percent either way.</p>
<div class="tblwrap"><table class="tbl"><caption>Accommodation, food and transport</caption><tbody>
{"".join(f'<tr><td>{e(x["name"])}</td><td>{rate(x)}</td></tr>' for x in STAY[1:])}{"".join(f'<tr><td>Food: {e(x["name"][0].lower()+x["name"][1:])}</td><td>{rs(x["rate"])} per person per day</td></tr>' for x in FOOD)}{"".join(f'<tr><td>{e(m["name"])}</td><td>{move_price(m)}</td></tr>' for m in MOVE)}</tbody></table></div>
<div class="tblwrap"><table class="tbl"><caption>Activities, per adult</caption><thead><tr><th>Activity</th><th>Sri Lankan</th><th>Foreign visitor</th></tr></thead><tbody>
{"".join(f'<tr><td>{link(x)}</td><td>{act_price(x,"l")}</td><td>{act_price(x,"f")}</td></tr>' for x in ACTS)}</tbody></table></div>
<p class="small">Two people share a room, up to six share a safari jeep, and a day trip has no nights. Bus fares follow the National Transport Commission fares of 6 July 2026, and fuel is based on Petrol 92 at Rs 394 a litre. Room prices are typical online rates in Kandy, Ella, Nuwara Eliya, Sigiriya and Mirissa. No trains were reaching Kandy when we checked, so plan on a bus for that part. Where a local ticket price is not published, the calculator leaves it out, so carry a little extra. Whale watching boats rarely publish a local price, so ask for one when you book.</p>"""
