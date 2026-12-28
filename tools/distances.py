"""Road distances between 17 towns, used on the road map, the tourist map and the road trip guide.
distances.json was measured once with the road graph in route_legs.py (OpenStreetMap roads): "A|B": [km, minutes without stops or heavy traffic]."""
import json, os
D = json.load(open(os.path.join(os.path.dirname(__file__), "distances.json")))
TOWNS = ["Colombo", "Airport", "Kandy", "Sigiriya", "Nuwara Eliya", "Ella", "Yala (Tissamaharama)", "Mirissa", "Galle", "Trincomalee", "Arugam Bay", "Anuradhapura", "Jaffna", "Ratnapura", "Polonnaruwa", "Udawalawe", "Tangalle"]
SHORT = {"Yala (Tissamaharama)": "Yala"}

def hours(m):
    q = max(1, round(m / 15)); h, r = divmod(q, 4)
    return ((str(h) if h else "") + ["", "¼", "½", "¾"][r]) + (" hour" if q <= 4 else " hours")
def km(a, b): return D[f"{a}|{b}"][0]
def trip(a, b): return f"{km(a, b)} km · {hours(D[f'{a}|{b}'][1])}"

def matrix(towns, caption="Distances between towns in kilometres"):
    head = "".join(f'<th scope="col">{SHORT.get(t, t)}</th>' for t in towns)
    rows = "".join(f'<tr><th scope="row">{SHORT.get(a, a)}</th>' + "".join("<td>–</td>" if a == b else f"<td>{km(a, b)}</td>" for b in towns) + "</tr>" for a in towns)
    return f'<div class="tblwrap"><table class="tbl"><caption>{caption}</caption><thead><tr><th scope="col">From / to</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'

PAIRS = [("Colombo", "Kandy"), ("Colombo", "Galle"), ("Colombo", "Sigiriya"), ("Colombo", "Nuwara Eliya"), ("Colombo", "Ella"), ("Colombo", "Mirissa"), ("Colombo", "Trincomalee"), ("Colombo", "Jaffna"), ("Airport", "Sigiriya"), ("Airport", "Kandy"),
         ("Kandy", "Sigiriya"), ("Kandy", "Nuwara Eliya"), ("Kandy", "Ella"), ("Sigiriya", "Trincomalee"), ("Sigiriya", "Anuradhapura"), ("Nuwara Eliya", "Ella"), ("Ella", "Yala (Tissamaharama)"), ("Ella", "Mirissa"), ("Ella", "Arugam Bay"), ("Mirissa", "Galle")]
def pairs(caption="Popular drives with distance and time"):
    return f'<div class="tblwrap"><table class="tbl"><caption>{caption}</caption><thead><tr><th scope="col">From</th><th scope="col">To</th><th scope="col">Distance</th><th scope="col">Driving time</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{SHORT.get(b, b)}</td><td>{km(a, b)} km</td><td>{hours(D[f'{a}|{b}'][1])}</td></tr>" for a, b in PAIRS) + "</tbody></table></div>"
NOTE = '<p class="small">Measured on December 2026 OpenStreetMap roads, on the usual quick route. Driving times leave out stops and heavy traffic, so allow a quarter more.</p>'
