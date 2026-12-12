"""Facts used by build_pages.py to write richer, quotable place and category pages."""

# Well-known towns used for "about X km from ..." statements (approximate town centres).
TOWNS = [
 ("Colombo", 6.9271, 79.8612), ("Kandy", 7.2906, 80.6337), ("Galle", 6.0329, 80.2168), ("Ella", 6.8667, 81.0466),
 ("Nuwara Eliya", 6.9697, 80.7672), ("Jaffna", 9.6684, 80.0074), ("Trincomalee", 8.5874, 81.2152),
 ("Anuradhapura", 8.3114, 80.4037), ("Polonnaruwa", 7.9403, 81.0188), ("Batticaloa", 7.7310, 81.6747),
 ("Matara", 5.9549, 80.5550), ("Badulla", 6.9934, 81.0550), ("Ratnapura", 6.6828, 80.3992),
 ("Kurunegala", 7.4863, 80.3647), ("Dambulla", 7.8742, 80.6511), ("Sigiriya", 7.9570, 80.7603),
 ("Negombo", 7.2083, 79.8358), ("Hambantota", 6.1241, 81.1185), ("Tissamaharama", 6.2783, 81.2875),
 ("Arugam Bay", 6.8405, 81.8368), ("Haputale", 6.7686, 80.9510), ("Kitulgala", 6.9890, 80.4170),
 ("Mannar", 8.9810, 79.9044), ("Vavuniya", 8.7514, 80.4971), ("Puttalam", 8.0362, 79.8283),
 ("Kalpitiya", 8.2333, 79.7667), ("Hatton", 6.8916, 80.5955), ("Monaragala", 6.8728, 81.3507),
 ("Ampara", 7.2975, 81.6820), ("Kegalle", 7.2513, 80.3464), ("Matale", 7.4675, 80.6234),
 ("Bentota", 6.4210, 80.0005), ("Mirissa", 5.9483, 80.4716), ("Kilinochchi", 9.3803, 80.3770),
 ("Mullaitivu", 9.2671, 80.8142), ("Chilaw", 7.5758, 79.7953), ("Kalutara", 6.5854, 79.9607),
 ("Embilipitiya", 6.3439, 80.8490), ("Mahiyanganaya", 7.3195, 81.0034), ("Bandarawela", 6.8259, 80.9982), ("Weligama", 5.9750, 80.4297), ("Tangalle", 6.0243, 80.7941), ("Hikkaduwa", 6.1395, 80.1063),
 ("Unawatuna", 6.0100, 80.2490), ("Nilaveli", 8.6900, 81.1900), ("Pasikudah", 7.9290, 81.5610), ("Habarana", 8.0350, 80.7490), ("Wellawaya", 6.7370, 81.1020), ("Dickwella", 5.9660, 80.6970),
]

# schema.org types per subcategory (always combined with TouristAttraction).
SCHEMA = {
 "Waterfall": "Waterfall", "Beach": "Beach", "Beach and surf": "Beach", "Beach and dunes": "Beach", "Beach and kitesurfing": "Beach",
 "Peak": "Mountain", "Hike": "Mountain", "Viewpoint": "Place", "Campsite": "Campground", "Camping": "Campground",
 "National park": "Park", "Forest reserve": "Park", "Rainforest": "Park", "Botanical garden": "Park", "Bird sanctuary": "Park",
 "Lake": "LakeBodyOfWater", "Reservoir": "LakeBodyOfWater", "Ancient reservoir": "LakeBodyOfWater", "Lagoon": "BodyOfWater", "River": "RiverBodyOfWater",
 "Temple": "BuddhistTemple", "Buddhist temple": "BuddhistTemple", "Kovil": "HinduTemple", "Hindu temple": "HinduTemple",
 "Church": "Church", "Mosque": "Mosque", "Museum": "Museum", "Landmark": "LandmarksOrHistoricalBuildings",
 "Fort": "LandmarksOrHistoricalBuildings", "Fort ruins": "LandmarksOrHistoricalBuildings", "Ruins": "LandmarksOrHistoricalBuildings",
 "Archaeological site": "LandmarksOrHistoricalBuildings", "Ancient city": "LandmarksOrHistoricalBuildings", "Ancient capital": "LandmarksOrHistoricalBuildings", "Rock fortress": "LandmarksOrHistoricalBuildings", "Stupa": "LandmarksOrHistoricalBuildings", "Ancient stupas": "LandmarksOrHistoricalBuildings", "Rock temple": "BuddhistTemple", "Nature reserve": "Park", "Village": "Place", "Lighthouse": "LandmarksOrHistoricalBuildings",
 "Colonial building": "LandmarksOrHistoricalBuildings", "Colonial ruins": "LandmarksOrHistoricalBuildings", "Cave": "Place",
 "Island": "Place", "Hill town": "City",
}

# Plural labels for headings: "134 waterfalls in Sri Lanka", "46 campsites in Sri Lanka".
LABEL = {"Waterfalls": "waterfalls", "Beaches": "beaches", "Hikes & viewpoints": "hikes and viewpoints", "Camping": "campsites and camping spots",
         "Lakes, rivers & springs": "lakes, rivers and hot springs", "Caves": "caves", "Wildlife": "national parks and wildlife spots",
         "Water sports": "surf, dive and water sports spots", "Heritage": "heritage sites, temples and ruins", "Hill country": "hill country places"}
TITLE = {'Waterfalls': '{n} Waterfalls in Sri Lanka: Map, Heights & Best Time', 'Beaches': '{n} Beaches in Sri Lanka: Map & Best Season by Coast', 'Hikes & viewpoints': '{n} Hikes & Viewpoints in Sri Lanka: Map & Trail Tips', 'Camping': '{n} Campsites in Sri Lanka: Camping Map & Tips', 'Lakes, rivers & springs': '{n} Lakes, Rivers & Hot Springs in Sri Lanka', 'Caves': '{n} Caves in Sri Lanka: Map & Visitor Tips', 'Wildlife': '{n} National Parks & Wildlife Spots in Sri Lanka', 'Water sports': '{n} Surf, Dive & Water Sports Spots in Sri Lanka', 'Heritage': '{n} Heritage Sites, Temples & Ruins in Sri Lanka', 'Hill country': 'Sri Lanka Hill Country: {n} Towns, Tea Estates & Train Stops'}

# Hand-written category intros. {n} = places in category, {top} = most common province.
INTRO = {
 "Waterfalls": "Sri Lanka has hundreds of waterfalls, most of them in the central and Uva highlands where two monsoons feed hundreds of streams. The tallest, Bambarakanda Falls, drops 263 m near Kalupahana, and famous falls such as Diyaluma, Ravana, Dunhinda, St. Clair's and Baker's Falls are all within a few hours of Ella, Nuwara Eliya or Haputale. Most falls are fullest from October to January and again around May to July. This page lists all {n} waterfalls on Sri Lanka Travel Map, grouped by province, with heights where they are known.",
 "Beaches": "Sri Lanka's beaches follow the monsoons. The south and west coasts (Bentota, Hikkaduwa, Unawatuna, Mirissa, Tangalle) are calm and sunny from about November to April, while the east coast (Trincomalee, Nilaveli, Pasikudah, Arugam Bay) is best from about April to September. The north and the Kalpitiya peninsula add quieter lagoons and kitesurfing beaches. Here are all {n} beaches on the map, grouped by province.",
 "Hikes & viewpoints": "Sri Lanka's hill country is full of short sunrise walks and full-day climbs: Adam's Peak (Sri Pada) at 2,243 m, the Knuckles range, Ella Rock and Little Adam's Peak, Horton Plains and World's End, and rock viewpoints like Pidurangala beside Sigiriya. Mornings are usually clearest, as clouds build up in the afternoon. These are all {n} hikes, peaks and viewpoints on the map, grouped by province.",
 "Camping": "Camping in Sri Lanka ranges from organised tented camps near Yala, Udawalawe and Wilpattu to riverside camps at Kitulgala and mountain campsites in the Knuckles and around Horton Plains. Hill country nights can drop below 10°C, so pack warm layers. Many sites inside protected areas need a permit from the Department of Wildlife Conservation or Forest Department. Here are all {n} campsites and camping spots on the map.",
 "Lakes, rivers & springs": "From the ancient irrigation tanks of the dry zone, built over 1,500 years ago, to Gregory Lake in Nuwara Eliya, Kandy Lake and the hot springs of Kanniya and Maha Oya, Sri Lanka's lakes and rivers are some of its most peaceful places to visit. Here are all {n} lakes, rivers, reservoirs and springs on the map.",
 "Caves": "Many of Sri Lanka's caves are ancient Buddhist cave temples, such as the painted Dambulla Cave Temple, while others like Ravana's Cave near Ella and Belilena near Kitulgala are linked to legend and prehistory. Bring a torch, wear shoes with grip and follow temple rules. Here are all {n} caves on the map.",
 "Wildlife": "Sri Lanka has 26 national parks and many forest and bird reserves. Yala has one of the highest leopard densities in the world, Minneriya and Kaudulla host the 'Gathering' of hundreds of elephants in the dry season, Udawalawe is famous for elephants all year, and Sinharaja is a UNESCO-listed rainforest. Blue whales can be seen off Mirissa and Trincomalee in season. Here are all {n} wildlife spots on the map.",
 "Water sports": "Sri Lanka is a year-round surf and dive destination: the south coast (Weligama, Hikkaduwa, Midigama) works from November to April, Arugam Bay on the east coast from about April to October, and Kalpitiya is one of Asia's best kitesurfing spots. Kitulgala is the place for white-water rafting. Here are all {n} water sports spots on the map.",
 "Heritage": "Sri Lanka has eight UNESCO World Heritage Sites, six of them cultural: Anuradhapura, Polonnaruwa, Sigiriya, Dambulla, Kandy and Galle Fort. Beyond them are hundreds of ancient monasteries, stupas, kovils, churches, forts and ruins across the island. This page lists all {n} heritage sites on the map, grouped by province. Dress modestly at religious sites and remove shoes and hats where asked.",
 "Hill country": "Sri Lanka's hill country is a land of tea estates, cool towns and one of the world's most beautiful train rides. Nuwara Eliya, Ella, Haputale and Bandarawela are the main bases, and the railway between Nanu Oya and Badulla passes Pattipola, Ohiya, Demodara and the Nine Arches Bridge. Here are all {n} hill country places on the map.",
}
