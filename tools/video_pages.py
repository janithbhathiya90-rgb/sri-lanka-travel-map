"""Builds the destination video pages (videos/): a hub and one page per destination.
Each page has our own short 3D film (videos/media/<slug>.mp4 and .jpg), its transcript, travellers' videos from YouTube, food and places.
YouTube is only contacted after a visitor presses play. Called from build_pages.py with its helpers in `g`."""
import html, os

UPLOADED = "2026-12-25T12:00:00+05:30"
# YouTube rows: (kind, video id, title, channel, seconds). Checked on 25 December 2026: each one was played on the page. YouTube can still say "unavailable" later, so re-check now and then.
VIDEOS = [
 dict(slug="ella", name="Ella", secs=30, title="Ella in 30 seconds: a video guide", kicker="Hill country",
  lead="Little Adam's Peak, the Nine Arches Bridge, Diyaluma Falls and a plate of kottu, in half a minute.",
  desc="Watch Ella, Sri Lanka in 30 seconds, then see drone footage, a town walking tour and local food, with every place on a free map.",
  lines=["Ella. A small town, with a very big view.", "The blue train crosses the Nine Arches, right through the forest.", "And Diyaluma Falls? You'll hear it before you see it.", "Dinner is kottu. You'll hear that, too.", "Come from January to April, for the clearest mornings.", "Ella. Find it all on one free map."],
  about="Ella is a small hill town in Badulla District. The easy walk is Little Adam's Peak, the longer one is Ella Rock, and the Nine Arches Bridge is close enough to visit on foot. Diyaluma Falls is a separate trip by road, near Koslanda.",
  when="January to April has the clearest views, and mornings are clearest all year. The waterfalls are fullest from October to January.",
  food=("Kottu roti", "Roti chopped on a hot plate with vegetables, egg and sometimes chicken or cheese. You will hear the blades before you reach the shop. It is mostly an evening dish."),
  yt=[("Drone footage", "B4ejNw9UTgM", "ELLA SRI LANKA | CINEMATIC DRONE FOOTAGE", "Babe, where's our passports?", 197),
      ("Walking tour", "TI0mvt1pvt0", "Exploring Ella - Sri Lanka's Famous Mountain Getaway Town | 4K Walking Tour", "EchoSteps", 3516),
      ("Local food", "ShygaXrLxZk", "BEST Sri Lankan Food! Rice and Curry + Chicken Cheese Kottu In Ella Sri Lanka.", "It's Me Sai", 933)],
  places=["H-030", "H-006", "H-007", "W-011", "W-002", "W-003", "HC-002"],
  links=[("blog/things-to-do-in-ella.html", "Things to do in Ella"), ("blog/waterfalls-near-ella.html", "Waterfalls near Ella"), ("explore/badulla-district.html", "Badulla District guide"), ("trains/nanu-oya-to-ella.html", "Nanu Oya to Ella train times")]),
 dict(slug="sigiriya", name="Sigiriya", secs=28, title="Sigiriya in 30 seconds: a video guide", kicker="Cultural Triangle",
  lead="The Lion Rock, the walk up through the trees, and a village lunch at the end of it.",
  desc="Watch Sigiriya, Sri Lanka in 30 seconds, then see drone footage, a video of the climb and village food, with places nearby on a free map.",
  lines=["Sigiriya. A king built his palace on top of this rock.", "It's around twelve hundred steps. Start early, before the heat.", "Then, lunch in the village. Rice, and more curries than you can count.", "January to September is the dry season here.", "Sigiriya. Find it all on one free map."],
  about="Sigiriya is a 5th-century palace on top of a 200 m rock, with frescoes, the Mirror Wall and giant lion's paws on the way up. Pidurangala, the rock beside it, has the best view of Sigiriya itself.",
  when="January to September is the dry season. Go early in the day to beat the heat. For elephants at Minneriya, come from July to October.",
  food=("Rice and curry", "A plate of rice with several small curries, often dhal, jackfruit, beans and a fresh coconut sambol. Around Sigiriya, village lunches are often served on a lotus leaf."),
  yt=[("Drone footage", "LJBr1NoEiMU", "Sigiriya, Sri Lanka", "NGreyTravels", 34),
      ("The climb", "oxD75AyRiFA", "SRI LANKA - Climbing Sigiriya Rock (Lion Rock)", "Adventures with Edward", 643),
      ("Local food", "MuMFTk2lk-E", "Sri Lankan Village Food: FISHERMAN LOTUS LEAF LUNCH + Unique Roti in Sri Lanka!", "Luke Martin", 1538)],
  places=["HE-001", "H-020", "HE-012", "WL-004", "WL-005"],
  links=[("blog/cultural-triangle-sri-lanka-guide.html", "Cultural Triangle guide"), ("routes/cultural-triangle-route.html", "Cultural Triangle route"), ("explore/matale-district.html", "Matale District guide"), ("ticket-prices/", "Sigiriya ticket price and hours")]),
 dict(slug="galle", name="Galle", secs=28, title="Galle in 30 seconds: a video guide", kicker="South coast",
  lead="The fort walls, the lighthouse, turtles on the Hikkaduwa reef, and hoppers for breakfast.",
  desc="Watch Galle, Sri Lanka in 30 seconds, then see drone footage, a walking tour of Galle Fort and street food, with beaches nearby on a free map.",
  lines=["Galle Fort. Walk the old walls, all the way to the lighthouse.", "Up the coast in Hikkaduwa, turtles glide over the reef.", "Breakfast is hoppers. Crisp edges, soft middle.", "The sea is calmest from November to April.", "Galle. Find it all on one free map."],
  about="Galle Fort is a 17th-century Dutch fort with ramparts, a lighthouse, cafes and colonial streets. Unawatuna and Jungle Beach are close by, and Hikkaduwa, up the coast, has a shallow reef with sea turtles.",
  when="The fort is good all year. For the beaches and the reef, come from November to April. The sea is rough from May to September.",
  food=("Hoppers", "Bowl-shaped pancakes of rice flour and coconut milk, crisp at the edge and soft in the middle. Ask for an egg hopper, and eat it with a spicy sambol."),
  yt=[("Drone footage", "CWcFYO15iqY", "Fly Over Galle Fort, Sri Lanka Cinematic Drone Video", "Flying Islander", 103),
      ("Walking tour", "DMIhGXWLNH4", "Walking Through the Streets of Galle Fort, Sri Lanka | 4K Ultra HD Virtual Tour", "Street Walker", 2329),
      ("Local food", "66hz-6wXUUk", "Street food, hoppers and roti, and a Galle Fort food tour", "Hungry Two Travel", 2157)],
  places=["HE-056", "HE-064", "B-017", "B-018", "B-014", "WL-034"],
  links=[("explore/galle-district.html", "Galle District guide"), ("weather/galle.html", "Galle weather"), ("trains/colombo-to-galle-and-matara.html", "Colombo to Galle train times"), ("routes/southern-coast-route.html", "Southern coast route")]),
 dict(slug="mirissa", name="Mirissa", secs=29, title="Mirissa in 30 seconds: a video guide", kicker="South coast",
  lead="Palm trees, whales offshore from November to April, and a sunset with grilled fish.",
  desc="Watch Mirissa, Sri Lanka in 30 seconds, then see drone footage, a beach and Coconut Tree Hill walk and a seafood lunch, with places on a free map.",
  lines=["Mirissa. Palm trees, warm sand, and nowhere to be.", "From November to April, whales pass just offshore.", "And every evening, the sky puts on a show.", "Dinner is today's catch, right by the water.", "It's a short ride along the coast from Galle.", "Mirissa. Find it all on one free map."],
  about="Mirissa is a palm-lined bay on the south coast, with Parrot Rock and Coconut Tree Hill at its edges. It is the main base for whale watching trips, and Weligama next door is a gentle place to learn to surf.",
  when="November to April has calm seas and whales. The sea is rough from May to September.",
  food=("Grilled fish", "In the evening, beach restaurants put out the day's fish and prawns. You choose one, agree the price, and they grill it. Always ask the price before they cook."),
  yt=[("Drone footage", "ZDvHjvhvaBM", "Mirissa, Sri Lanka, 4K Cinematic Drone Footage, Relaxing Music", "Wild Ether", 158),
      ("Walking tour", "4TvNxp7UFLQ", "Mirissa Beach & Coconut Hill Sri Lanka 4K", "Wonderliv Travel", 1205),
      ("Local food", "NuLbcreLcWc", "Seafood Lunch in Mirissa Beach Sri Lanka", "Chandeena", 973)],
  places=["B-025", "V-006", "B-026", "WL-026", "B-024"],
  links=[("explore/matara-district.html", "Matara District guide"), ("blog/best-beaches-in-sri-lanka-by-season.html", "Best beaches by season"), ("blog/best-beaches-for-swimming-in-sri-lanka.html", "Best beaches for swimming"), ("routes/southern-coast-route.html", "Southern coast route")]),
 dict(slug="hill-country-train", media="train", name="The hill country train", secs=30, title="Nanu Oya to Ella train in 30 seconds: a video guide", kicker="Scenic train journey",
  lead="Tea hills from the window, the Nine Arches Bridge, and a cup of Ceylon tea.",
  desc="Watch the Nanu Oya to Ella train ride in 30 seconds, then see two full journeys filmed by travellers, with stops on a free map and current times.",
  lines=["Get a window seat. It's tea hills, all the way.", "From Nanu Oya to Ella, the train takes the long way round.", "Then come the Nine Arches. Have your camera ready.", "And a cup of tea, grown right outside.", "Check the timetable before you go.", "The hill country train. Find every stop on one free map."],
  about="Nanu Oya is the station for Nuwara Eliya. From there the line climbs and winds past Idalgashinna and Haputale to Ella. The Nine Arches Bridge comes just after Ella, so stay on towards Demodara or Badulla if you want to cross it.",
  note='Parts of the hill line have been closed since a cyclone in late 2025, and trains can stop at short notice. Check <a href="../trains/">what is running now</a> before you plan around it.',
  when="January to April has the clearest views, and mornings are clearest all year.",
  food=("Ceylon tea", "This line runs through tea estates, and most towns along it have somewhere to taste a pot. On the train, sellers often walk through with snacks such as fried lentil cakes, called vadai."),
  yt=[("The journey", "XboJ24jyArI", "Sri Lanka's Scenic Train Ride From Nanu Oya to Ella", "Judy - Ann \"The Travelling Rose\" Hines", 794),
      ("Over the bridge", "0Lfft5EoQOU", "Sri Lanka train ride over Nine Arch Bridge", "nepāla360", 554)],
  places=["HC-001", "H-035", "H-005", "HC-003", "HC-020", "H-008", "H-030", "HC-002"],
  links=[("trains/nanu-oya-to-ella.html", "Nanu Oya to Ella train times and fares"), ("trains/", "What is running now"), ("blog/kandy-to-ella-train.html", "Kandy to Ella train guide"), ("routes/hill-country-route.html", "Hill country route")]),
]
OF_PLACE = {}
for _v in VIDEOS:
    for _i in _v["places"]: OF_PLACE.setdefault(_i, []).append(_v)

def watch_links(pid):
    """Links from a place page to the videos that show it."""
    L = OF_PLACE.get(pid)
    return '<p class="small">Watch: ' + " · ".join(f'<a href="../videos/{v["slug"]}.html">{html.escape(v["title"].split(":")[0])}</a>' for v in L) + "</p>" if L else ""

PLAY = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'
JS = """<script>document.querySelectorAll('.yt button').forEach(function(b){b.addEventListener('click',function(){var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1&rel=0';f.title=b.dataset.t;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';b.replaceWith(f);f.focus()})})</script>"""

def build(g):
    e, by, card, crumbs, layout, write, pages, trim, BASE, SITE, ORG, SHARE = (g[k] for k in ("e", "by", "card", "crumbs", "layout", "write", "pages", "trim", "BASE", "SITE", "ORG", "SHARE"))
    HEAD = '<link rel="stylesheet" href="../assets/videos.css">\n'
    mins = lambda s: f"{s} sec" if s < 60 else f"{round(s/60)} min"
    def vc(v):
        m = v.get("media", v["slug"])
        return f'<a class="vcard" href="{v["slug"]}.html"><span class="vth"><img src="media/{m}.jpg" alt="" width="1280" height="720" loading="lazy" decoding="async"><i>{PLAY}</i><em>{v["secs"]} sec</em></span><b>{e(v["name"])}</b><small>{e(v["lead"])}</small></a>'
    def yt(r):
        kind, i, t, ch, s = r
        return (f'<figure class="yt"><button type="button" data-id="{i}" data-t="{e(t)}" aria-label="Play {e(kind.lower())}: {e(t)}, by {e(ch)}">{PLAY}<b>{e(kind)}</b><small>{mins(s)} on YouTube</small></button>'
                f'<figcaption><a href="https://www.youtube.com/watch?v={i}" rel="noopener">{e(t)}</a><br>Filmed by {e(ch)}</figcaption></figure>')
    for v in VIDEOS:
        m = v.get("media", v["slug"]); path = f'videos/{v["slug"]}.html'
        for x in (f"videos/media/{m}.mp4", f"videos/media/{m}.jpg"):
            if not os.path.exists(x): raise SystemExit(f"{x} is missing")
        cr, cr_ld = crumbs([("Travel videos", "videos/"), (v["name"], None)], 1)
        body = f"""<article class="wrap post">{cr}
<h1>{e(v["title"])}</h1>
<p class="lead">{e(v["lead"])}</p>
<video class="film" controls playsinline preload="none" poster="media/{m}.jpg" width="1280" height="720" aria-label="{e(v["name"])}: {v["secs"]}-second film with captions"><source src="media/{m}.mp4" type="video/mp4"><a href="media/{m}.mp4">Watch the film</a></video>
<p class="small">Our own film, with sound and captions. The scenes are 3D animation, not real footage, so details differ from the real place.</p>
<details class="tr"><summary>Read the words</summary>{''.join(f'<p>{e(x)}</p>' for x in v["lines"])}</details>
<h2>About {e(v["name"][0].lower() + v["name"][1:] if v["name"].startswith("The ") else v["name"])}</h2>
<p>{e(v["about"])}</p>{f'<p>{v["note"]}</p>' if v.get("note") else ''}
<p><strong>Best time to go:</strong> {e(v["when"])}</p>
<h2>See the real place</h2>
<p>Videos filmed by travellers. They play from YouTube, which may use cookies once you press play.</p>
<div class="yts">{''.join(yt(r) for r in v["yt"])}</div>
<h2>{"What to drink" if m == "train" else "What to eat"}: {e(v["food"][0][0].lower() + v["food"][0][1:] if m != "train" else v["food"][0])}</h2>
<p>{e(v["food"][1])}</p>
<h2>Places in this guide</h2>
<div class="grid">{''.join(card(by[i], 1) for i in v["places"])}</div>
<div class="btns" style="margin-top:18px"><a class="btn go" href="../#{v["places"][0]}">Open on the map</a>{SHARE}</div>
<h2>Plan your visit</h2>
<ul class="more">{''.join(f'<li><a href="../{u}">{e(t)}</a></li>' for u, t in v["links"])}</ul>
<h2>More travel videos</h2>
<div class="vgrid">{''.join(vc(x) for x in VIDEOS if x is not v)}</div>
</article>{JS}"""
        ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"], "description": v["desc"], "thumbnailUrl": [f"{BASE}videos/media/{m}.jpg"], "uploadDate": UPLOADED,
              "duration": f'PT{v["secs"]}S', "contentUrl": f"{BASE}videos/media/{m}.mp4", "url": BASE + path, "transcript": " ".join(v["lines"]), "inLanguage": "en", "isFamilyFriendly": True, "publisher": ORG}
        write(path, layout(v["title"], trim(v["desc"]), path, body, 1, f"videos/media/{m}.jpg", [ld, cr_ld], "article", None, v["title"], head=HEAD,
            card={"title": v["title"].split(":")[0], "kicker": "Travel video", "sub": v["kicker"], "color": "#c8452a", "icon": ""}))
        pages.append((path, f"videos/media/{m}.jpg"))
    cr, cr_ld = crumbs([("Travel videos", None)], 1)
    body = f"""<section class="wrap">{cr}
<h1>Sri Lanka travel videos</h1>
<p class="lead">See a place before you go. Each guide starts with a 30-second film, then drone footage, walks, train rides and local food filmed by travellers.</p>
<div class="vgrid">{''.join(vc(v) for v in VIDEOS)}</div>
<p class="small">The 30-second films are 3D animations made by {SITE}. The longer videos on each page are real footage by the creators named beside them.</p>
<div class="cta"><strong>Been somewhere worth seeing?</strong><span>Open a place on the map and add your own photo. Many places are still waiting for their first one.</span><a class="btn go" href="../blog/hidden-places-waiting-for-a-first-photo.html">Places without a photo</a></div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Sri Lanka travel videos", "url": BASE + "videos/", "publisher": ORG,
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{BASE}videos/{v["slug"]}.html', "name": v["title"]} for i, v in enumerate(VIDEOS)]}}
    write("videos/index.html", layout("Sri Lanka travel videos: drone, train, walks and food", "Sri Lanka travel videos: 30-second films of Ella, Sigiriya, Galle, Mirissa and the hill country train, plus drone footage, walking tours and food.",
        "videos/", body, 1, "videos/media/ella.jpg", [ld, cr_ld], "website", None, "Sri Lanka travel videos", head=HEAD,
        card={"title": "Sri Lanka travel videos", "kicker": "Watch before you go", "sub": "Drone, train, walks and local food", "color": "#c8452a", "icon": ""}))
    pages.append(("videos/", "videos/media/ella.jpg"))
