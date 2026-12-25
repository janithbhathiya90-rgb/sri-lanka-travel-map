"""Prices for the travel budget calculator (budget/index.html). Edit here, then run tools/build_pages.py.
All prices are in LKR unless the key ends in "usd". assets/budget.js uses the same numbers and the same
sums as total() below; tools/test_budget.js checks that the two agree."""
import math

CHECKED = "25 December 2026"
USD = 333  # LKR per US dollar on 25 December 2026

# rate = per room per night (two people share), or per person when per="bed"
STAY = [
    dict(k="free", name="Family or friends", note="No room cost", rate=0, per="room"),
    dict(k="hostel", name="Hostel bed", note="Shared dorm", rate=3000, per="bed"),
    dict(k="guest", name="Guesthouse", note="Simple double room", rate=8000, per="room"),
    dict(k="mid", name="Mid-range hotel", note="About 3 stars", rate=19000, per="room"),
    dict(k="comfort", name="Comfort hotel", note="About 4 stars", rate=35000, per="room"),
    dict(k="lux", name="Luxury", note="5 stars and boutique", rate=70000, per="room"),
]
# per person per day
FOOD = [
    dict(k="low", name="Local kades", note="Rice packets, kottu, short eats", rate=1800),
    dict(k="mid", name="A mix", note="Local places and some restaurants", rate=4000),
    dict(k="high", name="Restaurants", note="Hotel meals and cafes", rate=9000),
]
# pp_km: per person per km. veh_km / veh_day: per vehicle. seats: people per vehicle.
# tuk: short tuk-tuk hops per day, per 3 people. free_km / over_km: hire cars charge past a daily limit.
MOVE = [
    dict(k="bus", name="Bus and train", note="Normal bus, 2nd or 3rd class train", pp_km=5, tuk=600),
    dict(k="ac", name="AC bus and reserved train", note="More comfortable seats", pp_km=10, tuk=600),
    dict(k="bike", name="Own motorbike", note="Fuel only, 2 per bike", veh_km=10, seats=2),
    dict(k="own", name="Own car", note="Fuel, parking and tolls", veh_km=33, veh_day=500, seats=4),
    dict(k="rent", name="Rented car", note="You drive, fuel included", veh_km=33, veh_day=8500, seats=4, free_km=80, over_km=75),
    dict(k="driver", name="Car or van with driver", note="Fuel and driver included", veh_day=22000, seats=3, big_day=33000, big_seats=8),
]
PACE = [
    dict(k="near", name="One area", note="About 40 km a day", km=40),
    dict(k="some", name="A few places", note="About 80 km a day", km=80),
    dict(k="round", name="Round the island", note="About 130 km a day", km=130),
]
# ln: shown instead of a price where no local price is published (counted as 0, never guessed).
# Fees should match tools/fees.py. l / f: per person, Sri Lankan / foreign adult. lg / fg: shared by the group, for each jeep of 6.
def _park(jeep, veh=300):  # DWC ticket + service charge + vehicle fee + 18% VAT, plus the jeep
    return dict(l=round(150*1.18), f=round(25*USD*1.18, -2), lg=round((400+veh)*1.18)+jeep, fg=round((10*USD+veh)*1.18, -2)+jeep)
NOPUB = "Local price not published"
ACTS = [
    dict(k="sigiriya", name="Sigiriya Rock Fortress", id="HE-001", l=120, f=35*USD),
    dict(k="pidurangala", name="Pidurangala Rock", id="H-020", l=0, ln=NOPUB, f=1000),
    dict(k="dambulla", name="Dambulla Cave Temple", id="HE-012", l=0, ln=NOPUB, f=3000),
    dict(k="polonnaruwa", name="Polonnaruwa Ancient City", id="HE-010", l=0, ln=NOPUB, f=30*USD),
    dict(k="anuradhapura", name="Anuradhapura Sacred City", id="HE-002", l=0, f=30*USD),
    dict(k="tooth", name="Temple of the Tooth, Kandy", id="HE-013", l=0, f=3000),
    dict(k="horton", name="Horton Plains and World's End", id="WL-014", **_park(0, 150)),
    dict(k="yala", name="Yala half-day safari", id="WL-001", **_park(21500)),
    dict(k="udawalawe", name="Udawalawe half-day safari", id="WL-002", **_park(15000)),
    dict(k="whales", name="Whale watching, Mirissa", id="WL-026", l=16000, f=16000),
    dict(k="surf", name="Surf lesson, Weligama", id="WS-002", l=6000, f=6000),
    dict(k="raft", name="White-water rafting, Kitulgala", id="WS-008", l=3000, f=22*USD),
]
DATA = dict(usd=USD, stay=STAY, food=FOOD, move=MOVE, pace=PACE, acts=ACTS)

def _get(L, k): return next(x for x in L if x["k"] == k)

def total(who, days, people, stay, food, move, pace, acts=()):
    """Same sums as calc() in assets/budget.js. Returns group costs in LKR."""
    s, f, m, km = _get(STAY, stay), _get(FOOD, food), _get(MOVE, move), _get(PACE, pace)["km"]*days
    up = lambda a, b: math.ceil(a/b)
    st = s["rate"]*(days-1)*(people if s["per"] == "bed" else up(people, 2))
    if m["k"] == "driver":
        tr = days*(m["veh_day"] if people <= m["seats"] else m["big_day"]*up(people, m["big_seats"]))
    elif "pp_km" in m:
        tr = m["pp_km"]*km*people + m["tuk"]*days*up(people, 3)
    else:
        v = up(people, m["seats"])
        tr = v*(m["veh_km"]*km + m.get("veh_day", 0)*days + max(0, km-m.get("free_km", 0)*days)*m.get("over_km", 0))
    a = "l" if who == "lk" else "f"
    ac = sum(x[a]*people + x.get(a+"g", 0)*up(people, 6) for x in ACTS if x["k"] in acts)
    r = dict(stay=st, food=f["rate"]*people*days, move=tr, acts=ac)
    r["total"] = sum(r.values()); r["pp"] = r["total"]/people
    return r
