"""Itineraries behind the trip quiz (trip-quiz/).

Every quiz answer (interest, style, number of days) is a list of day codes. Most codes point at a day of a
ready-made route in routes.json, so a change there also changes the quiz:
  c1..c5 Cultural Triangle, h1..h6 Hill Country, s1..s5 Southern Coast, n1..n6 Northern, w1..w7 Wildlife,
  a1..a8 Adventure, and d3.1, d7.2, d14.5, d21.9 for the 3, 7, 14 and 21 day routes.
DAYS holds the extra days that join two routes together or give a slower day.
expand() stops the build if a day would start in a different town from where the last one ended."""

ROUTES = {"c": "cultural-triangle-route", "h": "hill-country-route", "s": "southern-coast-route", "n": "northern-sri-lanka-route",
          "w": "wildlife-and-nature-route", "a": "adventure-route", **{f"d{n}.": f"sri-lanka-{n}-day-itinerary" for n in (3, 5, 7, 10, 14, 21)}}
START = "Colombo"
DAYS_OPTIONS = (3, 5, 7, 10, 14, 21)

# code: (from town, night's stop, title, stops, driving minutes, text)
DAYS = {
 # --- coast ---
 "mirissa-home": ("Unawatuna", "Colombo", "Mirissa, then home", ["V-006", "B-025"], 210, "Drive along the bay to Mirissa and walk out to Coconut Tree Hill while the light is soft. Swim and have lunch at Mirissa Beach, then take the expressway back to Colombo."),
 "mirissa-galle-home": ("Mirissa", "Colombo", "Last swim, Galle Fort and home", ["B-025", "HE-056"], 180, "Have a last swim at Mirissa Beach, walk the ramparts of Galle Fort on the way and take the expressway to Colombo."),
 "unawatuna-rest": ("Unawatuna", "Unawatuna", "A free day by the sea", ["HE-064"], 20, "Nothing you have to do today. Sleep in, swim, and read a book. If you get restless, go back to Galle Fort for sunset by Galle Lighthouse."),
 "mirissa-rest": ("Mirissa", "Mirissa", "A slow day in Mirissa", ["B-026"], 0, "Leave the car parked. Walk over the hill to Secret Beach, have a long lunch and watch the sun go down over the bay."),
 "tangalle-rest": ("Tangalle", "Tangalle", "Quiet coves around Tangalle", ["B-032"], 15, "Spend the day at Goyambokka Beach, a small, sheltered cove west of Tangalle. There is nowhere else you need to be."),
 "tangalle-udawalawe": ("Tangalle", "Udawalawe", "From the beach to the elephants", ["HE-031", "WL-003"], 105, "Climb to the cave paintings at Mulkirigala Rock Temple on the way inland, then see orphaned calves being fed at the Elephant Transit Home in Udawalawe."),
 "tangalle-swim-home": ("Tangalle", "Colombo", "A last swim, then home", ["B-030"], 180, "Stop for a swim at Dickwella Beach and lunch by the sea, then join the expressway for the drive back to Colombo."),
 "surf-1": ("Colombo", "Hikkaduwa", "Snorkel and surf in Hikkaduwa", ["WL-034", "B-014"], 135, "Leave Colombo early. Snorkel over the Hikkaduwa Coral Reef in the calm of the morning, then rent a board or take a lesson at Hikkaduwa Beach in the afternoon."),
 "surf-2": ("Hikkaduwa", "Weligama", "Galle Fort, Jungle Beach and Weligama", ["HE-056", "B-018", "B-024"], 100, "Walk the walls of Galle Fort early, swim at Jungle Beach below Rumassala hill, and reach Weligama Beach for a late afternoon surf."),
 "surf-3-home": ("Weligama", "Colombo", "Dawn surf and Mirissa", ["B-025", "V-006"], 190, "Get one more surf in at first light. Have breakfast at Mirissa Beach, walk to Coconut Tree Hill, then take the expressway to Colombo."),
 "surf-lake": ("Weligama", "Weligama", "Koggala Lake and Dalawella", ["WS-012", "B-019"], 60, "Give your shoulders a rest from surfing. Kayak among the islands of Koggala Lake, then try the rope swing and rock pool at Dalawella Beach."),
 "weligama-coast": ("Weligama", "Tangalle", "Whales, Dondra and Tangalle", ["HE-065", "HE-032", "WL-030"], 165, "From November to April, whale watching boats leave Mirissa, just along the coast, at about 6.30 am. Afterwards drive east past Dondra Lighthouse and the giant Buddha at Wewurukannala Vihara. In the evening, visit Rekawa Turtle Watch near Tangalle."),
 "mirissa-active": ("Mirissa", "Mirissa", "Learn to surf at Weligama", ["B-024", "B-026"], 30, "Take a surf lesson on the soft waves at Weligama Beach, ten minutes along the coast. Snorkel at Secret Beach in the afternoon if the sea is calm."),
 # --- Udawalawe, Yala ---
 "udawalawe-ella": ("Udawalawe", "Ella", "Dawn safari, then up to Ella", ["WL-002", "HE-037"], 150, "Elephants are almost certain in Udawalawe National Park at dawn. Drive on past the rock carvings at Buduruwagala and climb the pass to Ella by late afternoon."),
 "ella-udawalawe": ("Ella", "Udawalawe", "Diyaluma Falls and baby elephants", ["W-002", "WL-003"], 150, "Come down from the hills by way of Diyaluma Falls, the second highest in the country. At Udawalawe, watch orphaned calves being fed at the Elephant Transit Home."),
 "udawalawe-mirissa": ("Udawalawe", "Mirissa", "Dawn safari, then the sea", ["WL-002", "V-006"], 180, "See elephants at dawn in Udawalawe National Park. Drive down to the coast after breakfast and be on Coconut Tree Hill in Mirissa for sunset."),
 "colombo-udawalawe": ("Colombo", "Udawalawe", "Colombo to Udawalawe", ["WL-003"], 240, "Drive down in the morning and settle in near the park. In the afternoon, watch orphaned elephant calves being fed at the Elephant Transit Home before they go back to the wild."),
 "udawalawe-tissa": ("Udawalawe", "Tissamaharama", "Elephants at dawn, birds at dusk", ["WL-002", "WL-009"], 165, "Elephants are almost certain in Udawalawe National Park at dawn. Rest through the heat, then watch waders on the lagoons of Bundala National Park in the late afternoon."),
 "colombo-tissa": ("Colombo", "Tissamaharama", "Straight down to Yala country", ["WL-009", "HE-030"], 270, "Leave early and take the expressway south. Spend the late afternoon among the lagoons and birds of Bundala National Park, and the evening by the lake near Tissamaharama Stupa."),
 "yala-full": ("Tissamaharama", "Tissamaharama", "A full day in Yala", ["WL-001"], 60, "Be at the gate of Yala National Park when it opens and stay for the day, with a break in the shade at noon. A full day gives you the best chance of a leopard and sloth bears."),
 "tissa-udawalawe-home": ("Tissamaharama", "Colombo", "Udawalawe on the way home", ["WL-002", "WL-003"], 330, "Leave before light for a morning safari in Udawalawe National Park, where elephant herds are easy to find. See the calves at the Elephant Transit Home, then drive back to Colombo."),
 "tissa-coast": ("Tissamaharama", "Mirissa", "Along the south coast to Mirissa", ["HE-077", "V-006"], 180, "Take a slower morning after two early starts. Stop at Ussangoda, a strange plain of bare red earth above the sea, and end at Coconut Tree Hill in Mirissa."),
 # --- Cultural Triangle ---
 "sigiriya-slow": ("Sigiriya", "Sigiriya", "Sigiriya without the rush", ["HE-001"], 15, "Climb Sigiriya Rock Fortress at opening time, before the heat and the tour buses. Keep the afternoon for the pool, a village lunch or a nap."),
 "polonnaruwa-day": ("Sigiriya", "Sigiriya", "Polonnaruwa by bicycle", ["HE-010", "HE-011"], 120, "Hire a bicycle and take the whole morning over Polonnaruwa Ancient City. Finish at the four stone Buddhas of Gal Vihara, then drive back to Sigiriya."),
 "sigiriya-elephants": ("Habarana", "Habarana", "Sigiriya and more elephants", ["HE-001", "WL-004"], 90, "Climb Sigiriya Rock Fortress at opening time. In the afternoon take a jeep into Minneriya National Park, which is at its best from July to October. In other months ask locally where the herds are."),
 "colombo-habarana": ("Colombo", "Habarana", "Colombo to the elephant country", ["WL-005"], 255, "Drive north in the morning and check in around Habarana. Mid-afternoon, take a jeep into Kaudulla National Park to look for elephants around the old reservoir."),
 "habarana-kandy": ("Habarana", "Kandy", "South to Kandy", ["HE-012", "HE-018"], 165, "See the painted caves of Dambulla Cave Temple early, stop at Aluvihare Rock Temple near Matale, and reach Kandy in the afternoon."),
 "habarana-riverston": ("Habarana", "Riverston", "Dambulla to the Knuckles", ["HE-012", "H-012"], 180, "See Dambulla Cave Temple early, then drive into the Knuckles range. Riverston Gap is windy and often in cloud, with big views when it clears."),
 "sigiriya-riverston": ("Sigiriya", "Riverston", "Sigiriya at dawn, then the Knuckles", ["HE-001", "H-012"], 165, "Climb Sigiriya Rock Fortress at opening time. After lunch drive into the Knuckles range to Riverston Gap, which is windy, often in cloud, and has big views when it clears."),
 "riverston-kandy": ("Riverston", "Kandy", "Cliffs and a waterfall swim", ["H-011", "W-076"], 210, "Take the easy walk to the cliff edge at Pitawala Pathana, then the short trail to Sera Ella, a wide curtain of a waterfall. Reach Kandy by evening."),
 "sigiriya-kandy": ("Sigiriya", "Kandy", "Matale to Kandy", ["HE-019", "HE-018"], 150, "Break the drive at Nalanda Gedige, a small stone temple that mixes Hindu and Buddhist styles, and at Aluvihare Rock Temple, where the Buddhist scriptures were first written down."),
 # --- Kandy and the hills ---
 "kandy-hike": ("Kandy", "Kandy", "Hanthana ridge and the Temple of the Tooth", ["H-016", "HE-013"], 40, "Walk the grassy ridges of the Hanthana Mountain Range in the morning, with a guide if it is misty. Go to the Temple of the Sacred Tooth Relic for the evening ceremony."),
 "kandy-home": ("Kandy", "Colombo", "Gardens and the road home", ["HC-014", "HC-006"], 180, "Spend two hours in the Royal Botanic Gardens, Peradeniya, and drive back to Colombo after lunch over the Kadugannawa Pass, with a stop for the view of Bible Rock."),
 "kandy-tower-home": ("Kandy", "Colombo", "Ambuluwawa Tower and home", ["H-019", "HC-006"], 225, "Drive up to Ambuluwawa Tower near Gampola and climb the narrow outside spiral if you have a head for heights. Return to Colombo over the Kadugannawa Pass."),
 "kandy-temples": ("Kandy", "Kandy", "The three temples west of Kandy", ["HE-014", "HE-015", "HE-016"], 60, "Drive the 14th-century temple loop west of the city: Gadaladeniya Temple, Lankathilaka Temple and the carved wooden pillars of Embekke Devalaya."),
 "kandy-galle": ("Kandy", "Galle", "Kandy to Galle Fort", ["HC-014", "HE-056"], 300, "See the Royal Botanic Gardens, Peradeniya, when they open. The drive south takes most of the day, mainly on the expressway. Reach Galle Fort in time to walk the walls at sunset."),
 "galle-day": ("Galle", "Galle", "A day inside Galle Fort", ["HE-064", "B-017"], 25, "Wander the lanes, museums and cafes of the old town and see Galle Lighthouse. When it gets hot, Unawatuna Beach is ten minutes away."),
 "galle-home": ("Galle", "Colombo", "Masks, mangroves and home", ["HE-074", "H-045"], 180, "Take the coast road north. Look around the Ariyapala Mask Museum in Ambalangoda, then ride a boat through the mangroves of Madu Ganga before the last stretch to Colombo."),
 "kandy-kitulgala": ("Kandy", "Kitulgala", "Rafting at Kitulgala", ["H-047"], 150, "Drive over the hills to Kitulgala, the centre of white-water rafting in Sri Lanka. Raft the Kelani River in the afternoon with a licensed operator that gives you a helmet and life jacket."),
 "tea-rest": ("Nuwara Eliya", "Nuwara Eliya", "Tea and gardens", ["HC-007", "HC-015"], 45, "Tour Pedro Tea Estate and taste the tea with a view of the fields. Spend the afternoon in Hakgala Botanical Garden, or by a fire if it rains."),
 "tea-home": ("Nuwara Eliya", "Colombo", "A tea estate, then home", ["HC-007", "WL-020"], 300, "Tour Pedro Tea Estate early and walk through Victoria Park in the centre of town. Leave after lunch for the drive back to Colombo, which takes about five hours."),
 "ella-rest": ("Ella", "Ella", "An easy day in Ella", ["H-006", "W-011"], 30, "Little Adam's Peak is a gentle walk with one of the best views in the hills. Cool off beside Ravana Falls, then find a cafe with a view."),
 "ella-dunhinda": ("Ella", "Ella", "Dunhinda Falls", ["W-010"], 100, "Drive to Badulla and walk the forest trail to Dunhinda Falls, about 20 to 30 minutes each way. The spray gives the falls their name."),
 "ella-lipton": ("Ella", "Ella", "Sunrise at Lipton's Seat", ["H-008", "H-006"], 150, "Leave in the dark for sunrise at Lipton's Seat, and walk down through the tea if your legs allow. Climb Little Adam's Peak at the end of the afternoon."),
 "ella-diyaluma": ("Ella", "Ella", "Diyaluma's upper pools", ["W-003", "W-002"], 120, "Hike to the Upper Diyaluma Pools, natural rock pools above a 220 m drop, and see Diyaluma Falls from the road below. Go with a local guide, stay well back from the edge, and do not go after heavy rain."),
 "ella-home": ("Ella", "Colombo", "The way home", ["H-030"], 315, "Have a slow breakfast and walk to the Nine Arches Bridge to watch a train go over. The drive to Colombo takes most of the afternoon."),
 "ella-nuwaraeliya": ("Ella", "Nuwara Eliya", "Ella to Nuwara Eliya", ["HC-015", "H-035"], 120, "Go up through the tea by car or, when services are running, by train to Nanu Oya. See Hakgala Botanical Garden and end the day beside Gregory Lake."),
 "nuwaraeliya-tea": ("Nuwara Eliya", "Nuwara Eliya", "A tea estate and a park", ["HC-007", "WL-020"], 30, "Tour Pedro Tea Estate and taste the tea with a view of the fields. Spend the afternoon in Victoria Park, a good place for hill birds."),
 "nuwaraeliya-kandy": ("Nuwara Eliya", "Kandy", "Down the tea road to Kandy", ["HC-012", "W-006"], 135, "Follow the A5 down through the tea. Stop for a cup at Bluefield Tea Gardens and for the view of Ramboda Falls, and reach Kandy in the afternoon."),
 "nuwaraeliya-horton": ("Nuwara Eliya", "Nuwara Eliya", "Horton Plains and World's End", ["H-005", "W-013"], 120, "Leave at 5 am and walk the 9 km loop on Horton Plains to World's End and Baker's Falls before the mist comes in. Sleep it off in the afternoon."),
 "nuwaraeliya-nallathanniya": ("Nuwara Eliya", "Nallathanniya", "Down to the foot of Adam's Peak", ["V-029"], 135, "Drive past the Castlereigh Reservoir Viewpoint to Nallathanniya. Eat early and be in bed by 8 pm, because the climb starts at about 2 am."),
 "peak-kitulgala": ("Nallathanniya", "Kitulgala", "Adam's Peak by night", ["H-001"], 105, "Start up Adam's Peak at about 2 am. The climb of roughly 5,500 steps takes three to four hours and ends at sunrise. Sleep, have a big breakfast and drive down to Kitulgala."),
 "peak-home": ("Nallathanniya", "Colombo", "Adam's Peak, then home", ["H-001"], 240, "Start up Adam's Peak at about 2 am. The climb of roughly 5,500 steps takes three to four hours and ends at sunrise. Sleep for a few hours before the drive back to Colombo."),
 "kitulgala-home": ("Kitulgala", "Colombo", "White water and home", ["H-047"], 135, "Raft the Kelani River at Kitulgala in the morning with a licensed operator, then drive back to Colombo after lunch."),
}
LL = {"Riverston": [7.525, 80.735], "Galle": [6.0329, 80.2168]}

def _(s): return s.split()
PLANS = {
 "beach.relax": {
  3: _("s1 s2 mirissa-home"), 5: _("s1 s2 s3 s4 s5"), 7: _("s1 s2 unawatuna-rest s3 mirissa-rest s4 tangalle-swim-home"),
  10: _("s1 s2 unawatuna-rest s3 s4 tangalle-udawalawe udawalawe-ella ella-rest d21.16 ella-home"),
  14: _("s1 s2 unawatuna-rest s3 s4 tangalle-rest tangalle-udawalawe udawalawe-ella ella-rest d21.16 ella-nuwaraeliya nuwaraeliya-tea nuwaraeliya-kandy d3.3")},
 "beach.adventure": {
  3: _("surf-1 surf-2 surf-3-home"), 5: _("surf-1 surf-2 a7 weligama-coast s5"), 7: _("surf-1 surf-2 a7 weligama-coast tangalle-udawalawe udawalawe-ella h6"),
  10: _("surf-1 surf-2 surf-lake a7 weligama-coast tangalle-udawalawe udawalawe-ella a5 ella-diyaluma h6"),
  14: _("surf-1 surf-2 surf-lake a7 weligama-coast tangalle-udawalawe udawalawe-ella a5 ella-diyaluma ella-nuwaraeliya nuwaraeliya-horton nuwaraeliya-nallathanniya peak-kitulgala kitulgala-home")},
 "mountains.relax": {
  3: _("h1 h3 tea-home"), 5: _("h1 h3 h4 h5 h6"), 7: _("h1 h2 h3 tea-rest h4 h5 h6"),
  10: _("h1 h2 h3 tea-rest h4 h5 ella-rest ella-udawalawe udawalawe-mirissa mirissa-galle-home"),
  14: _("d3.1 sigiriya-slow sigiriya-kandy h2 h3 tea-rest h4 h5 ella-rest ella-dunhinda ella-udawalawe udawalawe-mirissa mirissa-rest mirissa-galle-home")},
 "mountains.adventure": {
  3: _("a1 a2 peak-home"), 5: _("a1 a2 a3 a4 h6"), 7: _("a1 a2 a3 a4 a5 ella-diyaluma h6"),
  10: _("a1 a2 a3 a4 a5 ella-lipton a6 surf-lake a7 a8"),
  14: _("d3.1 sigiriya-riverston riverston-kandy kandy-hike kandy-kitulgala a2 a3 a4 a5 ella-lipton a6 surf-lake a7 a8")},
 "wildlife.relax": {
  3: _("colombo-udawalawe udawalawe-mirissa w7"), 5: _("colombo-udawalawe udawalawe-tissa w6 mirissa-rest w7"),
  7: _("colombo-habarana w3 w4 w5 w6 mirissa-rest w7"), 10: _("colombo-habarana sigiriya-elephants w3 tea-rest w4 w5 w6 mirissa-rest s4 s5"),
  14: _("w1 w2 sigiriya-elephants habarana-kandy h2 h3 nuwaraeliya-tea w4 w5 w6 mirissa-rest s4 tangalle-rest tangalle-swim-home")},
 "wildlife.adventure": {
  3: _("colombo-tissa yala-full tissa-udawalawe-home"), 5: _("colombo-udawalawe udawalawe-tissa yala-full tissa-coast w7"), 7: _("w1 w2 w3 w4 w5 w6 w7"),
  10: _("w1 w2 sigiriya-elephants w3 w4 w5 w6 mirissa-active s4 s5"),
  14: _("w1 w2 sigiriya-elephants habarana-riverston riverston-kandy kandy-hike h3 w4 w5 yala-full tissa-coast mirissa-active s4 s5")},
 "culture.relax": {
  3: _("d3.1 d3.2 d3.3"), 5: _("d3.1 sigiriya-slow polonnaruwa-day c5 kandy-home"), 7: _("c1 c2 c3 sigiriya-slow polonnaruwa-day c5 kandy-home"),
  10: _("c1 c2 c3 sigiriya-slow polonnaruwa-day c5 kandy-temples kandy-galle galle-day galle-home"),
  14: [f"d14.{i}" for i in range(1, 15)]},
 "culture.adventure": {
  3: _("d3.1 d3.2 d3.3"), 5: _("c1 c2 c3 c4 c5"), 7: _("c1 c2 c3 c4 c5 kandy-temples kandy-tower-home"),
  10: _("c1 c2 c3 c4 c5 kandy-temples h3 h4 h5 h6"),
  14: _("c1 c2 n2 n3 n4 n5 d21.7 d21.8 d21.9 d21.10 d21.11 d21.12 kandy-temples kandy-tower-home")},
}
for k in PLANS: PLANS[k][21] = [f"d21.{i}" for i in range(1, 22)]

# With three weeks everyone gets the full loop of the island, plus one line on how to tilt it.
TILT = {"beach": "Three weeks is enough to circle the island. For more beach, take a night from Anuradhapura and one from Kandy, and spend them in Trincomalee (April to September) or Mirissa (December to April).",
        "mountains": "Three weeks is enough to circle the island. For more mountains, skip the days in Jaffna and spend them in Haputale, the Knuckles range or on Adam's Peak.",
        "wildlife": "Three weeks is enough to circle the island. For more wildlife, skip the days in Jaffna and add Wilpattu National Park near Anuradhapura and a day in Udawalawe National Park.",
        "culture": "Three weeks is enough to circle the island. It takes in the ancient cities, Jaffna, Kandy and Galle, so there is no need to change much."}

def _route_day(code, routes):
    for pre, slug in sorted(ROUTES.items(), key=lambda x: -len(x[0])):
        if code.startswith(pre) and code[len(pre):].isdigit():
            r = routes[slug]; n = int(code[len(pre):])
            return r, r["plan"][n-1], (r["start"] if n == 1 else r["plan"][n-2]["base"])
    raise SystemExit(f"quiz: unknown day code {code}")

def expand(routes_list, by):
    """-> (days by code, plans by 'interest.style.days'). Raises if the pieces no longer fit together."""
    routes = {r["slug"]: r for r in routes_list}
    ll = {**LL, **{d["base"]: d["base_ll"] for r in routes_list for d in r["plan"]}}
    days, plans = {}, {}
    for key, lens in PLANS.items():
        for n, codes in lens.items():
            if len(codes) != n: raise SystemExit(f"quiz: {key}.{n} has {len(codes)} days")
            at, seen = START, set()
            for c in codes:
                if c in DAYS:
                    frm, base, title, stops, mins, text = DAYS[c]; src = None; tip = ""
                else:
                    r, d, frm = _route_day(c, routes)
                    base, title, stops, mins, text, tip, src = d["base"], d["title"], d["stops"], d["drive_min"], d["text"], d.get("tip") or "", r["slug"]
                if frm != at: raise SystemExit(f"quiz: {key}.{n}: day {c} starts in {frm} but the traveller is in {at}")
                bad = [s for s in stops if s not in by]
                if bad: raise SystemExit(f"quiz: {c} uses unknown places {bad}")
                rep = seen & set(stops)
                if rep and n != 21: print(f"  quiz note: {key}.{n} repeats {[by[x]['name'] for x in rep]} on {c}")
                seen |= set(stops); at = base
                days[c] = {"t": title, "b": base, "ll": [round(x, 4) for x in ll[base]], "s": stops, "m": mins, "x": text, **({"tip": tip} if tip else {}), **({"r": src} if src else {})}
            plans[f"{key}.{n}"] = codes
    return days, plans
