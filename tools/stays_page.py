"""Builds the accommodation finder (stays/). The list is stays.json (tools/stays/build.py); the page logic is assets/stays.js.
stays/owner.html is where owners send their own prices, facilities and photos (assets/owner.js, supabase/stays.sql).
Called from build_pages.py with its helpers in `g`. near(p) also writes the "Stays nearby" part of each place page."""
import hashlib, html, json, os
D = json.load(open("stays.json", encoding="utf-8"))
S = D["stays"]
e = html.escape
# key: (filter label, one, many)
KIND = {"hotel": ("Hotels", "hotel", "hotels"), "villa": ("Villas", "villa or bungalow", "villas and bungalows"), "guest": ("Guesthouses", "guesthouse", "guesthouses"),
        "homestay": ("Homestays", "homestay", "homestays"), "hostel": ("Hostels", "hostel", "hostels"), "camp": ("Camping sites", "camping site", "camping sites"),
        "eco": ("Eco-lodges", "eco-lodge", "eco-lodges"), "boutique": ("Boutique hotels", "boutique hotel", "boutique hotels")}
FAC = {"wifi": "Wi-Fi", "pool": "Pool", "beach": "By a beach", "ac": "Air conditioning", "food": "Restaurant", "access": "Wheelchair access"}
# Same price steps as the budget calculator (tools/budget_data.py)
BUDGET = [(1, "Budget", "Often under Rs 10,000"), (2, "Mid-range", "Often Rs 10,000 to 25,000"), (3, "High-end", "Often over Rs 25,000")]
# Only owners can add these; the map data has none
OWNER_FAC = {"parking": "Parking", "breakfast": "Breakfast", "hotwater": "Hot water", "kitchen": "Kitchen", "family": "Family rooms"}
POPULAR = ["Ella", "Kandy", "Galle", "Nuwara Eliya", "Sigiriya", "Mirissa", "Unawatuna", "Hikkaduwa", "Weligama", "Arugam Bay", "Negombo", "Colombo", "Trincomalee", "Jaffna", "Anuradhapura", "Tissamaharama"]
ver = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
ROUND = len(S) // 100 * 100

def counts(rows):
    c = {}
    for r in rows: c[D["types"][r[3]]] = c.get(D["types"][r[3]], 0) + 1
    return sorted(c.items(), key=lambda t: -t[1])
def words(rows, n=3):
    c = counts(rows); t = [f"{v} {KIND[k][1 if v == 1 else 2]}" for k, v in c[:n]]
    rest = len(rows) - sum(v for _, v in c[:n])
    if rest: t.append(f"{rest} other{'s' if rest > 1 else ''}")
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1]
def within(km, lat, lon, r): return [s for s in S if abs(s[0] - lat) < r / 110 and km(lat, lon, s[0], s[1]) <= r]

def near(p, km):
    for r in (5, 10, 25):
        L = within(km, p["lat"], p["lon"], r)
        if len(L) >= 3: break
    if not L: return ""
    return (f'<h2>Stays nearby</h2><p>Our list has {len(L)} place{"s" if len(L) > 1 else ""} to stay within {r} km of {e(p["name"])}: {words(L)}.</p>'
            f'<div class="btns"><a class="btn" href="../stays/?place={p["id"]}&amp;km={r}" rel="nofollow">See stays near {e(p["name"])}</a></div>')

def build(g):
    P, km, crumbs, layout, write, pages, faq_html, faq_ld, BASE, TOWNS = (g[k] for k in ("P", "km", "crumbs", "layout", "write", "pages", "faq_html", "faq_ld", "BASE", "TOWNS"))
    os.makedirs("stays", exist_ok=True)
    # Towns and places the search box knows: [name, lat, lon, place id or ""]
    spots = [[t[0], t[1], t[2], ""] for t in sorted(TOWNS)] + [[p["name"], round(p["lat"], 4), round(p["lon"], 4), p["id"]] for p in sorted(P, key=lambda p: p["name"])]
    json.dump(spots, open("stays/spots.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tot = dict(counts(S))
    chip = lambda name, k, t, sub="": f'<label class="schip"><input type="checkbox" name="{name}" value="{k}"><span>{t}{f"<small>{sub}</small>" if sub else ""}</span></label>'
    T = {t[0]: t for t in TOWNS}
    town = "".join(f'<a class="wtown" href="./?near={e(n.lower().replace(" ", "-"))}" rel="nofollow"><b>{e(n)}</b><br><small>{len(L)} stays within 5 km: {words(L, 2)}</small></a>'
                   for n in POPULAR for L in [within(km, T[n][1], T[n][2], 5)] if L)
    faq = [("How do I find a place to stay near a waterfall, beach or hike?", "Type the name of the place in the Where box, or tap \"See stays near\" on any place page. The list then shows the nearest stays first."),
           ("Are the budget levels real prices?", "No. They show what that type of stay usually costs per room and night, based on the type and star rating, because room prices change every day. When an owner has given us a price, we show that instead, with the month they sent it. Tap \"Check prices\" or call the stay before you go."),
           ("Can I book a room here?", "Not on this site. You can call the stay, open its own website, or check prices on Google. We don't earn a commission from any of the stays listed."),
           ("Why is a facility missing from a stay?", "Facilities are only shown when somebody has recorded them, and many small stays have few details. If you need something, such as a pool or wheelchair access, ask the stay before you book."),
           ("I own a place to stay. How do I add or correct it?", "Use our free owner page to send your prices, facilities and photos. We check every listing before it shows here."),
           ("How do I correct a stay I don't own?", "The list comes from OpenStreetMap, which anyone can edit for free. Fix the stay there, or email us and we will look at it.")]
    cr, cr_ld = crumbs([("Places to stay", None)], 1)
    body = f"""<article class="wrap stays">{cr}
<h1>Places to stay in Sri Lanka</h1>
<p class="lead">Find hotels, villas, guesthouses, homestays and campsites near the places you want to visit.</p>
<noscript><p class="note">The finder needs JavaScript. The number of stays in each town is listed below.</p></noscript>
<form id="sform" autocomplete="off" role="search" aria-label="Find a place to stay">
<div class="swhere"><label for="s-where">Where?</label><div class="sbox"><input id="s-where" type="search" list="s-spots" placeholder="Town, beach, waterfall or hotel name" enterkeyhint="search"><button class="btn" type="button" id="s-me">Near me</button></div><datalist id="s-spots"></datalist></div>
<label class="skm"><span>Distance</span><select id="s-km"><option value="2">2 km</option><option value="5">5 km</option><option value="10" selected>10 km</option><option value="25">25 km</option></select></label>
<button class="btn" type="button" id="s-more" aria-expanded="false" aria-controls="s-filters">Filters<b id="s-n"></b></button>
<div id="s-filters">
<fieldset><legend>Property type</legend><div class="schips">{"".join(chip("t", k, KIND[k][0]) for k in KIND if tot.get(k))}</div></fieldset>
<fieldset><legend>Budget level <small>per room and night</small></legend><div class="schips">{"".join(chip("b", k, n, t) for k, n, t in BUDGET)}</div><p class="small">A guide from the type and star rating, unless the owner gave us a price.</p></fieldset>
<fieldset><legend>Facilities</legend><div class="schips">{"".join(chip("f", k, n) for k, n in FAC.items())}</div><p class="small">Many stays don't list their facilities, so these filters hide some that may have them.</p></fieldset>
</div></form>
<div class="sview" role="group" aria-label="View"><button type="button" data-v="list" aria-pressed="true">List</button><button type="button" data-v="map" aria-pressed="false">Map</button></div>
<div class="shead"><p id="s-count" role="status">Loading places to stay…</p><button type="button" id="s-clear" hidden>Clear all</button></div>
<div class="sgrid"><div id="s-list"></div><div id="s-mapbox"><div id="s-map"></div></div></div>
<p class="small">The list comes from <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a> (ODbL), downloaded on {g["nice_date"](D["updated"])}. We have not visited these stays and don't recommend one over another. Some may have closed or changed their name, so call before you travel. Prices and photos marked as from the owner were sent by the stay itself.</p>
<div class="cta"><strong>Do you own a place to stay?</strong><span>Add your prices, facilities and photos to this list. It is free.</span><a class="btn go" href="owner.html">Add your place</a></div>
<script defer src="../assets/stays.js?v={ver('assets/stays.js')}"></script>
<h2>Stays in popular towns</h2><div class="grid">{town}</div>
<h2>Which type of stay suits you?</h2>
<ul><li><b>Guesthouses and homestays</b> are usually the cheapest private rooms. In a homestay you live with a family, often with home-cooked meals.</li>
<li><b>Villas and bungalows</b> are often rented as a whole house, which can work out cheaper per person for a family or group.</li>
<li><b>Hostels</b> sell beds in shared rooms and are most common in Ella, Colombo and the south coast surf towns.</li>
<li><b>Camping sites</b> inside national parks and forests need a permit or booking in advance. See our <a href="../blog/camping-in-sri-lanka.html">camping guide</a>.</li>
<li><b>Eco-lodges and boutique hotels</b> are small places with more character. Ask what is included, because some only sell packages with meals.</li></ul>
<p>To see what a whole trip could cost, use the <a href="../budget/">travel budget calculator</a>. Rooms fill early on <a href="../long-weekends/">long weekends</a>.</p>
<h2>Common questions</h2>{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p></article>"""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Sri Lanka accommodation finder", "url": BASE + "stays/", "applicationCategory": "TravelApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "publisher": {"@id": BASE + "#org"}}
    write("stays/index.html", layout("Places to stay in Sri Lanka: hotels, villas, homestays", f"Find {ROUND:,}+ hotels, villas, guesthouses, homestays, hostels and campsites in Sri Lanka near any beach, waterfall or town. Filter by type, budget and facilities.",
        "stays/", body, 1, None, [ld, cr_ld, faq_ld(faq)], head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n',
        card={"title": "Find a place to stay in Sri Lanka", "kicker": "Accommodation finder", "sub": "Hotels, villas, guesthouses, homestays and campsites", "color": "#c8452a", "icon": ""}))
    pages.append(("stays/", None))
    owner(g, chip)

def owner(g, chip):
    crumbs, layout, write, pages, faq_html, faq_ld = (g[k] for k in ("crumbs", "layout", "write", "pages", "faq_html", "faq_ld"))
    faq = [("How much does it cost?", "Nothing. Listing your place is free, and we don't take a commission from your guests."),
           ("When will my place show on the site?", "After we have checked it. Sign in on this page at any time to see if it is waiting, on the site or not approved."),
           ("How do you check that I'm the owner?", "You tell us how. For example, we can call the number on your sign or your website, or look at your Facebook page or tourist board (SLTDA) registration. Only our moderators see that note."),
           ("Can I change my prices later?", "Yes. Sign in here, tap Edit and send the new details. Your old details stay on the site until we approve the new ones."),
           ("Somebody else has listed my place. What do I do?", "Send your own details and explain it in the last box. We will check who runs the place before we change anything.")]
    cr, cr_ld = crumbs([("Places to stay", "stays/"), ("Add your place", None)], 1)
    opts = "".join(f'<option value="{k}">{v[1][0].upper() + v[1][1:]}</option>' for k, v in KIND.items())
    units = "".join(f'<option value="{k}">{v}</option>' for k, v in (("room", "per room"), ("bed", "per bed"), ("place", "for the whole place"), ("tent", "per tent"), ("person", "per person")))
    body = f"""<article class="wrap owner">{cr}
<h1>List your place to stay for free</h1>
<p class="lead">Do you run a hotel, villa, guesthouse, homestay, hostel or campsite in Sri Lanka? Add your prices, facilities and photos so travellers can find you.</p>
<ol class="osteps"><li><b>Find your place</b>It may already be on our list of {ROUND:,}+ stays.</li><li><b>Add your details</b>Prices, facilities, a phone number and up to 5 photos.</li><li><b>We check it</b>Then travellers see it in our finder.</li></ol>
<div id="owner">
<p id="owho" hidden><span>Signed in as <b id="owho-n"></b></span><button class="olink" type="button" id="o-out">Sign out</button></p>
<section class="obox" id="omine" hidden><h2>Your listings</h2><div id="olist"></div></section>
<p id="ostate" class="note" role="status">Loading the list of stays…</p><noscript><p class="note">This form needs JavaScript.</p></noscript>
<section class="obox" id="ofind" hidden><h2>Find your place</h2><label for="oq">Name of your place</label><input id="oq" type="search" autocomplete="off" placeholder="Type at least 3 letters"><div id="ohits" aria-live="polite"></div>
<p style="margin:14px 0 0"><button class="btn" type="button" id="onew">My place isn't on the list</button></p></section>
<form class="obox" id="oauth" hidden><h2 id="oa-h">Create a free account</h2><p id="oauth-w"></p>
<button class="btn" type="button" id="oa-google">Continue with Google</button><p class="oor">or use email</p>
<div id="oa-name"><label for="oa-nm">Your name</label><input id="oa-nm" autocomplete="name" maxlength="60"></div>
<label for="oa-em">Email</label><input id="oa-em" type="email" autocomplete="email" required><label for="oa-pw">Password</label><input id="oa-pw" type="password" minlength="6" required>
<p class="small" id="oa-legal" style="margin:12px 0 0">By creating an account you agree to our <a href="../terms.html">terms</a> and <a href="../privacy.html">privacy policy</a>.</p>
<p class="oerr" id="oa-err" role="alert"></p><p style="margin:14px 0 0"><button class="btn go" id="oa-go">Create account</button></p>
<button class="olink" type="button" id="oa-sw">I already have an account</button> &nbsp; <button class="olink" type="button" data-back>Choose another place</button></form>
<form class="obox" id="oform" novalidate hidden><h2 id="of-h">Your place</h2><button class="olink" type="button" data-back>Choose another place</button>
<p class="note" id="of-taken" hidden>Another account already manages this place. You can still send your details, and we will check who runs it.</p>
<label for="of-n">Name</label><input id="of-n" name="name" maxlength="80" autocomplete="off">
<label for="of-t">Type of place</label><select id="of-t" name="type">{opts}</select>
<fieldset><legend>Where is it?</legend><p class="small" id="o-pin" role="status" style="margin:0 0 8px"></p><div id="o-mapbox" hidden><div id="o-map"></div><button class="btn" type="button" id="o-here">I'm at my place now</button></div><button class="olink" type="button" id="o-move" hidden>Move the pin</button></fieldset>
<fieldset><legend>Price per night in rupees <small>Leave empty if you don't want to show one.</small></legend><div class="oprice"><label for="of-pf">Lowest<input id="of-pf" name="price_from" inputmode="numeric" placeholder="8500" maxlength="10"></label><label for="of-pt">Highest<input id="of-pt" name="price_to" inputmode="numeric" placeholder="12000" maxlength="10"></label><label for="of-pu">This price is<select id="of-pu" name="price_unit">{units}</select></label></div></fieldset>
<fieldset><legend>Facilities</legend><div class="schips">{"".join(chip("f", k, n) for k, n in {**FAC, **OWNER_FAC}.items())}</div></fieldset>
<label for="of-p">Phone number for guests <small>Travellers will see this number.</small></label><input id="of-p" name="phone" type="tel" autocomplete="off" placeholder="077 123 4567" maxlength="24">
<label for="of-w">Website or Facebook page</label><input id="of-w" name="website" inputmode="url" autocapitalize="off" autocomplete="off" placeholder="www.example.lk" maxlength="200">
<label for="of-a">About your place</label><textarea id="of-a" name="about" maxlength="500" placeholder="What guests like, meals, parking, how to get there"></textarea><span class="small" id="o-left"></span>
<fieldset><legend>Photos <small>Up to 5. Use photos you took or may use. The first one shows first.</small></legend><div id="o-photos"></div><label class="btn" id="o-addph" for="o-file" style="display:inline-flex;margin:0">Add photos</label><input id="o-file" type="file" accept="image/*" multiple class="ovis"><p class="oerr" id="o-pherr" role="status"></p></fieldset>
<label for="of-pr">How can we check that this is your place? <small>Only our moderators see this.</small></label><textarea id="of-pr" name="proof" maxlength="500" placeholder="For example: call the number on our sign, or our tourist board registration number"></textarea>
<label class="osure"><input type="checkbox" name="sure"><span>I own or manage this place, the details are true, and I may use these photos.</span></label>
<p class="oerr" id="o-err" role="alert"></p><button class="btn go" id="o-send">Send for review</button></form>
<section class="obox" id="odone" tabindex="-1" hidden><h2>Thank you, we have your details</h2><p>We will check them before they show on the site. We don't send emails about this yet, so come back to this page to see if your listing is approved.</p><button class="btn" type="button" data-back>Add another place</button></section>
</div>
<script defer src="../supabase.js"></script><script defer src="../assets/owner.js?v={ver('assets/owner.js')}"></script>
<h2>Common questions</h2>{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p></article>"""
    write("stays/owner.html", layout("List your hotel, villa or homestay in Sri Lanka for free", "Own a hotel, guesthouse, villa, homestay or campsite in Sri Lanka? Add your prices, facilities and photos to our free accommodation finder.",
        "stays/owner.html", body, 1, None, [cr_ld, faq_ld(faq)], head=f'<link rel="stylesheet" href="../assets/stays.css?v={ver("assets/stays.css")}">\n<link rel="stylesheet" href="../assets/owner.css?v={ver("assets/owner.css")}">\n'))
    pages.append(("stays/owner.html", None))
