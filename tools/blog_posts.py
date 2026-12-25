"""Blog posts for Sri Lanka Travel Map. Each post lists real places from places.json; intros are hand written."""
from magazine_posts import MAG_POSTS, places_body, ella_body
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
    items = [{"p": p, "extra": f"{fmt(d)} from Ella (straight line)"} for p, d in L]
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
    intro = [f"{len([p for p in P if not p.get('img')])} of the {len(P)} places on Sri Lanka Travel Map are still waiting for their first traveller photo. Some are well known locally but barely documented online. Others need a long walk, a local guide or a lucky day with the weather.",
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


import html as _h
def _pick(c, ids):
    by = {p["id"]: p for p in c["P"]}
    return [by[i] for i in ids if i in by]

def _table(caption, head, rows):
    e = lambda x: _h.escape(str(x))
    return ('<div class="tblwrap"><table class="tbl"><caption>' + e(caption) + '</caption><thead><tr>' + "".join(f'<th scope="col">{e(h)}</th>' for h in head)
            + '</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in rows) + '</tbody></table></div>')

def places_to_visit(c):
    ids = ["HE-001","H-030","HE-013","H-005","H-001","B-025","WL-001","HE-056","HE-012","HE-010","HE-002","B-040","W-002","H-006","WL-004","B-052","HC-001","WL-002","HC-019","H-020","WL-015","W-001","X-001","HE-043","WL-026"]
    items = [{"p": p} for p in _pick(c, ids)]
    intro = ["Sri Lanka packs ancient cities, misty tea country, rainforest, safari parks and palm-lined beaches into an island you can cross in a day. Choosing where to go is the hard part.",
             "These are the 25 places we would show a friend visiting for the first time, mixing the famous sights with a few places locals love. Each links to a full page with directions, the best time to visit and nearby places, and you can save them all on the map to plan your route.",
             "As a rough guide, the Cultural Triangle (Sigiriya, Dambulla, Polonnaruwa, Anuradhapura) needs 2 to 3 days, the hill country (Kandy, Nuwara Eliya, Ella) 3 to 4 days, and the south coast or east coast beaches as long as you can spare."]
    outro = ["Which coast you visit depends on the month: the south and west are best from November to April, the east from April to September. See our guide to the best time to visit Sri Lanka for a month-by-month plan."]
    return items, intro, outro

def ella(c):
    ids = ["H-030","H-006","H-007","W-011","H-031","HC-002","H-008","HC-001","W-002","W-003","W-010","H-009","HE-037","W-001"]
    items = [{"p": p, "extra": f'{c["fmt_km"](c["km"](*ELLA, p["lat"], p["lon"]))} from Ella (straight line)'} for p in _pick(c, ids)]
    intro = ["Ella is a small hill-country village at about 1,000 m, surrounded by tea estates, waterfalls and some of Sri Lanka's easiest and most rewarding hikes. Most visitors stay two or three nights, and that is about right.",
             "The classic Ella day is an early walk up Little Adam's Peak, the Nine Arches Bridge mid-morning when a train is due, and Ravana Falls on the way to somewhere else. With a second day, climb Ella Rock or take a tuk-tuk to Lipton's Seat and Diyaluma Falls.",
             "Here are the best things to do in and around Ella, closest first, with distances from the town centre."]
    outro = ["Ella gets busy from December to April and in August. Start walks by 7 am for clear views and fewer people, and carry a rain jacket: hill country weather turns quickly in the afternoon."]
    return items, intro, outro

def best_time(c):
    ids = ["B-025","WL-026","B-040","B-052","WL-027","WL-004","WL-001","H-001","H-005","HE-001","HE-013","WS-002"]
    items = [{"p": p} for p in _pick(c, ids)]
    intro = ["Sri Lanka has two monsoons that hit different coasts at different times, so there is always somewhere with good weather. The south-west monsoon (Yala) brings rain to the west coast, south coast and hill country from about May to September. The north-east monsoon (Maha) brings rain to the north and east from about October to January.",
             "That means December to March is the best time for the south and west coasts, Colombo, Galle, Kandy and the hill country, while April to September is best for the east coast (Trincomalee, Pasikudah, Arugam Bay) and the north. October and November are the wettest months island-wide, as the inter-monsoon brings afternoon storms almost everywhere."]
    outro = ["Big festivals are worth planning around: Sinhala and Tamil New Year in mid-April, Vesak in May (lanterns and free food stalls), and the Esala Perahera in Kandy in July or August. Hotels fill up and prices rise around these dates and over Christmas.",
             "Weather patterns are shifting, and storms can strike outside the usual seasons, as Cyclone Ditwah did in late 2025. Check the Department of Meteorology forecast before long drives or hikes."]
    return items, intro, outro

def best_time_table(c):
    rows = [("January","Excellent","Wet early, then improving","Good, cool nights","Adam's Peak season, Duruthu Perahera"),
            ("February","Excellent","Fair","Excellent","Best month for clear hill views"),
            ("March","Excellent","Good","Excellent","Whales off Mirissa"),
            ("April","Good, getting hot","Good","Good, busy in Nuwara Eliya","Sinhala and Tamil New Year"),
            ("May","Rain starts (south-west monsoon)","Excellent","Wet on western slopes","Vesak; east coast season begins"),
            ("June","Wet and windy","Excellent","Wet in the west, drier in Uva","Poson; Arugam Bay surf season"),
            ("July","Wet and windy","Excellent","Mixed","Esala Perahera (Kandy); Minneriya elephant Gathering"),
            ("August","Mixed","Excellent","Mixed","Perahera; peak of the Gathering"),
            ("September","Mixed","Good","Mixed","Last of the east coast season"),
            ("October","Inter-monsoon storms","Rain starts","Wet","Wettest month in many areas"),
            ("November","Improving late in the month","Wet (north-east monsoon)","Wet","Whale season starts off Mirissa"),
            ("December","Good","Wet","Improving","Adam's Peak season opens; Christmas peak")]
    return "<h2>Sri Lanka weather month by month</h2>" + _table("Best time to visit Sri Lanka by region and month", ["Month","South and west coast","East coast and north","Hill country","Highlights"], rows) + "<h2>Places to plan around the seasons</h2>"

def itinerary(c):
    ids = ["HE-001","H-020","HE-012","HE-010","HE-013","HC-014","HC-019","H-005","HC-001","H-030","H-006","WL-001","B-025","HE-056"]
    items = [{"p": p} for p in _pick(c, ids)]
    intro = ["Most first-time visitors follow the same loop: the Cultural Triangle in the north-central dry zone, the hill country by road and train, then the south coast beaches, returning to Colombo or the airport along the expressway.",
             "Below are three itineraries for 7, 10 and 14 days, built from the places on our map. Travel times are by private car or taxi; buses and trains are cheaper but slower. Every place links to a full guide with directions."]
    outro = ["From about May to September, swap the south coast for the east coast (Trincomalee and Nilaveli, or Arugam Bay), which has its best weather then. Leave a spare half-day in any plan: hill country roads are slow, and weather or rail repairs can change plans."]
    return items, intro, outro

def itinerary_table(c):
    d7 = [("1","Airport or Colombo to Sigiriya (about 4 hours)","Evening climb of Pidurangala Rock for sunset"),
          ("2","Sigiriya Rock Fortress early, Dambulla Cave Temple","Optional evening jeep safari at Minneriya or Kaudulla"),
          ("3","Polonnaruwa Ancient City by bicycle","Drive to Kandy (about 3 hours)"),
          ("4","Temple of the Tooth, Peradeniya Botanic Gardens","Drive to Nuwara Eliya (no trains from Kandy now)"),
          ("5","Horton Plains and World's End at dawn","Continue to Ella (about 2.5 hours)"),
          ("6","Little Adam's Peak, Nine Arches Bridge, Ravana Falls","Night in Ella"),
          ("7","Drive to Colombo or the south coast (5 to 6 hours)","Fly home or continue")]
    d10 = [("1-3","Cultural Triangle: Sigiriya, Dambulla, Polonnaruwa","Add Anuradhapura if you love history"),
           ("4-5","Kandy and Peradeniya","Evening cultural show; tea factory on the way out"),
           ("6","Nuwara Eliya","Gregory Lake, a tea estate tour"),
           ("7-8","Horton Plains, then Ella","Ella Rock or Lipton's Seat on day 8"),
           ("9","Yala National Park safari","Stay in Tissamaharama"),
           ("10","Mirissa or Galle","Galle Fort at sunset; head home")]
    d14 = [("1-4","Cultural Triangle with Anuradhapura and Mihintale","Slow mornings, early starts at the big sites"),
           ("5-6","Kandy","Knuckles day hike or Pinnawala"),
           ("7-8","Nuwara Eliya and Horton Plains","Ride the hill country train when services run"),
           ("9-10","Ella","Diyaluma Falls upper pools"),
           ("11","Yala or Udawalawe safari",""),
           ("12-14","South coast: Mirissa, Unawatuna, Galle Fort","Whale watching from November to April")]
    return ("<h2>7-day Sri Lanka itinerary</h2>" + _table("7 days in Sri Lanka", ["Day","Plan","Tip"], d7)
            + "<h2>10-day Sri Lanka itinerary</h2>" + _table("10 days in Sri Lanka", ["Days","Plan","Tip"], d10)
            + "<h2>2-week Sri Lanka itinerary</h2>" + _table("14 days in Sri Lanka", ["Days","Plan","Tip"], d14)
            + "<h2>The places on these routes</h2>")

def train(c):
    ids = ["HE-013","HC-019","HC-004","HC-005","H-005","HC-003","HC-020","HC-021","H-030","HC-002","W-010","HC-001"]
    items = [{"p": p} for p in _pick(c, ids)]
    intro = ["The railway from Kandy through the hill country to Ella and Badulla is often called one of the most beautiful train journeys in the world. It climbs through tea estates, cloud forest and tunnels to Pattipola, the highest station in Sri Lanka at 1,898 m, then drops past Haputale and Bandarawela to Ella. Beyond Ella the line crosses the Nine Arches Bridge and spirals round the Demodara Loop on its way down to Badulla.",
             "Service update: Cyclone Ditwah in late 2025 damaged long stretches of the up-country line. Trains between Nanu Oya (for Nuwara Eliya) and Badulla, which includes the most scenic section through Ella, resumed in June 2026. The line from Colombo reopened as far as Peradeniya and Gampola on 2 October 2026, but a landslide closed it again on 25 October. As of 23 December 2026, no trains reach Kandy, and none run from Kandy to Ella. Go to Nuwara Eliya by road and take the train from Nanu Oya.",
             "Kandy to Ella is about 150 km by rail and normally takes around 7 hours. Nanu Oya to Ella takes about 2 hours 25 minutes on the trains running now and covers the best of the scenery, so it is a good option while the full line is being restored."]
    outro = ["Reserved seats (first class observation car, second and third class reserved) can be booked up to 30 days ahead on the Sri Lanka Railways seat reservation website and sell out fast in the high season. Unreserved second and third class tickets are sold at the station on the day.",
             "Many travellers prefer the right-hand side going towards Ella for views over the valleys after Haputale, but both sides have great scenery, and the doors and open windows are where everyone ends up. Bring a jacket: it is cold and often misty at Pattipola and Ohiya."]
    return items, intro, outro

def train_table(c):
    rows = [("Kandy","about 500 m","Start of the hill country line; Temple of the Tooth"),
            ("Gampola and Nawalapitiya","about 450 to 600 m","River valleys and the first tea estates"),
            ("Hatton","about 1,250 m","Station for Adam's Peak via Nallathanni"),
            ("Talawakele","about 1,200 m","St. Clair's and Devon falls are close to the line"),
            ("Nanu Oya","about 1,600 m","Station for Nuwara Eliya, 8 km by road"),
            ("Pattipola","1,898 m","Highest station in Sri Lanka; road to Horton Plains"),
            ("Ohiya","about 1,770 m","Closest station to Horton Plains; tunnels and cloud forest"),
            ("Idalgashinna","about 1,600 m","Tiny station with a ridge walk to Haputale"),
            ("Haputale","about 1,430 m","Lipton's Seat and Dambatenne Tea Factory"),
            ("Bandarawela","about 1,230 m","Market town with a mild climate"),
            ("Ella","about 1,000 m","Little Adam's Peak, Ella Rock; the Nine Arches Bridge is just beyond the station"),
            ("Demodara","about 900 m","Demodara Loop, where the line passes under itself"),
            ("Badulla","about 680 m","End of the line; Dunhinda Falls")]
    src = ('<p class="note"><b>Trains running now:</b> Nanu Oya to Ella at 9:00 am daily and 2:30 pm daily except Wednesday. <a href="../trains/nanu-oya-to-ella.html">See the full timetable, fares and how to get there from Kandy</a>, or <a href="../trains/">check which lines are open</a>.</p>')
    return src + "<h2>Main stops from Kandy to Ella and Badulla</h2>" + _table("Kandy to Ella and Badulla train: main stops in order, approximate elevation and what to see", ["Station","Elevation","What to see"], rows) + "<h2>Places along the line</h2>"

def horton(c):
    ids = ["WL-014","H-005","W-013","V-026","V-024","C-001","HC-005","HC-004","H-003","H-004","W-001"]
    items = [{"p": p} for p in _pick(c, ids)]
    intro = ["Horton Plains National Park is a high, cool plateau at about 2,100 m in the central highlands, covered with grassland and cloud forest. It is part of the Central Highlands of Sri Lanka UNESCO World Heritage Site and the source of several of the island's major rivers.",
             "Most visitors walk the 9 km loop trail, which takes 3 to 4 hours and passes Mini World's End, World's End (a sheer drop of about 870 m) and Baker's Falls. On a clear morning you can see all the way to the south coast. By about 10 am, mist usually rolls in and the view at World's End disappears, so arrive at the gate around 6 am.",
             "The park is about 32 km from Nuwara Eliya via Pattipola (about an hour by road) and about 1.5 to 2 hours from Ella. Ohiya station is the closest railway stop. Plastic bottles and wrappers are checked at the entrance and must be left behind or declared."]
    outro = ["Tickets are sold at the park entrance and are priced separately for Sri Lankans and foreign visitors, plus vehicle and service charges. Fees change, so check current prices with the Department of Wildlife Conservation. Bring warm layers, rain gear, water and snacks; there is a small cafeteria at the visitor centre but no shops on the trail."]
    return items, intro, outro

D = "2026-12-12"
def _tallest_quick(items, c):
    a, b, d = items[0]["p"], items[1]["p"], items[2]["p"]
    return f"The tallest waterfall in Sri Lanka is {a['name']} at about {a['height_m']} m, near Kalupahana in Badulla District. The next tallest are {b['name']} ({b['height_m']} m) and {d['name']} ({d['height_m']} m). Most of Sri Lanka's tallest falls are in the Uva and Central highlands and are fullest from October to January."

POSTS = [
    dict(slug="places-to-visit-in-sri-lanka", date=D, title="25 best places to visit in Sri Lanka", desc="The 25 best places to visit in Sri Lanka, from Sigiriya and the Nine Arches Bridge to Mirissa, Yala and Jaffna, with the best time to go for each.", build=places_to_visit, before=places_body, cover=["HE-001"],
         quick="The best places to visit in Sri Lanka are Sigiriya Rock Fortress, the Temple of the Tooth in Kandy, the hill country around Ella and Nuwara Eliya (Nine Arches Bridge, Horton Plains), Yala National Park, Galle Fort and the beaches of Mirissa, Arugam Bay and Nilaveli. Allow at least 7 to 10 days to see the highlights.",
         faq=[("How many days do you need in Sri Lanka?", "Seven days is enough for the Cultural Triangle and the hill country. Ten days lets you add a safari and the south coast, and two weeks lets you travel at a relaxed pace or add the east coast or Jaffna."),
              ("What is Sri Lanka most famous for?", "Sri Lanka is famous for Ceylon tea, the rock fortress of Sigiriya, ancient Buddhist cities, wildlife such as leopards, elephants and blue whales, the hill country train ride to Ella, and its beaches."),
              ("Which part of Sri Lanka is best for a first visit?", "Most first-time visitors combine the Cultural Triangle (Sigiriya, Dambulla, Polonnaruwa), Kandy, the hill country (Nuwara Eliya and Ella) and the south coast (Mirissa and Galle).")]),
    dict(slug="best-time-to-visit-sri-lanka", date=D, title="Best time to visit Sri Lanka: month by month", desc="When to visit Sri Lanka: December to March for the south, west and hill country, April to September for the east coast, with a month-by-month weather table.", build=best_time, before=best_time_table, table=False, numbered=False,
         quick="The best time to visit Sri Lanka is December to March for the south and west coasts, Kandy and the hill country, and April to September for the east coast (Trincomalee, Pasikudah, Arugam Bay) and the north. October and November are the wettest months across most of the island.",
         faq=[("What is the rainy season in Sri Lanka?", "The south-west monsoon brings rain to the west, south and hill country from about May to September. The north-east monsoon brings rain to the north and east from about October to January. October and November often bring storms everywhere."),
              ("What is the cheapest time to visit Sri Lanka?", "May, June and September to November are usually the cheapest months for hotels on the south and west coasts, as they are outside the main season. The east coast is cheapest from November to March."),
              ("When can you see whales in Sri Lanka?", "Blue whales are seen off Mirissa on the south coast from about November to April, and off Trincomalee on the east coast from about May to September."),
              ("When is the elephant Gathering at Minneriya?", "The Gathering, when hundreds of elephants come to Minneriya and Kaudulla reservoirs, runs from about July to October in the dry season, peaking in August and September.")]),
    dict(slug="sri-lanka-itinerary-7-10-14-days", date=D, title="Sri Lanka itinerary: 7, 10 and 14 days", desc="Day-by-day Sri Lanka itineraries for 7 days, 10 days and 2 weeks: Sigiriya, Kandy, Nuwara Eliya, Horton Plains, Ella, Yala and the south coast.", build=itinerary, before=itinerary_table, table=False, cover=["H-030"],
         quick="A classic 7-day Sri Lanka itinerary is: days 1 and 2 Sigiriya, Pidurangala and Dambulla; day 3 Polonnaruwa, then on to Kandy; day 4 Kandy; day 5 Horton Plains and on to Ella; day 6 Ella; day 7 back to Colombo or the south coast. With 10 days add a Yala safari and Galle or Mirissa; with 14 days add Anuradhapura, more hill country time and the beach.",
         faq=[("Is 7 days enough for Sri Lanka?", "Yes, 7 days is enough for the highlights of the Cultural Triangle, Kandy and the hill country, but it is a busy trip. With a week, choose either the hill country or the beach rather than trying to do everything."),
              ("How do you get around Sri Lanka?", "Most visitors use a private car with driver, which is affordable and saves time. Trains are scenic but slow, and buses are cheap and frequent. Tuk-tuks are good for short trips, and ride-hailing apps work in larger towns."),
              ("Should I start in the hill country or the Cultural Triangle?", "Either works. Starting with the Cultural Triangle and ending at the beach is the most popular route, as it finishes with a few relaxing days near the airport.")]),
    dict(slug="things-to-do-in-ella", date=D, title="14 best things to do in Ella, Sri Lanka", desc="The best things to do in Ella: Nine Arches Bridge, Little Adam's Peak, Ella Rock, Ravana Falls, Lipton's Seat and Diyaluma Falls, with timings and tips.", build=ella, before=ella_body, cover=["H-030"], table_col="Distance from Ella",
         quick="The best things to do in Ella are watching a train cross the Nine Arches Bridge, hiking Little Adam's Peak (45 minutes) and Ella Rock (2 to 3 hours), seeing Ravana Falls, and day trips to Lipton's Seat and Diyaluma Falls. Two to three days in Ella is enough for most travellers.",
         faq=[("How many days do you need in Ella?", "Two full days is enough for Little Adam's Peak, the Nine Arches Bridge, Ella Rock and Ravana Falls. Add a third day for Lipton's Seat or Diyaluma Falls."),
              ("When does the train cross the Nine Arches Bridge?", "In December 2026, trains towards Badulla cross soon after leaving Ella at about 11:25 am and 4:55 pm. Trains from Badulla cross shortly before reaching Ella at about 9:52 am and 3:52 pm. The 9:52 am and 4:55 pm trains do not run on Wednesdays. Times change, so ask at Ella station on the day."),
              ("Is Little Adam's Peak or Ella Rock better?", "Little Adam's Peak is an easy 45-minute walk with great views, good for anyone. Ella Rock is a harder 2 to 3 hour climb with a bigger view over the Ella Gap.")]),
    dict(slug="kandy-to-ella-train", date=D, title="Kandy to Ella train: route, stops and 2026 status", desc="The Kandy to Ella train: 2026 service status after Cyclone Ditwah, journey time, the best stops, how to book seats and which side to sit.", build=train, before=train_table, table=False, cover=["HC-002"], numbered=False,
         quick="The Kandy to Ella train normally takes about 7 hours over roughly 150 km, through tea country to Pattipola (1,898 m), the highest station in Sri Lanka. After Cyclone Ditwah in late 2025, trains between Nanu Oya and Ella resumed in June 2026, but as of 23 December 2026 no trains run from Kandy. Go to Nanu Oya by road and take the train from there.",
         faq=[("How long is the train from Kandy to Ella?", "About 7 hours when the full line is open. Nanu Oya to Ella, the most scenic section, takes about 2 hours 25 minutes on the trains running now."),
              ("Is the Kandy to Ella train running in 2026?", "No. As of 23 December 2026, no trains run from Kandy. The Nanu Oya to Badulla section through Ella has been open since June 2026, with two trains each way a day. The line from Colombo is closed beyond Rambukkana after a landslide in October 2026."),
              ("Which side of the train is best from Kandy to Ella?", "Many travellers prefer the right-hand side, facing the direction of travel, for views over the valleys between Haputale and Ella, but both sides are scenic."),
              ("How do I book the Kandy to Ella train?", "Reserved seats can be booked up to 30 days ahead on the Sri Lanka Railways seat reservation website. Unreserved tickets are sold at the station on the day.")]),
    dict(slug="horton-plains-worlds-end-guide", date=D, title="Horton Plains and World's End: a complete guide", desc="How to visit Horton Plains and World's End: the 9 km loop trail, Baker's Falls, opening time, getting there from Nuwara Eliya and Ella, and tips.", build=horton, cover=["H-005"],
         quick="Horton Plains National Park is a plateau at about 2,100 m near Nuwara Eliya. Its 9 km loop trail takes 3 to 4 hours and passes World's End, a cliff with a drop of about 870 m, and Baker's Falls. Arrive by 6 am, as mist usually hides the view at World's End by about 10 am.",
         faq=[("How long is the World's End hike?", "The loop trail through Horton Plains to World's End and Baker's Falls is about 9 km and takes 3 to 4 hours at an easy pace."),
              ("What time does Horton Plains open?", "The park opens early in the morning, around 6 am. Arrive at opening time for the best chance of a clear view at World's End."),
              ("How do I get to Horton Plains from Nuwara Eliya?", "Horton Plains is about 32 km from Nuwara Eliya via Pattipola, roughly an hour by car or tuk-tuk. Most drivers leave Nuwara Eliya at about 5 am."),
              ("Can you see anything at World's End?", "On a clear morning you can see over the lowlands to the south coast. By mid-morning, mist often covers the view completely, so go early.")]),
    dict(slug="tallest-waterfalls-in-sri-lanka", date=D, title="The 15 tallest waterfalls in Sri Lanka", desc="Sri Lanka's tallest waterfalls ranked by height, from Bambarakanda and Diyaluma to hidden falls, with directions, the best season and nearby places.", build=tallest, cover=["W-001"], table_col="Height", quick=_tallest_quick,
         faq=[("Which is the tallest waterfall in Sri Lanka?", "Bambarakanda Falls in Badulla District is the tallest waterfall in Sri Lanka, at about 263 m."),
              ("Which is the second tallest waterfall in Sri Lanka?", "Diyaluma Falls near Koslanda is the second tallest, at about 220 m. Its upper pools are a popular place to swim in the dry season."),
              ("When is the best time to see waterfalls in Sri Lanka?", "Most waterfalls are fullest from October to January, after the north-east monsoon, and in May to July on the south-western slopes of the hills.")]),
    dict(slug="waterfalls-near-ella", date=D, title="Waterfalls near Ella: 15 falls within 25 km", desc="The best waterfalls near Ella, Sri Lanka, closest first: Ravana Falls, Diyaluma, Dunhinda and quieter hidden falls, with distances and directions.", build=near_ella, cover=["W-011"], table_col="Distance from Ella",
         quick="The closest waterfall to Ella is Ravana Falls, about 6 km down the Wellawaya road. Within an hour are Diyaluma Falls (220 m, the second tallest in Sri Lanka) and Dunhinda Falls near Badulla. All are fullest from October to January.",
         faq=[("How far is Ravana Falls from Ella?", "Ravana Falls is about 6 km from Ella town, right beside the main road to Wellawaya. A tuk-tuk takes about 15 minutes."),
              ("Can you swim at waterfalls near Ella?", "The upper pools of Diyaluma Falls are a popular swim spot in the dry season. Never swim near the edge of a drop or after heavy rain, when water levels can rise suddenly.")]),
    dict(slug="best-beaches-in-sri-lanka-by-season", date=D, title="Best beaches in Sri Lanka by season", desc="Which Sri Lankan coast to visit when: south and west beaches from November to April, east coast beaches from April to September, with top picks for each.", build=beaches, table_col="Coast and season",
         quick="From November to April the best beaches in Sri Lanka are on the south and west coasts: Mirissa, Unawatuna, Hikkaduwa, Bentota and Tangalle. From April to September go to the east coast: Nilaveli, Uppuveli, Pasikudah and Arugam Bay, where the sea is calm while the south-west monsoon hits the other side.",
         faq=[("Which is the best beach in Sri Lanka?", "It depends on the month. Mirissa and Unawatuna are favourites on the south coast from November to April, and Nilaveli, Pasikudah and Arugam Bay on the east coast from April to September."),
              ("Is it safe to swim in the sea in Sri Lanka?", "Many beaches have strong currents, especially in the monsoon season. Swim where locals swim, look for flags or lifeguards, and stay out of rough water.")]),
    dict(slug="cultural-triangle-sri-lanka-guide", date=D, title="Sri Lanka's Cultural Triangle: the essential sites", desc="A guide to the Cultural Triangle: Sigiriya, Anuradhapura, Polonnaruwa, Dambulla, Kandy and quieter ancient sites, with directions and tips.", build=triangle,
         quick="Sri Lanka's Cultural Triangle is the area between Anuradhapura, Polonnaruwa and Kandy, with five UNESCO World Heritage Sites: Anuradhapura, Polonnaruwa, Sigiriya, the Dambulla Cave Temple and the Sacred City of Kandy. Most travellers stay near Sigiriya or Dambulla for 2 to 3 days and visit the sites early in the morning.",
         faq=[("How many days do you need for the Cultural Triangle?", "Two to three days covers Sigiriya, Dambulla and Polonnaruwa. Add a day for Anuradhapura and Mihintale."),
              ("Sigiriya or Pidurangala: which should I climb?", "Do both if you can. Sigiriya has the frescoes, Mirror Wall and palace ruins. Pidurangala, next door, is cheaper and gives the classic view of Sigiriya Rock, best at sunrise or sunset.")]),
    dict(slug="sri-lanka-national-parks-and-wildlife", date=D, title="Where to see wildlife in Sri Lanka: national parks and more", desc="Where to see elephants, leopards, birds and whales in Sri Lanka: the best national parks, forest reserves and marine wildlife spots.", build=wildlife,
         quick="The best places to see wildlife in Sri Lanka are Yala National Park for leopards, Udawalawe for elephants all year, Minneriya and Kaudulla for the elephant Gathering (July to October), Wilpattu for a quieter safari, Sinharaja rainforest for endemic birds, and Mirissa for blue whales from November to April.",
         faq=[("Which national park is best for leopards in Sri Lanka?", "Yala National Park has one of the highest leopard densities in the world. Wilpattu is quieter and also good for leopards."),
              ("Where can you see elephants in Sri Lanka?", "Udawalawe National Park has elephants all year. Minneriya and Kaudulla host hundreds of elephants during the Gathering, from about July to October.")]),
    dict(slug="camping-in-sri-lanka", date=D, title="Camping in Sri Lanka: every campsite on the map", desc="Camping spots across Sri Lanka, from hill country campsites to riverside and national park camping, with access notes and the best season.", build=camping,
         quick="The most popular places to camp in Sri Lanka are the Knuckles range, Horton Plains, the riverside camps at Kitulgala, and tented camps near Yala, Udawalawe and Wilpattu. Camping inside national parks and forest reserves needs a permit from the Department of Wildlife Conservation or the Forest Department.",
         faq=[("Is wild camping allowed in Sri Lanka?", "Wild camping is not allowed inside national parks or forest reserves without a permit. On private land, ask the owner first. Organised campsites are the easiest option."),
              ("What should I pack for camping in the hill country?", "Warm layers, a rain jacket, a warm sleeping bag, a torch, leech socks and water. Hill country nights can drop below 10°C.")]),
    dict(slug="best-hikes-and-viewpoints-in-sri-lanka", date=D, title="Best hikes and viewpoints in Sri Lanka", desc="Sri Lanka's best hikes and viewpoints: Adam's Peak, Knuckles, Little Adam's Peak, Ella Rock and more, with access notes and seasons.", build=hikes, table_col="Elevation",
         quick="The best hikes in Sri Lanka are Adam's Peak (Sri Pada, 2,243 m, a night climb of about 5,500 steps), the Horton Plains loop to World's End, Ella Rock and Little Adam's Peak in Ella, Pidurangala Rock near Sigiriya, and the Knuckles range near Kandy. January to April usually has the clearest weather.",
         faq=[("When is the Adam's Peak season?", "The pilgrim season runs from the Unduvap Poya in December to Vesak in May. Outside it the path is quieter, wetter and the stalls are closed."),
              ("What is the easiest hike in Sri Lanka?", "Little Adam's Peak in Ella is one of the easiest and most rewarding, about 45 minutes each way on a good path.")]),
    dict(slug="jaffna-delft-island-and-the-north", date=D, title="Jaffna, Delft and the islands of the north: a travel guide", desc="How to visit Delft Island (Neduntheevu), Nainativu and the Jaffna Peninsula: wild ponies, the baobab tree, Dutch forts, Nallur and ferry tips.", build=jaffna, cover=["X-001"], table_col="Where",
         quick="To visit Delft Island (Neduntheevu), drive about an hour from Jaffna across the causeways to Kurikadduwan jetty on Punkudutivu and take the ferry, which takes about an hour. Plan a full day and go early. On the way, Nainativu has the Nagadeepa Purana Viharaya and Nagapooshani Amman Kovil.",
         faq=[("How do you get to Delft Island?", "Take a ferry from Kurikadduwan jetty on Punkudutivu, about an hour's drive from Jaffna. Seats are limited, so arrive early and check that day's ferry times locally."),
              ("What is there to see in Jaffna?", "Highlights include Nallur Kandaswamy Kovil, Jaffna Fort, the Jaffna Public Library, the islands of Nainativu and Delft, and Casuarina Beach.")]),
    dict(slug="hidden-places-waiting-for-a-first-photo", date=D, title="20 places in Sri Lanka waiting for their first photo", desc="Hidden waterfalls, caves and viewpoints in Sri Lanka that still have no traveller photo. Visit one and be the first to share it.", build=first_photo, numbered=True, table=False,
         quick="These are places on Sri Lanka Travel Map with a confirmed location but no traveller photo yet, mostly waterfalls, caves and viewpoints in the hill country. Visit one, take a photo and share it on the map, and yours becomes the picture every other traveller sees.",
         faq=[("How do I add a photo to a place?", "Open the place on the map, sign in and tap the button to share a photo. Your photo appears on the place for everyone, with your name.")]),
]

POSTS += MAG_POSTS
