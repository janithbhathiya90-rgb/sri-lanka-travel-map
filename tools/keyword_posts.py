"""Guides written for searches that had no page of their own (keyword research, 28 December 2026).
They are published in blog/ like every other guide. Same rules as magazine_posts.py: own words, no prices or opening hours,
and only facts from the place notes or from the sources listed at the end of a page.
Road distances come from tools/distances.py or were measured with the same road graph (tools/route_legs.py)."""
from magazine_posts import _items, _table, _sources
from distances import trip, matrix

DK = "2026-12-28"
SAFE = "<li><b>Turn back when the water turns brown.</b> Rain far upstream can make a stream rise in minutes, even if it is dry where you stand.</li>"

def _ul(title, rows): return f"<h2>{title}</h2><ul class=\"picks\">" + "".join(rows) + "</ul>"
def _b(b, t): return f"<li><b>{b}</b> {t}</li>"

# ---------- hidden waterfalls ----------
def hidden_falls(c):
    items = _items(c, [
        ("W-004", "189 m · long rural drive", "The third-highest waterfall in the country, and yet hardly anyone goes. It drops in two parts near Walapane, on a stream that starts below Pidurutalagala. Signs are few, so save the pin and ask in the last village."),
        ("W-012", "50 m · 1 km walk", "Not one fall but a wall of small ones, side by side in a green valley. Many people call it the widest waterfall in Sri Lanka. Go on a weekday, because it is no longer a secret with local groups."),
        ("W-046", "40 m · short walk", "Only about 4 km from Bomburu Ella, so see both on one trip. It falls in one long, thin tail. Do not mix it up with Ravana Falls near Ella, which has almost the same name."),
        ("W-019", "100 m · roadside", "A broad fall between two tea estates, with a name taken from Macbeth. The road from Ramboda or Kotmale is slow and beautiful, and most tour vans never turn off for it."),
        ("W-080", "127 m · rural road", "The tallest fall in the Kelani river basin, near Yatiyantota. It combines well with a night in Kitulgala, and it is one of the few really high falls you can reach from Colombo in a morning."),
        ("W-057", "141 m · walk needed", "A tall fall near Gilimale at the edge of the Peak Wilderness, the great forest around Adam's Peak. Take a local guide, as this is wet, leechy forest where paths are easy to lose."),
        ("W-059", "68 m · narrow estate road", "In the hills between Ratnapura and Balangoda. The road runs through tea and is rough in places, so go in a high vehicle and leave the afternoon free."),
        ("W-055", "40 m · 2 km walk", "Named after the Sinhala word for dust, because the water breaks into fine spray. It stands where the hills drop to the dry plains near Kalthota, so the walk can be hot. Carry water and a hat."),
        ("W-050", "60 m · near the A4", "An easy extra stop for anyone driving the southern edge of the hill country past Belihuloya. Most people rush by on the way to Haputale."),
        ("W-076", "10 m · steps", "Small, but with something the big ones do not have: a cave behind the water. Steps lead in, and you look out through the curtain of the fall. Combine it with Riverston and Pitawala Pathana."),
        ("W-069", "101 m · 1 km walk", "On the hot, eastern side of the Knuckles, with a natural pool at its foot. It suits a trip from Kandy to Mahiyangana by the winding 18 Bend road."),
        ("W-043", "Forest walk · guide", "A small fall in the forest below Ella. You will not find a big sign. Ask your guesthouse for a guide, and use it as a quiet morning before the crowds reach the Nine Arches Bridge.")])
    intro = ["Everyone stops at Ramboda, Devon and Ravana Falls. They are lovely, and they are also beside the main road. The falls on this page need a little more: a village road, a short walk or a question to a shopkeeper.",
             "All 12 are marked on our map, and each one has something worth the extra hour. We left out falls where we could not confirm the location or the way in."]
    outro = ["A hidden waterfall stays beautiful only if visitors take their rubbish home. If you reach one of these, share a photo on the map so the next traveller knows what the path looks like."]
    return items, intro, outro
def hidden_falls_body(c):
    return (_ul("Before you go to a quiet waterfall", [
        _b("Go with someone.", "Phone signal is weak in most of these valleys."), SAFE,
        _b("Do not jump.", "Pools hide rocks and logs, and most falls have no lifeguard and no rescue rope."),
        _b("Dress for leeches.", "In the wet hills, wear long socks and carry salt or soap."),
        _b("Ask before you cross an estate.", "Many paths run through private tea land. A polite word is almost always enough.")])
        + _table("Which hidden waterfall suits your route", ["You are staying in", "Go to", "Time to allow"], [
            ["Nuwara Eliya", "Bomburu Ella and Rawan Ella", "Most of a day"], ["Ratnapura", "Alupola Ella or Mapalana Falls", "Half to a full day"], ["Kitulgala or Colombo", "Olu Ella", "Half a day from Kitulgala"],
            ["Belihuloya", "Doowili Ella and Surathali Ella", "A full day"], ["Matale or Kandy", "Sera Ella with Riverston", "A full day"], ["Ella", "The Secret Waterfall", "Half a day"]])
        + "<h2>12 hidden waterfalls worth finding</h2>")

# ---------- hidden beaches ----------
def hidden_beach(c):
    items = _items(c, [
        ("B-026", "South · Nov to Apr", "The name gives it away, but it is still quieter than Mirissa's main beach. Rocks close off a natural pool where you can swim on calm days. The lane down is steep."),
        ("B-018", "South · Nov to Apr", "A small cove with forest behind it, on the far side of the hill from Unawatuna. Come before 9 am. By afternoon it is not hidden at all."),
        ("B-033", "South · Nov to Apr", "A secluded cove just west of Tangalle, and true to its name when you visit early on a weekday."),
        ("B-036", "South · Nov to Apr", "A long, empty beach with a lagoon behind it, east of Tangalle. It is a beach for walking. The open sea here is strong, so swim somewhere more sheltered."),
        ("B-016", "South-west · Nov to Apr", "One stop past Hikkaduwa, and much calmer. This was once the trading place for jaadi, Sri Lanka's salted fish, and it is still a working fishing village."),
        ("B-038", "South · Nov to Apr", "The sand runs below a bare plateau of red earth that looks like another planet. Come late in the day, when the colour is strongest. There is almost no shade."),
        ("B-045", "East · Apr to Sep", "The end of the road before Kumana National Park, with a Murugan temple, rocks and a surf break. Bring all your food and water, and drive in daylight because of elephants."),
        ("B-049", "East · Apr to Sep", "A quiet beach north of Pasikudah with a reef in water only 1 to 1.5 m deep. It is a marine sanctuary, so float over the coral and never stand on it."),
        ("B-056", "North-east · Apr to Sep", "White sand beside a seaside temple near Pulmoddai. Dress modestly on the temple side of the beach."),
        ("B-062", "North-east · Apr to Sep", "Wide, sandy and mostly empty. Places to eat and stay are few, so plan it as a stop on the way between Trincomalee and Jaffna."),
        ("B-060", "North · Apr to Sep", "Sand dunes up to about 16 m high and a church half buried in the sand, close to the northern tip of the island."),
        ("B-064", "North-west · Dec to Apr", "A remote strip on the Kalpitiya peninsula with a few eco-lodges and very little else. From May to October the wind takes over and the kitesurfers arrive."),
        ("B-066", "West · Nov to Apr", "An easy escape from Negombo, about 27 km further north. Long, open and local, with fishing boats under coconut trees. The sea can be rough.")])
    intro = ["Sri Lanka has more than 1,300 km of coast, and most visitors share about ten beaches of it. Drive a little further and you can still have a bay to yourself.",
             "These 13 hidden beaches go round the island, so there is a choice in every season. Some are for swimming and some are only for walking, and we say which."]
    outro = ["If you want calm water first and a quiet beach second, start with our list of the best beaches for swimming. Leave nothing behind on the sand, because these places have nobody to clean up after us."]
    return items, intro, outro
def hidden_beach_body(c):
    return (_table("Secluded beaches by season", ["When you travel", "Look here", "Quiet beaches"], [
        ["November to April", "South and west coast", "Secret Beach, Silent Beach, Dodanduwa, Ussangoda, Marawila"], ["April to September", "East and north coast", "Okanda, Kayankerni, Arisimale, Mullaitivu, Manalkadu"], ["October", "Between seasons", "Ask locally. The sea can be rough on both sides"]])
        + _ul("Staying safe on an empty beach", [
            _b("Nobody is watching.", "Quiet beaches have no lifeguards. If you are alone, stay out of deep water."),
            _b("Ask a fisherman.", "They know the current and where the rocks are."),
            _b("Bring water, food and cash.", "Most of these places have no shops."),
            _b("Leave before dark.", "In the south-east and the north, elephants use the same small roads.")])
        + "<h2>13 hidden beaches around the island</h2>")

# ---------- natural pools ----------
def pools(c):
    items = _items(c, [
        ("W-003", "Rock pools · steep hike", "Pools in smooth rock at the very top of Diyaluma, with the lowlands spread out below. It is the most famous natural pool in the country for good reason. Go with a local guide, stay well back from the edge and never go after heavy rain."),
        ("H-046", "River pools · easy", "Clear, cool water between big stones beside the A4. Families stop here on the way to the hill country. It is one of the simplest places to bathe if you are driving between Ratnapura and Haputale."),
        ("W-051", "River pools · short walk", "Rock pools a little way above Belihuloya town. Fewer people walk this far, so it is often calmer than the roadside pools."),
        ("W-047", "Waterfall pool · easy", "A local bathing spot off the road between Ella and Wellawaya. It is warm down here, so a dip feels good after a morning in the hills."),
        ("W-076", "Waterfall pool · steps", "A pool below a wide curtain of water, with a cave behind the fall. The rocks are always wet, so wear shoes that grip."),
        ("W-069", "Waterfall pool · 1 km walk", "A pool at the foot of a 101 m fall on the dry side of the Knuckles. Keep away from the point where the water lands."),
        ("W-084", "Waterfall pool · easy", "A small fall with a bathing pool inland from Kalutara, about 60 km from Colombo. This is the easy one for a half-day trip from the city."),
        ("H-034", "Built pool · ticket", "The lake itself is deep and swimming in it is not allowed. Next to it is a separate pool filled by the same mountain spring, and that is where you swim. It is cold."),
        ("H-015", "River · remote", "Villagers in Meemure bathe in the Heen Ganga, and guests do the same. Your host will show you the safe place. The drive in is long, so stay a night."),
        ("H-052", "Spring by the sea", "A stone tank of fresh spring water, a few steps from the ocean. It is a sacred place next to a very old Shiva temple, with separate pools for men and women, so follow local customs."),
        ("B-019", "Sea pool · Nov to Apr", "Rocks hold back the waves and leave a calm pool near the shore, close to Unawatuna. Good for a gentle swim in season."),
        ("B-020", "Sea pools · Nov to Apr", "Pools cut into the reef, which you can see best at low tide. Wear shoes, and look for sea urchins before you step."),
        ("B-027", "Reef lagoon · all year inside the reef", "The reef makes a wide natural pool near Matara. Local families come at weekends, and turtles come to feed. Look, but do not touch."),
        ("H-049", "Hot spring · dry zone", "Warm water in bathing tanks near Sooriyawewa. Go early in the morning, when the air is cooler than the water."),
        ("H-050", "Hot spring · dry zone", "A group of springs of different heat near Maha Oya town. Test the water with your hand first, because some are too hot to touch for long.")])
    intro = ["You do not need a hotel pool in Sri Lanka. There are river pools in the hills, rock pools in the reef and even hot springs in the dry zone.",
             "We chose 15 natural swimming pools and bathing places with a known way in. For each one you will see what kind of pool it is and how hard it is to reach."]
    outro = ["Bathing in rivers is part of daily life here. Women usually wear a cloth or a T-shirt and shorts, so cover up a little in villages, and do not use soap in the water."]
    return items, intro, outro
def pools_body(c):
    return (_table("Natural pools by area", ["You are near", "Pool", "Good to know"], [
        ["Colombo", "Thudugala Ella", "About 60 km, inland from Kalutara"], ["Kandy", "Sembuwatta spring pool", "Ticket at the gate, steep road"], ["Galle", "Dalawella and Thalpe", "Calm sea needed, November to April"],
        ["Ella", "Ellewala Falls, Upper Diyaluma", "The first is easy, the second is a steep hike"], ["Belihuloya", "Belihul Oya and Pahanthudawa", "Two pools on one river"], ["Jaffna", "Keerimalai", "Sacred spring, dress modestly"]])
        + _ul("Rules that keep people alive", [SAFE,
            _b("Never swim at Aberdeen Falls or at the foot of any big fall.", "The current pulls you under, and people have drowned."),
            _b("Sit, do not stand, near an edge.", "Wet rock is as slippery as ice."),
            _b("Check the depth first.", "Water levels change with the season and with dams upstream."),
            _b("Keep children within reach.", "Most natural pools have no fence and no guard.")])
        + "<h2>15 natural pools and springs</h2>")

# ---------- hidden Kandy ----------
def hidden_kandy(c):
    items = _items(c, [
        ("HE-017", "6 km · 45 minutes", "A small temple cut into a rock, with paintings that experts rate among the best of the Kandyan period. You will probably share it with one monk and a few birds."),
        ("HE-015", "11 km · 45 minutes", "A tall white temple on bare rock above the paddy fields. Climb the old steps from the lower side for the best first view."),
        ("HE-014", "12 km · 30 minutes", "Built of stone in 1344, with a South Indian style that you do not see elsewhere around Kandy. Look for the long inscription cut into the rock."),
        ("HE-016", "15 km · 45 minutes", "Come for the wooden pillars of the drummers' hall. Try to find the wrestlers, the dancers and the double-headed eagle."),
        ("V-043", "In town · 20 minutes", "A view over the town from beside one of the two leading monasteries of Kandy. It is a place where monks live and study, so dress modestly and keep your voice low."),
        ("H-016", "5 km · half a day", "Seven grassy peaks on the edge of town. Locals and students walk here at weekends, but few visitors know that Kandy has a mountain range at its back door."),
        ("HE-071", "5 km · 1 hour", "An old tea factory turned museum. The tea room on the top floor is worth the ride on its own."),
        ("W-070", "22 km · half a day", "A waterfall in the gardens of a hill hotel, on a road through tea and spice country. Ask at the hotel gate before you walk in."),
        ("H-034", "29 km · half a day", "A spring-fed lake between tea and pine trees. The road is steep and narrow, which keeps the big buses away."),
        ("HC-006", "16 km · 20 minutes", "Most cars race through the pass on the way from Colombo. Stop for the hole cut through the rock in the 1820s, the tower and the view to Bible Rock."),
        ("H-041", "29 km · 1 hour", "The highest dam in Sri Lanka, holding back a long lake between the hills. The viewpoint is on the road to Mahiyangana."),
        ("H-017", "24 km · a full day", "A forest hike on the ridge that once protected the Kandyan kingdom. Start early, take a guide and carry water."),
        ("H-015", "72 km · stay a night", "The wild end of Kandy District: a village below a needle of rock, with a road that takes longer than the map suggests.")])
    intro = ["Most people see the Temple of the Tooth, walk round the lake, visit the botanical garden and leave. That is a good day, but the hills around Kandy hide much more.",
             "These 13 hidden places in Kandy start in the town itself and move outwards. The first number is the distance by road from the lake, and the second is how long to spend there."]
    outro = ["For the famous sights and a one-day plan, see our main Kandy guide. For longer walks, see the hiking places near Kandy."]
    return items, intro, outro
def hidden_kandy_body(c):
    return ("<h2>A one-day loop of quiet Kandy</h2><p>The three old temples lie close together south-west of the town, so they make the best first trip. Hire a tuk-tuk for the morning and agree the price before you leave.</p>"
        + _table("Quiet Kandy in one day", ["Time", "Where", "Why now"], [["8:00 am", "Degaldoruwa Cave Temple", "Cool, quiet and close to town"], ["10:00 am", "Gadaladeniya, Lankathilaka and Embekke", "See all three before the midday heat"], ["1:00 pm", "Lunch near Pilimathalawa", "The village is known for brass work"], ["2:30 pm", "Ceylon Tea Museum", "Indoors for the hottest hours, or for rain"], ["4:30 pm", "Hanthana slopes or the Asgiriya view", "Soft light over the town"]])
        + _ul("Good to know", [_b("Dress for temples.", "Cover shoulders and knees, and take off shoes and hats."), _b("Carry small notes.", "Some of these temples ask for a small fee."), _b("Rain comes late.", "Afternoon showers are common from October to December, so walk in the morning.")])
        + "<h2>13 hidden places in and around Kandy</h2>")

# ---------- near Colombo ----------
def near_colombo(c):
    items = _items(c, [
        ("HE-024", "11 km · Half a morning", "One of the holiest Buddhist temples in the country, with wall paintings that cover the inner rooms. It is close enough for a visit before breakfast."),
        ("B-001", "South edge of the city · Evening", "The easy beach evening. Take the coastal train, walk on the sand and stay for the sunset below the old governor's house."),
        ("H-044", "24 km · Half a day", "Flat, quiet water behind the coast, made for a slow boat ride or lunch by the lake."),
        ("WL-022", "26 km · Half a day", "A marsh between Colombo and Negombo. Take the early boat for birds and water monitors."),
        ("HC-016", "32 km · Half a day", "The garden where Asia's first rubber trees were planted. It has wide lawns and shade, and far fewer people than Peradeniya."),
        ("WS-013", "36 km · Half a day", "Fishing boats, mangroves and an old Dutch canal. It is also the simplest trip if your flight leaves in the evening."),
        ("B-005", "43 km · Half a day", "A wide beach at the mouth of the Kalu Ganga. Combine it with Kalutara Bodhiya, the white stupa by the bridge that you can walk inside."),
        ("HC-018", "51 km · Half a day", "A young garden with rainforest trees, near Avissawella. Add the old stone temple of Berendi Kovil close by."),
        ("AR-008", "About 55 km · 1 hour", "A half-finished stone temple from the time of King Rajasinghe I, with a dark story behind it."),
        ("H-053", "69 km · Full day", "A huge cave reached by temple steps, where people lived tens of thousands of years ago. A trip for anyone who likes history without crowds."),
        ("AR-006", "70 km · 1 hour", "A great flat-topped brick stupa just off the Kandy road, at the birthplace of King Parakramabahu I."),
        ("HE-076", "72 km · Full day with Bentota", "A dreamy garden of statues, steps and shade, made by the artist Bevis Bawa over 60 years."),
        ("B-008", "80 km · Full day", "The classic beach day from Colombo: river boat, water sports and a long golden beach. The expressway makes it quick."),
        ("W-056", "81 km · Full day", "The best-known waterfall within a day trip of the city. Go on a weekday."),
        ("H-047", "88 km · Full day or overnight", "White-water rafting on the Kelani river, plus jungle walks. Rafting depends on the water level, so call before you leave home."),
        ("WL-031", "88 km · Full day", "Elephants at the river, on the way to Kandy. Read our notes on the place page and decide if it suits you."),
        ("WL-029", "92 km · Full day with Bentota", "Turtle hatcheries beside the Galle Road. Choose one that lets you watch and does not ask you to hold the animals."),
        ("H-018", "101 km · Full day, steep walk", "A table-shaped mountain with a hard final climb and a huge view. For fit groups who start before sunrise."),
        ("H-045", "104 km · Full day", "A boat safari among mangroves and tiny islands at Balapitiya. The late afternoon is cooler and better for birds."),
        ("HE-064", "125 km · Full day", "Galle in a day is easy by the expressway. Walk the walls, have lunch in the fort and be back by night.")])
    intro = ["You do not have to pack a bag to get out of the city. Beaches, waterfalls, gardens and a river for rafting are all within about two and a half hours of Colombo.",
             "These are 20 places to visit near Colombo for a one-day trip, nearest first. Distances are by road from Colombo Fort, so leave before 7 am if you want an easy drive out."]
    outro = ["Have only one free day? Take Kitulgala for adventure, Bentota for the beach or Bopath Falls for a waterfall. For a night away, look at our ready-made routes and long weekend plans."]
    return items, intro, outro
def near_colombo_body(c):
    return (_table("Best one-day trips near Colombo by group", ["Going with", "Try", "Why"], [
        ["Couples", "Bentota with Brief Garden, or Galle Fort", "Slow lunch, gardens and sunset"], ["Young children", "Henarathgoda garden, Negombo lagoon, Kalutara beach", "Short drives and room to run"], ["Friends", "Kitulgala rafting, Bible Rock", "A full, active day"],
        ["Parents and grandparents", "Kelaniya temple, Kalutara Bodhiya, Bolgoda Lake", "Little walking"], ["Between flights", "Negombo lagoon or Muthurajawela", "Both close to the airport"]])
        + _ul("How to make a day trip work", [
            _b("Beat the traffic.", "Leaving the city after 7 am can add an hour. The same is true when you return between 5 and 7 pm."),
            _b("Use the right road.", "The Southern Expressway is quick for Bentota, Galle and Kalutara District. For Kitulgala and Ratnapura you use the ordinary road through Avissawella."),
            _b("Go by train where you can.", "Mount Lavinia, Kalutara and Bentota are on the coastal line. Check our train page first."),
            _b("Avoid Poya weekends.", "Everyone has the same idea, and waterfalls and beaches fill up.")])
        + '<p>Looking only for a swim or a photo stop in the forest? See the <a href="waterfalls-near-colombo.html">waterfalls near Colombo</a>. Hoping to stay in the city? See <a href="../explore/colombo-district.html">places to visit in Colombo</a>.</p>'
        + "<h2>20 places near Colombo, nearest first</h2>")

# ---------- Mirissa ----------
def mirissa(c):
    items = _items(c, [
        ("B-025", "In Mirissa · Any time", "Start here. Swim in the middle of the bay in season, walk out to Parrot Rock when the tide is low and choose a table on the sand for the evening."),
        ("V-006", "In Mirissa · Sunrise or sunset", "The palm-covered red headland from a thousand photos. Sunrise is quiet. At sunset you will share it."),
        ("WL-026", "Harbour · Early morning", "Boats leave at about 6 to 7 am and stay out 3 to 5 hours. Blue whales are the prize, from about November to April. Choose a boat that keeps its distance, and take a seasickness tablet before you board."),
        ("B-026", "In Mirissa · Morning", "A rocky cove with a natural pool, up and over the hill. Good for a swim and snorkel when the sea is calm."),
        ("B-024", "6 km · Morning", "The best place in Sri Lanka to stand up on a surfboard for the first time. Schools line the bay, and the sand is soft when you fall."),
        ("B-028", "8 km · Afternoon", "Mirissa without the music. A surf beach with a slower pace, next to Polhena."),
        ("WS-011", "10 km · Morning", "Shallow water inside a reef where turtles feed. Go with a guide who does not touch them, and keep your fins off the coral."),
        ("HE-059", "11 km · 30 minutes", "A Dutch fort so small that you can walk around it in minutes, in the shape of a star."),
        ("B-022", "13 km · Afternoon", "Surf breaks and cafés strung along the main road, with stilt fishermen further on towards Koggala."),
        ("HE-033", "16 km · 45 minutes", "A giant Buddha above a long underground passage covered in paintings. It is a good choice for a rainy hour."),
        ("HC-013", "17 km · 2 hours", "See how low-country tea is grown and taste the white tea that made the estate famous."),
        ("HE-034", "19 km · 1 hour", "The southern tip of the island, with a blue Vishnu shrine and, close by, the tallest lighthouse in Sri Lanka."),
        ("B-031", "33 km · Half a day", "A small horseshoe bay with waves for learners and plenty of places for lunch. Stop at the giant Buddha of Wewurukannala on the way."),
        ("X-033", "37 km · 45 minutes", "Sea water shoots up through a crack in the rock. It works best when the sea is rough, so it is a good plan for a windy day.")])
    intro = ["Mirissa is small. You can walk from one end of the bay to the other in 15 minutes, and that is part of the charm. But it also sits in the middle of the best stretch of the south coast.",
             "Here are 14 things to do in Mirissa and close by, with the distance by road and the best time of day for each one."]
    outro = ["Two full days are enough for Mirissa itself. Add a third if you want a surf lesson in Weligama or a day trip to Galle."]
    return items, intro, outro
def mirissa_body(c):
    return ("<h2>Two days in Mirissa</h2>" + _table("A simple 2-day plan for Mirissa", ["When", "Day 1", "Day 2"], [
        ["Early morning", "Whale watching boat", "Sunrise at Coconut Tree Hill"], ["Late morning", "Rest and a late breakfast", "Snorkel at Polhena or surf at Weligama"], ["Afternoon", "Secret Beach", "Star Fort, Weherahena and Dondra"], ["Evening", "Dinner on the sand", "Sunset from Parrot Rock at low tide"]])
        + _ul("What to do when", [
            _b("It rains:", "visit Weherahena temple, the tea estate at Handunugoda or Galle Fort, where there are shops and cafés to hide in."),
            _b("You have children:", "pick Polhena for calm water, a short surf lesson for older ones and a turtle visit at Rekawa on a night when they can stay up late."),
            _b("It is evening:", "tables come out on the sand after sunset. Some places play music until late, so book a room away from the beach if you sleep early."),
            _b("It is May to September:", "the sea is rough and whale boats mostly stop. Treat Mirissa as a stop on a land trip, or go to the east coast instead.")])
        + f"<p>Mirissa is about {trip('Colombo', 'Mirissa')} from Colombo by the Southern Expressway, {trip('Galle', 'Mirissa')} from Galle and {trip('Ella', 'Mirissa')} from Ella, without stops or heavy traffic. The coastal train also stops here.</p><h2>14 things to do in and around Mirissa</h2>")

# ---------- viewpoints ----------
def viewpoints(c):
    items = _items(c, [
        ("X-034", "Easy · lift", "The highest view in Colombo, over the city, the port and the sea. Go up an hour before sunset and you get day, dusk and lights with one ticket."),
        ("V-006", "Easy · 10-minute walk", "A palm-covered headland above the south coast. Low, but hard to beat for colour."),
        ("H-024", "Easy · road to the top", "A giant white Buddha sits on this rock and looks over Kurunegala, its lake and a ring of other rocks with animal names."),
        ("H-008", "Easy by tuk-tuk, or a long walk", "On a clear morning you can see from the tea hills almost to the sea. Be there by 7 am, because cloud usually fills the valley later."),
        ("H-006", "Easy · 45 minutes", "The best return for the least effort in the hill country. You look straight across the Ella Gap."),
        ("H-011", "Easy · 20 minutes", "A flat meadow that ends in a cliff. People call it Mini World's End, and it has none of the crowds of the big one."),
        ("H-012", "Easy · beside the road", "A windy pass where the weather changes by the minute. When the mist opens, the whole Knuckles range appears."),
        ("V-024", "Easy · 4x4 road", "A bend at about 1,530 m on an old estate road above Belihuloya, with two reservoirs shining far below. The road is rough and the weather turns quickly."),
        ("HC-003", "Easy · by the station", "A tiny station on a ridge, with a drop on both sides. It is a favourite of walkers who follow the hills to Haputale."),
        ("V-029", "Easy · beside the road", "A long lake between tea hills near Hatton. It pairs well with a trip to Adam's Peak."),
        ("H-019", "Medium · narrow stairs", "The view goes all the way round, but the last stairs of the spiral are very narrow and open to the wind. Skip the top if heights worry you."),
        ("H-020", "Medium · 45 minutes", "The place to see Sigiriya, not to stand on it. The last part is a scramble over boulders, so use both hands."),
        ("HE-001", "Medium · 1,200 steps", "From the palace on top you look over gardens, forest and hills in every direction. Climb at opening time."),
        ("H-007", "Medium · 3 to 4 hours return", "A bigger walk than Little Adam's Peak, with a bigger view over the Ella Gap."),
        ("H-005", "Medium · 9 km loop", "A cliff of about 870 m at the edge of a cold, high plain. Mist often arrives by 10 am, so start at dawn."),
        ("H-026", "Hard · half a day", "A grassy 1,527 m peak north of Badulla with a full circle of hills around it. Campers come for sunrise."),
        ("H-001", "Hard · 5,500 steps", "Sunrise from the sacred mountain, when its shadow falls across the clouds as a perfect triangle. The season is December to May.")])
    intro = ["Sri Lanka is flat at the edges and steep in the middle, so a short climb can show you half the island. The best viewpoints are not always the hardest to reach.",
             "This list runs from easy to hard. More than half of the 17 are easy, so there is a view here for every age."]
    outro = ["The rule for every viewpoint in the hills is the same: go early. By late morning, cloud has usually covered the view you came for."]
    return items, intro, outro
def viewpoints_body(c):
    return (_table("The best viewpoint for what you want", ["You want", "Go to"], [
        ["A 360-degree view", "Narangala, Ambuluwawa Tower or Sigiriya"], ["A high mountain summit", "Adam's Peak, 2,243 m"], ["A view without a walk", "Lipton's Seat by tuk-tuk, Riverston Gap or Ethagala"], ["Sunrise", "Adam's Peak, Pidurangala or Lipton's Seat"], ["Sunset", "Coconut Tree Hill or the Lotus Tower"], ["A sheer cliff", "World's End or Pitawala Pathana"]])
        + _ul("Tips for a clear view", [_b("Check the season.", "January to April is usually clearest in the hills, and June to August is often clear around Ella and Badulla."), _b("Arrive before 7 am.", "Take a torch and a warm layer."), _b("Stay behind the edge.", "Most cliffs have no fence, and people have fallen while taking photos."), _b("Do not fly a drone without permission.", "You need approval, and parks and temples have their own rules.")])
        + '<p>Want a longer walk? See the <a href="best-hikes-and-viewpoints-in-sri-lanka.html">best hiking places in Sri Lanka</a>.</p><h2>17 viewpoints, easy to hard</h2>')

# ---------- waterfalls near Colombo ----------
def falls_colombo(c):
    items = _items(c, [
        ("W-089", "45 km · about 1¼ hours", "One of the closest waterfalls to the city, in the green country behind Hanwella. It is small, so go for the drive and the quiet, and go after rain."),
        ("W-082", "59 km · about 1½ hours", "A 45 m fall on the Algama Oya, off the Kandy road near Warakapola. It is a good stop on the way to Kandy."),
        ("W-084", "62 km · about 1¼ hours", "Small and easy, with a pool where people bathe. The expressway helps, and you can finish the day on Kalutara beach."),
        ("W-056", "81 km · about 2 hours", "The favourite. The river squeezes through a gap and opens out like a Bo leaf. The path is short, and there are shops, so it suits families."),
        ("W-080", "85 km · about 2 hours", "At 127 m, this is the tallest fall you can visit from Colombo in half a day. The last roads are rural."),
        ("W-009", "104 km · about 3 hours", "A powerful 98 m fall near Ginigathhena, past Kitulgala. Look, but do not swim. People have drowned in the pool."),
        ("W-005", "About 110 km · over 3 hours", "A 129 m fall in the hills above Kitulgala. Better with a night in Kitulgala or Hatton than as a rushed day."),
        ("W-057", "About 115 km · about 3 hours", "A 141 m fall near Gilimale, beyond Ratnapura. Make it a long day and take a local guide for the forest path.")])
    intro = ["Colombo is flat, but the first hills begin only an hour or so inland. That is where the closest waterfalls are.",
             "These eight waterfalls near Colombo are in order of distance by road from the city. The first five work well as a half-day or an easy day trip."]
    outro = ["If you have a night to spare, the really big falls start at Kitulgala and Ratnapura."]
    return items, intro, outro
def falls_colombo_body(c):
    return ("<h2>Towns people search from</h2>" + _table("Nearest waterfall by town", ["You start in", "Closest good choice"], [["Avissawella or Hanwella", "Thummodara Ranmudu Ella"], ["Horana or Kalutara", "Thudugala Ella"], ["Ratnapura", "Bopath Falls, 19 km away, and little Katugas Ella in the town"], ["Kitulgala or Yatiyantota", "Olu Ella"], ["Warakapola or Kegalle", "Dunumala Ella"]])
        + _ul("Before you leave", [_b("Best months:", "about May to September, and again after the October and November rain. In February and March, small falls can nearly dry up."), SAFE, _b("Weekdays are better.", "On Sundays and Poya days Bopath is packed."), _b("Alcohol and water do not mix.", "It is a common cause of drownings at picnic spots.")])
        + "<h2>8 waterfalls near Colombo, nearest first</h2>")

# ---------- road trip ----------
def roadtrip(c):
    items = _items(c, [
        ("HE-012", "Day 2", "Break the drive north here. The caves are right above the main road, and an hour is enough."),
        ("HE-001", "Day 2 to 3", "Climb at opening time on day 3 and be down before the heat. Drive in daylight only, because elephants cross the roads around Habarana."),
        ("HE-018", "Day 4", "A short stop among giant boulders on the road from Dambulla to Kandy."),
        ("HE-013", "Day 4", "Park outside the centre of Kandy and take a tuk-tuk in. The lakeside roads are slow and parking is hard."),
        ("W-006", "Day 5", "The A5 climbs past the falls and through a tunnel. There is space to stop and eat."),
        ("H-005", "Day 6", "Leave Nuwara Eliya at about 5 am. The road to Horton Plains is narrow and cold, and it can be very misty."),
        ("H-030", "Day 7", "Leave the car at your guesthouse in Ella and walk."),
        ("W-011", "Day 8", "It is right beside the road as you drop from Ella towards the plains. Use low gear on the long way down."),
        ("WL-002", "Day 8", "Safari jeeps do the driving inside the park, so your own car gets a rest."),
        ("B-025", "Day 9", "The first swim of the trip, if you travel between November and April."),
        ("HE-064", "Day 10", "Walk the fort in the morning, then take the expressway to Colombo or straight to the airport.")])
    intro = ["A road trip is the best way to see how quickly Sri Lanka changes. You can leave the dry plains after breakfast and need a jumper by dinner.",
             "This 10-day loop starts and ends at the airport near Negombo. It covers ancient cities, tea country and the south coast, and no driving day is much longer than three hours before stops."]
    outro = ["Prefer to let someone else drive? Every stop here also works with a hired car and driver. For day-by-day plans of other lengths, see our ready-made routes."]
    return items, intro, outro
def roadtrip_body(c):
    legs = [("1", "Airport", "Negombo", "10 to 15 km · half an hour", "Rest, buy a SIM card, sort out your licence"), ("2", "Negombo", "Sigiriya", trip("Airport", "Sigiriya"), "Dambulla Cave Temple"), ("3", "Sigiriya", "Stay", "Short drives", "Sigiriya Rock, afternoon safari"),
            ("4", "Sigiriya", "Kandy", trip("Sigiriya", "Kandy"), "Nalanda Gedige, Aluvihare"), ("5", "Kandy", "Nuwara Eliya", trip("Kandy", "Nuwara Eliya"), "Ramboda Falls, a tea factory"), ("6", "Nuwara Eliya", "Stay", "Short drives", "Horton Plains and World's End"),
            ("7", "Nuwara Eliya", "Ella", trip("Nuwara Eliya", "Ella"), "Hakgala garden, Nine Arches Bridge"), ("8", "Ella", "Udawalawe", trip("Ella", "Udawalawe"), "Ravana Falls, afternoon safari"), ("9", "Udawalawe", "Mirissa", trip("Udawalawe", "Mirissa"), "Beach by lunch"), ("10", "Mirissa", "Airport", trip("Mirissa", "Airport"), "Galle Fort")]
    return ("<h2>The 10-day loop</h2>" + _table("Sri Lanka road trip map in words: distances and driving time", ["Day", "From", "To", "Drive", "Stop on the way"], [list(x) for x in legs])
        + "<p class=\"small\">Driving times leave out stops and heavy traffic. In the hills, add half an hour for every slow bus you will get stuck behind.</p>"
        + "<h2>Shorter and longer versions</h2>" + _ul("If you have 5, 7 or 14 days", [
            _b("5 days:", "Negombo, Sigiriya, Kandy, Nuwara Eliya and back. Skip the south."),
            _b("7 days:", "one night each in Sigiriya, Kandy and Nuwara Eliya, two in Ella, then Mirissa and home by the expressway."),
            _b("14 days:", "add Anuradhapura before Sigiriya, a second night in Udawalawe or Yala, and three nights on the coast."),
            _b("In June to August:", "swap Mirissa for Trincomalee. Drive Ella to Arugam Bay, then up the east coast.")]).replace("<h2>If", "<h3>If").replace("days</h2>", "days</h3>")
        + "<h2>Driving in Sri Lanka: what to know</h2><ul class=\"picks\">"
        + _b("Drive on the left.", "Buses and lorries expect you to give way, whatever the rule says.")
        + _b("A foreign licence is not enough on its own.", "You need a local permit as well. The motor traffic department has a counter in the arrivals area of the main airport that issues a temporary Sri Lankan licence for cars and motorcycles. You must show a full licence with at least one year left on it, plus a certified translation if it is not in English.")
        + _b("Tuk-tuks have a separate rule.", "The airport licence does not cover three-wheelers. The rules for visitors who drive tuk-tuks were being argued in court in 2026, so ask the rental company to show you the current rule in writing.")
        + _b("No tuk-tuks or motorcycles on expressways.", "Plan the coastal A2 instead, which is slower and prettier.")
        + _b("Do not drive after dark.", "Dogs, bicycles without lights and, in the dry zone, wild elephants are all on the road.")
        + _b("Fill up before the hills.", "Fuel stations are far apart around Horton Plains, the Knuckles and Kumana.")
        + "</ul>" + _sources("28 December 2026", [("airport.lk, temporary driving licence for tourists", "https://www.airport.lk/services/Temporary%20Driving%20License%20for%20International%20Tourists%20at%20BIA.pdf"), ("Daily FT", "https://www.ft.lk/front-page/DMT-launches-temporary-driving-licences-for-tourists-at-BIA/44-779860"), ("Ada Derana Business on the tuk-tuk licence case", "https://bizenglish.adaderana.lk/court-of-appeal-restores-order-in-tuk-tuk-licence-dispute/"), ("Wikipedia, Expressways of Sri Lanka", "https://en.wikipedia.org/wiki/Expressways_of_Sri_Lanka")])
        + "<h2>How far is it between the main stops?</h2><p>Use this table to change the route. All distances are by road.</p>" + matrix(["Colombo", "Airport", "Sigiriya", "Kandy", "Nuwara Eliya", "Ella", "Udawalawe", "Mirissa", "Galle"])
        + '<p>There is a bigger table for 17 towns on our <a href="../maps/sri-lanka-road-map.html">Sri Lanka road map</a>, which you can also print.</p><h2>The best stops on the loop</h2>')

# ---------- Sigiriya and Dambulla ----------
def sigiriya(c):
    items = _items(c, [
        ("HE-001", "Sigiriya · 3 hours", "The reason you came. Go through the water gardens, past the painted ladies and between the lion's paws to the palace on top. Start at opening time, wear a hat and carry water."),
        ("H-020", "3 km from Sigiriya · 2 hours", "The rock next door, with the best view of Sigiriya itself. Dress for the temple at the bottom. The last few metres are a scramble."),
        ("V-053", "1 km from Sigiriya · 45 minutes", "Giant stones piled into walls long before King Kasyapa built his palace. Almost nobody stops, although it is close to the main gate."),
        ("H-021", "5 km from Sigiriya · 1 to 2 hours", "A quieter rock with a reclining Buddha and a wide view. Ask in the village for the path."),
        ("HE-012", "Dambulla · 1½ hours", "Five caves full of Buddha statues, with paintings across the whole ceiling. The steps are hot in the middle of the day, so come early or after 3 pm."),
        ("AR-022", "Near Kandalama · 1 hour", "A forest monastery beside a dark, still pond. It is a calm walk under trees, and a good answer to the crowds at the rock."),
        ("AR-018", "South of Dambulla · 1 hour", "Ruins and old trees between a lake and wooded hills, just off the road to Kandy."),
        ("WL-004", "23 km from Sigiriya · Half a day", "Jeep safaris for elephants. In August and September, hundreds gather on the dry lake bed. Ask your driver which park the herds are in that week."),
        ("WL-005", "56 km from Sigiriya · Half a day", "The other half of the elephant story. When the water rises at Minneriya, the herds often move here."),
        ("H-022", "29 km from Sigiriya · Half a day", "Stone paths and pools of an old monastery in thick forest. Go in the morning."),
        ("V-051", "31 km from Sigiriya · 1 to 2 hours", "A pink quartz hill in a forest of na trees, the national tree. Early light shows the colour best."),
        ("HE-009", "50 km from Sigiriya · 1 hour", "A standing Buddha about 12 m tall, cut from one rock in the 5th century. Combine it with the great lake of Kala Wewa."),
        ("HE-019", "41 km from Sigiriya · 30 minutes", "A small stone temple with mixed Hindu and Buddhist carving. Stop on the way to Kandy.")])
    intro = ["Sigiriya and Dambulla are only about 20 km apart, so almost everyone visits them together. Sigiriya has the famous rock. Dambulla has the painted caves, the bigger town and the main roads.",
             "Here are 13 places to visit in and around both, with the time each one needs, so that you can fill one day or three."]
    outro = ["From here it is about 90 km to Kandy, 56 km to Polonnaruwa and 73 km to Anuradhapura, so Sigiriya also works as a base for all three ancient cities."]
    return items, intro, outro
def sigiriya_body(c):
    return ("<h2>One, two or three days</h2>" + _table("A simple plan for Sigiriya and Dambulla", ["", "Morning", "Afternoon"], [["<b>Day 1</b>", "Sigiriya Rock at opening time", "Dambulla Cave Temple after 3 pm"], ["<b>Day 2</b>", "Sunrise on Pidurangala, then rest", "Safari at Minneriya or Kaudulla"], ["<b>Day 3</b>", "Polonnaruwa by bicycle, or Ritigala", "Kaludiya Pokuna and Kandalama lake"]])
        + _ul("Stay in Sigiriya or Dambulla?", [_b("Sigiriya", "is a village. Stay here for quiet nights, rock views and an early start."), _b("Dambulla", "is a busy market town on the A9. Stay here if you travel by bus, as almost every bus to the north and east passes through."), _b("Habarana", "is the best base for safaris and is a short drive from both.")])
        + _ul("Before you go", [_b("Tickets:", 'foreign visitors pay a high fee at Sigiriya. See our <a href="../ticket-prices/">ticket prices page</a> before you decide between the rock and Pidurangala.'), _b("Clothes:", "shoulders and knees covered at Dambulla and Pidurangala, and shoes off at the temple door."), _b("Wasps:", "Sigiriya has wild wasp nests. Stay quiet when the signs ask you to."), _b("Elephants:", "do not walk or ride a bicycle on the roads at dusk or at night.")])
        + f"<p>Sigiriya is about {trip('Colombo', 'Sigiriya')} from Colombo and {trip('Kandy', 'Sigiriya')} from Kandy, without stops.</p><h2>13 places to visit</h2>")

# ---------- hidden Ella ----------
def hidden_ella(c):
    items = _items(c, [
        ("W-037", "1 km · 1 hour", "A small fall close to town that most people miss, because they are all on the bus to the big Ravana Falls."),
        ("W-039", "On foot · 2 hours", "You follow the railway line from Ella station to reach it. Step well clear when a train comes, and never walk in a tunnel or on a bridge."),
        ("W-043", "9 km · Half a day with a guide", "A little fall in the forest near Karandagolla. A guide helps, as the path is not marked."),
        ("CV-002", "11 km · Half a day with a guide", "An underground lake deep inside a hill. The way in is narrow, dark and muddy, so go only with a guide and lights, and not at all if you dislike tight spaces."),
        ("W-040", "12 km · Half a day", "In the hills east of Ella, near Ballaketuwa. Combine it with Kombukara Falls, which is very close."),
        ("W-041", "12 km · Half a day", "The other half of the Ballaketuwa trip. The road through the tea is as good as the falls."),
        ("H-058", "15 km · Half a day with a guide", "Very old drawings of birds on a rock face high in the hills. Look, but do not touch the stone."),
        ("V-041", "29 km · 2 hours", "A wooden bridge with a tiled roof, beside a cave temple. It is usually dated to the 16th century."),
        ("HE-037", "30 km · 1 hour", "Seven huge figures carved in a cliff near Wellawaya. Stop here on the way from Ella to the south coast."),
        ("H-009", "34 km · A full day", "A mountain of nine peaks between Ella and Badulla. It is much higher and much emptier than Ella Rock."),
        ("X-036", "27 km · 1 hour", "An English country house in the clouds near Haputale, now a monastery. Check the opening days before you travel.")])
    intro = ["Ella can feel busy. The Nine Arches Bridge has a crowd for every train, and Little Adam's Peak is busy at sunrise and sunset. Drive ten minutes in any other direction and it is quiet again.",
             "These 11 hidden places in Ella and the hills around it are for a second or third day. Distances are by road from the town."]
    outro = ["First time in Ella? See the famous places first, with our guide to things to do in Ella, then come back to this list."]
    return items, intro, outro
def hidden_ella_body(c):
    return (_table("A quiet alternative for each famous stop", ["Everyone goes to", "Try this", "Why"], [["Ravana Falls", "Little Ravana Falls", "Close to town, few people"], ["Ella Rock", "Namunukula", "Higher and empty, but needs a full day"], ["Nine Arches Bridge", "Bogoda Wooden Bridge", "Centuries older, and you may be alone"], ["Little Adam's Peak", "The tea hills around Ballaketuwa", "Open views and two waterfalls"]])
        + _ul("Tips for the quiet side of Ella", [_b("Ask for a local guide.", "Your guesthouse will know one. Agree the price and the time before you leave."), SAFE, _b("Leave early.", "Rain usually comes in the afternoon, above all from October to December."), _b("Wear proper shoes.", "Estate paths are steep, and leeches come out after rain.")])
        + '<p>For the well-known sights, see <a href="things-to-do-in-ella.html">things to do in Ella</a> and <a href="waterfalls-near-ella.html">waterfalls near Ella</a>.</p><h2>11 hidden places around Ella</h2>')

# ---------- falls near Nuwara Eliya ----------
def falls_ne(c):
    items = _items(c, [
        ("W-014", "4 km · Easy", "The closest fall to the town, above the Pedro tea estate. Combine it with a visit to the tea factory."),
        ("W-022", "9 km · Easy", "On the river near Nanu Oya station, so it fits well before or after a train ride."),
        ("W-012", "16 km, then a walk · Medium", "A wide wall of small falls in a green valley. This is our pick if you have only one free morning and like a short walk."),
        ("W-015", "16 km · Train view", "Best seen from the train between Nanu Oya and Ambewela. Sit on the side with the valley and have your camera ready."),
        ("W-019", "20 km · Easy", "A broad fall between tea estates at Pundaluoya, on a slow and beautiful road."),
        ("W-006", "21 km · Easy", "Three steps of water beside the main road to Kandy. A path leads down to the lower pool."),
        ("W-018", "About 21 km · Roadside view", "A tall, narrow fall across the valley at Ramboda. You look at it from the road, as there is no easy path."),
        ("W-020", "22 km · Easy", "A pretty fall in three steps beside the Ramboda Pass road."),
        ("W-008", "25 km · Easy", "Wide and white between tea hills, near Talawakelle. The viewpoint is right on the A7."),
        ("W-046", "27 km · Medium", "One tall, thin fall about 4 km from Bomburu Ella. See both in one trip."),
        ("W-007", "29 km · Easy", "Only a few minutes from St. Clair's, so nobody sees just one of them. It drops about 97 m in a tea-covered valley."),
        ("W-013", "32 km · Park ticket", "Inside Horton Plains, on the walk to World's End. The rocks near the water are slippery, so stay on the path."),
        ("W-004", "32 km, then a walk · Hard", "At 189 m, the giant of the area. The way in is long and poorly signed, so keep a full day for it.")])
    intro = ["No other town in Sri Lanka has so many waterfalls around it. The rain falls on the high hills, and the rivers leave the plateau in every direction.",
             "Here are 13 waterfalls near Nuwara Eliya with the road distance from the town, so that you can pick the ones on your way in or out."]
    outro = ["If you arrive from Kandy, see Ramboda on the way up. If you leave for Hatton or Adam's Peak, see St. Clair's and Devon on the way down. That leaves your day in town free."]
    return items, intro, outro
def falls_ne_body(c):
    return (_table("Waterfalls by the road you take", ["Road", "Falls on the way"], [["From Kandy (A5)", "Ramboda, Puna Ella, Devathura"], ["To Hatton (A7)", "St. Clair's, Devon"], ["To Welimada and Uduhawara", "Bomburu Ella, Rawan Ella"], ["By train to Ella", "Elgin Falls"], ["To Horton Plains", "Baker's Falls"]])
        + _ul("Good to know", [_b("Fullest:", "about May to September, with a second good period after the October and November rain."), _b("Clearest:", "January to April, when paths are drier but the falls are thinner."), SAFE, _b("Pack a jacket.", "Nuwara Eliya is the coldest town in the country, and spray makes it colder.")])
        + "<h2>13 waterfalls near Nuwara Eliya</h2>")

# ---------- falls near Badulla ----------
def falls_badulla(c):
    items = _items(c, [
        ("W-010", "4 km, then a 1.5 km walk", "The queen of them all, 63 m of water that turns to smoke at the bottom. Go early, before the day trippers, and keep food away from the monkeys."),
        ("W-044", "23 km", "A quiet fall in the Passara area, for people who enjoy an empty country road as much as the water at the end of it."),
        ("W-037", "25 km", "Close to Ella town and easy to add to a day there."),
        ("W-041", "27 km", "In the tea hills near Ballaketuwa, east of Ella."),
        ("W-040", "28 km", "Very near Kombukara, so see the two together."),
        ("W-011", "29 km", "The most visited fall in the district, right beside the road below Ella. Hold on to your snacks here too."),
        ("W-046", "44 km", "A 40 m fall at the western edge of the district, near Uduhawara."),
        ("W-001", "56 km, then a walk", "Sri Lanka's tallest waterfall, about 263 m high, near Kalupahana. The walk from the road passes through pine forest. After dry weeks it can be only a thread, so go after rain."),
        ("W-002", "62 km", "The second tallest, about 220 m. The view from the main road costs nothing and takes ten minutes."),
        ("W-003", "62 km, then a steep hike", "The rock pools at the top of Diyaluma. Take a guide, and do not go after heavy rain.")])
    intro = ["Badulla District has both of the tallest waterfalls in Sri Lanka, and one of the most beautiful is only a few minutes from the town.",
             "These 10 waterfalls near Badulla are in order of distance by road from the town centre."]
    outro = ["Dunhinda takes a morning. For Bambarakanda and Diyaluma, sleep a night in Haputale or Ella and see both in one day."]
    return items, intro, outro
def falls_badulla_body(c):
    return (_table("Two easy waterfall days", ["Day", "Morning", "Afternoon"], [["Badulla and Ella", "Dunhinda Falls", "Demodara, Ella town and Ravana Falls"], ["The tall ones", "Bambarakanda Falls from Kalupahana", "Diyaluma Falls near Koslanda"]])
        + _ul("When to go", [_b("October to January:", "the north-east rain fills the falls of Uva. Paths are slippery, so take care."), _b("February to April:", "still good water in most years, with better weather for walking."), _b("June to September:", "dry and windy. Small falls can almost disappear."), SAFE])
        + '<p>Staying in Ella? Our <a href="waterfalls-near-ella.html">waterfalls near Ella</a> page measures everything from there.</p><h2>10 waterfalls near Badulla, nearest first</h2>')

# ---------- hikes near Kandy ----------
def hikes_kandy(c):
    items = _items(c, [
        ("H-016", "5 km · Easy to medium · half a day", "The home mountain of Kandy. Walk one or two of the seven grassy peaks and be back for lunch. Go in dry weather, because the grass is slippery."),
        ("H-011", "59 km · Easy · 20 minutes", "A flat walk across a meadow to a cliff. It is the best choice for families."),
        ("H-012", "53 km · Easy · 1 hour", "A walk up to a windy gap in the hills. Bring a jacket, even in March."),
        ("H-025", "About 25 km · Medium · a full day", "A ridge east of Kandy with spice gardens on its lower slopes. Paths are not signed, so ask for a guide in the town."),
        ("V-028", "41 km · Medium · half a day", "The top of the Dolosbage hills, at about 1,500 m. You climb through tea, then grass and rock."),
        ("H-017", "24 km · Hard · a full day", "The classic forest hike of the area, usually started from the railway side. When trains are not running past Rambukkana, begin from the road near Pilimathalawa."),
        ("H-018", "38 km · Hard · half a day", "Steep, with a rocky last part. You are standing on the flat-topped mountain that people photograph from the Kandy road."),
        ("H-013", "65 km · Hard · a full day with a guide", "A rocky summit in the Knuckles with a view all round."),
        ("H-015", "72 km · Village walks · stay a night", "A base for easy walks to river pools and paddy fields, under the great rock of Lakegala."),
        ("H-014", "75 km · Very hard · guide needed", "A steep, dangerous peak above Meemure. Most visitors should enjoy it from below."),
        ("H-010", "About 70 km · Very hard · 2 days", "The high forest of the Knuckles. You need a permit from the Forest Department and a guide, and you must be ready for rain at any time.")])
    intro = ["Kandy sits in a bowl of hills, so you can be on a mountain path half an hour after breakfast. A little further out is the Knuckles range, some of the best hiking country in Sri Lanka.",
             "These 11 hiking places near Kandy go from short family walks to two-day treks. Each one shows the distance by road, how hard it is and the time you need."]
    outro = ["For walks in the rest of the country, see our guide to the best hikes in Sri Lanka."]
    return items, intro, outro
def hikes_kandy_body(c):
    return (_table("Which hike near Kandy is right for you?", ["You are", "Go to"], [["Short of time", "Hanthana, close to town"], ["With children", "Pitawala Pathana and Riverston Gap"], ["On a solo trip", "Hanthana or Riverston, where you will meet other people"], ["Fit, with one full day", "Alagalla or Bible Rock"], ["Ready for a trek", "Manigala or the Knuckles, with a guide"]])
        + _ul("Before you walk", [_b("Best months:", "January to April. July and August are often fine in the Knuckles too."), _b("Permits:", "long treks in the Knuckles need a Forest Department permit and a guide. Ask before you travel."), _b("Leeches:", "wear long socks after rain, and do not worry. They are harmless."), _b("Water:", "carry two litres each. There are no shops on the paths."), _b("Tell someone.", "Leave your route with your guesthouse, and turn back by 2 pm if you are not at the top.")])
        + "<h2>11 hiking places, easy to very hard within reach of Kandy</h2>")

KEY_POSTS = [
    dict(slug="hidden-waterfalls-in-sri-lanka", date=DK, title="12 hidden waterfalls in Sri Lanka and how to reach them", desc="Hidden waterfalls in Sri Lanka away from the main roads: Kurundu Oya, Bomburu Ella, Olu Ella, Sera Ella and more, with height, walk and best season.", build=hidden_falls, before=hidden_falls_body, table_col="Height and way in", cover=["W-012", "W-004"],
         quick="The best hidden waterfalls in Sri Lanka include Kurundu Oya Falls (189 m), Bomburu Ella and Rawan Ella near Nuwara Eliya, Olu Ella near Yatiyantota, Mapalana and Alupola near Ratnapura, and Sera Ella in the Knuckles, which has a cave behind the water. Most need a short walk and are fullest from about May to September.",
         faq=lambda items, c: [("What is the best hidden waterfall in Sri Lanka?", "Bomburu Ella is our first choice, because it is very wide and beautiful and needs only a walk of about 1 km. For a real adventure, go to Kurundu Oya Falls, the third highest in the country."),
              ("Which waterfall in Sri Lanka has a cave behind it?", "Sera Ella near Laggala, on the northern side of the Knuckles. Steps lead into a cave behind the falling water."),
              ("Can you swim at hidden waterfalls in Sri Lanka?", "Only at a few, such as the pools at Sera Ella and Ratna Ella, and only when the water is low and clear. Never swim after rain or below a big fall."),
              ("How many waterfalls are there in Sri Lanka?", f"There is no official count. Our map has {sum(p['category'] == 'Waterfalls' for p in c['P'])} named waterfalls, and there are many more small ones that appear only in the rainy months.")]),
    dict(slug="hidden-beaches-in-sri-lanka", date=DK, title="13 hidden beaches in Sri Lanka away from the crowds", desc="Hidden and secluded beaches in Sri Lanka for every season: Secret Beach, Silent Beach, Okanda, Kayankerni, Manalkadu and more, with safety notes.", build=hidden_beach, before=hidden_beach_body, table_col="Coast and season", cover=["B-026", "B-045"],
         quick="The best hidden beaches in Sri Lanka are Secret Beach in Mirissa, Silent Beach near Tangalle and Dodanduwa from November to April, and Okanda, Kayankerni, Arisimale and Mullaitivu from April to September. Quiet beaches have no lifeguards, so ask local people before you swim.",
         faq=[("Which beach in Sri Lanka is the least crowded?", "Mullaitivu, Arisimale and Manalkadu in the north and north-east see very few visitors. In the south, try Marakolliya or Ussangoda on a weekday."),
              ("Where is Secret Beach in Sri Lanka?", "It is a small rocky cove just west of Mirissa town, down a steep lane. A tuk-tuk from Mirissa takes a few minutes."),
              ("Are hidden beaches in Sri Lanka safe?", "The people are friendly, but the sea can be dangerous. There are no lifeguards, so do not swim alone, and stay out when the waves are high."),
              ("Can I camp on a beach in Sri Lanka?", "Ask the local police or the landowner first, and use a proper campsite where there is one. Beaches where turtles nest should be left dark and empty at night.")]),
    dict(slug="natural-pools-in-sri-lanka", date=DK, title="15 natural swimming pools in Sri Lanka", desc="Natural swimming pools in Sri Lanka: river pools at Belihuloya, Upper Diyaluma, reef pools near Galle and hot springs, with how to stay safe.", build=pools, before=pools_body, table_col="Type and effort", cover=["W-003", "H-034"],
         quick="The best natural swimming pools in Sri Lanka are the Upper Diyaluma rock pools, the river pools at Belihuloya, the spring pool at Sembuwatta near Kandy, Ellewala Falls below Ella, and the reef pools at Dalawella, Thalpe and Polhena on the south coast. Go in dry weather and leave the water at once if it turns brown.",
         faq=[("Is there a natural pool near Colombo?", "The closest easy one is Thudugala Ella, inland from Kalutara and about 60 km from Colombo. It is small and gets busy at weekends."),
              ("Where are the natural pools near Kandy?", "Sembuwatta, about 29 km from Kandy, has a pool filled by a mountain spring. Meemure, deep in the Knuckles, has river pools, but plan to stay a night."),
              ("Where are the natural rock pools near Galle?", "At Dalawella and Thalpe, a few kilometres past Unawatuna. Visit at low tide on a calm day, from about November to April."),
              ("Are natural pools in Sri Lanka safe for children?", "Shallow river pools and the reef lagoon at Polhena can be, with an adult in the water. Avoid pools below big waterfalls and any pool after rain."),
              ("Does Sri Lanka have hot springs?", "Yes. Kanniya near Trincomalee, Madunagala near Hambantota and Maha Oya in Ampara District are the best known.")]),
    dict(slug="hidden-places-in-kandy", date=DK, title="13 hidden places in Kandy most visitors miss", desc="Hidden places in Kandy beyond the Temple of the Tooth: cave paintings, three old temples, tea hills, waterfalls and Meemure, with distances.", build=hidden_kandy, before=hidden_kandy_body, table_col="Distance and time", cover=["HE-015", "HE-017"],
         quick="The best hidden places in Kandy are the painted cave temple at Degaldoruwa, the three old temples of Gadaladeniya, Lankathilaka and Embekke, the Hanthana hills and the tea museum. Further out, try Hunnas Falls, Sembuwatta Lake, Alagalla mountain and Meemure village. The three temples make an easy half-day by tuk-tuk.",
         faq=[("What can you see in Kandy apart from the temple?", "Walk in the Hanthana hills, see the carved wood at Embekke, visit the Ceylon Tea Museum and look for the wall paintings at Degaldoruwa. All are within about 15 km of the lake."),
              ("Which hidden places in Kandy are good for couples?", "Sembuwatta Lake, the Hanthana slopes in the late afternoon and the quiet rock of Lankathilaka are all good for two."),
              ("Can I visit the three temples near Kandy in half a day?", "Yes. Gadaladeniya, Lankathilaka and Embekke are close together, about 11 to 15 km from Kandy. Allow three to four hours with a tuk-tuk."),
              ("How far is Meemure from Kandy?", "About 72 km by road, but the last part is slow and rough. Allow three hours or more, and stay a night.")]),
    dict(slug="places-to-visit-near-colombo", date=DK, title="20 places to visit near Colombo for a one-day trip", desc="Places to visit near Colombo in one day: beaches, waterfalls, rafting, gardens and temples, with road distance and ideas for couples and families.", build=near_colombo, before=near_colombo_body, table_col="Distance and time", cover=["B-008", "H-047"],
         quick="The best places to visit near Colombo in one day are Bentota beach (80 km), Kitulgala for rafting (88 km), Bopath Falls (81 km), Negombo lagoon (36 km), Kalutara (43 km) and Galle Fort (125 km by expressway). For a half-day, choose Kelaniya temple, Bolgoda Lake or the Henarathgoda garden.",
         faq=[("Where can I go for one day from Colombo?", "Bentota for the beach, Kitulgala for rafting, Galle for the fort or Bopath Falls for a waterfall. All are about two to two and a half hours away or less."),
              ("What are the best places near Colombo for couples?", "Bentota with Brief Garden, a sunset at Mount Lavinia, or a slow day inside Galle Fort."),
              ("Where can I take kids near Colombo?", "Henarathgoda garden, Kalutara beach, the lagoon boats at Negombo and the Dehiwala zoo are all short trips. Start early, before it gets hot."),
              ("What can I see near Colombo airport?", "Negombo beach and lagoon and the Muthurajawela wetlands are the closest. Both fit into half a day between flights."),
              ("Can I visit Kandy from Colombo in one day?", "You can, but it is about 116 km and three hours each way. It is better to stay a night.")]),
    dict(slug="things-to-do-in-mirissa", date=DK, title="14 things to do in Mirissa: beaches, whales and trips", desc="Things to do in Mirissa: whale watching, Coconut Tree Hill, Secret Beach, surfing in Weligama and turtles at Polhena, with a 2-day plan.", build=mirissa, before=mirissa_body, table_col="Where and when", cover=["V-006", "B-025"],
         quick="The best things to do in Mirissa are whale watching (November to April), sunrise or sunset at Coconut Tree Hill, a swim at Secret Beach, a surf lesson in Weligama and snorkelling with turtles at Polhena. Two days are enough for the town, and three if you add Galle or Hiriketiya.",
         faq=[("What is Mirissa famous for?", "Whale watching, Coconut Tree Hill and a curved beach with restaurants on the sand."),
              ("What can you do in Mirissa at night?", "Eat fresh fish at a table on the beach and listen to music at the bars by the water. Rekawa turtle watch, more than an hour away, is a quieter choice."),
              ("Is Mirissa good for kids?", "Yes, from December to April. The middle of the bay is calmest, and Polhena, about 10 km away, is better for small children."),
              ("What is there to do in Mirissa when it rains?", "Visit the painted tunnel at Weherahena, the Handunugoda tea estate or Galle Fort. Rain is often short, so check again after an hour."),
              ("Is Mirissa or Weligama better?", "Stay in Mirissa for the beach, food and whales. Stay in Weligama to learn to surf. They are only about 6 km apart.")]),
    dict(slug="viewpoints-in-sri-lanka", date=DK, title="17 best viewpoints in Sri Lanka, from easy to hard", desc="The best viewpoints in Sri Lanka: Lipton's Seat, World's End, Pidurangala, Riverston, Narangala and more, sorted by effort, with sunrise tips.", build=viewpoints, before=viewpoints_body, table_col="Effort", cover=["H-008", "H-005"],
         quick="The best viewpoints in Sri Lanka are World's End in Horton Plains, Lipton's Seat near Haputale, Pidurangala beside Sigiriya, Little Adam's Peak in Ella and the summit of Adam's Peak. For a view without a walk, choose Riverston Gap, Ethagala in Kurunegala or the Lotus Tower. Go before 7 am, as cloud builds up later.",
         faq=[("What is the highest viewpoint in Sri Lanka?", "Of the places people can climb freely, Adam's Peak at 2,243 m is the best known. Pidurutalagala is higher, at 2,524 m, but the top is a military area."),
              ("Which place in Sri Lanka has a 360-degree view?", "Narangala near Badulla, Ambuluwawa Tower near Gampola, Manigala in the Knuckles and the top of Sigiriya all have a view in every direction."),
              ("Which viewpoints can you reach by car?", "Riverston Gap, Castlereigh, Ethagala in Kurunegala and Lipton's Seat, although a tuk-tuk or small vehicle is better for the last one."),
              ("What is the best time of day for views in the hills?", "Sunrise to about 9 am. In the hill country, cloud usually rises by late morning.")]),
    dict(slug="waterfalls-near-colombo", date=DK, title="8 waterfalls near Colombo for a day trip", desc="Waterfalls near Colombo with road distance and time: Thummodara Ranmudu Ella, Thudugala, Dunumala, Bopath, Olu Ella and more, nearest first.", build=falls_colombo, before=falls_colombo_body, table_col="From Colombo", cover=["W-056"],
         quick="The closest waterfalls to Colombo are Thummodara Ranmudu Ella near Hanwella (45 km), Dunumala Ella near Warakapola (59 km) and Thudugala Ella near Kalutara (62 km). The best-known day trip is Bopath Falls near Kuruwita, 81 km and about two hours away. Go from May to September for the most water.",
         faq=[("What is the nearest waterfall to Colombo?", "Thummodara Ranmudu Ella near Hanwella, about 45 km by road. It is small and needs rain to look its best."),
              ("Can you bathe at a waterfall near Colombo?", "Thudugala Ella has a bathing pool. At Bopath, stay at the edge and follow the warning signs, as the main pool is dangerous."),
              ("How far is Bopath Falls from Colombo?", "About 81 km, or around two hours by Avissawella and Kuruwita without heavy traffic."),
              ("When is the best time to see waterfalls near Colombo?", "From about May to September, during and after the south-west monsoon. October and November are also good.")]),
    dict(slug="sri-lanka-road-trip-itinerary", date=DK, title="Sri Lanka road trip itinerary: 10-day loop by car", desc="A 10-day Sri Lanka road trip itinerary with distances and driving times, 5, 7 and 14-day versions, licence rules and tips for driving yourself.", build=roadtrip, before=roadtrip_body, table=False, numbered=False, cover=["HC-022", "W-006"],
         quick="The best 10-day Sri Lanka road trip is a loop from the airport to Sigiriya, Kandy, Nuwara Eliya, Ella, Udawalawe, Mirissa and Galle, about 750 km between the main stops. No day has much more than three hours of driving, before stops and traffic. Visitors need a local driving permit as well as their own licence, or can hire a car with a driver.",
         faq=[("How many days do you need for a Sri Lanka road trip?", "Ten days is comfortable for the classic loop. Seven days works if you skip one safari and one beach night. Two weeks lets you add Anuradhapura or the east coast."),
              ("Can tourists drive in Sri Lanka?", "Yes, with a local permit. The motor traffic department issues a temporary licence for cars and motorcycles at a counter in the main airport. It does not cover tuk-tuks."),
              ("Is it better to hire a driver in Sri Lanka?", "For a first visit, often yes. Roads are narrow and busy, and a driver knows where to stop. Drive yourself if you have experience of Asian traffic and enjoy it."),
              ("What is the best month for a road trip in Sri Lanka?", "January to March suits this loop best, with drier hills and a calm south coast. From May to September, end on the east coast instead."),
              ("Can I do this road trip by tuk-tuk?", "Yes, but plan 14 days or more, as tuk-tuks are slow in the hills and are not allowed on expressways. Check the current licence rule with the rental company first.")]),
    dict(slug="places-to-visit-in-sigiriya-and-dambulla", date=DK, title="13 places to visit in Sigiriya and Dambulla", desc="Places to visit in Sigiriya and Dambulla: the rock fortress, Pidurangala, the cave temple, elephant safaris and quiet ruins, with a 3-day plan.", build=sigiriya, before=sigiriya_body, table_col="Where and how long", cover=["HE-001", "HE-012"],
         quick="The best places to visit in Sigiriya are the Rock Fortress and Pidurangala Rock. In Dambulla, see the Cave Temple. The two towns are about 20 km apart, so one full day covers both. Add a second day for an elephant safari at Minneriya or Kaudulla, and a third for Polonnaruwa or Ritigala.",
         faq=[("Can you visit Sigiriya and Dambulla in one day?", "Yes. Climb Sigiriya at opening time, rest at midday and see the Dambulla caves in the late afternoon."),
              ("Is Sigiriya or Pidurangala better?", "Sigiriya has the history, gardens and paintings. Pidurangala is cheaper and has the best view of Sigiriya. If you have two mornings, do both."),
              ("How many days do you need in Sigiriya?", "Two nights are ideal: one day for the rock and the caves, and one for a safari and Pidurangala."),
              ("What is there to do in Dambulla?", "See the Cave Temple, walk among the ruins at Kaludiya Pokuna and Menikdena, and take a drive around Kandalama lake."),
              ("What is the best time to visit Sigiriya?", "January to April is mostly dry. August and September are hot but best for elephants at Minneriya. Start early in every month.")]),
    dict(slug="hidden-places-in-ella", date=DK, title="11 hidden places in Ella away from the crowds", desc="Hidden places in Ella beyond the Nine Arches Bridge: quiet waterfalls, an underground lake, rock art, an old wooden bridge and Namunukula.", build=hidden_ella, before=hidden_ella_body, table_col="Distance and time", cover=["V-041", "W-037"],
         quick="The best hidden places in Ella are Little Ravana Falls, Kital Ella along the railway line, the falls at Ballaketuwa, the underground lake of Nil Diya Pokuna and the bird drawings at Kurullangala. Further out, see the Bogoda Wooden Bridge and the Buduruwagala rock carvings. Take a local guide for the caves and forest paths.",
         faq=[("Is there a secret waterfall in Ella?", "Yes. A small fall near Karandagolla, about 9 km from town, is known as the Secret Waterfall. The path is not marked, so go with a local guide."),
              ("How do I avoid the crowds in Ella?", "Stay two or three nights, start at sunrise, visit the famous places on weekdays and use the afternoons for the tea hills east of town."),
              ("Is Nil Diya Pokuna safe?", "Only with a guide, good shoes and proper lights. The way down is narrow, muddy and dark. Do not go after heavy rain."),
              ("How many days should I spend in Ella?", "Two days for the main sights, and a third for the hidden ones on this page.")]),
    dict(slug="waterfalls-near-nuwara-eliya", date=DK, title="13 waterfalls near Nuwara Eliya, with distances", desc="Waterfalls near Nuwara Eliya by road distance: Lover's Leap, Bomburu Ella, Ramboda, St. Clair's, Devon, Baker's Falls and more, with a route.", build=falls_ne, before=falls_ne_body, table_col="From Nuwara Eliya", cover=["W-008", "W-006"],
         quick="The best waterfalls near Nuwara Eliya are Lover's Leap (4 km), Bomburu Ella (about 16 km and a short walk), Ramboda Falls (21 km), St. Clair's Falls (25 km) and Devon Falls (29 km). Ramboda is on the road from Kandy, and St. Clair's and Devon are on the road to Hatton.",
         faq=[("Which waterfall is closest to Nuwara Eliya?", "Lover's Leap Falls, about 4 km from the town by the Pedro tea estate."),
              ("Which waterfalls can I see between Kandy and Nuwara Eliya?", "Ramboda Falls, Puna Ella and Devathura Ella, all near the A5 at Ramboda."),
              ("Can you swim in the waterfalls near Nuwara Eliya?", "It is better not to. The water is very cold and currents are strong."),
              ("When are the waterfalls near Nuwara Eliya fullest?", "From about May to September, and again after the rains of October and November.")]),
    dict(slug="waterfalls-near-badulla", date=DK, title="10 waterfalls near Badulla, nearest first", desc="Waterfalls near Badulla with road distances: Dunhinda, Ravana, Bambarakanda, Diyaluma and quiet falls around Passara and Ella, plus best months.", build=falls_badulla, before=falls_badulla_body, table_col="From Badulla", cover=["W-010", "W-001"],
         quick="The best waterfall near Badulla is Dunhinda Falls, 63 m high and only about 5 km from the town. Badulla District also has Sri Lanka's two tallest falls: Bambarakanda (about 263 m, 56 km away) and Diyaluma (about 220 m, 62 km away). Ravana Falls near Ella is 29 km away.",
         faq=[("What is the most famous waterfall in Badulla?", "Dunhinda Falls, about 5 km from the town. The walk from the car park is about 1.5 km each way."),
              ("What is the tallest waterfall in Badulla District?", "Bambarakanda Falls near Kalupahana, at about 263 m. It is also the tallest in Sri Lanka."),
              ("When is the best time to visit Dunhinda Falls?", "November to March, after the north-east rain. In the dry months from June to September there is less water."),
              ("Can you swim at Dunhinda Falls?", "No. The rocks are slippery and the current is strong. Enjoy it from the viewing platform.")]),
    dict(slug="hiking-places-near-kandy", date=DK, title="11 hiking places near Kandy, from easy to hard", desc="Hiking places near Kandy with distance, time and difficulty: Hanthana, Riverston, Alagalla, Bible Rock, Knuckles and Meemure, plus permit tips.", build=hikes_kandy, before=hikes_kandy_body, table_col="Distance and level", cover=["H-016", "H-012"],
         quick="The best hiking places near Kandy are Hanthana (5 km, half a day), Alagalla (24 km, a full day), Bible Rock (38 km), and Riverston and Pitawala Pathana (53 to 59 km) for easy walks with big views. For a serious trek, go to Manigala or the Knuckles with a guide and a permit.",
         faq=[("Where can I hike near Kandy in one day?", "Hanthana for a half-day, or Alagalla, Bible Rock or Riverston for a full day."),
              ("Is Hanthana hard to climb?", "No. It is a medium walk on open grass, and you can turn back at any peak. Avoid it in rain or lightning."),
              ("Do I need a permit for the Knuckles?", "Yes, for long treks and camping in the forest. The Forest Department gives permits and requires a guide. Short walks such as Pitawala Pathana need only a small ticket."),
              ("Can I hike alone near Kandy?", "Hanthana and Riverston are fine in good weather in daylight. For Alagalla, Manigala and the Knuckles, go with a guide or a group.")]),
]
