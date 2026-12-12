"""Blog posts for Sri Lanka Travel Map. Each post lists real places from places.json; intros are hand written."""
ELLA = (6.8667, 81.0466)
KANDY = (7.2936, 80.6413)

def tallest(c):
    P = c["P"]
    L = sorted([p for p in P if p["category"] == "Waterfalls" and p.get("height_m")], key=lambda p: -p["height_m"])[:15]
    items = [{"p": p, "extra": f'{p["height_m"]} m'} for p in L]
    intro = ["Sri Lanka's central highlands catch the rain of two monsoons, and the water has to go somewhere. The result is a remarkable number of waterfalls for an island its size, from thin ribbons that drop hundreds of metres off escarpments to wide curtains you can swim beneath.",
             f"These are the {len(L)} tallest waterfalls on Sri Lanka Travel Map, ranked by height. Heights for waterfalls are often measured differently by different sources, so treat them as a guide rather than a final word.",
             "Most of them are at their fullest from October to January, after the north-east monsoon, and again around May to June in the south-west of the hills. In the dry months some shrink to a trickle, so it is worth checking recent photos before a long drive."]
    outro = ["Waterfall pools can be deep and currents strong after rain. Never swim above a drop, and avoid the base of a fall during heavy rain, when rocks and debris can come over the edge."]
    return items, intro, outro

def near_ella(c):
    P, km, fmt = c["P"], c["km"], c["fmt_km"]
    L = sorted([(p, km(*ELLA, p["lat"], p["lon"])) for p in P if p["category"] == "Waterfalls"], key=lambda t: t[1])
    L = [t for t in L if t[1] <= 25][:15]
    items = [{"p": p, "extra": f"{fmt(d)} from Ella"} for p, d in L]
    intro = ["Ella is the base camp of Sri Lanka's hill country. Most travellers come for Little Adam's Peak and the Nine Arch Bridge, but the hills around the town hide a remarkable number of waterfalls within an easy tuk-tuk ride.",
             f"Here are {len(items)} waterfalls within about 25 km of Ella town, closest first, with directions for each. Distances are straight-line, so allow extra time on the winding hill roads.",
             "Ravana Falls sits right on the main road and gets busy by late morning. For quieter spots, go early or pick one of the smaller falls further down this list."]
    outro = ["Combine two or three of these in a day by tuk-tuk, and save the ones you want to visit on Sri Lanka Travel Map. Tap “Plan a route” in My trips to open them as one Google Maps route."]
    return items, intro, outro

def beaches(c):
    P = c["P"]
    sw = [p for p in P if p["category"] == "Beaches" and p["province"] in ("Southern", "Western")]
    ea = [p for p in P if p["category"] == "Beaches" and p["province"] in ("Eastern", "Northern")]
    nw = [p for p in P if p["category"] == "Beaches" and p["province"] == "North Western"]
    pick = lambda L, n: sorted(L, key=lambda p: (not p.get("img"), bool(p["needs_check"])))[:n]
    items = ([{"p": p, "extra": "South and west coast · best Nov to Apr"} for p in pick(sw, 8)] +
             [{"p": p, "extra": "East coast · best Apr to Sep"} for p in pick(ea, 6)] +
             [{"p": p, "extra": "North-west coast"} for p in pick(nw, 2)])
    intro = ["Sri Lanka has beach weather all year, but not on every coast at once. The south-west monsoon brings rough seas to the west and south coasts from about May to September, while the east coast is calm and sunny. From roughly November to April it flips, and the south and west are at their best.",
             "So the real question is not which beach is best, but which beach is best this month. This guide picks highlights from both coasts on Sri Lanka Travel Map, so you can choose by season.",
             f"In total the map has {len(sw)} beaches on the south and west coasts, {len(ea)} in the east and north, and {len(nw)} on the north-west coast around Kalpitiya."]
    outro = ["Swimming conditions change quickly. Look for flags and lifeguards, ask locals about rip currents, and stay out of the water when the sea is rough, even on a sunny day."]
    return items, intro, outro

def triangle(c):
    by = c["by"]
    names = ["Sigiriya Rock Fortress", "Anuradhapura Sacred City", "Polonnaruwa Ancient City", "Dambulla Cave Temple", "Temple of the Sacred Tooth Relic", "Mihintale", "Gal Vihara", "Ruwanwelisaya", "Jaya Sri Maha Bodhi", "Avukana Buddha Statue", "Aluvihare Rock Temple", "Nalanda Gedige", "Yapahuwa Rock Fortress"]
    idx = {p["name"]: p for p in c["P"]}
    items = [{"p": idx[n]} for n in names if n in idx]
    intro = ["The Cultural Triangle is the area between Anuradhapura, Polonnaruwa and Kandy, where Sri Lanka's ancient kingdoms built their capitals, monasteries and great stupas over more than two thousand years. Several of its sites are UNESCO World Heritage Sites.",
             "You could spend weeks here, but most travellers base themselves near Sigiriya or Dambulla and make day trips. This guide covers the essential sites and a few quieter ones, all linked to directions on the map.",
             "Dress respectfully at religious sites: cover shoulders and knees, remove shoes and hats where asked, and never pose with your back to a Buddha statue."]
    outro = ["Start early. The big sites are hot and shadeless by midday, and climbing Sigiriya in the cool of the morning is far more pleasant."]
    return items, intro, outro

def wildlife(c):
    P = c["P"]
    parks = [p for p in P if p["category"] == "Wildlife" and ("National Park" in p["name"] or "Reserve" in p["name"] or "Sanctuary" in p["name"])]
    other = [p for p in P if p["category"] == "Wildlife" and p not in parks and any(k in p["name"] for k in ("Whale", "Dolphin", "Turtle", "Elephant"))]
    items = [{"p": p} for p in parks[:14]] + [{"p": p} for p in other[:5]]
    intro = ["For a small island, Sri Lanka packs in an extraordinary range of wildlife: Asian elephants, leopards, sloth bears, crocodiles, hundreds of bird species, and blue whales offshore.",
             "Most wildlife watching happens on jeep safaris in the national parks, which are run by the Department of Wildlife Conservation with fixed entry fees and opening hours. Rainforest reserves like Sinharaja are explored on foot with a guide.",
             f"These are the {len(items)} best places on Sri Lanka Travel Map to see Sri Lanka's wildlife, from the famous parks to marine encounters on the coast."]
    outro = ["Choose operators who keep their distance from animals, stay on the tracks and don't crowd sightings. Never feed wild animals, especially elephants at roadside stops."]
    return items, intro, outro

def camping(c):
    P = c["P"]
    L = sorted([p for p in P if p["category"] == "Camping"], key=lambda p: (not p.get("img"), p["name"]))
    items = [{"p": p} for p in L]
    intro = ["Camping in Sri Lanka has grown fast, from rustic riverside pitches to organised campsites with tents and meals provided. Nights in the hill country can be surprisingly cold, while lowland sites are warm and humid, so pack for where you are going.",
             f"Here are all {len(items)} camping spots currently on Sri Lanka Travel Map, with access notes and the best season for each.",
             "Many campsites near national parks and forest reserves need advance booking or a permit. Contact the site or the relevant authority before you go, and never light fires where it isn't allowed."]
    outro = ["Leave no trace: carry out all rubbish, keep noise down at night and use existing toilets or dig well away from streams."]
    return items, intro, outro

def hikes(c):
    P = c["P"]
    L = sorted([p for p in P if p["category"] == "Hikes & viewpoints"], key=lambda p: (not p.get("img"), -(p.get("height_m") or 0)))[:15]
    items = [{"p": p, "extra": f'{p["height_m"]} m' if p.get("height_m") else ""} for p in L]
    intro = ["From the pre-dawn pilgrimage up Adam's Peak to short sunrise walks above tea estates, Sri Lanka's hill country is made for hiking. Trails range from easy strolls to full-day climbs through cloud forest.",
             f"These are {len(items)} of the best hikes and viewpoints on Sri Lanka Travel Map, with access notes and the best season for each.",
             "Weather in the mountains changes quickly. Start early, carry water and rain gear, and hire a local guide for longer or remote trails such as those in the Knuckles range."]
    outro = ["Leeches are common on wet trails. Long socks, leech socks or a little salt or soap on your shoes help keep them off."]
    return items, intro, outro

def first_photo(c):
    P = c["P"]
    L = [p for p in P if not p.get("img") and not p["needs_check"] and p["category"] in ("Waterfalls", "Hikes & viewpoints", "Caves", "Lakes, rivers & springs", "Camping")][:20]
    items = [{"p": p} for p in L]
    intro = [f"More than {len([p for p in P if not p.get('img')])} places on Sri Lanka Travel Map are still waiting for their first traveller photo. Some are well known locally but barely documented online. Others need a long walk, a local guide or a lucky day with the weather.",
             "If you love finding places that haven't been photographed to death, this list is for you. Each one has a confirmed location and directions, but no picture yet.",
             "Visit one, take a photo, and be the first to share it on Sri Lanka Travel Map. Your photo will be the one every future traveller sees."]
    outro = ["Tell someone where you're going, check access with locals, and respect private land and temple rules when photographing."]
    return items, intro, outro

def jaffna(c):
    P, km, fmt = c["P"], c["km"], c["fmt_km"]
    JAF = (9.6615, 80.0255)
    order = ["X-001","X-002","X-004","X-003","X-005","X-006","X-007"]
    by = {p["id"]: p for p in P}
    first = [by[i] for i in order if i in by]
    rest = sorted([p for p in P if p["district"] == "Jaffna" and p["id"] not in order], key=lambda p: (not p.get("img"), km(*JAF, p["lat"], p["lon"])))
    items = [{"p": p, "extra": "Delft Island" if "Delft" in p["name"] or p["id"]=="X-001" else "Nainativu"} for p in first]
    items += [{"p": p, "extra": f'{fmt(km(*JAF, p["lat"], p["lon"]))} from Jaffna town'} for p in rest[:16]]
    intro = ["The Jaffna Peninsula and its islands feel like a different Sri Lanka: palmyra palms, coral-stone walls, Hindu kovils, Dutch forts and a lagoon that turns pink at sunset. Most visitors spend one day in Jaffna town. Give it three and you can reach the islands as well.",
             "The highlight for many is Delft (Neduntheevu), a remote island of wild ponies, a giant baobab tree and Dutch-era ruins. Ferries leave from Kurikadduwan jetty on Punkudutivu, about an hour's drive from Jaffna over the causeways. Seats are limited and the sea can be rough, so go early and check that day's ferry times locally.",
             "On the way you can stop at Nainativu, home to both the Nagadeepa Purana Viharaya and the Nagapooshani Amman Kovil, which makes it sacred to Buddhists and Hindus alike. Below are the island sights first, then the best of the peninsula."]
    outro = ["Carry cash, water and sun protection for the islands, as there are few shops. Dress modestly at temples, and remove shoes and, at many kovils, shirts for men. If you visit one of the places on this list that still has no photo, share yours on Sri Lanka Travel Map and it becomes the picture every other traveller sees."]
    return items, intro, outro

POSTS = [
    dict(slug="tallest-waterfalls-in-sri-lanka", title="The 15 tallest waterfalls in Sri Lanka", desc="Sri Lanka's tallest waterfalls ranked by height, from Bambarakanda and Diyaluma to hidden falls, with directions, the best season and nearby places.", build=tallest, cover=["W-001"]),
    dict(slug="waterfalls-near-ella", title="Waterfalls near Ella: 15 falls within 25 km", desc="The best waterfalls near Ella, Sri Lanka, closest first: Ravana Falls, Diyaluma, Dunhinda and quieter hidden falls, with distances and directions.", build=near_ella, cover=["W-011"]),
    dict(slug="best-beaches-in-sri-lanka-by-season", title="Best beaches in Sri Lanka by season", desc="Which Sri Lankan coast to visit when: south and west beaches from November to April, east coast beaches from April to September, with top picks for each.", build=beaches),
    dict(slug="cultural-triangle-sri-lanka-guide", title="Sri Lanka's Cultural Triangle: the essential sites", desc="A guide to the Cultural Triangle: Sigiriya, Anuradhapura, Polonnaruwa, Dambulla, Kandy and quieter ancient sites, with directions and tips.", build=triangle),
    dict(slug="sri-lanka-national-parks-and-wildlife", title="Where to see wildlife in Sri Lanka: national parks and more", desc="Where to see elephants, leopards, birds and whales in Sri Lanka: the best national parks, forest reserves and marine wildlife spots.", build=wildlife),
    dict(slug="camping-in-sri-lanka", title="Camping in Sri Lanka: every campsite on the map", desc="Camping spots across Sri Lanka, from hill country campsites to riverside and national park camping, with access notes and the best season.", build=camping),
    dict(slug="best-hikes-and-viewpoints-in-sri-lanka", title="Best hikes and viewpoints in Sri Lanka", desc="Sri Lanka's best hikes and viewpoints: Adam's Peak, Knuckles, Little Adam's Peak, Ella Rock and more, with access notes and seasons.", build=hikes),
    dict(slug="jaffna-delft-island-and-the-north", title="Jaffna, Delft Island and the islands of the north: a travel guide", desc="How to visit Delft Island (Neduntheevu), Nainativu and the Jaffna Peninsula: wild ponies, the baobab tree, Dutch forts, Nagadeepa, Nallur and more, with ferry tips.", build=jaffna, cover=["X-001"]),
    dict(slug="hidden-places-waiting-for-a-first-photo", title="20 hidden places in Sri Lanka waiting for their first photo", desc="Hidden waterfalls, caves and viewpoints in Sri Lanka that still have no traveller photo. Visit one and be the first to share it.", build=first_photo, numbered=True),
]
