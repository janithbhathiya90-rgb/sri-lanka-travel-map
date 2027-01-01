"""Bookable tours on Viator, shown on the /experiences/ pages (affiliate links: we earn a commission on bookings).

One list per activity slug: (our own title, place, time, path on viator.com). Seen on viator.com on CHECKED.
Write titles in our own words. Do not copy Viator's photos, prices, ratings or reviews here: they change, and need their API.
Never change or remove pid, mcid or medium in link(): without them bookings are not credited. `campaign` is ours, and shows in Viator's reports.
Leave out tours that break the advice on our pages, such as swimming with whales, or feeding or chasing animals."""
CHECKED = "2027-01-01"
PID, MCID = "P00340562", "42383"

def link(path, campaign):
    return f"https://www.viator.com{path}?pid={PID}&mcid={MCID}&medium=link&campaign={campaign}"

ALL_TOURS = "/Sri-Lanka/d19-ttd"
TOURS = {
 "surfing-lessons": [
  ("Private surf lesson with an instructor", "Weligama", "2 hours", "/tours/Galle/Surf-and-Stay-Private-surf-Lessons-in-weligama-Sri-Lanka/d22288-345879P4"),
  ("Surf school lesson on the bay", "Weligama", "1.5 hours", "/tours/Galle/Ride-a-Wave-Surf-School/d22288-411209P1"),
  ("Private lesson or surf guiding", "Weligama", "1.5 hours", "/tours/Galle/Surf-with-Apple/d22288-5508206P1"),
  ("Beginner surf lesson", "Arugam Bay", "1.5 hours", "/tours/Sri-Lanka/Arugambay-Surf-Tours-5-Days/d19-143576P2")],
 "scuba-diving": [
  ("First scuba dive for beginners", "Unawatuna", "3 hours", "/tours/Galle/Discover-SCUBA-Diving-in-Beautiful-Unawatuna-Bay/d22288-180321P3"),
  ("Dive trip from Unawatuna", "Unawatuna", "4 hours", "/tours/Galle/Scuba-Diving-at-Unawatuna/d22288-139033P1"),
  ("PADI Open Water course", "Nilaveli", "4 days", "/tours/Sri-Lanka/PADI-OPEN-WATER-DIVER-COURSE/d19-124100P12")],
 "snorkelling": [
  ("Boat trip to Pigeon Island", "Nilaveli", "3 hours", "/tours/Sri-Lanka/Snorkeling-Trip-to-Pigeon-Island/d19-124100P31"),
  ("Pigeon Island from Uppuveli beach", "Trincomalee", "3 to 4 hours", "/tours/Sri-Lanka/Pigeon-Island-Snorkeling-Tour-Start-from-Uppuveli-Beach/d19-145088P4")],
 "whale-watching": [
  ("Morning whale and dolphin trip", "Mirissa", "5 hours", "/tours/Galle/Whales-and-Dolphins-Watching-Tour-in-Mirissa-Luxury-Cruiser/d22288-420368P1"),
  ("Whale trip on a larger boat", "Mirissa", "4 hours", "/tours/Galle/Whale-Watching-Mirissa-Boat-Tour/d22288-117305P1")],
 "wildlife-safaris": [
  ("Private jeep safari", "Udawalawe", "4 to 5 hours", "/tours/Udawalawa/Udawalawe-National-Park/d50718-337947P1"),
  ("Jeep safari, half or full day", "Yala", "4 to 14 hours", "/tours/Yala-National-Park/Private-Tour-Yala-National-Park-Safari/d24382-86951P2"),
  ("Jeep safari with park tickets", "Wilpattu", "4 to 12 hours", "/tours/Wilpattu-National-Park/Wilpattu-National-Park-Safari-Jeep-with-Tickets/d52062-227066P136"),
  ("Elephant safari in the park that is open", "Minneriya or Kaudulla", "3 to 4 hours", "/tours/Sigiriya/Elephant-Safari-In-Minneriya-National-Park/d25903-323105P2"),
  ("Half-day jeep safari", "Kumana", "4 to 6 hours", "/tours/Sri-Lanka/Kumana-National-Park-Night-Camping-2-days-1-Night/d19-143576P3")],
 "cooking-classes": [
  ("Cooking class in town", "Ella", "2 hours", "/tours/Ella/Ella-Sri-Lanka-Cooking-Class/d60470-5527354P1"),
  ("Cooking class in a family restaurant", "Unawatuna", "3 hours", "/tours/Galle/cooking-class/d22288-139611P1"),
  ("Private cooking class with transfers", "Kandy", "3 hours", "/tours/Kandy/Private-Traditional-Sri-Lankan-Cooking-Class-in-Kandy-with-Hotel-Transfers/d22283-367462P1"),
  ("Cooking class in a home kitchen", "Sigiriya", "2 hours", "/tours/Sigiriya/Organic-cooking-class-and-lessons/d25903-218001P2")],
 "village-experiences": [
  ("Village tour with ox cart, boat and lunch", "Sigiriya", "3 hours", "/tours/Sigiriya/Private-Village-Tour-Including-Traditional-Sri-Lankan-Lunch/d25903-16052P188"),
  ("Village bike tour with lunch", "Sigiriya", "2.5 hours", "/tours/Sigiriya/Sigiriya-Cycle-Tour-Explore-Village-Life-in-Sigiriya-and-Enjoy-a-Village-Lunch/d25903-184419P7")],
 "tea-factory-tours": [
  ("Halpewatte tea factory tour", "Ella", "1 hour", "/tours/Ella/Uva-Halpewatta-Tea-Factory-Tour-in-Ella-Srilanka/d60470-234013P1"),
  ("Labookellie tea factory and tasting", "Nuwara Eliya", "1 hour 45 minutes", "/tours/Nuwara-Eliya/Labookellie-Tea-Factory-Tour-from-Nuwara-Eliya/d33889-366731P6"),
  ("Tea fields and factory walk", "Hatton", "3 hours", "/tours/Central-Sri-Lanka/Tea-Tour-and-Tea-Factoury/d28132-329396P1")],
 "cycling-and-trekking": [
  ("Lagoon and village bike ride", "Galle", "2 to 3 hours", "/tours/Galle/Lagoon-and-Village-Cycling-Tour/d22288-8037P1"),
  ("Ancient city by bicycle with a guide", "Anuradhapura", "4.5 hours", "/tours/Anuradhapura/Anuradhapura-heritage-cycle-guide-tour/d27018-5597366P4"),
  ("Knuckles five peaks hike", "Knuckles", "8.5 hours", "/tours/Central-Sri-Lanka/Knuckles-5-peak-Hiking/d28132-5570430P1"),
  ("Knuckles spice trail trek", "From Kandy", "7 to 9 hours", "/tours/Kandy/Knuckles-Spice-Trail/d22283-232261P2"),
  ("Horton Plains and World's End walk", "Horton Plains", "4 to 6 hours", "/tours/Nuwara-Eliya/Horton-Plains-Worlds-End-Tour-From-Nuwaraeliya/d33889-72105P1")],
 "cultural-shows": [
  ("Dance and fire show with tuk-tuk ride", "Kandy", "1 hour", "/tours/Kandy/Exciting-evening-with-Fire-Dancing-cultural-show/d22283-108917P220"),
  ("Lake Club dance show", "Kandy", "2 hours", "/tours/Kandy/Kandy-Lake-Club-Cultural-Dance-Show-Experience/d22283-420105P19")],
 # These have no /experiences/ page of their own. They show on town, district, month, train and weather pages.
 "city-tours": [
  ("Tuk-tuk city tour with entry fees and snacks", "Colombo", "4 hours", "/tours/Colombo/Morning-City-Tour/d4619-180602P2"),
  ("Private Jaffna city tour", "Jaffna", "5 hours", "/tours/Jaffna/Explore-Jaffna-by-motorcycle/d28058-465801P1"),
  ("Tuk-tuk tour of Negombo", "Negombo", "3 to 5 hours", "/tours/Negombo/Negombo-City-Tour-with-Expert-Local-Guide-Travel-Asia-Ceylon/d33888-5589405P6"),
  ("Polonnaruwa day tour from Sigiriya", "Polonnaruwa", "3 to 6 hours", "/tours/Sigiriya/Sigiriya-Village-Tour-with-Traditional-Sri-Lankan-Lunch/d25903-323105P4")],
 "food-tours": [("Local food tour by tuk-tuk", "Colombo", "3 hours", "/tours/Colombo/Colombo-City-Local-Food-Tour/d4619-479548P3")],
 "river-trips": [
  ("Madu River boat safari", "Balapitiya", "2 hours", "/tours/Bentota/Madu-River-Boat-Safari-Balapitiya/d24419-92122P70"),
  ("White water rafting", "Kitulgala", "2 hours", "/tours/Kandy/White-Water-Rafting-Kitulgala/d22283-135461P7")],
}

# Where each tour happens: (lat, lon, district, place ids it visits). Used to show a tour on pages about places close to it.
WHERE = {
 "Weligama": (5.971, 80.425, "Matara", {"B-024", "WS-002"}), "Mirissa": (5.948, 80.455, "Matara", {"B-025", "WL-026"}),
 "Unawatuna": (6.010, 80.248, "Galle", {"B-017", "WS-010"}), "Galle": (6.032, 80.217, "Galle", {"HE-056"}),
 "Nilaveli": (8.690, 81.190, "Trincomalee", {"WS-009"}), "Trincomalee": (8.610, 81.220, "Trincomalee", {"WS-009"}),
 "Udawalawe": (6.4745, 80.8786, "Ratnapura", {"WL-002"}), "Yala": (6.281, 81.404, "Hambantota", {"WL-001"}), "Wilpattu": (8.334, 80.165, "Puttalam", {"WL-007"}),
 "Minneriya or Kaudulla": (8.0365, 80.800, "Polonnaruwa", {"WL-004", "WL-005"}),
 "Ella": (6.8745, 81.0465, "Badulla", set()), "Nuwara Eliya": (6.970, 80.770, "Nuwara Eliya", set()), "Hatton": (6.840, 80.620, "Nuwara Eliya", set()),
 "Kandy": (7.2936, 80.6413, "Kandy", {"HE-013"}), "From Kandy": (7.450, 80.800, "Kandy", set()), "Knuckles": (7.450, 80.800, "Kandy", set()),
 "Sigiriya": (7.957, 80.760, "Matale", {"HE-001"}), "Anuradhapura": (8.350, 80.396, "Anuradhapura", {"HE-003", "HE-004"}),
 "Colombo": (6.934, 79.843, "Colombo", set()), "Negombo": (7.209, 79.838, "Gampaha", set()), "Balapitiya": (6.275, 80.040, "Galle", set()), "Jaffna": (9.669, 80.014, "Jaffna", set()),
 "Arugam Bay": (6.840, 81.836, "Ampara", {"B-040"}), "Kumana": (6.620, 81.770, "Ampara", {"WL-008"}), "Polonnaruwa": (7.940, 81.001, "Polonnaruwa", {"HE-010"}),
 "Horton Plains": (6.802, 80.800, "Nuwara Eliya", {"WL-014", "H-005"}), "Kitulgala": (6.990, 80.418, "Kegalle", set()),
}
# Tours at sea only run well in season.
SEASON = {"Weligama": "November to April", "Mirissa": "November to April", "Unawatuna": "November to April", "Nilaveli": "May to September", "Trincomalee": "May to September", "Arugam Bay": "April to October"}
SEA = {"surfing-lessons", "scuba-diving", "snorkelling", "whale-watching"}
# Travel guides (blog/) that show tours: slug -> (heading, product codes).
GUIDES = {
 "things-to-do-in-ella": ("Tours in Ella", ["5527354P1", "234013P1"]),
 "things-to-do-in-mirissa": ("Tours in Mirissa and Weligama", ["420368P1", "345879P4", "117305P1"]),
 "places-to-visit-in-sigiriya-and-dambulla": ("Tours near Sigiriya", ["16052P188", "323105P2", "218001P2"]),
 "cultural-triangle-sri-lanka-guide": ("Tours in the Cultural Triangle", ["5597366P4", "323105P2", "16052P188"]),
 "sri-lanka-national-parks-and-wildlife": ("Safaris you can book", ["337947P1", "86951P2", "227066P136", "323105P2"]),
 "hiking-places-near-kandy": ("Guided hikes near Kandy", ["5570430P1", "232261P2"]),
 "best-beaches-in-sri-lanka-by-season": ("Tours on the coast", ["345879P4", "420368P1", "124100P31"]),
}
# Ready-made routes: (day, product code), chosen to fit where the route is that day. Check them when a route's days change.
ROUTE_TOURS = {
 "sri-lanka-3-day-itinerary": [(1, "218001P2"), (2, "108917P220")],
 "sri-lanka-5-day-itinerary": [(2, "108917P220"), (3, "366731P6"), (4, "5527354P1")],
 "sri-lanka-7-day-itinerary": [(2, "323105P2"), (3, "108917P220"), (4, "366731P6"), (6, "5527354P1")],
 "sri-lanka-10-day-itinerary": [(2, "323105P2"), (3, "108917P220"), (5, "366731P6"), (7, "5527354P1"), (9, "86951P2"), (10, "420368P1")],
 "sri-lanka-14-day-itinerary": [(2, "5597366P4"), (4, "323105P2"), (6, "108917P220"), (10, "5527354P1"), (12, "86951P2"), (13, "420368P1")],
 "sri-lanka-21-day-itinerary": [(8, "124100P31"), (9, "323105P2"), (11, "108917P220"), (15, "5527354P1"), (18, "86951P2"), (20, "420368P1")],
 "cultural-triangle-route": [(2, "5597366P4"), (3, "218001P2"), (5, "108917P220")],
 "hill-country-route": [(2, "108917P220"), (3, "366731P6"), (5, "5527354P1")],
 "southern-coast-route": [(2, "180321P3"), (3, "345879P4"), (4, "420368P1")],
 "northern-sri-lanka-route": [(1, "5597366P4")],
 "wildlife-and-nature-route": [(2, "227066P136"), (5, "337947P1"), (6, "86951P2"), (7, "420368P1")],
 "adventure-route": [(7, "345879P4")],
}

# Viator's own photo of each tour, chosen by eye with tools/tour_photos.py. Viator's partner terms let us show them next to the tour link, unchanged.
# So they load from Viator's server in the sizes it offers, and we keep no copies. check_tours.py reports a photo that Viator has taken away.
def photo(code, size): return f"https://media-cdn.tripadvisor.com/media/attractions-splice-spp-{size}/{PHOTOS[code]}"
PHOTOS = {
 "345879P4": "r/35/7d/32/38/caption.jpg",
 "411209P1": "11/22/89/cf.jpg",
 "5508206P1": "r/33/1a/2b/00/caption.jpg",
 "180321P3": "11/e7/af/0b.jpg",
 "139033P1": "0a/38/69/35.jpg",
 "124100P12": "0e/fc/11/b7.jpg",
 "124100P31": "0e/fc/15/2b.jpg",
 "145088P4": "r/33/da/1a/74/caption.jpg",
 "420368P1": "11/85/09/0e.jpg",
 "117305P1": "r/33/c9/1e/51/caption.jpg",
 "337947P1": "0d/ec/4b/c7.jpg",
 "86951P2": "10/3f/4d/07.jpg",
 "227066P136": "13/d1/56/28.jpg",
 "323105P2": "0d/09/9f/df.jpg",
 "5527354P1": "14/64/b1/d1.jpg",
 "139611P1": "0b/d2/52/7e.jpg",
 "367462P1": "0f/92/cb/3c.jpg",
 "218001P2": "12/20/81/87.jpg",
 "16052P188": "r/35/4c/62/5a/caption.jpg",
 "184419P7": "09/37/ab/aa.jpg",
 "234013P1": "0a/0d/73/1f.jpg",
 "366731P6": "17/11/fe/54.jpg",
 "329396P1": "0d/0a/cf/f4.jpg",
 "8037P1": "15/4f/3f/9c.jpg",
 "5597366P4": "16/2f/8d/8e.jpg",
 "5570430P1": "15/7b/53/07.jpg",
 "232261P2": "0a/05/f3/5d.jpg",
 "108917P220": "0b/08/6c/22.jpg",
 "420105P19": "17/0f/e1/43.jpg",
 "135461P7": "10/26/6a/b1.jpg",
 "143576P2": "07/86/2e/91.jpg",
 "143576P3": "10/5b/7b/24.jpg",
 "180602P2": "r/34/e8/0b/23/caption.jpg",
 "323105P4": "12/03/ac/3c.jpg",
 "465801P1": "r/32/fa/0d/9e/caption.jpg",
 "479548P3": "r/34/e4/6f/65/caption.jpg",
 "5589405P6": "17/0b/1e/79.jpg",
 "72105P1": "06/74/1f/8e.jpg",
 "92122P70": "0a/3b/05/7b.jpg",
}
