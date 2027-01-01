"""One yellow box with hotels (Stay22) and tours (Viator) together, for pages that do not have a box of their own (Janith, 2027-01-01).
A page template holds the marker %%BOOK%% where the box belongs. layout() in build_pages.py fills it in with fill(path, body).
PAGES says which towns and tours each page gets. Months, towns and weather pages follow the rules in pick().
Left out on purpose: the home page, legal pages, forms, menus and lists, printable maps, the pages of single stays (they have their own hotel button)
and pages that are hidden from Google."""
from html import escape as e
import hotel_blocks, tour_blocks
from months_data import MONTHS, VERDICT
from title_case import title

MARK = "%%BOOK%%"
MN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
def in_season(t, month):
    """False for a tour at sea outside its season. month = 1 to 12."""
    if not t["season"]: return True
    a, b = (MN.index(x) + 1 for x in t["season"].split(" to "))
    return a <= month <= b if a <= b else month >= a or month <= b

def box(name, towns, tours, campaign, up="../"):
    """towns = names. tours = product codes. One note covers both companies."""
    if not towns and not tours: return ""
    campaign = campaign[:60]; T = [tour_blocks.CODE[c] for c in tours]
    what = "Hotels and tours" if towns and T else "Hotels" if towns else "Tours"
    H = "".join(f'<li><a class="tour" {hotel_blocks.attrs(hotel_blocks.hotels(campaign, address=f"{t}, Sri Lanka"), "box")}><span class="tx"><b>Hotels in {e(t)}</b><small>Pick your dates to see prices</small></span><span class="tgo">See Prices</span></a></li>' for t in towns)
    who = " and ".join(x for x, y in ((f'Stay22 (<a href="{up}terms.html#hotels">hotels</a>)', towns), (f'Viator (<a href="{up}terms.html#tours">tours</a>)', T)) if y)
    return (f'<section class="tourbox bookbox" id="book-trip"><h2>{e(what)} {e(name)}</h2><p class="affnote">Affiliate links through {who}: if you book, we may earn a commission, at no extra cost to you.</p>'
            + (f'<div class="hotelbox"><ul class="tours n1">{H}</ul></div>' if H else "") + (tour_blocks.rows(T, campaign) if T else "")
            + (f'<p class="affnote">We have not taken these tours ourselves. Read the recent reviews and the cancellation terms before you pay. Photos: the tour operators, through Viator.</p>' if T else "") + '</section>')

# path -> (words after "Hotels and tours", towns, tours)
PAGES = {
 "events/": ("for the festivals", ["Kandy", "Colombo", "Anuradhapura", "Galle"], ["108917P220", "180602P2", "5597366P4", "323105P2"]),
 "budget/": ("for your budget", ["Colombo", "Kandy", "Ella", "Mirissa"], ["180602P2", "108917P220", "337947P1", "420368P1"]),
 "ticket-prices/": ("near these places", ["Sigiriya", "Kandy", "Anuradhapura", "Tissamaharama"], ["16052P188", "5597366P4", "86951P2", "72105P1"]),
 "buses/": ("where the buses go", ["Kandy", "Galle", "Nuwara Eliya", "Jaffna"], ["108917P220", "366731P6", "465801P1"]),
 "trains/": ("along the railway", ["Galle", "Ella", "Anuradhapura", "Jaffna", "Trincomalee", "Nuwara Eliya"], ["5527354P1", "5597366P4", "465801P1"]),
 "trains/colombo-to-galle-and-matara.html": ("in Galle and Matara", ["Galle", "Matara"], ["8037P1", "420368P1", "345879P4"]),
 "trains/colombo-to-kandy.html": ("in Kandy", ["Kandy"], ["108917P220", "367462P1", "232261P2"]),
 "trains/nanu-oya-to-ella.html": ("in Nuwara Eliya and Ella", ["Nuwara Eliya", "Ella"], ["72105P1", "366731P6", "5527354P1"]),
 "trains/colombo-to-anuradhapura.html": ("in Anuradhapura", ["Anuradhapura"], ["5597366P4", "227066P136"]),
 "trains/colombo-to-jaffna.html": ("in Jaffna", ["Jaffna"], ["465801P1"]),
 "trains/colombo-to-trincomalee.html": ("in Trincomalee", ["Trincomalee", "Nilaveli"], ["124100P31", "145088P4"]),
 "trains/colombo-to-polonnaruwa-and-batticaloa.html": ("in Polonnaruwa and Batticaloa", ["Polonnaruwa", "Batticaloa"], ["323105P4", "323105P2"]),
 "stays/": ("in popular towns", ["Colombo", "Kandy", "Ella", "Galle", "Mirissa", "Sigiriya"], []),
 # Districts without a town guide (town guides have a hotel map and tours already)
 "explore/ampara-district.html": ("in Arugam Bay", ["Arugam Bay"], ["143576P2", "143576P3"]),
 "explore/gampaha-district.html": ("in Negombo", ["Negombo"], ["5589405P6"]),
 "explore/kegalle-district.html": ("in Kitulgala and Kegalle", ["Kitulgala", "Kegalle"], ["135461P7"]),
 "explore/puttalam-district.html": ("in Kalpitiya and Wilpattu", ["Kalpitiya", "Puttalam"], ["227066P136"]),
 "explore/monaragala-district.html": ("in Monaragala District", ["Wellawaya", "Kataragama"], ["86951P2"]),
 "explore/kilinochchi-district.html": ("in Kilinochchi", ["Kilinochchi"], []),
 "explore/mannar-district.html": ("in Mannar", ["Mannar"], []),
 "explore/vavuniya-district.html": ("in Vavuniya", ["Vavuniya"], []),
 # Categories
 "explore/waterfalls.html": ("near the waterfalls", ["Ella", "Nuwara Eliya", "Haputale", "Kitulgala"], ["135461P7", "5527354P1", "72105P1"]),
 "explore/beaches.html": ("by the beach", ["Mirissa", "Unawatuna", "Arugam Bay", "Nilaveli"], ["345879P4", "420368P1", "124100P31", "143576P2"]),
 "explore/heritage.html": ("near the old cities", ["Sigiriya", "Anuradhapura", "Polonnaruwa", "Kandy"], ["5597366P4", "323105P4", "16052P188", "108917P220"]),
 "explore/wildlife.html": ("for a safari", ["Tissamaharama", "Udawalawe", "Habarana", "Arugam Bay"], ["86951P2", "337947P1", "323105P2", "143576P3"]),
 "explore/hikes-and-viewpoints.html": ("for hikers", ["Ella", "Nuwara Eliya", "Kandy", "Haputale"], ["72105P1", "5570430P1", "232261P2"]),
 "explore/lakes-rivers-and-springs.html": ("by the water", ["Kandy", "Nuwara Eliya", "Kitulgala", "Bentota"], ["92122P70", "135461P7"]),
 "explore/camping.html": ("near the camping spots", ["Ella", "Haputale", "Kandy", "Kitulgala"], ["5570430P1", "135461P7", "72105P1"]),
 # Things to do: the tours are higher up on these pages already
 "experiences/surfing-lessons.html": ("near the surf", ["Weligama", "Hiriketiya", "Arugam Bay"], []),
 "experiences/scuba-diving.html": ("near the dive centres", ["Unawatuna", "Nilaveli", "Hikkaduwa"], []),
 "experiences/snorkelling.html": ("near the reefs", ["Nilaveli", "Hikkaduwa", "Unawatuna"], []),
 "experiences/whale-watching.html": ("near the boats", ["Mirissa", "Trincomalee", "Kalpitiya"], []),
 "experiences/wildlife-safaris.html": ("near the parks", ["Tissamaharama", "Udawalawe", "Habarana", "Anuradhapura"], []),
 "experiences/cooking-classes.html": ("near the classes", ["Ella", "Unawatuna", "Kandy", "Sigiriya"], []),
 "experiences/village-experiences.html": ("near the villages", ["Habarana", "Sigiriya"], []),
 "experiences/tea-factory-tours.html": ("in tea country", ["Nuwara Eliya", "Ella", "Hatton", "Haputale"], []),
 "experiences/cycling-and-trekking.html": ("for walkers and cyclists", ["Ella", "Kandy", "Sigiriya", "Nuwara Eliya"], []),
 "experiences/cultural-shows.html": ("near the shows", ["Kandy", "Habarana"], []),
}
# Travel guides. Those in tours_data.GUIDES have a tour box already, so they get hotels only.
GUIDES = {
 "things-to-do-in-ella": ("in Ella", ["Ella"], []),
 "things-to-do-in-mirissa": ("in Mirissa and Weligama", ["Mirissa", "Weligama"], []),
 "places-to-visit-in-sigiriya-and-dambulla": ("in Sigiriya and Dambulla", ["Sigiriya", "Dambulla"], []),
 "cultural-triangle-sri-lanka-guide": ("in the Cultural Triangle", ["Sigiriya", "Anuradhapura", "Polonnaruwa", "Kandy"], []),
 "sri-lanka-national-parks-and-wildlife": ("near the parks", ["Tissamaharama", "Udawalawe", "Habarana", "Anuradhapura"], []),
 "hiking-places-near-kandy": ("in Kandy", ["Kandy"], []),
 "best-beaches-in-sri-lanka-by-season": ("by the beach", ["Mirissa", "Unawatuna", "Arugam Bay", "Nilaveli"], []),
 "horton-plains-worlds-end-guide": ("near Horton Plains", ["Nuwara Eliya", "Haputale"], ["72105P1", "366731P6"]),
 "camping-in-sri-lanka": ("for campers", ["Ella", "Haputale", "Kitulgala", "Udawalawe"], ["5570430P1", "337947P1", "135461P7"]),
 "best-places-for-couples-in-sri-lanka": ("for two", ["Ella", "Mirissa", "Nuwara Eliya", "Bentota"], ["420368P1", "5527354P1", "92122P70"]),
 "best-places-for-families-in-sri-lanka": ("for families", ["Kandy", "Sigiriya", "Negombo", "Bentota"], ["323105P2", "16052P188", "108917P220", "92122P70"]),
 "best-places-for-solo-travellers-in-sri-lanka": ("for solo travellers", ["Ella", "Kandy", "Mirissa", "Arugam Bay"], ["5527354P1", "345879P4", "180602P2"]),
 "hidden-places-in-kandy": ("in Kandy", ["Kandy"], ["367462P1", "232261P2", "108917P220"]),
 "hidden-places-in-ella": ("in Ella", ["Ella"], ["5527354P1", "234013P1"]),
 "hidden-places-in-sri-lanka": ("off the main road", ["Jaffna", "Kalpitiya", "Haputale", "Arugam Bay"], ["465801P1", "5570430P1", "143576P3"]),
 "hidden-beaches-in-sri-lanka": ("by the beach", ["Tangalle", "Weligama", "Nilaveli", "Arugam Bay"], ["345879P4", "145088P4", "143576P2"]),
 "hidden-waterfalls-in-sri-lanka": ("near the waterfalls", ["Ella", "Nuwara Eliya", "Haputale", "Kitulgala"], ["135461P7", "72105P1"]),
 "tallest-waterfalls-in-sri-lanka": ("near the waterfalls", ["Haputale", "Ella", "Nuwara Eliya"], ["366731P6", "5527354P1"]),
 "waterfalls-near-ella": ("in Ella", ["Ella"], ["5527354P1", "234013P1"]),
 "waterfalls-near-nuwara-eliya": ("in Nuwara Eliya", ["Nuwara Eliya"], ["366731P6", "72105P1"]),
 "waterfalls-near-badulla": ("in Badulla and Ella", ["Badulla", "Ella"], ["234013P1", "5527354P1"]),
 "waterfalls-near-colombo": ("in Colombo and Kitulgala", ["Colombo", "Kitulgala"], ["135461P7", "180602P2"]),
 "natural-pools-in-sri-lanka": ("near the pools", ["Ella", "Kitulgala", "Kandy"], ["135461P7", "5570430P1"]),
 "kandy-to-ella-train": ("along the hill line", ["Kandy", "Nuwara Eliya", "Ella"], ["108917P220", "366731P6", "5527354P1"]),
 "viewpoints-in-sri-lanka": ("near the viewpoints", ["Ella", "Haputale", "Nuwara Eliya", "Sigiriya"], ["72105P1", "5570430P1"]),
 "best-hikes-and-viewpoints-in-sri-lanka": ("for hikers", ["Ella", "Nuwara Eliya", "Kandy", "Hatton"], ["72105P1", "5570430P1", "232261P2"]),
 "places-to-visit-near-colombo": ("in Colombo and Negombo", ["Colombo", "Negombo"], ["180602P2", "479548P3", "5589405P6"]),
 "best-restaurants-in-colombo": ("in Colombo", ["Colombo"], ["479548P3", "180602P2"]),
 "best-beaches-for-swimming-in-sri-lanka": ("by the beach", ["Unawatuna", "Mirissa", "Pasikudah", "Nilaveli"], ["180321P3", "124100P31", "345879P4"]),
 "jaffna-delft-island-and-the-north": ("in Jaffna", ["Jaffna"], ["465801P1"]),
 "places-to-visit-in-sri-lanka": ("for your trip", ["Colombo", "Kandy", "Ella", "Sigiriya", "Galle", "Mirissa"], ["180602P2", "108917P220", "86951P2", "420368P1"]),
 "sri-lanka-road-trip-itinerary": ("for your trip", ["Kandy", "Ella", "Sigiriya", "Galle"], ["323105P2", "337947P1", "8037P1"]),
 "best-time-to-visit-sri-lanka": ("for every season", ["Mirissa", "Ella", "Sigiriya", "Trincomalee"], ["420368P1", "5527354P1", "323105P2", "124100P31"]),
}
NO_GUIDE = {"sri-lanka-travel-mistakes-to-avoid", "hidden-places-waiting-for-a-first-photo"}   # advice and a call for photos: nothing to book

# Months: towns and tours of each region, in the order of VERDICT (south-west, hills, dry zone, east)
REGION = [(["Galle", "Mirissa"], ["420368P1", "345879P4"]), (["Ella", "Nuwara Eliya"], ["5527354P1", "366731P6"]),
          (["Sigiriya", "Anuradhapura"], ["323105P2", "5597366P4"]), (["Trincomalee", "Arugam Bay"], ["124100P31", "143576P2"])]
def for_month(n):
    """The regions that are good that month, best first. In a poor month, the least bad ones."""
    v = VERDICT[n]; ok = sorted((j for j in range(4) if v[j] >= min(3, max(v))), key=lambda j: -v[j])
    mix = lambda k: [REGION[j][k][i] for i in range(2) for j in ok if k == 0 or in_season(tour_blocks.CODE[REGION[j][1][i]], n)][:4]
    return f"for {MN[n - 1]}", mix(0), mix(1)

AT = {}   # town -> (lat, lon, slug), set by build_pages.py
KM = None
def tours_near(lat, lon, limit=3, far=25):
    L = sorted(((KM(lat, lon, *t["ll"]), t) for t in tour_blocks.T if "course" not in t["title"]), key=lambda x: x[0])
    return [t["code"] for t in tour_blocks.vary([t for d, t in L if d <= far], limit)]

def pick(path):
    if path in PAGES: return PAGES[path]
    d, _, f = path.partition("/"); s = f.removesuffix(".html")
    if d == "blog": return GUIDES[s]
    if d == "months": return for_month([m["name"].lower() for m in MONTHS].index(s) + 1)
    if d in ("weather", "stays"):
        town, (la, lo, _) = next((t, x) for t, x in AT.items() if x[2] == s)
        return f"in {town}" if d == "weather" else f"around {town}", [town] if d == "weather" else [], tours_near(la, lo)   # stays/ has the hotel map

def fill(path, body, hidden=False):
    if MARK not in body: return body
    s = path.partition("/")[2].removesuffix(".html")
    html = "" if hidden or path.startswith("blog/") and s in NO_GUIDE else box(*pick(path), campaign="box-" + path.removesuffix(".html").strip("/").replace("/", "-"))
    return body.replace(MARK, html)
