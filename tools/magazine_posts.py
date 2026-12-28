"""Articles written for the Sri Lanka Travel Magazine (magazine/index.html). They are published in blog/ like every other guide.
MAGAZINE at the bottom is the running order of the magazine front page: (section, path from the site root, short label)."""
import html as _h
from urllib.parse import quote_plus

DM = "2026-12-25"
_e = lambda x: _h.escape(str(x), quote=True)

def _items(c, rows):
    """rows: (place id, extra label, text). Places that no longer exist are skipped."""
    return [{"p": c["by"][i], "extra": x, "text": t} for i, x, t in rows if i in c["by"]]

def _table(caption, head, rows):
    """Cells may hold HTML, so rows must be hand-written text."""
    return ('<div class="tblwrap"><table class="tbl"><caption>' + caption + '</caption><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head)
            + '</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + '</tbody></table></div>')

def _sources(when, links):
    return f'<p class="small">Checked {when}. Sources: ' + ", ".join(f'<a href="{_e(u)}" rel="noopener">{_e(n)}</a>' for n, u in links) + '.</p>'

# ---------- best restaurants in Colombo ----------
# (name, area, address, food, price band, text). Bands: $ under about Rs. 1,500 a person, $$ Rs. 1,500 to 5,000, $$$ above that.
EAT = [
    ("Sri Lankan rice and curry, hoppers and kottu", [
        ("Upali's by Nawaloka", "Colombo 7", "65 Dr C.W.W. Kannangara Mawatha", "Sri Lankan", "$$",
         "The easy first choice for Sri Lankan food in the city: home-style curries, hoppers and string hoppers in a busy, air-conditioned house near Viharamahadevi Park. Order a few curries to share, and try the hathmaluwa (seven-vegetable curry). Come before 12:30 pm for lunch or expect a wait."),
        ("Palmyrah", "Colombo 3", "Renuka City Hotel, 328 Galle Road", "Jaffna and Sri Lankan", "$$",
         "The place to try northern cooking without the drive to Jaffna. Go for the Jaffna crab curry, the mutton dishes and milk hoppers, and leave room for watalappan."),
        ("Nuga Gama", "Colombo 3", "Cinnamon Grand, 77 Galle Road", "Sri Lankan buffet", "$$$",
         "A village-style courtyard under a big banyan tree in the hotel garden, with clay-pot curries and hoppers made in front of you. It is a hotel buffet at a hotel price, but it is fun with children and good for visitors who want to taste many dishes at once."),
        ("VOC Cafe, Dutch Burgher Union", "Colombo 5", "114 Reid Avenue, Thunmulla", "Dutch Burgher and Sri Lankan", "$",
         "Come here for lamprais, the Burgher classic of rice, curries and frikkadels baked in a banana leaf. Hoppers are not served every day, so call first if that is what you want."),
        ("Green Cabin", "Colombo 3", "453 Galle Road, Kollupitiya", "Sri Lankan bakery and lunch", "$",
         "An old Colombo favourite for a quick rice and curry lunch, lamprais and short eats such as patties and seeni sambol buns. It is a daytime place, so do not leave it for dinner."),
        ("Hotel de Pilawoos", "Colombo 3", "Galle Road, Kollupitiya", "Kottu", "$",
         "The late-night kottu stop. Cheese kottu is the order, eaten at a shared table to the sound of the blades. Several shops use a similar name, so check the pin before you get in the tuk-tuk."),
        ("Shanmugas", "Colombo 6", "53/3 Ramakrishna Road, Wellawatte", "South Indian vegetarian", "$",
         "One of the best vegetarian meals in the city: masala dosa, idli, ulundu vadai and thali, a short walk from Wellawatte Beach. Vegans will find plenty to eat too."),
    ]),
    ("Seafood and crab", [
        ("Ministry of Crab", "Colombo 1", "Old Dutch Hospital, Fort", "Sri Lankan mud crab", "$$$",
         "The most famous restaurant in Sri Lanka, in a Dutch colonial hospital building, and No. 94 on the extended Asia's 50 Best Restaurants list for 2026. Crabs are sold by size, and the pepper crab and garlic chilli crab are the ones to get. Book ahead, and note that it closes on Poya days."),
        ("The Lagoon", "Colombo 3", "Cinnamon Grand, 77 Galle Road", "Seafood", "$$$",
         "You pick your fish, prawns or crab from the display, then choose how the kitchen cooks it. A good option for a group that cannot agree on one style of food."),
        ("Beach Wadiya", "Colombo 6", "2 Station Avenue, Wellawatte", "Seafood by the sea", "$$",
         "Simple tables next to the sand and the railway line, with grilled fish, devilled prawns and calamari. Go at sunset for the setting. Service is relaxed, so do not come in a hurry."),
    ]),
    ("Special dinners", [
        ("Nihonbashi by Dharshan", "Port City", "Plot 01, 1-12 Chaithya Road, Port City Colombo", "Japanese", "$$$",
         "Chef Dharshan Munidasa's Japanese restaurant, now in Port City, with a sushi counter and Sri Lankan seafood treated the Japanese way. It opens for lunch and dinner, and lunch is the gentler way to try it."),
        ("Avartana", "Colombo 1", "ITC Ratnadipa, 21 Galle Face Road", "Modern South Indian", "$$$",
         "Long tasting menus that turn South Indian flavours into small, surprising plates. Dinner only, smart casual, and one for a birthday or an anniversary."),
        ("GINI", "Colombo 5", "8 Havelock Place", "Fire-cooked small plates", "$$$",
         "Sri Lankan produce cooked over fire, such as grilled Mullaitivu prawns, with good cocktails. It is closed at the start of the week, so check the day before you plan."),
    ]),
    ("Garden cafés and easy lunches", [
        ("Paradise Road The Gallery Café", "Colombo 3", "2 Alfred House Road", "International with Sri Lankan dishes", "$$",
         "A courtyard café in the former office of architect Geoffrey Bawa, with changing art on the walls. The desserts are the reason many people come back."),
        ("Barefoot Garden Café", "Colombo 3", "704 Galle Road", "Café, Sri Lankan and international", "$$",
         "Lunch under the trees behind the Barefoot handloom shop. Combine it with shopping for gifts and books. There is often live jazz on Sundays."),
    ]),
]

def _eat_card(n, r):
    name, area, addr, food, band, text = r
    q = quote_plus(f"{name.split(',')[0]} {addr} Colombo Sri Lanka")
    return (f'<section class="item eat"><h3>{n}. {_e(name)}</h3><p class="meta">{_e(food)} · {_e(area)} · {band}</p><p>{_e(text)}</p>'
            f'<p class="links"><span>{_e(addr)}</span> · <a href="https://www.google.com/maps/search/?api=1&amp;query={_e(q)}" rel="noopener">Find it on Google Maps</a></p></section>')

def eat_body(c):
    n, out = 0, []
    alls = [r for _, L in EAT for r in L]
    out.append(_table("Best restaurants in Colombo at a glance", ["Restaurant", "Area", "Food", "Price"], [[f"<b>{_e(r[0])}</b>", _e(r[1]), _e(r[3]), r[4]] for r in alls]))
    out.append('<p class="small">Price per person, as a guide: $ is under about Rs. 1,500, $$ is about Rs. 1,500 to 5,000, and $$$ is more than that. Restaurants add a service charge and taxes, so check the menu first.</p>')
    for title, L in EAT:
        out.append(f"<h2>{_e(title)}</h2>")
        for r in L:
            n += 1; out.append(_eat_card(n, r))
    dutch, green = c["by"].get("X-035"), c["by"].get("HE-070")
    out.append('<h2>Street food at Galle Face Green</h2><p>Come to ' + (f'<a href="../place/{green["slug"]}.html">Galle Face Green</a>' if green else "Galle Face Green")
        + ' around sunset, when the carts light up and families fly kites. Try isso wade (crisp lentil cakes topped with prawns), kottu and sweet mango with chilli and salt. Choose a cart with a queue, where the food is fresh off the heat, and bring small notes.</p>')
    out.append("<h2>What to order in Colombo</h2>" + _table("Sri Lankan dishes to try first", ["Dish", "What it is", "Best time"], [
        ["Rice and curry", "Rice with several vegetable curries, sambol, papadam and fish or meat", "Lunch"],
        ["Hoppers (appa)", "Bowl-shaped pancakes of rice flour and coconut milk, often with an egg", "Dinner"],
        ["Kottu", "Chopped roti fried with egg, vegetables and chicken or cheese", "Late evening"],
        ["Lamprais", "Rice, curries and frikkadels baked in a banana leaf", "Lunch"],
        ["Isso wade", "Fried lentil cakes with prawns on top", "Sunset snack"],
        ["Watalappan", "Steamed coconut and jaggery custard", "Dessert"]]))
    out.append('<h2>Tips for eating out in Colombo</h2><ul class="picks"><li><b>Eat rice and curry at lunch.</b> Local places cook once for the day, and the best curries are gone by about 1 pm.</li>'
        '<li><b>Say how spicy you like it.</b> Ask for "less chilli" when you order, not when the food arrives.</li>'
        '<li><b>Plan around Poya days.</b> Alcohol is not sold on the monthly full moon holiday, and some restaurants close.</li>'
        '<li><b>Use PickMe or Uber.</b> A pinned drop-off avoids mix-ups between places with similar names.</li>'
        '<li><b>Call before a long trip across town.</b> Opening hours change often.</li></ul>')
    out.append(_sources("in December 2026", [("Ministry of Crab", "https://www.ministryofcrab.com/colombo/hansard/faq/"), ("Asia's 50 Best Restaurants 2026", "https://www.the50.com/stories/News/asias-50-best-restaurants-2026-the-51-100-list.html"),
        ("Nihonbashi", "https://nihonbashi.lk/locations/"), ("Cinnamon Hotels", "https://www.cinnamonhotels.com/cinnamon-grand-colombo/dining/the-lagoon"), ("ITC Ratnadipa", "https://www.marriott.com/en-us/hotels/cmblc-itc-ratnadipa-a-luxury-collection-hotel-colombo/dining"),
        ("Daily FT on Palmyrah", "https://www.ft.lk/food__beverage/Palmyrah-A-taste-of-Jaffna-a-tradition-of-family/39-801035")])
        + '<p class="small">We chose these from published reviews and restaurant information. Nobody paid to be on the list. Know a place that should be here? <a href="mailto:info@srilankatravelmap.com">Tell us</a>.</p>')
    out.append("<h2>See the city between meals</h2>")
    return "".join(out)

def restaurants(c):
    items = _items(c, [
        ("X-035", "Fort", "One of the oldest buildings in Fort, with Ministry of Crab and several other restaurants and shops around its courtyards. It is a good place to start an evening."),
        ("HE-070", "Seafront", "Colombo's seaside lawn, best at sunset, when the food carts are busy and there is a breeze off the sea."),
        ("X-034", "Near Beira Lake", "Go up for the view over the city and the sea, then head to Colombo 3 or Colombo 7 for dinner.")])
    intro = ["Colombo is the best place in Sri Lanka to eat your way around the island. In one day you can have dosa in Wellawatte, rice and curry in Cinnamon Gardens, prawn wade by the sea and mud crab in a Dutch colonial building.",
             "This list mixes places for every budget, from kottu shops to tasting menus, and says what to order at each one."]
    return items, intro, ["Travelling on from here? See our guide to the best places to visit in Sri Lanka, or open the map to find what is near you."]

# ---------- beaches for swimming ----------
def swimming(c):
    items = _items(c, [
        ("B-046", "East · about May to September", "The gentlest big beach in Sri Lanka. A reef shelters the bay and the water stays shallow a long way out, so it suits children and nervous swimmers. Wear water shoes, as there is broken coral in places."),
        ("B-027", "South · all year inside the reef, calmest Nov to Apr", "A small beach near Matara where a reef close to shore makes a natural pool. It is popular with local families at weekends. Stay inside the reef, and if you see a turtle, do not touch, feed or chase it."),
        ("B-019", "South · about November to April", "Rocks and reef hold back the waves and leave a calm pool near the shore, a few minutes from Unawatuna. Keep children inside the sheltered part, as the sea beyond it is open."),
        ("B-017", "South · about November to April", "A curved bay with calmer water than most of the south coast, plus cafés and rooms right on the sand. Swim in the middle of the bay. It can still get waves on rough days, so stay close to children."),
        ("B-018", "South · about November to April", "A small cove below Rumassala hill, good for a swim and a snorkel on a calm morning. It gets crowded late in the day and has few facilities."),
        ("B-031", "South · about November to March", "Swim in the inner, sheltered part of this horseshoe bay and leave the mouth of the bay to the surfers."),
        ("B-032", "South · about November to April", "A small cove that is a much better choice for a swim than the long open beach at Tangalle, where the undertow is strong."),
        ("B-052", "East · about May to September", "Long, quiet and clear in season, with boats to Pigeon Island for snorkelling. The Coast Guard still lists it among the beaches where people get into trouble, so swim in the morning, when the sea is usually calmest, and stay in your depth."),
        ("B-051", "East · about May to September", "An easy base just north of Trincomalee, with guesthouses and food on the beach, so there are usually other people in the water."),
        ("B-050", "East · about May to September", "A clear, sheltered bay looked after by the Air Force, with a small entry fee. It is one of the tidiest beaches near Trincomalee. Bring your ID."),
        ("B-057", "North · about April to September", "Jaffna's favourite family beach, shallow and calm, with shade from the casuarina trees."),
        ("B-025", "South · about December to April", "Fine for a swim in the centre of the bay in season. Keep away from the rocks and headlands at both ends, where currents are stronger.")])
    intro = ["Sri Lanka has hundreds of beaches, but a beautiful beach is not always a safe one. The best places to swim are bays and lagoons protected by a reef, visited in the right season.",
             "We picked these beaches for calm water first and looks second. Each one has the months when the sea is usually at its best."]
    outro = ["No beach is safe every day of the year. If locals are staying out of the water, stay out too."]
    return items, intro, outro

def swimming_body(c):
    return ("<h2>Which coast is calm, and when</h2>" + _table("Swimming season by coast", ["Coast", "Usually calm", "Usually rough"], [
        ["South and west (Negombo to Tangalle)", "November or December to April", "May to September or October"],
        ["East (Trincomalee to Arugam Bay)", "April or May to September", "November to February or March"],
        ["North (Jaffna)", "April to September", "November to February"]])
        + "<h2>Beaches where you need extra care</h2><p>The Sri Lanka Coast Guard has named Mount Lavinia, Panadura, Balapitiya, Bentota, Moragalla, Hikkaduwa, Mirissa and Nilaveli among the coast's higher-risk areas. Many people swim at these beaches every day, so this does not mean you must avoid them. It means you should pick a calm day, stay near a lifeguard and keep in your depth. The open beach at Tangalle also has a strong undertow.</p>"
        + '<h2>How to swim safely</h2><ul class="picks"><li><b>Watch the sea for five minutes first.</b> A calm-looking gap between breaking waves, or foam and sand moving out to sea, can be a rip current.</li>'
          '<li><b>Ask your hotel or a local where to swim today.</b> Most beaches have no flags, and lifeguards are only at some of the busier ones.</li>'
          '<li><b>If a current takes you, do not fight it.</b> Float, raise an arm and shout, then swim along the shore until you are out of it, and only then swim in.</li>'
          '<li><b>Do not swim after alcohol, after dark or alone.</b></li>'
          '<li><b>Be just as careful inland.</b> Most drownings in Sri Lanka happen in rivers, lakes and reservoirs, not in the sea.</li></ul>'
        + _sources("in December 2026", [("The Morning, on Coast Guard rescues (July 2026)", "https://www.themorning.lk/articles/P6ilQbijJiqEYivtjFpP"), ("Sri Lanka Travel Guides, beach safety", "https://www.srilankatravelguides.com/blog/sri-lanka-beach-safety"), ("UK travel advice", "https://www.gov.uk/foreign-travel-advice/sri-lanka/safety-and-security")])
        + "<h2>The best beaches for swimming</h2>")

# ---------- couples ----------
def couples(c):
    items = _items(c, [
        ("HE-056", "Best for: a weekend away", "Stay inside the walls in an old Dutch house, wander the lanes when the day trippers have gone, and walk the ramparts for sunset. Two nights is ideal, with a beach day at Unawatuna in between."),
        ("HC-020", "Best for: misty mornings", "Quieter than Ella and often covered in cloud by the afternoon. Watch the sunrise at Lipton's Seat, walk down through the tea and spend the rest of the day doing very little."),
        ("HC-021", "Best for: active couples", "Climb Little Adam's Peak early, watch a train cross the Nine Arches Bridge and finish with dinner in the village. Pick a room with a view over the Ella Gap, a little outside the main street, for quiet nights."),
        ("HC-019", "Best for: cool weather", "Colonial bungalows, log fires and rose gardens at about 1,870 m. Take a slow walk round Gregory Lake, have high tea and pack a jacket each. Avoid the April holidays if you want peace."),
        ("H-020", "Best for: sunrise together", "The view of Sigiriya at first light is one of the best on the island. The last part is a scramble over boulders, so take turns with the torch. The climb starts in a temple, so cover shoulders and knees."),
        ("HE-075", "Best for: a day trip from Bentota", "Architect Geoffrey Bawa's country garden, with lake views, statues and shady corners. Join a tour, then have a slow lunch nearby."),
        ("B-032", "Best for: a quiet beach stay", "A small cove west of Tangalle with a handful of places to stay. This is where to go when Mirissa feels too busy."),
        ("B-025", "Best for: sunset and seafood", "Walk up Coconut Tree Hill, watch the sun go down and choose your fish on the beach. Whale watching boats go out from about November to April."),
        ("B-052", "Best for: May to September", "When the south coast is stormy, the east is calm. Walk for a long way on soft sand, then take a morning boat to Pigeon Island."),
        ("H-036", "Best for: a gentle evening", "Stroll the shady path round the lake, visit the Temple of the Tooth in the evening and stay on a hill above the town for the lights."),
        ("HE-070", "Best for: a free date in Colombo", "Kites, sea breeze, prawn wade and a big sunset. Follow it with dinner in Fort or Colombo 3."),
        ("B-053", "Best for: snorkelling", "Shallow coral, turtles and small reef sharks, a short boat ride from Nilaveli. Go on the first boat, before the crowds.")])
    intro = ["The best places for couples in Sri Lanka are the ones where you can slow down: a room inside an old fort, a tea estate in the mist, or a small beach with nothing to do.",
             "Here are 12 ideas for honeymoons, anniversaries and simple weekends away, with something for each season and budget."]
    outro = ["For dinner ideas in the city, see our guide to the best restaurants in Colombo. For calm water, see the best beaches for swimming."]
    return items, intro, outro

def couples_body(c):
    return ("<h2>Three easy trips for two</h2>" + _table("Ready-made trips for couples", ["Trip", "Plan", "Best months"], [
        ["2 nights: fort and beach", "Galle Fort for two nights, with a day at Unawatuna or Dalawella", "December to April"],
        ["3 nights: tea country", "One night in Nuwara Eliya, two in Haputale or Ella", "January to April"],
        ["7 nights: honeymoon", "Two nights near Sigiriya, two in the hills, three on the south coast. Use Nilaveli instead of the south from May to September", "All year, if you switch coasts"]])
        + '<h2>Good to know before you go</h2><ul class="picks"><li><b>Carry ID for both of you.</b> Hotels ask for an identity card or passport at check-in.</li>'
          '<li><b>Keep it discreet in public.</b> Holding hands is fine in most places. Kissing in public, and any affection at a temple, is not well received.</li>'
          '<li><b>Tell the hotel it is a special trip.</b> Many places will decorate the room or arrange a private dinner if you ask a few days ahead.</li>'
          '<li><b>Book early for Christmas, New Year and long weekends.</b> Small places in Galle Fort and Ella fill up first.</li></ul>'
        + "<h2>12 romantic places in Sri Lanka</h2>")

# ---------- families ----------
def families(c):
    items = _items(c, [
        ("WL-002", "Ages 3 and up · half a day", "The most reliable place to show children wild elephants, at any time of year. Choose a morning or late afternoon safari of about three hours, and visit the Elephant Transit Home at feeding time."),
        ("B-046", "All ages · about May to September", "Shallow, calm water and soft sand make this the easiest beach holiday in the country with small children."),
        ("B-019", "All ages · about November to April", "A calm pool behind the rocks near Unawatuna. Stay inside the sheltered part, and visit Galle Fort in the afternoon."),
        ("HC-014", "All ages · 2 to 3 hours", "Wide lawns, giant trees and flat paths that work for pushchairs. Bring a picnic mat and go in the morning, before it gets hot."),
        ("H-035", "Ages 3 and up · 2 hours", "Boat rides, pony rides and space to run, in cool air. Pack warm clothes, as children feel the cold here in the evenings."),
        ("H-006", "Ages 5 and up · 2 hours", "A first mountain that most children can climb, on a clear path through tea. Start early, carry water and hold hands near the edges at the top."),
        ("HC-011", "Ages 6 and up · 1 hour", "See how tea goes from leaf to cup, with a tasting at the end. Ask first which days the machines are running."),
        ("H-045", "Ages 4 and up · 2 hours", "A boat safari through mangrove tunnels and past small islands, with monitor lizards and birds on the way. Ask for life jackets for everyone, and politely say no to fish spas or animals offered for photos."),
        ("WL-030", "Ages 6 and up · evening", "On some nights turtles come ashore to lay eggs, and local guides take small groups to watch in the dark. It can mean a late night and a long wait, and there is no promise of a turtle."),
        ("HE-073", "Ages 6 and up · 1 to 2 hours", "Toys, masks, carts and tools from old village life, beside the home of the writer of Madol Doova. A good rainy-day stop near Galle."),
        ("X-034", "Ages 4 and up · 1 to 2 hours", "A fast lift and a view over the whole city. Easy to combine with kites and wade at Galle Face Green."),
        ("WL-004", "Ages 3 and up · best August and September", "In the dry season, hundreds of elephants gather around the old reservoir. Afternoon is the best time.")])
    intro = ["Sri Lanka is an easy country to travel with children. People are kind to them, distances are short on the map, and there are elephants. The trick is to plan less than you think you can do.",
             "These are the best family destinations on our map, with the ages they suit and how long to allow."]
    outro = ["Travelling in the school holidays? April, August and December are the busiest months, so book rooms and safari jeeps early."]
    return items, intro, outro

def families_body(c):
    return ("<h2>Where to base your family</h2>" + _table("Best family bases in Sri Lanka", ["Base", "Why it works", "Nights"], [
        ["Sigiriya or Habarana", "Elephants, village boat rides and hotels with pools", "2"],
        ["Kandy", "Botanic gardens, the lake and a break in a long drive", "1 to 2"],
        ["Nuwara Eliya", "Cool weather, boats, ponies and strawberries", "2"],
        ["Unawatuna or Dalawella", "Calm swimming from about November to April, with Galle close by", "3 or more"],
        ["Pasikudah", "The shallowest water, from about May to September", "3 or more"],
        ["Udawalawe", "A short, simple safari on the way to the coast", "1"]])
        + '<h2>Tips for travelling with children</h2><ul class="picks"><li><b>Keep drives under three hours.</b> Hill roads are slow and winding, so carry bags and plain biscuits for car sickness.</li>'
          '<li><b>Ask for car seats in writing.</b> Many hired cars do not carry them, so bring your own for small children.</li>'
          '<li><b>Do the big thing before 10 am.</b> Use the afternoon for a pool, a nap or a museum.</li>'
          '<li><b>Think twice about Sigiriya with toddlers.</b> There are about 1,200 steps with steep metal stairs. School-age children usually manage well early in the day.</li>'
          '<li><b>Pack a small kit.</b> Rehydration salts, plasters, insect repellent, sunscreen and hats.</li></ul>'
        + "<h2>12 places children enjoy</h2>")

# ---------- solo ----------
def solo(c):
    items = _items(c, [
        ("HC-021", "Easiest to meet people", "The simplest place to start alone. Hostels and cafés are close together, and there is always someone walking to the Nine Arches Bridge or Little Adam's Peak."),
        ("B-024", "Learn something new", "Book a few surf lessons and you have a group by the second day. Weligama has gentle waves, many surf schools and plenty of hostels."),
        ("HE-056", "Easy to explore on foot", "A small walled town where you can walk everywhere, with museums, shops and cafés that are comfortable for one."),
        ("HE-010", "A day by bicycle", "Hire a bicycle and move through the ruins at your own speed. The sites are close together and the ground is mostly flat."),
        ("H-020", "Sunrise with company", "Early climbers usually walk up together, so ask at your guesthouse who is going. Carry a torch, and wait for others at the boulder section near the top."),
        ("HE-013", "Culture in the city centre", "Go for the evening puja and stay near the lake, so you can walk back along lit streets."),
        ("HC-020", "Quiet days and long walks", "A calm town for walkers who have had enough of crowds. The walk down from Lipton's Seat follows estate roads with tea pickers and villages along the way."),
        ("B-040", "Surf town, April to October", "Relaxed and social in season, with yoga, surf lessons and shared safaris to Kumana. Out of season it is very quiet."),
        ("HE-058", "For your second trip", "Jaffna feels different from the south, with its own food, temples and islands. Hire a bicycle for the town and take buses to the islands."),
        ("B-031", "Slow week by the sea", "A small bay with yoga, surfing and cafés where people work on laptops. Good if you want to stay in one place for a while.")])
    intro = ["Sri Lanka is a good country for travelling alone. Buses and trains go almost everywhere, guesthouses are often run by families who look after you, and the popular route is full of other solo travellers.",
             "These are the best places to go on your own, chosen for how easy they are to reach, how simple it is to meet people and how comfortable they feel for one."]
    outro = ["If it is your first time, Colombo to Kandy, Ella and the south coast is an easy loop, and you will keep meeting the same people along the way."]
    return items, intro, outro

def solo_body(c):
    return ("<h2>A simple 10-day solo route</h2>" + _table("10 days alone in Sri Lanka", ["Days", "Where", "How to get there"], [
        ["1 to 2", "Sigiriya: Pidurangala at sunrise, the rock fortress", "Bus via Dambulla"],
        ["3", "Polonnaruwa by bicycle", "Local bus"],
        ["4 to 5", "Kandy: the temple, the lake and Peradeniya", "Bus from Dambulla"],
        ["6 to 7", "Ella: hikes and the Nine Arches Bridge", "Road to Nanu Oya, then the train"],
        ["8 to 10", "Weligama or Mirissa and Galle Fort. Swap for Arugam Bay from May to September", "Bus or shared van"]])
        + '<p class="small">Trains do not currently run all the way from Kandy to Ella. See the <a href="kandy-to-ella-train.html">latest status of the Kandy to Ella train</a>.</p>'
        + '<h2>Staying safe on your own</h2><ul class="picks"><li><b>Agree the tuk-tuk price first, or use PickMe or Uber.</b> The app shows the fare and the driver, and you can share your trip.</li>'
          '<li><b>Tell someone before you hike.</b> For remote trails such as the Knuckles, hire a local guide and do not go alone.</li>'
          '<li><b>Arrive before dark.</b> Buses thin out in the evening, and small towns go quiet early.</li>'
          '<li><b>Keep a power bank and an offline map.</b> Signal drops in the hills and in parks.</li>'
          '<li><b>Save these numbers:</b> 119 for police, 1990 for an ambulance and 011 242 1052 for the tourist police.</li></ul>'
        + "<h2>For women travelling alone</h2><p>Many women travel alone in Sri Lanka and have a great trip, but unwanted attention does happen, mostly in crowded buses, stations and markets. Sit near other women or families on the bus, choose places to stay with recent reviews from women, and cover shoulders and knees away from the beach. At night take a booked car rather than a tuk-tuk from the street. If someone makes you uncomfortable, be loud and move towards other people. They will help.</p>"
        + _sources("in December 2026", [("UK travel advice", "https://www.gov.uk/foreign-travel-advice/sri-lanka/safety-and-security")])
        + "<h2>10 best places to travel alone</h2>")

# ---------- hidden places ----------
def hidden(c):
    items = _items(c, [
        ("H-022", "Instead of: a busy ruin", "Stone paths, bridges and a huge old bathing pool, half taken back by the forest. You may have it almost to yourself on a weekday."),
        ("H-015", "Instead of: Ella", "A village at the end of a rough mountain road, under the sharp peak of Lakegala. Stay with a family, bathe in the river and switch your phone off."),
        ("H-012", "Instead of: Horton Plains", "A windy pass on the quieter side of the Knuckles, with waterfalls and the cliff at Pitawala Pathana close by."),
        ("HE-020", "Instead of: Sigiriya", "A royal rock fortress with a beautiful carved stairway and very few visitors. It works well as a stop on the way to Anuradhapura."),
        ("HE-031", "Instead of: Dambulla", "Painted cave temples on five levels of a tall rock, a short drive inland from Tangalle."),
        ("AR-021", "Add to: Polonnaruwa", "Rings of slim stone pillars around four seated Buddhas, standing alone north of Polonnaruwa. Many people who love ruins call it their favourite."),
        ("HE-037", "Add to: Ella or Yala", "Seven tall figures carved in a rock face in quiet forest near Wellawaya. An easy stop on the road from the hills to the south coast."),
        ("V-041", "Add to: Badulla", "A small covered bridge built only of wood, on an old route across the hills, next to a cave temple."),
        ("WL-011", "Instead of: Yala", "Elephants, birds and far fewer jeeps, between Matale and Polonnaruwa."),
        ("WL-008", "Instead of: Yala", "The wild neighbour of Yala, reached from Arugam Bay, with nesting water birds from about April to July. Check that the park is open before you go."),
        ("AR-047", "For explorers", "Hundreds of ruins of an early Buddhist monastery spread over a jungle hill north of Ampara. Go in the morning with plenty of water, and ask about access first."),
        ("X-001", "For a full day", "Wild ponies, coral walls and a slow ferry, far away from everything. Take the early boat and check the return time before you leave the jetty."),
        ("B-060", "For the end of the road", "High sand dunes and a half-buried church near Point Pedro, at the very top of the island."),
        ("HE-019", "A 30-minute stop", "A small stone temple that mixes Hindu and Buddhist styles, just off the Kandy to Dambulla road. Most tour buses drive straight past.")])
    intro = ["Most visitors follow the same loop of Sigiriya, Kandy, Ella and Mirissa. It is a good loop, but step off it for a day and Sri Lanka feels like a different country.",
             "These 14 hidden places are less visited, but they are real destinations with something to see. For each one we say which famous place it can replace, or what to combine it with."]
    outro = ["Quiet places stay special when visitors are careful. Take your rubbish home, dress for the temple, buy lunch in the village and ask before you photograph people.",
             "Been to one of these? Add your photo on the map and help the next traveller. Many places are still waiting for a first photo."]
    return items, intro, outro

def hidden_body(c):
    return ('<h2>Before you leave the main road</h2><ul class="picks"><li><b>Call ahead.</b> Ask a local guesthouse about the road and the weather, especially after heavy rain.</li>'
            '<li><b>Fill up and bring cash.</b> Fuel, ATMs and phone signal get thin quickly.</li>'
            '<li><b>Allow double the time.</b> Thirty kilometres on a mountain road can take two hours.</li>'
            '<li><b>Do not walk in elephant country at dawn, dusk or night.</b> Around Ritigala, Wasgamuwa and Kumana, stay in a vehicle at those times.</li></ul>'
            '<p>Looking in one area? See the <a href="hidden-places-in-kandy.html">hidden places in Kandy</a>, <a href="hidden-places-in-ella.html">hidden places in Ella</a>, <a href="hidden-waterfalls-in-sri-lanka.html">hidden waterfalls</a> and <a href="hidden-beaches-in-sri-lanka.html">hidden beaches</a>.</p>'
            "<h2>14 hidden places worth the detour</h2>")

# ---------- mistakes ----------
def mistakes(c):
    items = []
    intro = ["Most trips to Sri Lanka go smoothly, and people are quick to help when they do not. But the same few mistakes cost travellers time, money or a whole day of the holiday.",
             "Here are 15 travel mistakes to avoid, and what to do instead. The first part is about planning, the second about getting around, and the last about respect and safety."]
    outro = ["Ready to plan? Start with the best places to visit in Sri Lanka and check the best time to visit for the month you are coming."]
    return items, intro, outro

_G = lambda s, t: f'<a href="{s}.html">{t}</a>'
MISTAKES = [
    ("Planning mistakes", [
        ("Going to the wrong coast for the season", f"The south and west are best from about December to April, and the east from about May to September. Pick the month first and the beach second. Our {_G('best-time-to-visit-sri-lanka', 'month-by-month guide')} shows where to go when."),
        ("Trying to see everything in a week", f"The map looks small, but hill roads are slow. Five hotels in seven nights means you mostly see the inside of a car. Choose two or three areas. See our <a href=\"../routes/\">7, 10 and 14-day plans</a>."),
        ("Planning on the train from Kandy to Ella", f"The full line has not reopened since the cyclone of late 2025. As of late December 2026, trains run only between Nanu Oya, Ella and Badulla. Travel by road to Nanu Oya, near Nuwara Eliya, and take the train from there. {_G('kandy-to-ella-train', 'Check the latest status')}."),
        ("Arriving without an ETA, or paying the wrong website", 'Foreign visitors need an electronic travel authorisation before they arrive. Since 25 May 2026 the 30-day tourist ETA is free for citizens of 40 countries, but you must still apply. Use only the official site, <a href="https://eta.gov.lk/slvisa/visainfo/center.jsp?locale=en_US" rel="noopener">eta.gov.lk</a>. Many lookalike sites charge extra.'),
        ("Forgetting about Poya days and long weekends", "Every full moon is a public holiday. Alcohol is not sold, some places close, and roads to the hills and beaches are packed when it makes a long weekend. Check the <a href=\"../long-weekends/\">2027 long weekend dates</a> before you book."),
    ]),
    ("Mistakes on the road", [
        ("Getting into a tuk-tuk without a price", "Agree the fare before you sit down, or use PickMe or Uber where they work. If a driver tells you your hotel or a temple is closed today, thank them and go anyway. It is often a way to take you to a shop."),
        ("Driving without the right papers", "A foreign licence is not enough on its own. You need a Sri Lankan recognition permit or a temporary licence. Tourists can get one for cars and motorcycles at the Colombo airport counter, but that counter does not cover tuk-tuks. Without the right permit, your insurance may not pay."),
        ("Leaving late in the morning", f"World's End is often hidden in mist by about 10 am, Sigiriya is hot by mid-morning, and animals rest at midday. An early start fixes all three. See the {_G('horton-plains-worlds-end-guide', 'Horton Plains guide')}."),
        ("Carrying only a card", "Bank ATMs are easy to find in towns, but buses, small shops, village guesthouses and some entrance gates want cash. Keep small notes, and use ATMs attached to a bank."),
        ("Hanging out of the train for a photo", "People have died doing this. Tunnels, signal posts and rock walls pass very close to the doors. Take the picture from inside, and never stand on the Nine Arches Bridge when a train is due."),
    ]),
    ("Respect and safety mistakes", [
        ("Dressing for the beach at a temple", "Cover shoulders and knees, and take off shoes and hats. Carry a light scarf and a pair of socks, because the stone gets very hot at midday."),
        ("Posing with your back to a Buddha statue", "It is seen as disrespectful, and people have been arrested over disrespect to Buddhist images. Stand beside the statue or face it. Cover any Buddha tattoo, as visitors with visible ones have been refused entry or deported."),
        ("Swimming because the sea looks calm", f"Currents are strong on many beaches, and most have no lifeguard. Ask a local first, and choose one of the {_G('best-beaches-for-swimming-in-sri-lanka', 'safer beaches for swimming')}. Be careful at waterfalls too, where water can rise quickly after rain."),
        ("Feeding or crowding wild animals", "Do not feed roadside elephants, touch turtles or ask a safari driver to get closer. Taking coral or shells is against the law."),
        ("Flying a drone without permission", "You need approval from the Civil Aviation Authority, with security clearance. Drones flown without it can be taken away, and you can be arrested. If you do not have the permit, leave it at home."),
    ]),
]
def mistakes_body(c):
    n, out = 0, []
    for title, L in MISTAKES:
        out.append(f"<h2>{title}</h2>")
        for t, x in L:
            n += 1; out.append(f'<section class="item"><h3>{n}. {_e(t)}</h3><p>{x}</p></section>')
    out.append('<h2>Quick checklist before you travel</h2><ul class="picks"><li>ETA approved and saved on your phone (foreign visitors)</li><li>The right coast for the month</li><li>Poya days and long weekends checked</li><li>First and last nights booked</li><li>Light clothes that cover shoulders and knees, plus a warm layer for the hills</li><li>PickMe or Uber installed, with offline maps</li><li>Cash in small notes, and a reusable water bottle</li></ul>')
    out.append(_sources("in December 2026", [("Department of Immigration ETA site", "https://eta.gov.lk/slvisa/visainfo/center.jsp?locale=en_US"), ("UK travel advice", "https://www.gov.uk/foreign-travel-advice/sri-lanka/safety-and-security"),
        ("Ada Derana, on airport driving licences", "https://www.adaderana.lk/news/111107/temporary-driving-licenses-for-tourists-to-be-issued-at-bia-from-today"), ("Rough Guides, on common scams", "https://www.roughguides.com/destinations/asia/sri-lanka/crime-safety/common-scams/")]))
    return "".join(out)

# ---------- extra sections for two older guides ----------
def places_body(c):
    return ("<h2>Pick by the kind of trip you want</h2>" + _table("Where to go in Sri Lanka by type of trip", ["You want", "Go to", "Read next"], [
        ["Ancient cities", "Sigiriya, Dambulla, Polonnaruwa, Anuradhapura", _G("cultural-triangle-sri-lanka-guide", "Cultural Triangle guide")],
        ["Hills, tea and walks", "Ella, Haputale, Nuwara Eliya", _G("things-to-do-in-ella", "Things to do in Ella")],
        ["A calm swim", "Unawatuna and Polhena, or Pasikudah from May", _G("best-beaches-for-swimming-in-sri-lanka", "Best beaches for swimming")],
        ["Wildlife", "Udawalawe, Yala, Minneriya, Wilpattu", _G("sri-lanka-national-parks-and-wildlife", "National parks guide")],
        ["Time for two", "Galle Fort, Haputale, Tangalle", _G("best-places-for-couples-in-sri-lanka", "Best places for couples")],
        ["A family holiday", "Udawalawe, Kandy, Pasikudah or Dalawella", _G("best-places-for-families-in-sri-lanka", "Best places for families")],
        ["To travel alone", "Ella, Weligama, Galle Fort", _G("best-places-for-solo-travellers-in-sri-lanka", "Best places for solo travellers")],
        ["Fewer crowds", "Ritigala, Meemure, Yapahuwa, Delft", _G("hidden-places-in-sri-lanka", "Hidden places")]])
        + "<h2>The 25 best places</h2>")

def ella_body(c):
    return ("<h2>One day and two days in Ella</h2>" + _table("Ella plans", ["Time", "Day 1", "Day 2"], [
        ["Early morning", "Little Adam's Peak by 6:30 am", "Ella Rock, starting by 7 am with water and an offline map"],
        ["Late morning", "Nine Arches Bridge for a train", "Back in the village for a late breakfast"],
        ["Afternoon", "Ravana Falls and Ravana's Cave by tuk-tuk", "Halpewatte Tea Factory and the Demodara Loop"],
        ["Evening", "Dinner in the village", "Sunset from a café above the Ella Gap"]])
        + "<h2>Getting to Ella</h2><p>Trains do not currently run all the way from Kandy to Ella. As of late December 2026, trains run only between Nanu Oya, Ella and Badulla. From Kandy, go by road to Nanu Oya (about 3 to 4 hours) and take the train from there (about 2.5 hours), or drive the whole way in about 5 to 6 hours. From Colombo the drive takes about 5 to 6 hours. "
        + _G("kandy-to-ella-train", "Read the train guide") + " before you book.</p>"
        + '<h2>What to know before you go</h2><ul class="picks"><li><b>The bridge, Little Adam\'s Peak and Ravana Falls are free.</b> You do not need a paid tour for the Nine Arches Bridge. It is a short, signed walk.</li>'
          '<li><b>Ask for train times the day before.</b> The station and your guesthouse will know, and trains often run late.</li>'
          '<li><b>Do not climb the rocks at Ravana Falls.</b> There have been deadly falls, and bathing is restricted after rain.</li>'
          '<li><b>Skip Ella Rock after heavy rain.</b> The path is steep and slippery. A local guide helps, as the turnings are confusing.</li></ul>'
        + _sources("in December 2026", [("Reservations.lk Ella guide", "https://blog.reservations.lk/things-to-do-in-ella/"), ("Head South Sri Lanka, train status", "https://headsouthsrilanka.com/blog/kandy-ella-train-status")])
        + "<h2>14 best things to do in and around Ella</h2>")

MAG_POSTS = [
    dict(slug="best-restaurants-in-colombo", date=DM, title="15 best restaurants in Colombo", desc="The best restaurants in Colombo for every budget: rice and curry, hoppers, kottu, mud crab, seafood, garden cafés and street food, with what to order.", build=restaurants, before=eat_body, table=False, numbered=False, cover=["X-035"],
         quick="For Sri Lankan food in Colombo, start with Upali's by Nawaloka, Palmyrah for Jaffna dishes and Hotel de Pilawoos for kottu. For a special night, book Ministry of Crab, Nihonbashi or Avartana. For cheap eats, go to Shanmugas in Wellawatte or the food carts at Galle Face Green.",
         faq=[("What food is Colombo famous for?", "Colombo is known for rice and curry, hoppers, kottu, lamprais, isso wade (prawn and lentil cakes) from Galle Face Green, and mud crab."),
              ("Do I need to book Ministry of Crab?", "Yes, book ahead, especially for dinner at weekends. The restaurant is closed on Poya days."),
              ("Where can vegetarians eat in Colombo?", "Shanmugas in Wellawatte is fully vegetarian, with dosa, idli and thali. Most rice and curry places also have several vegetable curries, but ask whether they contain Maldive fish."),
              ("Where can I eat late at night in Colombo?", "Kottu shops such as Hotel de Pilawoos on Galle Road stay open late, long after most restaurants have closed.")]),
    dict(slug="best-beaches-for-swimming-in-sri-lanka", date=DM, title="12 best beaches for swimming in Sri Lanka", desc="The best beaches in Sri Lanka for swimming, chosen for calm water: Pasikudah, Polhena, Dalawella, Unawatuna and more, with seasons and safety tips.", build=swimming, before=swimming_body, table_col="Coast and season", cover=["B-019"],
         quick="The best beaches for swimming in Sri Lanka are Pasikudah on the east coast (about May to September), and Polhena, Dalawella and Unawatuna on the south coast (about November to April). All are sheltered by a reef or a bay. No beach is safe every day, so ask locals before you go in.",
         faq=[("What is the safest beach to swim in Sri Lanka?", "Pasikudah is one of the safest, as the bay is sheltered and shallow for a long way out. On the south coast, the reef pool at Polhena is a good choice."),
              ("Can you swim in Sri Lanka in December?", "Yes, on the south and west coasts, where the sea usually becomes calmer from about December to April. The east coast is rough at that time."),
              ("Can you swim in Sri Lanka in July and August?", "Yes, on the east coast, at beaches such as Pasikudah, Uppuveli and Nilaveli. The south and west coasts are usually rough."),
              ("Are there lifeguards on Sri Lankan beaches?", "Some busy beaches have lifeguards during the day, but many have none, and flags are not common. Always ask about conditions first.")]),
    dict(slug="best-places-for-couples-in-sri-lanka", date=DM, title="12 best places for couples in Sri Lanka", desc="Romantic places in Sri Lanka for honeymoons, anniversaries and weekends: Galle Fort, Haputale, Ella, Tangalle, Nilaveli and more, with easy trip plans.", build=couples, before=couples_body, table_col="Good to know", cover=["HE-064"],
         quick="The best places for couples in Sri Lanka are Galle Fort for a weekend, Haputale and Ella for hills and tea, Nuwara Eliya for cool weather, and Tangalle or Mirissa for the beach. From May to September, choose Nilaveli on the east coast instead of the south.",
         faq=[("Where should we go for a honeymoon in Sri Lanka?", "A good week is two nights near Sigiriya, two in the hill country and three on the beach. Use the south coast from December to April and the east coast from May to September."),
              ("What is the most romantic town in Sri Lanka?", "Galle Fort is our pick, with old streets, small hotels and sunset walks on the ramparts. Haputale is the best choice in the hills."),
              ("Is public affection acceptable in Sri Lanka?", "Holding hands is fine in most places. Kissing in public is frowned upon, and you should avoid any affection at temples.")]),
    dict(slug="best-places-for-families-in-sri-lanka", date=DM, title="12 best places for families in Sri Lanka", desc="The best family destinations in Sri Lanka, with ages and time needed: elephants at Udawalawe, calm beaches, gardens, boat rides and easy walks.", build=families, before=families_body, table_col="Ages and time", cover=["WL-002"],
         quick="The best places for families in Sri Lanka are Udawalawe for elephants, Pasikudah (May to September) or Dalawella (November to April) for calm swimming, Kandy for the Peradeniya gardens, and Nuwara Eliya for cool weather and boat rides. Plan two or three bases and keep drives under three hours.",
         faq=[("Is Sri Lanka good for a family holiday?", "Yes. Children are welcome almost everywhere, and elephants, beaches, trains and easy walks are all within a few hours of each other. Plan short drives and early starts."),
              ("Which safari is best with young children?", "Udawalawe is a good choice, because you can see elephants all year and a half-day trip is enough. Minneriya is excellent in August and September."),
              ("Can children climb Sigiriya?", "Most school-age children manage it early in the morning. There are about 1,200 steps, with steep metal stairs, so it is not suitable for pushchairs and is hard with toddlers.")]),
    dict(slug="best-places-for-solo-travellers-in-sri-lanka", date=DM, title="10 best places for solo travellers in Sri Lanka", desc="Where to travel alone in Sri Lanka: Ella, Weligama, Galle Fort, Polonnaruwa and more, with a 10-day route and safety tips for women.", build=solo, before=solo_body, table_col="Why go alone", cover=["H-007"],
         quick="The best places for solo travellers in Sri Lanka are Ella, Weligama and Galle Fort, where it is easy to get around and meet people. Add Polonnaruwa by bicycle, Haputale for quiet walks and Arugam Bay from April to October. Use ride apps, arrive before dark and hike with others.",
         faq=[("Is Sri Lanka safe for solo travellers?", "Sri Lanka is generally a comfortable place to travel alone. Take normal care with your things, agree fares first, arrive before dark and do not hike remote trails alone."),
              ("Is Sri Lanka safe for women travelling alone?", "Many women travel alone without serious trouble, but harassment does happen, mostly in crowded buses, stations and markets. Use booked cars at night and choose places to stay with recent reviews from women."),
              ("Where can solo travellers meet people in Sri Lanka?", "Ella, Weligama, Mirissa, Hiriketiya and Arugam Bay in season are the most social places, with hostels, surf lessons and shared trips.")]),
    dict(slug="hidden-places-in-sri-lanka", date=DM, title="14 hidden and unexplored places in Sri Lanka", desc="Hidden places and unexplored gems in Sri Lanka away from the crowds: Ritigala, Meemure, Yapahuwa, Medirigiriya, Wasgamuwa, Delft and more, with what to combine them with.", build=hidden, before=hidden_body, table_col="How to use it", cover=["H-015"],
         quick="Some of the best hidden places in Sri Lanka are the forest monastery at Ritigala, Meemure village in the Knuckles, Yapahuwa rock fortress, Medirigiriya near Polonnaruwa, Wasgamuwa National Park and Delft Island off Jaffna. Most are close to a famous sight, so you can add one to a normal route.",
         faq=[("What are the most unexplored places in Sri Lanka?", "The north and the far east see the fewest visitors. Manalkadu near Point Pedro, Delft Island, Kumana and the jungle ruins at Rajagala near Ampara are among the least explored places you can still reach by road or boat."),
              ("Where are the hidden gems near Kandy and Ella?", "Near Kandy, try Degaldoruwa, the three old temples and Meemure. Near Ella, try the Bogoda Wooden Bridge and Buduruwagala. We have a separate guide to the hidden places in each town."),
              ("What is a less crowded alternative to Sigiriya?", "Yapahuwa Rock Fortress has a carved stairway, a view and far fewer visitors. Pidurangala, next to Sigiriya, is cheaper but is busy at sunrise."),
              ("What is a quieter alternative to Yala?", "Wasgamuwa, Kumana and Wilpattu all have fewer jeeps than Yala. Wilpattu is also known for leopards."),
              ("Do I need a 4x4 to reach hidden places in Sri Lanka?", "Most places on this list can be reached by car or tuk-tuk. The road to Meemure is steep and rough, so a high vehicle or a local driver is a better choice there.")]),
    dict(slug="sri-lanka-travel-mistakes-to-avoid", date=DM, title="15 Sri Lanka travel mistakes to avoid", desc="Common Sri Lanka travel mistakes and what to do instead: the wrong coast, the Kandy to Ella train, ETA websites, tuk-tuk fares, temples and swimming.", build=mistakes, before=mistakes_body, table=False, cover=["HC-003"],
         quick="The biggest Sri Lanka travel mistakes are choosing the wrong coast for the season, trying to see too much in a week, counting on the full Kandy to Ella train, using unofficial ETA websites, and swimming without asking about currents. Dress for temples, never pose with your back to a Buddha statue and agree tuk-tuk fares first.",
         faq=[("What should you not do in Sri Lanka?", "Do not pose with your back to a Buddha statue, wear beach clothes in a temple, feed wild animals, fly a drone without permission or lean out of a moving train."),
              ("What should I avoid in Sri Lanka to save money?", "Avoid unofficial ETA websites, tuk-tuk rides without an agreed price, and shops a driver takes you to without being asked. Eat rice and curry where local people have lunch."),
              ("Is 7 days enough for Sri Lanka?", "Yes, if you choose two or three areas. A week works well for Sigiriya, Kandy and the hills, or for the hills and one coast.")]),
]

# Phrases in closing paragraphs that link to another article.
OUT_LINKS = {"things to do in Ella": "things-to-do-in-ella", "hiking places near Kandy": "hiking-places-near-kandy", "best hikes in Sri Lanka": "best-hikes-and-viewpoints-in-sri-lanka", "hidden beaches": "hidden-beaches-in-sri-lanka", "best places to visit in Sri Lanka": "places-to-visit-in-sri-lanka", "best restaurants in Colombo": "best-restaurants-in-colombo", "best beaches for swimming": "best-beaches-for-swimming-in-sri-lanka", "best time to visit": "best-time-to-visit-sri-lanka"}
# Magazine pages that are not guides in POSTS: path -> (title, short text, place whose photo is used).
MAG_EXTRA = {"explore/kandy-district.html": ("Things to do in Kandy", "A one-day plan for Kandy with the Temple of the Tooth, the lake and the Peradeniya gardens, plus every place on the map in the district.", "HE-013")}
# Running order of the magazine front page. The first article is the big one at the top.
MAGAZINE = [
    ("Start here", ["blog/places-to-visit-in-sri-lanka.html", "blog/sri-lanka-travel-mistakes-to-avoid.html", "blog/hidden-places-in-sri-lanka.html", "blog/places-to-visit-near-colombo.html", "blog/sri-lanka-road-trip-itinerary.html"]),
    ("Who are you travelling with?", ["blog/best-places-for-couples-in-sri-lanka.html", "blog/best-places-for-families-in-sri-lanka.html", "blog/best-places-for-solo-travellers-in-sri-lanka.html"]),
    ("Food, beaches and towns", ["blog/best-restaurants-in-colombo.html", "blog/best-beaches-for-swimming-in-sri-lanka.html", "explore/kandy-district.html", "blog/things-to-do-in-ella.html"]),
]
