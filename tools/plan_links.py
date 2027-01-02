"""The trip-planning tools, in the groups used by the Plan tab, the side menu, the /plan/ page,
the page footer and the "Keep planning" links under each tool.
Each group: (title, colour, rows). Each row: (path from the site root, title, icon name from ICON in index.html, short line under the title).
Add a new tool to the group it belongs to; every menu picks it up when build_pages.py runs."""
GROUPS = [
    ("Start here", "#1a56a0", [
        ("trip-quiz/", "Find your perfect trip", "quiz", "5 questions, a ready-made plan"),
        ("routes/", "Ready-made routes", "trips", "12 itineraries, 3 to 21 days"),
        ("./?ask", "Travel assistant", "chat", "Ask for places or a day-by-day plan"),
    ]),
    ("Pick your dates", "#e08a12", [
        ("long-weekends/", "Long weekends 2027", "cal", "9 breaks with trip ideas"),
        ("months/", "Where to go this month", "sun", "Weather and places in season"),
        ("events/", "Festivals and events 2027", "flag", "Peraheras, poya days and seasons"),
        ("weather/", "Weather by town", "cloud", "Live now, plus 5-day forecasts"),
    ]),
    ("Stay and do", "#0f7f7f", [
        ("stays/", "Places to stay", "bed", "Hotels, villas, homestays, camping"),
        ("near-me/", "Places near me", "pin", "The closest places to where you are"),
        ("experiences/", "Things to do", "surf", "10 experiences and the best months"),
        ("./#s", "Nearby services", "shop", "ATMs, hospitals, fuel, toilets"),
    ]),
    ("Costs and transport", "#1f6fb8", [
        ("budget/", "Travel budget calculator", "wallet", "What will your trip cost?"),
        ("ticket-prices/", "Ticket prices and hours", "ticket", "What you pay at the gate"),
        ("trains/", "Train times", "train", "What is running now"),
        ("buses/", "Bus fares", "bus", "Normal, AC and highway buses"),
    ]),
    ("Maps and reading", "#8d153a", [
        ("blog/", "Travel guides", "list", "Best time to go, costs and tips"),
        ("magazine/", "Travel magazine", "book", "Best places, food, beaches and tips"),
        ("maps/", "Printable maps", "map", "Districts, roads, rivers, beaches"),
        ("maps/my-sri-lanka-map.html", "My Sri Lanka map", "pin", "Tap the districts you have visited"),
    ]),
]
PLAN = [row for _, _, rows in GROUPS for row in rows]
