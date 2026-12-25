"""Ticket prices and opening hours. Used by build_pages.py (place pages, map app) and practical_pages.py (/ticket-prices/).

Each entry: local / foreign = adult price as shown to visitors; short = "local" and "foreign" for the map card;
more = child, SAARC and extra charges; hours; src = key in SOURCES; checked = the day we last compared it with the source.
official=False means no price list from the site owner could be read, so the price is what recent visitors and guides report.
Never add a price without a source. When you re-check, update "checked" (and SOURCES dates) even if nothing changed."""
CHECKED = "2026-12-25"
VAT = 0.18

SOURCES = {
 "ccf": ("Central Cultural Fund price list dated 14 October 2026", "https://ccf.gov.lk/is/index.php"),
 "dwc": ("Wildlife Department fees, Gazette 2292/11, in force since 2 September 2022", "https://www.dwc.gov.lk/?p=479"),
 "zoo": ("Department of National Zoological Gardens", "https://nationalzoo.gov.lk/"),
 "garden": ("Department of National Botanic Gardens", "https://botanicgardens.gov.lk/service/royal-botanic-gardens-peradeniya/"),
 "tooth": ("Sri Dalada Maligawa visitor questions", "https://sridaladamaligawa.lk/faq/"),
 "museum": ("Department of National Museums ticket prices, 2026", "https://www.museum.gov.lk/v1/services/ticket-pricing"),
 "lotus": ("Colombo Lotus Tower", "https://colombolotustower.lk/tickets"),
 "ambuluwawa": ("Amazing Lanka", "https://amazinglanka.com/wp/ambuluwawa/"),
 "mysl": ("MySL Travel fee list, March 2026", "https://mysltravel.com/?p=14740"),
 "dambulla": ("Oura Travel, October 2026, and MySL Travel, March 2026", "https://ouratravel.com/dambulla-cave-temple-guide/"),
 "mihintale": ("MySL Travel, October 2025", "https://mysltravel.com/?p=22945"),
 "gregory": ("TravelTriangle", "https://traveltriangle.com/sri-lanka-tourism/nuwara-eliya/places-to-visit/lake-gregory/entry-fees"),
 "victoria": ("TravelTriangle, October 2026", "https://traveltriangle.com/sri-lanka-tourism/nuwara-eliya/places-to-visit/victoria-park/entry-fees"),
}

# Wildlife parks (gazette categories). Fees below are before 18% VAT.
PARK1 = dict(group="National parks: main parks", local="Rs 120 to 150", foreign="US$20 to 25", short=("Rs 120–150 + tax", "US$20–25 + tax"),
  more="Children aged 6 to 12: Rs 80 to 100 for Sri Lankans, US$10 to 15 for foreign visitors. Under 6 free. SAARC visitors: US$15 to 20. The higher price applies in the tourist season set by the Wildlife Department. "
       "Added on top: a service charge for each vehicle (Rs 400 for a local group, US$10 for a foreign group), a vehicle fee (car Rs 150, jeep or van Rs 300) and 18% VAT. Safari jeep hire is separate.",
  hours="6 am to 6 pm", src="dwc", official=True)
PARK2 = dict(group="National parks: other parks", local="Rs 60", foreign="US$12", short=("Rs 60 + tax", "US$12 + tax"),
  more="Children aged 6 to 12: Rs 30 for Sri Lankans, US$6 for foreign visitors. Under 6 free. SAARC visitors: US$10. "
       "Added on top: a service charge for each vehicle (Rs 400 for a local group, US$10 for a foreign group), a vehicle fee (car Rs 150, jeep or van Rs 300) and 18% VAT. Safari jeep hire is separate.",
  hours="6 am to 6 pm", src="dwc", official=True)
GARDEN = dict(group="Gardens and zoos", local="Rs 200", foreign="Rs 3,540", short=("Rs 200", "Rs 3,540"),
  more="Sri Lankan children under 13 and school groups: Rs 30. Sri Lankans over 60 with NIC: Rs 50. Foreign children aged 5 to 12: Rs 1,770. Foreign students with proof: Rs 2,360.",
  hours="7:30 am to 6 pm daily, tickets sold until 5 pm", src="garden", official=True)

FEES = {
 "HE-001": dict(group="Ancient cities, temples and museums", local="About Rs 120", foreign="US$35", short=("about Rs 120", "US$35"),
   more="The Sri Lankan price is as reported in the press, because the online price list shows only foreign rates. Sri Lankans under 18 enter free. SAARC visitors, foreign children aged 6 to 12 and ISIC students: US$20. Foreign children under 6 free. Foreign tickets are paid in rupees at the day's rate.",
   hours="7 am to 5 pm (ticket counter)", src="ccf", official=True),
 "HE-002": dict(group="Ancient cities, temples and museums", local="Free (museums about Rs 120)", foreign="US$30", short=("Free", "US$30"),
   more="SAARC visitors and foreign children aged 6 to 12: US$15. Under 6 free. Some temples inside the city charge foreign visitors a small separate fee. The free entry for Sri Lankans is as reported by a local tour operator in October 2025.",
   hours="7 am to 5 pm (ticket counter)", src="ccf", official=True),
 "HE-010": dict(group="Ancient cities, temples and museums", local="Not published, ask at the counter", foreign="US$30", short=("ask at counter", "US$30"),
   more="SAARC visitors and foreign children aged 6 to 12: US$15. Under 6 free. The ticket covers Gal Vihara and the museum.",
   hours="7 am to 5 pm (ticket counter)", src="ccf", official=True),
 "HE-011": dict(group=None, local="Part of the Polonnaruwa ticket", foreign="Part of the US$30 Polonnaruwa ticket", short=("Polonnaruwa ticket", "Polonnaruwa ticket"),
   more="SAARC visitors and foreign children aged 6 to 12: US$15 for the whole of Polonnaruwa.", hours="7 am to 5 pm (ticket counter)", src="ccf", official=True),
 "H-022": dict(group="Ancient cities, temples and museums", local="Not published, ask at the counter", foreign="US$6", short=("ask at counter", "US$6"),
   more="SAARC visitors and foreign children aged 6 to 12: US$3.", hours="7 am to 5 pm (ticket counter)", src="ccf", official=True),
 "HE-013": dict(group="Ancient cities, temples and museums", local="Free", foreign="Rs 3,000", short=("Free", "Rs 3,000"),
   more="Visitors from SAARC countries, Thailand and Myanmar: Rs 2,500. The ticket includes the Dalada Museum, World Buddhist Museum, Tusker Museum and Royal Elephant Stable. Buy it only from the machines at the temple.",
   hours="5:30 am to 8 pm daily; pujas at 5:30 am, 9:30 am and 6:30 pm", src="tooth", official=True),
 "HE-012": dict(group="Ancient cities, temples and museums", local="Not published, ask at the counter", foreign="About Rs 3,000, cash", short=("ask at counter", "about Rs 3,000"),
   more="SAARC visitors: about Rs 2,500. The temple runs its own ticket office, near the car park below the caves. Some visitors in 2026 reported paying Rs 2,000.",
   hours="From 7 am; buy tickets before 5 pm", src="dambulla", official=False),
 "HE-008": dict(group="Ancient cities, temples and museums", local="Not published, ask at the counter", foreign="About Rs 1,000", short=("ask at counter", "about Rs 1,000"),
   more="Not covered by the Anuradhapura ticket.", hours="", src="mihintale", official=False),
 "HE-068": dict(group="Ancient cities, temples and museums", local="Rs 100", foreign="US$5", short=("Rs 100", "US$5"),
   more="Children: Rs 50 for Sri Lankans, US$3 for foreign visitors.", hours="9 am to 4 pm; closed on public holidays", src="museum", official=True),
 "H-020": dict(group="Viewpoints and towers", local="Not published, ask at the temple", foreign="About Rs 1,000", short=("ask at temple", "about Rs 1,000"),
   more="Foreign children: about Rs 500. Paid at the temple at the foot of the rock. It is not part of the Sigiriya ticket.", hours="", src="mysl", official=False),
 "H-019": dict(group="Viewpoints and towers", local="Rs 150", foreign="Rs 2,750", short=("Rs 150", "Rs 2,750"),
   more="Children: Rs 50 for Sri Lankans, Rs 1,500 for foreign visitors. Vehicles: motorbike Rs 100, three-wheeler Rs 150, car or van Rs 350.", hours="", src="ambuluwawa", official=False),
 "X-034": dict(group="Viewpoints and towers", local="Rs 500", foreign="US$20", short=("Rs 500", "US$20"),
   more="Observation deck. Children aged 3 to 12: Rs 200 for Sri Lankans, US$10 for foreign visitors. Under 3 free. Pixel Bloom is an extra Rs 350 for Sri Lankan adults and is included in the foreign ticket. Prices are as listed by travel guides in December 2026.",
   hours="Monday to Friday 9 am to 10 pm, weekends 9 am to 11 pm; tickets stop 1 hour before closing", src="lotus", official=False),
 "WL-032": dict(group="Gardens and zoos", local="Rs 295", foreign="US$17.70", short=("Rs 295", "US$17.70"),
   more="Children under 12: Rs 118 for Sri Lankans, US$8.85 for foreign visitors. SAARC visitors: US$11.80, children US$5.90. School groups of 20 or more: Rs 59 a child.",
   hours="8:30 am to 5 pm daily", src="zoo", url="https://nationalzoo.gov.lk/dehiwala-zoo/", official=True),
 "WL-031": dict(group="Gardens and zoos", local="Rs 295", foreign="US$17.70", short=("Rs 295", "US$17.70"),
   more="Children under 12: Rs 118 for Sri Lankans, US$8.85 for foreign visitors. SAARC visitors: US$11.80, children US$5.90. River bathing is watched with a separate Rs 885 pass (9:15 to 11:45 am and 2:15 to 3:45 pm).",
   hours="Ticket counter 8:30 am to 5 pm daily", src="zoo", url="https://nationalzoo.gov.lk/pinnawala-elephant-orphanage/", official=True),
 "H-035": dict(group="Gardens and zoos", local="About Rs 100", foreign="About Rs 200", short=("about Rs 100", "about Rs 200"),
   more="For the main lake park. Boats and rides cost extra.", hours="8 am to 6 pm daily", src="gregory", official=False),
 "WL-020": dict(group="Gardens and zoos", local="About Rs 40", foreign="About Rs 300", short=("about Rs 40", "about Rs 300"),
   more="Children pay about half.", hours="About 7 am to 6 pm", src="victoria", official=False),
}
for _i in ("WL-001", "WL-002", "WL-004", "WL-005", "WL-007", "WL-013", "WL-014", "B-053"): FEES[_i] = dict(PARK1)
for _i in ("H-005", "WS-009"): FEES[_i] = dict(PARK1, group=None)  # second entry for the same park
for _i in ("WL-008", "WL-009", "WL-010", "WL-011", "WL-012", "WL-019", "X-017", "X-032"): FEES[_i] = dict(PARK2)
for _i, _u in (("HC-014", "royal-botanic-gardens-peradeniya"), ("HC-015", "botanic-gardens-hakgala"), ("HC-016", "henarathgoda-botanic-gardens-gampaha"),
               ("HC-017", "dry-zone-botanic-gardens-mirijjawila"), ("HC-018", "wet-zone-botanic-gardens-awissawella")):
    FEES[_i] = dict(GARDEN, url=f"https://botanicgardens.gov.lk/service/{_u}/")
FEES["WL-001"]["hours"] = "6 am to 6 pm, usually closed from noon to 2 pm"
FEES["B-053"]["more"] = FEES["WS-009"]["more"] = PARK1["more"].replace("(car Rs 150, jeep or van Rs 300)", "(boat Rs 150)").replace("each vehicle", "each boat").replace(" Safari jeep hire is separate.", " Boat hire is separate.").replace("a vehicle fee", "a boat fee")
for _f in FEES.values(): _f.setdefault("checked", CHECKED)

# Places we could not confirm: said openly on the page instead of guessing.
UNSURE = ["WL-015", "WL-016", "WL-017", "WL-003", "WL-006", "HE-025"]
# Reported free to enter.
FREE = ["HE-056", "H-030", "H-006", "W-011", "HE-070"]

def fee_line(f): return f'Sri Lankans: {f["local"]}. Foreign visitors: {f["foreign"]}.'
