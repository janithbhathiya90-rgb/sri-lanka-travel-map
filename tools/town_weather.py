"""Weather pages. LIVE_TOWNS (end of file) get current conditions and a 5-day forecast on weather/, and the main town of each
district also on its explore/ page. TOWN_WEATHER are the 5 towns with a full page of their own (weather/<slug>.html), chosen 2026-12-25 by monthly searches in Sri Lanka
("nuwara eliya weather" 40,500, "kandy weather" 40,500, Jaffna and Anuradhapura 18,100 each, Galle 14,800).
Write more full pages only if these bring clicks.

hi/lo = average daily high/low in C, mm = average rain, wet = average days with 1 mm of rain or more, January to December.
Source: WMO Climate Normals 1991-2020 for Sri Lanka, published by NOAA (Kandy uses the Katugastota station).
The live forecast is loaded in the browser by assets/weather.js from MET Norway (CC BY 4.0).
dry / rain = place ids suggested for dry and rainy days. alt = metres above sea level, which the forecast needs in the hills.
"""
MON = ["January","February","March","April","May","June","July","August","September","October","November","December"]
SOURCE_URL = "https://www.nodc.noaa.gov/archive/arc0216/0253808/2.2/data/0-data/Region-2-WMO-Normals-9120/SriLanka/CSV/"

TOWN_WEATHER = [
 dict(slug="nuwara-eliya", town="Nuwara Eliya", district="Nuwara Eliya", lat=6.9697, lon=80.7672, alt=1870, station="Nuwara Eliya",
  hi=[19.9,21.0,22.3,22.5,21.5,19.2,18.6,19.0,19.5,19.7,19.8,19.4], lo=[10.4,10.2,10.8,11.9,13.4,13.8,13.5,13.3,12.9,12.6,12.3,11.5],
  mm=[115.6,72.7,72.2,133.5,171.7,168.3,155.0,132.4,161.2,246.6,226.4,182.9], wet=[9.5,6.7,7.1,12.6,13.4,15.1,16.0,13.9,14.5,18.9,17.6,14.9],
  lead="Nuwara Eliya is cool all year. Days average 19 to 23°C and nights 10 to 14°C, about ten degrees cooler than Colombo. February and March are the driest months, and October and November the wettest.",
  about=["The town sits at about 1,870 m, so height, not season, keeps it cold. January and February have the coldest nights, averaging about 10°C, and on clear, still nights the ground can turn white with frost.",
         "Rain is shared across the year because both monsoons reach the central hills. Mornings are usually the clearest part of the day, with cloud building up after lunch."],
  best="February and March are the best months for dry weather and clear views at Horton Plains. April is a little wetter but is the big holiday season, so book early.",
  pack="Pack a warm jacket, long trousers, socks and a light rain jacket in any month. For a dawn start at Horton Plains, add a hat and gloves.",
  dry=["H-005","H-035","HC-015","W-013","H-032","WL-020"], rain=["HC-007","HC-009","W-006","W-008","HE-048"],
  dry_tip="A clear morning is Horton Plains weather. Leave by 5 am, because mist usually reaches World's End by about 10 am.",
  rain_tip="Go for a tea factory tour, a slow lunch, or the waterfalls you can see from the road, which look best after rain. Leave Horton Plains for a clearer morning.",
  faq=[("What is the coldest month in Nuwara Eliya?","February has the lowest average night temperature, about 10.2°C, followed closely by January at about 10.4°C. Some nights drop much lower and bring ground frost."),
       ("Does it snow in Nuwara Eliya?","No. It is not cold enough for snow. What people sometimes photograph in January and February is ground frost on the grass in the early morning."),
       ("Is Nuwara Eliya rainy in December?","Often, yes. December averages about 183 mm of rain over 15 days. Showers are more common later in the day, so plan outdoor sights for the morning.")]),
 dict(slug="kandy", town="Kandy", district="Kandy", lat=7.2936, lon=80.6413, alt=500, station="Katugastota, on the edge of Kandy",
  hi=[28.6,30.2,32.0,31.4,30.2,28.6,28.2,28.5,28.9,28.9,28.8,28.0], lo=[18.8,18.7,19.9,21.4,21.8,21.9,21.8,21.3,20.8,20.7,20.5,19.8],
  mm=[103.2,78.1,97.6,189.1,141.2,124.5,108.0,95.4,123.5,303.3,268.9,203.6], wet=[7.6,6.1,6.8,13.2,10.4,13.6,12.5,11.4,12.4,18.1,16.5,12.7],
  lead="Kandy is warm by day and pleasant at night, with average highs of 28 to 32°C and lows of 19 to 22°C. January to March is the driest time. October and November are the wettest months.",
  about=["At about 500 m, Kandy is cooler than Colombo, mostly in the evenings. March is the hottest month, with average highs of 32°C, and December to February nights are the coolest.",
         "The heaviest rain comes in October and November, often as afternoon thunderstorms. June to September brings frequent but usually lighter showers."],
  best="January to March is best for dry days and hikes around Hanthana and the Knuckles. July and August are good too, with moderate rain, and one of them holds the Esala Perahera.",
  pack="Light clothes work all year. Add a thin layer for evenings from December to February, an umbrella from April onwards, and clothes that cover shoulders and knees for the temples.",
  dry=["HC-014","H-036","H-019","H-016","HE-015","HE-016"], rain=["HE-071","HE-013","HE-017","HE-014"],
  dry_tip="Good weather for the Botanic Gardens and the hills. Climb Ambuluwawa or Hanthana in the morning, before cloud builds.",
  rain_tip="Stay under a roof at the Tea Museum, the Temple of the Tooth or a dance show. Skip Hanthana and the Knuckles, where trails get slippery and leeches come out.",
  faq=[("What is the best month to visit Kandy?","February has the least rain, about 78 mm over 6 days on average. January and March are nearly as dry. Choose July or August if you want to see the Esala Perahera."),
       ("Is Kandy cold at night?","Not really. Average lows are 19 to 22°C. A thin jumper is enough on December, January and February evenings."),
       ("Does it rain a lot in Kandy in December?","December averages about 204 mm over 13 days. It is wetter than January, but many days are still dry, especially late in the month.")]),
 dict(slug="jaffna", town="Jaffna", district="Jaffna", lat=9.6684, lon=80.0074, alt=5, station="Jaffna",
  hi=[29.3,30.7,32.8,33.8,32.9,32.5,32.6,32.2,31.8,31.2,29.8,28.9], lo=[21.7,21.7,23.4,26.2,27.8,27.7,27.2,26.7,26.5,25.3,23.7,23.0],
  mm=[44.3,25.9,42.5,64.7,66.2,18.5,22.6,57.3,81.0,235.0,437.3,273.9], wet=[3.9,2.3,3.9,5.6,3.7,1.6,2.5,4.2,4.7,12.4,17.1,11.9],
  lead="Jaffna is hot and mostly dry, with average highs of 29 to 34°C. Almost 70% of the year's rain falls from October to December. January to March is dry and the most comfortable time to visit.",
  about=["Jaffna gets its rain from the north-east monsoon. November alone averages 437 mm, about a third of the year's total, and low roads can flood after long spells of rain.",
         "From May to August there is little rain, strong sun and a steady wind. Nights stay warm, averaging about 27°C, so an air-conditioned room is worth it."],
  best="January to March is best: dry, a little cooler and good for the islands. August is hot, but it is usually the month of the Nallur festival.",
  pack="Bring a hat, sunscreen and more water than you think you need, because there is little shade. Carry clothes that cover shoulders and knees for the kovils, and a rain jacket from October to December.",
  dry=["X-001","B-057","H-052","B-060","HE-058","B-059"], rain=["HE-043","X-008","HE-045","X-013"],
  dry_tip="Dry and calm days are right for Delft and Nainativu. Go early, before the heat, and check the ferry times locally.",
  rain_tip="Keep to the town: Nallur Kovil, the Public Library and a long Jaffna lunch. Ferries to the islands can stop when the sea is rough.",
  faq=[("What is the hottest month in Jaffna?","April, with an average daily high of 33.8°C. May has the warmest nights, averaging 27.8°C."),
       ("When is the rainy season in Jaffna?","October to December. November is the wettest month, with about 437 mm over 17 days on average."),
       ("Is January a good time to visit Jaffna?","Yes. January averages only 44 mm of rain over 4 days, with highs of about 29°C and nights near 22°C.")]),
 dict(slug="anuradhapura", town="Anuradhapura", district="Anuradhapura", lat=8.3499, lon=80.3966, alt=90, station="Anuradhapura",
  hi=[30.4,32.2,34.8,34.7,33.7,33.2,33.5,33.8,33.9,32.5,30.8,29.8], lo=[21.8,22.2,23.5,24.6,25.4,25.4,25.2,25.0,24.7,24.0,23.3,22.6],
  mm=[86.0,60.1,62.1,180.1,93.8,15.4,23.6,42.6,66.5,259.0,281.4,224.6], wet=[6.4,4.3,5.0,11.0,5.9,2.5,2.5,4.4,5.1,13.8,17.2,12.2],
  lead="Anuradhapura is hot all year, with average highs of 30 to 35°C. June to August is the driest time and October to December the wettest. January and February are the most comfortable months for walking around the ruins.",
  about=["March and April are the hottest months, with average highs close to 35°C, and April also brings short, heavy afternoon storms.",
         "From June to September there is very little rain, a dry wind and strong sun. The stone terraces around the stupas, where you walk barefoot, can be painfully hot by late morning."],
  best="January and February have the best mix of cooler days and little rain. June to August is reliably dry, but start at sunrise and rest from about 11 am to 3 pm.",
  pack="Wear light, pale clothes that cover shoulders and knees, and carry socks for the hot stone, a hat for between shrines and plenty of water. Bring an umbrella from October to December.",
  dry=["HE-008","HE-004","HE-006","HE-005","HE-009","H-022"], rain=["HE-003","HE-007","HE-072"],
  dry_tip="Do the stupas before 10 am, rest at midday and keep Mihintale for sunset.",
  rain_tip="Showers cool the stone, so the Sacred City is still a good idea with an umbrella. Wait for a dry spell before climbing at Mihintale or Ritigala, where the steps get slippery.",
  faq=[("What is the best time of day to visit Anuradhapura?","Sunrise to about 10 am, and again after 3.30 pm. The middle of the day is very hot for most of the year and there is little shade around the stupas."),
       ("How hot is Anuradhapura in April?","The average daily high is 34.7°C, and nights average 24.6°C. Afternoon thunderstorms are common, with about 11 rainy days in the month."),
       ("When is the rainy season in Anuradhapura?","October to December, with 225 to 281 mm of rain a month. April has a shorter wet spell of about 180 mm.")]),
 dict(slug="galle", town="Galle", district="Galle", lat=6.0329, lon=80.2168, alt=10, station="Galle",
  hi=[29.9,30.7,31.6,31.4,30.4,29.4,29.0,29.0,29.2,29.4,29.9,29.9], lo=[23.4,23.7,24.6,25.3,26.0,25.7,25.4,25.4,25.2,24.8,24.2,23.7],
  mm=[86.8,71.1,89.9,201.9,315.9,184.0,172.6,161.9,260.9,344.5,282.6,175.9], wet=[6.6,5.8,6.9,11.8,17.2,16.6,15.1,14.2,17.1,18.2,14.9,11.2],
  lead="Galle is warm and humid all year, with average highs of 29 to 32°C. January to March is the driest time and has the calmest sea. May and October are the wettest months.",
  about=["Temperature hardly changes in Galle: the hottest month is less than three degrees warmer than the coolest. Rain and sea conditions are what separate the seasons.",
         "From about May to September the south-west monsoon brings waves, wind and strong currents. Rain often comes in bursts with sunshine between, so the fort is still enjoyable, but swimming often is not."],
  best="December to March is the season for beaches, snorkelling and sunset on the ramparts. February is the driest month. In April and August you may find fewer crowds, with a higher chance of showers.",
  pack="Pack light clothes, sunscreen, a hat and swimwear. Add a small umbrella outside January to March, and something that covers your shoulders for temples and churches.",
  dry=["B-017","B-018","HE-056","B-019","B-014","H-045"], rain=["HE-073","HC-013","HE-074","HE-056"],
  dry_tip="Walk the ramparts early, swim at Unawatuna or Jungle Beach, and be back on the fort wall for sunset. Check the waves first: a dry day can still have a rough sea.",
  rain_tip="Visit the museums and cafes inside the fort, the folk museum at Koggala or a tea estate inland. Stay out of the sea when it is rough.",
  faq=[("Can you swim in Galle in July?","Often not safely. The south-west monsoon makes the sea rough from about May to September. Look for flags, ask locals and stay out if the waves are strong. The east coast, such as Trincomalee, is calm at that time."),
       ("What is the driest month in Galle?","February, with about 71 mm of rain over 6 days on average. January and March are nearly as dry."),
       ("Is December a good time to visit Galle?","Yes, mostly. Rain drops to about 176 mm over 11 days and the sea is usually calmer. The second half of the month is busy, so book early.")]),
]

# Every town in seo_data.TOWNS, by region, in the order shown on weather/. The build stops if one is missing.
LIVE_TOWNS = [
 ("Hill country", ["Kandy","Nuwara Eliya","Ella","Haputale","Bandarawela","Badulla","Hatton","Kitulgala","Matale","Kegalle","Ratnapura","Mahiyanganaya","Wellawaya","Monaragala"]),
 ("South coast", ["Galle","Unawatuna","Hikkaduwa","Weligama","Mirissa","Matara","Dickwella","Tangalle","Hambantota","Tissamaharama","Embilipitiya"]),
 ("Colombo and the west coast", ["Colombo","Negombo","Kalutara","Bentota","Chilaw","Puttalam","Kalpitiya","Kurunegala"]),
 ("Ancient cities", ["Anuradhapura","Polonnaruwa","Sigiriya","Dambulla","Habarana"]),
 ("East coast", ["Trincomalee","Nilaveli","Pasikudah","Batticaloa","Arugam Bay","Ampara"]),
 ("North", ["Jaffna","Kilinochchi","Mullaitivu","Mannar","Vavuniya"]),
]
# Heights in metres where MET's own terrain model is clearly off (checked 2026-12-25). Others use MET's height.
ALT = {"Ella": 1041, "Haputale": 1431, "Bandarawela": 1225}
# Order in which towns keep their badge on the map when there is no room for all; the rest follow in LIVE_TOWNS order.
MAP_FIRST = ["Colombo","Kandy","Galle","Jaffna","Trincomalee","Nuwara Eliya","Anuradhapura","Batticaloa","Hambantota","Puttalam","Arugam Bay","Mannar","Ella","Ratnapura","Mullaitivu","Polonnaruwa","Mirissa","Sigiriya","Negombo","Matara","Badulla"]
# Main town of a district, where the name differs.
DISTRICT_TOWN = {"Gampaha": "Negombo", "Moneragala": "Monaragala"}
