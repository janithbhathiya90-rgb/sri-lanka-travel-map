"""The maps/ folder: free printable maps and the "My Sri Lanka" map of visited districts.
Map files are drawn by tools/maps/print_maps.py; build_pages.py calls build(globals()) here."""
import hashlib, json, os
from distances import TOWNS as DTOWNS, matrix, pairs, NOTE

G = json.load(open("tools/maps/geo.json", encoding="utf-8"))
NUM = json.load(open("tools/maps/numbers.json"))
CAPITAL = {"Western": "Colombo", "Central": "Kandy", "Southern": "Galle", "Northern": "Jaffna", "Eastern": "Trincomalee", "North Western": "Kurunegala", "North Central": "Anuradhapura", "Uva": "Badulla", "Sabaragamuwa": "Ratnapura"}
# Checked 2026-12-25: en.wikipedia.org lists of rivers, A-grade highways and expressways; newswire.lk 2026-12-01 for the Central Expressway.
RIVERS = [("Mahaweli Ganga", 335, "Trincomalee"), ("Malwathu Oya", 164, "Vankalai, near Mannar"), ("Kala Oya", 148, "North of Puttalam, beside Wilpattu"), ("Kelani Ganga", 145, "Colombo"), ("Yan Oya", 142, "Pulmoddai"), ("Deduru Oya", 142, "Chilaw"), ("Walawe Ganga", 138, "Ambalantota"), ("Maduru Oya", 135, "Kalkudah"), ("Maha Oya", 134, "Kochchikade, near Negombo"), ("Kalu Ganga", 129, "Kalutara"), ("Kirindi Oya", 117, "Bundala"), ("Kumbukkan Oya", 116, "Kumana"), ("Menik Ganga", 114, "Yala"), ("Gin Ganga", 113, "Gintota, near Galle")]
ROADS = [("E01", "Southern Expressway: Kottawa (Colombo) to Galle, Matara and Hambantota"), ("E02", "Outer Circular Expressway: Kottawa to Kerawalapitiya, around Colombo"), ("E03", "Colombo to Katunayake (the airport)"), ("E04", "Central Expressway: Mirigama to Kurunegala is open, the rest is being built"),
         ("A1", "Colombo to Kandy"), ("A2", "Colombo to Galle, Matara, Hambantota and Wellawaya"), ("A3", "Peliyagoda to Negombo, Chilaw and Puttalam"), ("A4", "Colombo to Ratnapura, Wellawaya, Pottuvil and Batticaloa"), ("A5", "Peradeniya to Nuwara Eliya, Badulla and Chenkalady"), ("A6", "Ambepussa to Kurunegala, Dambulla, Habarana and Trincomalee"), ("A7", "Avissawella to Hatton and Nuwara Eliya"), ("A9", "Kandy to Dambulla, Vavuniya and Jaffna"), ("A10", "Katugastota to Kurunegala and Puttalam"), ("A12", "Puttalam to Anuradhapura and Trincomalee"), ("A14", "Medawachchiya to Mannar and Talaimannar"), ("A15", "Batticaloa to Trincomalee"), ("A32", "Navatkuli (Jaffna) to Mannar")]
CREDIT = '<a href="https://www.openstreetmap.org/copyright" rel="noopener">© OpenStreetMap contributors</a>'

def ver(path): return hashlib.sha1(open(path, "rb").read()).hexdigest()[:8]

def build(g):
    e, crumbs, faq_html, faq_ld, layout, write, fit_title, pages, BASE, SITE, P, by, LABEL, CSLUG, DSLUG, thin = (g[k] for k in
        ("e", "crumbs", "faq_html", "faq_ld", "layout", "write", "fit_title", "pages", "BASE", "SITE", "P", "by", "LABEL", "CSLUG", "DSLUG", "thin"))
    head = f'<link rel="stylesheet" href="../assets/maps.css?v={ver("assets/maps.css")}">\n'
    prov, count = {}, {}
    for h in g["DHUB"]: prov.setdefault(h["prov"], []).append(h["d"]); count[h["d"]] = h["n"]
    dl = lambda d: f'<a href="../explore/{DSLUG[d]}.html">{e(d)}</a>'
    size = lambda f: f"{os.path.getsize(f)/1024:.0f} KB" if os.path.getsize(f) < 1e6 else f"{os.path.getsize(f)/1048576:.1f} MB"

    def table(cols, rows, cap):
        return f'<div class="tblwrap"><table class="tbl"><caption>{cap}</caption><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in cols) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>"
    def numbers(key, col, val):
        def name(p): return e(p["name"]) if thin(p) else f'<a href="../place/{p["slug"]}.html">{e(p["name"])}</a>'
        return table(["No.", "Place", "District", col], [[str(i), name(by[x]), e(by[x]["district"]), e(val(by[x]))] for i, x in enumerate(NUM[key], 1)], "Numbers on the map")

    district = table(["District", "Province", "Places to visit"], [[dl(d), e(pv), str(count[d])] for d, pv in sorted((d, pv) for pv, ds in prov.items() for d in ds)], "The 25 districts of Sri Lanka")
    province = table(["Province", "Capital", "Districts"], [[f"<b>{e(pv)}</b>", CAPITAL[pv], ", ".join(dl(d) for d in sorted(ds))] for pv, ds in sorted(prov.items())], "The 9 provinces of Sri Lanka")
    nfall, nbeach = (sum(p["category"] == c for p in P) for c in ("Waterfalls", "Beaches"))
    # key, menu name, page title, meta description, intro, what the map shows, extra html, faq
    M = [
      ("sri-lanka-district-map", "District map", "Sri Lanka District Map: Free PDF and Picture (25 Districts)", "Free Sri Lanka district map with all 25 districts and 9 provinces. Download as an A4 PDF or picture to print or share.",
       "A clear map of Sri Lanka's 25 districts, each with its name and coloured by province. Free to download, print and share.",
       district, [("How many districts are there in Sri Lanka?", "Sri Lanka has 25 districts, grouped into 9 provinces. Each district is named after its main town."),
                  ("Which is the largest district in Sri Lanka?", "Anuradhapura District is the largest by area, at about 7,200 square kilometres. Colombo District is the smallest, at about 700 square kilometres."),
                  ("Which districts are in the Northern Province?", "The Northern Province has five districts: Jaffna, Kilinochchi, Mannar, Mullaitivu and Vavuniya.")]),
      ("sri-lanka-province-map", "Province map", "Sri Lanka Province Map: 9 Provinces and Capitals (Free PDF)", "Free Sri Lanka province map showing the 9 provinces, their capitals and district borders. Download an A4 PDF or picture.",
       "Sri Lanka's 9 provinces with their capital cities and the district borders inside them. Free to download, print and share.",
       province, [("How many provinces are there in Sri Lanka?", "Sri Lanka has 9 provinces: Central, Eastern, North Central, North Western, Northern, Sabaragamuwa, Southern, Uva and Western."),
                  ("What is the largest province in Sri Lanka?", "The North Central Province is the largest by area. It has two districts, Anuradhapura and Polonnaruwa."),
                  ("What is the capital of the Eastern Province?", "Trincomalee is the capital of the Eastern Province.")]),
      ("sri-lanka-road-map", "Road map", "Sri Lanka Road Map With Distances (Free PDF)", "Free Sri Lanka road map with expressways, A roads and railways, plus a table of distances in km between 17 towns. Download an A4 PDF or picture.",
       "Expressways, numbered A roads and railway lines on one page, with about 40 towns and cities. Keep it in the car for places with no signal.",
       table(["Road", "Route"], [[f"<b>{a}</b>", e(b)] for a, b in ROADS], "Main roads in Sri Lanka") + "<h2>Sri Lanka distance chart</h2><p>Kilometres by road between the towns that travellers use most. On a phone, slide the table sideways.</p>" + matrix(DTOWNS) + "<h2>Driving times</h2>" + pairs() + NOTE + '<p>The railway lines show where the tracks run, not which trains are running. Parts of the hill country line have been closed by storm damage, so read our <a href="../blog/kandy-to-ella-train.html">Kandy to Ella train guide</a> before you plan a train trip.</p>',
       [("How far is Sigiriya from Colombo?", "About 174 km by road, or around 3½ hours without stops."),
        ("How far is Ella from Colombo?", "About 200 km by Ratnapura, but the road is slow. Allow five and a half to six and a half hours."),
        ("How long does it take to drive around Sri Lanka?", "A loop from Colombo to Sigiriya, Kandy, Ella, the south coast and back is about 750 km. Take at least seven days, because many roads are slow."),
        ("Which expressways are open in Sri Lanka?", "In December 2026 you can drive on the Southern Expressway (E01), the Outer Circular Expressway around Colombo (E02), the Colombo to Katunayake airport expressway (E03) and the Mirigama to Kurunegala part of the Central Expressway (E04)."),
        ("Which road goes from Colombo to Kandy?", "The A1 runs from Colombo to Kandy, about 116 km."),
        ("Which road goes to Jaffna?", "The A9 runs from Kandy to Jaffna through Matale, Dambulla, Vavuniya and Kilinochchi, about 321 km.")]),
      ("sri-lanka-river-map", "River map", "Sri Lanka River Map: Main Rivers and Lengths (Free PDF)", "Free Sri Lanka river map with the main rivers and reservoirs named, plus a table of the longest rivers. A4 PDF or picture.",
       "The main rivers of Sri Lanka by name, with the big reservoirs, ancient tanks and lagoons. Useful for school projects and trip planning.",
       table(["River", "Length", "Reaches the sea at"], [[e(a), f"{b} km", e(c)] for a, b, c in RIVERS], "The longest rivers in Sri Lanka") + '<p class="small">Lengths are commonly published figures and differ a little between sources.</p><p><a href="../explore/lakes-rivers-and-springs.html">Lakes, rivers and hot springs you can visit</a></p>',
       [("What is the longest river in Sri Lanka?", "The Mahaweli Ganga is the longest river in Sri Lanka, at about 335 km. It starts in the hill country, passes Kandy and reaches the sea near Trincomalee."),
        ("Which river flows through Colombo?", "The Kelani Ganga. It is about 145 km long and reaches the sea just north of Colombo city."),
        ("Which river flows through Kandy?", "The Mahaweli Ganga flows around the city of Kandy.")]),
      ("sri-lanka-tourist-map", "Tourist map", "Sri Lanka Tourist Map: 45 Attractions and Places (PDF)", "Free map of tourist places in Sri Lanka: 45 attractions, parks, beaches and main roads, with a distance table. Download an A4 PDF or picture.",
       f"{len(NUM['sri-lanka-tourist-map'])} famous places on one page: ancient cities, national parks, beaches, waterfalls and hill country viewpoints, with the main roads between them.",
       numbers("sri-lanka-tourist-map", "Type", lambda p: p["subcategory"]) + "<h2>Distances between tourist places</h2><p>How far the main stops are from each other by road, so you can see what fits into one day.</p>" + pairs() + NOTE + '<p>For all 17 towns in one table, see the <a href="sri-lanka-road-map.html">Sri Lanka road map</a>. Not in Sri Lanka\'s main tourist areas? Find <a href="../near-me/">tourist places near you</a>.</p><p><a href="../routes/">See how to fit these into 7, 10 or 14 days</a></p>',
       [("Where can I get a map of tourist places in Sri Lanka?", "On this page. Download the PDF to print it, or save the picture to your phone. For photos, directions and more than 700 attractions, open the live Sri Lanka travel map."),
        ("Is this a good sightseeing map for one week?", "Yes. Use the distance table to choose stops that are close together, such as Sigiriya, Kandy, Nuwara Eliya and Ella. Four or five bases are enough for a week."),
        ("What are the must-see places in Sri Lanka?", "Sigiriya, the Temple of the Tooth in Kandy, Ella and the Nine Arches Bridge, Galle Fort, Yala National Park, Anuradhapura, Polonnaruwa and the south coast beaches are on most first trips. All are on this map."),
        ("Can I use this map offline?", "Yes. Save the PDF or the picture to your phone and it opens without internet.")]),
      ("sri-lanka-waterfalls-map", "Waterfalls map", "Sri Lanka Waterfalls Map: Free PDF with Heights", f"Free map of Sri Lanka's waterfalls: {len(NUM['sri-lanka-waterfalls-map'])} numbered falls with names and heights, and {nfall - len(NUM['sri-lanka-waterfalls-map'])} more marked. A4 PDF or picture.",
       f"The hill country up close, with {len(NUM['sri-lanka-waterfalls-map'])} waterfalls by name and height and {nfall - len(NUM['sri-lanka-waterfalls-map'])} smaller falls marked with a dot.",
       numbers("sri-lanka-waterfalls-map", "Height", lambda p: f"{p['height_m']} m" if p.get("height_m") else "Not known") + f'<p><a href="../explore/waterfalls.html">See all {nfall} waterfalls with photos and directions</a></p>',
       [("Where are most waterfalls in Sri Lanka?", "Most are in the hill country, in Nuwara Eliya, Badulla, Ratnapura, Kandy and Kegalle districts."),
        ("What is the tallest waterfall in Sri Lanka?", "Bambarakanda Falls, at about 263 m, near Kalupahana in Badulla District."),
        ("When are the waterfalls fullest?", g["BEST"]["Waterfalls"])]),
      ("sri-lanka-beach-map", "Beach map", "Sri Lanka Beach Map: Best Beaches by Season (Free PDF)", f"Free map of Sri Lanka's beaches: {len(NUM['sri-lanka-beach-map'])} named beaches coloured by their best season. Download an A4 PDF or picture.",
       f"{len(NUM['sri-lanka-beach-map'])} beaches around the coast, coloured by season, so you can see at a glance which side of the island suits your dates.",
       numbers("sri-lanka-beach-map", "Best time", lambda p: g["first_sentence"](p["best_time"]).split(";")[0].rstrip(".") if p["best_time"] else "Check locally") + f'<p><a href="../explore/beaches.html">See all {nbeach} beaches with photos and directions</a></p>',
       [("Which side of Sri Lanka has the best beaches in December?", "The south and west coasts, from Negombo to Tangalle, are at their best from about November to April."),
        ("Which beaches are good from April to September?", "The east coast: Nilaveli, Pasikudah and Arugam Bay are best from about April to September.")]),
      ("sri-lanka-blank-map", "Blank map", "Blank Map of Sri Lanka: Free Outline Map to Print (PDF)", "Free blank map of Sri Lanka for school and colouring: a plain outline and a version with 25 district borders. A4 PDF or picture.",
       "Black and white outline maps to colour in, label or use in class. One shows only the coastline, the other adds the 25 district borders.",
       '<h2>Ideas for using it</h2><ul><li>Label the 25 districts, then check with the <a href="sri-lanka-district-map.html">district map</a>.</li><li>Draw the main rivers and check with the <a href="sri-lanka-river-map.html">river map</a>.</li><li>Colour the districts you have visited, or do it on screen with <a href="my-sri-lanka-map.html">My Sri Lanka map</a>.</li></ul>',
       [("Can teachers print this map for a class?", "Yes. Print as many copies as you need. Please keep the credit line at the bottom of the page.")]),
    ]
    names = {m[0]: m[1] for m in M}
    def sheet(key, alt, lazy=False, big=False):
        """Preview with the two download buttons."""
        f = f"maps/files/{key}"
        return f'''<figure class="sheet{' big' if big else ''}"><a href="files/{key}.png"><img src="files/{key}-preview.jpg" alt="{e(alt)}" width="900" height="1272"{' loading="lazy"' if lazy else ' fetchpriority="high"'}></a>
<figcaption class="btns"><a class="btn go" href="files/{key}.pdf" download data-map="{key}" data-format="pdf">Download PDF <small>A4, {size(f+".pdf")}</small></a><a class="btn" href="files/{key}.png" download data-map="{key}" data-format="png">Save picture <small>{size(f+".png")}</small></a></figcaption></figure>'''
    track = '<script>document.addEventListener("click",function(ev){var a=ev.target.closest("a[data-map]");if(a){window.dataLayer=window.dataLayer||[];dataLayer.push({event:"map_download",map_name:a.dataset.map,map_format:a.dataset.format})}});</script>'
    use = f'''<h2 id="use">Printing and sharing</h2><p>Print the PDF on A4 paper at "Fit to page". Send the picture on WhatsApp or save it to your phone. The maps are free to print, copy and share, also at school, as long as the credit line at the bottom stays on them. Borders, roads and rivers come from {CREDIT}, simplified for print, so they are not for legal or survey use.</p>'''
    tile = lambda k, t, sub, lazy=True: f'<a class="mapcard" href="{k}.html"><img src="files/{k}-preview.jpg" alt="" width="900" height="1272"{" loading=\"lazy\"" if lazy else ""}><b>{e(t)}</b><small>{e(sub)}</small></a>'
    SUB = {"sri-lanka-district-map": "All 25 districts", "sri-lanka-province-map": "9 provinces and capitals", "sri-lanka-road-map": "Expressways, A roads, railways", "sri-lanka-river-map": "Main rivers and reservoirs", "sri-lanka-tourist-map": "45 famous places", "sri-lanka-waterfalls-map": "Names and heights", "sri-lanka-beach-map": "Coloured by season", "sri-lanka-blank-map": "For school and colouring"}
    mine = '<div class="cta"><strong>How much of Sri Lanka have you seen?</strong><span>Tap the districts you have visited and get a picture of your own map to share. Free, no sign-in.</span><a class="btn go" href="my-sri-lanka-map.html">Make my map</a></div>'
    def img_ld(key, name, desc): return {"@context": "https://schema.org", "@type": "ImageObject", "name": name, "description": desc, "contentUrl": f"{BASE}maps/files/{key}.png", "thumbnailUrl": f"{BASE}maps/files/{key}-preview.jpg", "creditText": f"{SITE}, map data © OpenStreetMap contributors", "creator": {"@type": "Organization", "@id": BASE+"#org", "name": SITE, "url": BASE}, "copyrightNotice": "Map data © OpenStreetMap contributors", "acquireLicensePage": f"{BASE}maps/#use", "license": "https://www.openstreetmap.org/copyright"}

    for key, short, title, desc, intro, extra, faq in M:
        cr_html, cr_ld = crumbs([("Printable maps", "maps/"), (short, None)], 1)
        live = {"sri-lanka-waterfalls-map": "../#c=waterfalls", "sri-lanka-beach-map": "../#c=beaches"}.get(key, "../")
        second = "<h2>With district borders</h2>" + sheet("sri-lanka-blank-district-map", "Blank map of Sri Lanka with the borders of the 25 districts", True) if key == "sri-lanka-blank-map" else ""
        body = f"""<article class="wrap post maps">
{cr_html}
<h1>{'Blank map of Sri Lanka' if key == 'sri-lanka-blank-map' else 'Sri Lanka ' + e(short[0].lower() + short[1:])}</h1>
<p class="lead">{e(intro)}</p>
{sheet(key, f"{short} of Sri Lanka")}
{second}
{extra}
<div class="btns"><a class="btn go" href="{live}">Open the live map</a><a class="btn" href="./">All printable maps</a></div>
{use}
<h2>Frequently asked questions</h2>
{faq_html(faq)}
{mine}
<h2>More free maps</h2><div class="mapgrid small4">{''.join(tile(k, n, SUB[k]) for k, n in (list(names.items()) * 2)[list(names).index(key) + 1:][:4])}</div>
<p class="small"><a href="./">All printable maps</a> · Last updated %%UPDATED%%</p>
</article>{track}"""
        path = f"maps/{key}.html"; prev = f"maps/files/{key}-preview.jpg"
        write(path, layout(title, desc, path, body, 1, prev, [img_ld(key, f"Sri Lanka {short.lower()}", desc), cr_ld, faq_ld(faq)], og_alt=f"{short} of Sri Lanka", head=head,
              card={"title": f"Sri Lanka {short[0].lower() + short[1:]}", "kicker": "Free to print", "sub": SUB[key], "color": "#1a56a0", "icon": ""}))
        pages.append((path, f"maps/files/{key}.png"))

    # ---------- hub ----------
    cr_html, cr_ld = crumbs([("Printable maps", None)], 1)
    faq = [("Are these Sri Lanka maps free?", "Yes. You can download, print and share all of them for free. Please keep the credit line at the bottom."),
           ("What size are the maps?", "Each PDF is one A4 page and stays sharp when you zoom in or enlarge it to A3. The picture version is about 2,000 by 2,800 pixels."),
           ("Is there a map of Sri Lanka with districts?", "Yes. The district map names all 25 districts and colours them by province. There is also a blank version without names.")]
    order = ["sri-lanka-district-map", "sri-lanka-province-map", "sri-lanka-road-map", "sri-lanka-river-map", "sri-lanka-waterfalls-map", "sri-lanka-beach-map", "sri-lanka-blank-map"]
    body = f"""<section class="wrap maps">
{cr_html}
<h1>Sri Lanka maps to print and share</h1>
<p class="lead">Free maps of Sri Lanka as an A4 PDF or a picture: districts, provinces, roads, rivers, waterfalls, beaches and a blank outline for school. No sign-up. For directions and photos, <a href="../">open the live map</a>.</p>
<div class="mapgrid">{''.join(tile(k, names[k], SUB[k], i > 1) for i, k in enumerate(order))}<a class="mapcard mine" href="my-sri-lanka-map.html"><span class="minimap" aria-hidden="true"><svg viewBox="50 50 970 1600">{''.join(f'<path d="{d}"{' class="on"' if n in ("Colombo", "Gampaha", "Kandy", "Galle", "Matara", "Nuwara Eliya", "Badulla", "Matale", "Anuradhapura", "Trincomalee", "Hambantota") else ""}/>' for n, d in G["web"].items())}</svg></span><b>My Sri Lanka map</b><small>Tap where you have been, then share it</small></a></div>
<h2>Sri Lanka tourist map</h2>
<p>The one to take on a trip: 45 famous places, the national parks, the main cities and the roads between them. <a href="sri-lanka-tourist-map.html">See the list of places</a>.</p>
{sheet("sri-lanka-tourist-map", "Tourist map of Sri Lanka with 45 famous places", True)}
{use}
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p>
</section>{track}"""
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Sri Lanka maps to print and share", "url": BASE+"maps/", "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i+1, "url": f"{BASE}maps/{k}.html", "name": f"Sri Lanka {names[k].lower()}"} for i, k in enumerate(order + ["sri-lanka-tourist-map"])]}}
    write("maps/index.html", layout("Sri Lanka Map: Free Printable Maps (PDF and Picture)", "Free Sri Lanka maps to print or share: districts, provinces, roads, rivers, waterfalls, beaches, tourist places and a blank outline. A4 PDF or picture.", "maps/", body, 1, "maps/files/sri-lanka-tourist-map-preview.jpg", [coll, cr_ld, faq_ld(faq)], head=head,
          card={"title": "Free Sri Lanka maps to print", "kicker": "PDF and picture", "sub": "Districts, provinces, roads, rivers, waterfalls and more", "color": "#1a56a0", "icon": ""}))
    pages.append(("maps/", "maps/files/sri-lanka-tourist-map.png"))

    # ---------- My Sri Lanka map ----------
    cr_html, cr_ld = crumbs([("Printable maps", "maps/"), ("My Sri Lanka map", None)], 1)
    ds = sorted(G["web"]); pv = {d: p for p, L in prov.items() for d in L}
    def label(d):
        x, y = G["center"][d]; words = d.split(); s = {"Colombo": 21, "Kegalle": 23, "Kalutara": 23, "Matara": 23, "Gampaha": 23, "Kilinochchi": 23, "Nuwara Eliya": 23, "Mannar": 24, "Jaffna": 24}.get(d, 28)
        if len(words) == 2: return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{s}"><tspan x="{x:.0f}" dy="-.15em">{words[0]}</tspan><tspan x="{x:.0f}" dy="1.05em">{words[1]}</tspan></text>'
        return f'<text x="{x:.0f}" y="{y + s*.35:.0f}" font-size="{s}">{d}</text>'
    data = {"d": [[d, pv[d], DSLUG[d], G["web"][d]] for d in ds]}
    faq = [("Do I need an account to make my map?", "No. Your choices are saved only in this browser, on this device. Nothing is sent to us unless you use the share buttons, and then only what you choose to send."),
           ("How do I share my map?", "Tap Share my map to send the picture through WhatsApp, Facebook, Instagram or any app on your phone. On a computer, use Save picture."),
           ("What counts as visiting a district?", "That is up to you. Most people count a district if they stopped there for a sight, a meal or a night, not if they only drove through.")]
    body = f"""<section class="wrap maps mymap">
{cr_html}
<h1>My Sri Lanka map</h1>
<p class="lead">Tap every district you have visited. We colour in your map, count your score out of 25 and make a picture you can share.</p>
<p class="friend" id="friend" hidden></p>
<div class="mm">
<div class="mmap"><svg id="mm" viewBox="50 50 970 1600" role="group" aria-label="Map of the 25 districts of Sri Lanka">{''.join(f'<path data-i="{i}" d="{G["web"][d]}"><title>{d}</title></path>' for i, d in enumerate(ds))}<g class="lab" aria-hidden="true">{''.join(label(d) for d in ds)}</g></svg></div>
<div class="mside">
<div class="score" aria-live="polite"><b id="n">0</b><span>of 25 districts<strong id="lvl">Where have you been?</strong></span></div>
<div class="meter"><i id="bar"></i></div>
<p class="provs" id="provs"></p>
<label class="nm">Your name on the picture <small>(optional)</small><input id="who" type="text" maxlength="18" autocomplete="given-name" placeholder="My"></label>
<div class="btns"><button class="btn go" id="share" type="button">Share my map</button><button class="btn" id="save" type="button">Save picture</button><a class="btn" id="wa" href="https://wa.me/" target="_blank" rel="noopener">WhatsApp a link</a></div>
<p class="msg" id="msg" role="status"></p>
<div class="btns"><button class="btn lite" id="been" type="button" hidden>Add places I marked on the map</button><button class="btn lite" id="clear" type="button">Clear all</button></div>
<div id="next"></div>
</div></div>
<h2>Or pick from the list</h2>
<div class="chips" id="chips">{''.join(f'<button type="button" aria-pressed="false" data-i="{i}">{d}</button>' for i, d in enumerate(ds))}</div>
<div class="shot" id="shot" hidden><h2>Your picture</h2><p>On a phone you can also press and hold the picture to save it.</p><img id="pic" alt="Your map of visited districts in Sri Lanka" width="1080" height="1350"></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p><a href="./">Free printable maps of Sri Lanka</a> · <a href="../explore/">Places to visit in every district</a></p>
<p class="small">District borders: {CREDIT}, simplified. Last updated %%UPDATED%%</p>
</section>
<script type="application/json" id="mmdata">{json.dumps(data, separators=(",", ":"))}</script>
<script src="../assets/my-map.js?v={ver('assets/my-map.js')}"></script>"""
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "My Sri Lanka map", "url": BASE+"maps/my-sri-lanka-map.html", "applicationCategory": "TravelApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "LKR"}}
    write("maps/my-sri-lanka-map.html", layout("My Sri Lanka Map: Districts I Have Visited (Free)", "Tap the districts of Sri Lanka you have visited, see your score out of 25 and share a picture of your own map. Free, no sign-in.", "maps/my-sri-lanka-map.html", body, 1, "maps/files/my-sri-lanka-map-example.jpg", [app, cr_ld, faq_ld(faq)], og_alt="A map of visited districts in Sri Lanka", head=head,
          card={"title": "How much of Sri Lanka have you seen?", "kicker": "My Sri Lanka map", "sub": "Tap your districts and share your score", "color": "#1a56a0", "icon": ""}))
    pages.append(("maps/my-sri-lanka-map.html", None))
