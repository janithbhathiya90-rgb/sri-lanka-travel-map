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
  ("Private lesson or surf guiding", "Weligama", "1.5 hours", "/tours/Galle/Surf-with-Apple/d22288-5508206P1")],
 "scuba-diving": [
  ("First dive for beginners", "Unawatuna", "3 hours", "/tours/Galle/Discover-SCUBA-Diving-in-Beautiful-Unawatuna-Bay/d22288-180321P3"),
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
  ("Elephant safari in the park that is open", "Minneriya or Kaudulla", "3 to 4 hours", "/tours/Sigiriya/Elephant-Safari-In-Minneriya-National-Park/d25903-323105P2")],
 "cooking-classes": [
  ("Cooking class in town", "Ella", "2 hours", "/tours/Ella/Ella-Sri-Lanka-Cooking-Class/d60470-5527354P1"),
  ("Cooking class in a family restaurant", "Unawatuna", "3 hours", "/tours/Galle/cooking-class/d22288-139611P1"),
  ("Private class with hotel transfers", "Kandy", "3 hours", "/tours/Kandy/Private-Traditional-Sri-Lankan-Cooking-Class-in-Kandy-with-Hotel-Transfers/d22283-367462P1"),
  ("Organic cooking in a home kitchen", "Sigiriya", "2 hours", "/tours/Sigiriya/Organic-cooking-class-and-lessons/d25903-218001P2")],
 "village-experiences": [
  ("Village tour with ox cart, boat and lunch", "Sigiriya", "3 hours", "/tours/Sigiriya/Private-Village-Tour-Including-Traditional-Sri-Lankan-Lunch/d25903-16052P188"),
  ("Village by bicycle, with lunch", "Sigiriya", "2.5 hours", "/tours/Sigiriya/Sigiriya-Cycle-Tour-Explore-Village-Life-in-Sigiriya-and-Enjoy-a-Village-Lunch/d25903-184419P7")],
 "tea-factory-tours": [
  ("Halpewatte tea factory tour", "Ella", "1 hour", "/tours/Ella/Uva-Halpewatta-Tea-Factory-Tour-in-Ella-Srilanka/d60470-234013P1"),
  ("Labookellie factory and tasting", "Nuwara Eliya", "1 hour 45 minutes", "/tours/Nuwara-Eliya/Labookellie-Tea-Factory-Tour-from-Nuwara-Eliya/d33889-366731P6"),
  ("Tea fields and factory walk", "Hatton", "3 hours", "/tours/Central-Sri-Lanka/Tea-Tour-and-Tea-Factoury/d28132-329396P1")],
 "cycling-and-trekking": [
  ("Lagoon and village bike ride", "Galle", "2 to 3 hours", "/tours/Galle/Lagoon-and-Village-Cycling-Tour/d22288-8037P1"),
  ("Ancient city by bicycle with a guide", "Anuradhapura", "4.5 hours", "/tours/Anuradhapura/Anuradhapura-heritage-cycle-guide-tour/d27018-5597366P4"),
  ("Knuckles five peaks hike", "Knuckles", "8.5 hours", "/tours/Central-Sri-Lanka/Knuckles-5-peak-Hiking/d28132-5570430P1"),
  ("Knuckles spice trail trek", "From Kandy", "7 to 9 hours", "/tours/Kandy/Knuckles-Spice-Trail/d22283-232261P2")],
 "cultural-shows": [
  ("Dance and fire show with tuk-tuk ride", "Kandy", "1 hour", "/tours/Kandy/Exciting-evening-with-Fire-Dancing-cultural-show/d22283-108917P220"),
  ("Lake Club dance show", "Kandy", "2 hours", "/tours/Kandy/Kandy-Lake-Club-Cultural-Dance-Show-Experience/d22283-420105P19")],
}
