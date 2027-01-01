"""Privacy policy, terms and community rules for Sri Lanka Travel Map. Plain-English, kept short.
Set CONTACT to the site's contact email once it exists."""
CONTACT = "info@srilankatravelmap.com"
UPDATED = "15 December 2026"
TERMS_UPDATED = "1 January 2027"
PRIVACY_UPDATED = "1 January 2027"

def _contact():
    return (f'email <a href="mailto:{CONTACT}">{CONTACT}</a>' if CONTACT else
            "use the Report button on any post, or contact the site owner through the "
            '<a href="https://github.com/janithbhathiya90-rgb/sri-lanka-travel-map/issues" rel="noopener">project page</a>')

def pages():
    c = _contact()
    privacy = f"""<h1>Privacy policy</h1><p class="byline">Last updated {PRIVACY_UPDATED}</p>
<p class="lead">Sri Lanka Travel Map is a free travel map of Sri Lanka. This page explains what we collect, why, and the choices you have. We keep it as short and plain as we can.</p>
<h2>If you just browse</h2>
<p>You can use the map, place pages and guides without an account. Places you save or mark as visited are stored only in your own browser (local storage) until you sign in. If you tap "Near me", your location is used in your browser to sort places by distance and is not sent to us. Questions you type into the travel assistant are answered inside your browser and are not sent to us.</p>
<p>To show the site we rely on a few services that receive your IP address and browser details like any website does: GitHub Pages (hosting), OpenFreeMap (map tiles), Google Fonts (fonts), Wikimedia Commons (some photos) and, on our weather pages, MET Norway (the forecast). Directions links open Google Maps, which has its own privacy policy.</p>
<h2>If you create an account</h2>
<ul>
<li><b>Account details:</b> your email address, a password (stored securely by our login provider, never visible to us) and the name you choose. If you sign in with Google, Google shares your name, email address and profile picture with us; we never see your Google password.</li>
<li><b>Profile:</b> anything you add, such as a username, home town and bio. Your name, username and profile are public.</li>
<li><b>What you post:</b> photos, captions, visit dates, comments and likes. These are public and linked to your name.</li>
<li><b>Your map activity:</b> places and day-by-day itineraries you save (private to you, unless you share an itinerary link) and places you mark as visited (counted on the public leaderboard).</li>
<li><b>Place suggestions and reports</b> you send, which only our moderators can see.</li>
<li><b>Place to stay listings:</b> if you list a place you own or manage, its name, location, prices, facilities, phone number, website, description and photos become public after we approve them. Your account name and email are not shown with the listing, and the note on how to check your ownership is only for our moderators.</li>
</ul>
<p>We use this only to run Sri Lanka Travel Map: to show your posts, keep your trips in sync across devices, rank the leaderboard, and keep the community safe. We don't sell your data and we don't use it for advertising.</p>
<p>Photos are resized in your browser before upload. Resizing usually removes hidden photo details such as GPS location, but check your photo if that matters to you.</p>
<h2 id="hotjar">How we see what works on the site</h2>
<p>We use Hotjar, a service from Contentsquare, to learn how people use the site so we can improve it. It records things like the pages you open, taps, clicks and scrolling, and your device and browser type, and it can replay a visit. It uses cookies and browser storage to recognise repeat visits for up to 13 months. What you type into forms is hidden before it is sent. Contentsquare explains more in its <a href="https://contentsquare.com/privacy-center/" rel="noopener">privacy center</a>.</p>
<p>If you visit from the European Economic Area, the UK or Switzerland, Hotjar only runs if you accept analytics cookies in the consent message. You can change your choice with "Cookie settings" at the bottom of any place or guide page, or in the map menu.</p>
<h2>Links to hotels and booking sites</h2>
<p>Our <a href="stays/">places to stay</a> list and the page of each stay link to hotels' own websites. These are ordinary links and we don't earn a commission from them. Those sites have their own privacy policies.</p>
<h2 id="hotels">Hotel prices and links through Stay22</h2>
<p>Some pages, and the place panel on our map, show a hotel price map or hotel links from Stay22, a company that connects travel sites with booking sites such as Booking.com, Expedia and Vrbo. These are affiliate links: if you book after using one, we may earn a commission. On the page of a stay, "Check prices" sends the name and town of that stay, so that the booking site can find it. Stay22's script also runs on most of our pages, but not on the home page map, the pages of single stays or the owner form. It reads the text of the page to add hotel links where they fit, and turns links to booking sites into affiliate links.</p>
<p>To do this, Stay22 receives your internet address, your browser and device type, your approximate location based on the internet address, and the page you are on. It may use cookies, browser storage and an identifier for your browser to count clicks and connect a booking to us. We don't send Stay22 your name or email address. If you visit from the European Economic Area, the UK or Switzerland, the script only runs after you accept advertising cookies, and the map only loads when you tap it. What you enter on a booking site is covered by that site's privacy policy, and <a href="https://www.stay22.com/" rel="noopener">Stay22</a> has its own. We also count how often the map and the hotel links are used.</p>
<h2 id="tours">Links to tours on Viator</h2>
<p>Our <a href="experiences/">things to do</a> pages, ready-made routes and many of our guide, town, weather, month, train and place pages, and the place panel on our map, link to tours on Viator, a booking site owned by Tripadvisor. These are affiliate links: if you book after using one, we may earn a commission. The link tells Viator that you came from our site and from which page, and Viator may use cookies to connect a booking to us. We don't send Viator your name or email address, and we only see reports about clicks, bookings and commission. What you enter on Viator is covered by <a href="https://www.viator.com/support/privacyPolicy" rel="noopener">Viator's privacy policy</a>. The tour photos load from Tripadvisor's image server, so it sees your internet address when they are shown, as with any picture from another site. We also count which tour links are used on our site.</p>
<h2 id="enquiries">When you ask about a room</h2>
<p>There are two kinds of "Ask about a room" form, and each one says where your message goes.</p>
<p><b>Send enquiry.</b> This emails your name, email address, dates, number of guests, message and, if you add it, phone number to us at Sri Lanka Travel Map. We use them only to answer you, and we may pass your dates, name and message to the stay you asked about so that it can tell us if a room is free. The enquiry stays in our mailbox for up to 12 months and then we delete it. You can ask us to delete it sooner. To stop spam we also keep a scrambled form of your internet address for about a day.</p>
<p><b>Ask on WhatsApp or SMS.</b> This writes a message and opens it in WhatsApp or your SMS app. You send it yourself, straight to the stay. We don't receive or store your name, dates or message. We only count that the button was used.</p>
<h2 id="advertising">Advertising</h2>
<p>Some pages show ads served by Google AdSense. Google and its partners use cookies to show ads based on your visits to this and other websites. You can turn off personalised ads in <a href="https://adssettings.google.com/" rel="noopener">Google Ads Settings</a>, and learn more in <a href="https://policies.google.com/technologies/ads" rel="noopener">how Google uses information from sites that use its services</a>. The interactive map itself does not show ads.</p>
<p>If you visit from the European Economic Area, the UK or Switzerland, Google asks for your consent before ad or analytics cookies are used, and until you choose, Google tags run without them. To change your choice later, tap "Cookie settings" at the bottom of any place or guide page, or in the map menu.</p>
<p>If you visit from a US state with its own privacy law (such as California, Colorado, Virginia or Texas), Google shows a "Do Not Sell or Share My Personal Information" link. Use it to opt out of the sale or sharing of your personal information for ads. We don't sell your personal information ourselves.</p>
<h2>Where it's stored</h2>
<p>Account data and photos are stored with Supabase, our database and login provider, on servers that may be outside Sri Lanka. Access is limited by security rules, so other users can only change their own content.</p>
<h2>Your choices</h2>
<ul>
<li>Edit your profile or delete any post or comment at any time.</li>
<li>Delete your account from your profile ("Delete my account"). This permanently removes your account, photos, posts, comments, likes, visits, saves, itineraries and any place to stay listings.</li>
<li>Take down a place to stay listing at any time on the <a href="stays/owner.html">owner page</a>.</li>
<li>For any other privacy question or request, {c}.</li>
</ul>
<h2>Children</h2><p>Sri Lanka Travel Map is not meant for children under 13. If you are under 18, ask a parent or guardian before creating an account.</p>
<h2>Changes</h2><p>If we change this policy we'll update the date above, and tell signed-in users about important changes.</p>"""
    terms = f"""<h1>Terms of use</h1><p class="byline">Last updated {TERMS_UPDATED}</p>
<p class="lead">By using Sri Lanka Travel Map you agree to these terms. If you don't agree, please don't use the site.</p>
<h2>Travel information</h2>
<p>Place details, directions, seasons and fees are a guide only. They come from open data, public sources and travellers, and can be wrong or out of date. Places can be dangerous: rivers rise quickly, trails can be unmarked, and some areas need permits. Check local conditions, follow official advice and signs, and use your own judgement. You visit places at your own risk.</p>
<h2>Your account</h2>
<p>Give accurate details, keep your password safe, and use only one account. You're responsible for what you post. We may suspend or remove accounts that break these terms or the <a href="community.html">community rules</a>.</p>
<h2>What you post</h2>
<p>You keep ownership of your photos and words. By posting, you give Sri Lanka Travel Map a free, worldwide licence to show, resize and share them on the site and in Sri Lanka Travel Map's own promotion, with credit to your name where practical. You can remove your content at any time, which ends this licence for future use. Only post photos you took yourself or have the right to share.</p>
<h2>Moderation</h2>
<p>We may hide or remove content that breaks the rules, and we're not obliged to review everything. If you see something wrong, use Report.</p>
<h2>Third-party content</h2>
<p>Some photos come from Wikimedia Commons under their own licences and are credited on each page. Map data is © OpenStreetMap contributors. Some contact details of places to stay come from the Overture Maps Foundation (overturemaps.org), including data © 2024 Foursquare Labs, Inc. (Apache 2.0). Directions are provided by Google Maps.</p>
<h2>Places to stay and bookings</h2>
<p>Sri Lanka Travel Map is free to use and is supported by advertising and by commission on tours and hotel bookings. We list places to stay for information only, from open map data and from owners. We don't take bookings, and nobody pays us to be on that list. We may earn a commission when you book a room on a booking site through our links. Prices, availability, payments, changes and refunds are between you and the stay or the booking site you choose.</p>
<h2 id="tours">Tours and activities</h2>
<p>Some pages link to tours sold on Viator. These are affiliate links: if you book through one, we may earn a commission from Viator, at no extra cost to you. We don't run, sell or check these tours. Your booking, payment, changes and refunds are between you, Viator and the tour operator, under Viator's own terms. Commission does not change the places or the advice on our pages.</p>
<h2 id="hotels">Hotel prices and booking links</h2>
<p>Some pages show hotel prices and links to booking sites through Stay22, and its script can add hotel links to the text of a page. These are affiliate links: if you book through one, we may earn a commission, at no extra cost to you. We don't set or check the prices. Your booking, payment, changes and refunds are between you, the booking site and the hotel. Commission does not change the places or the advice on our pages.</p>
<h2>If you list a place to stay</h2>
<p>Listing is free. Only list a place you own or manage, keep its prices and details true and up to date, and only send photos you may use. We check listings before they show, but that check is not a guarantee or a recommendation. We may refuse, change the owner of, or take down a listing that is wrong, misleading or disputed.</p>
<h2>No warranty</h2>
<p>Sri Lanka Travel Map is provided free and "as is". To the extent the law allows, we aren't liable for losses arising from using the site or relying on its information.</p>
<h2>Contact</h2><p>To get in touch, {c}.</p>"""
    community = f"""<h1>Community rules</h1><p class="byline">Last updated {UPDATED}</p>
<p class="lead">Sri Lanka Travel Map is a place for travellers to help each other discover Sri Lanka. Keep it friendly, useful and real.</p>
<h2>Do</h2>
<ul>
<li>Share your own photos and honest, practical tips: road conditions, the best time to go, fees, parking, safety.</li>
<li>Post photos of the place you tag, so other travellers know what to expect.</li>
<li>Be kind in comments, even when you disagree.</li>
<li>Respect sacred sites, local people and wildlife in what you post.</li>
</ul>
<h2>Don't</h2>
<ul>
<li>Post anything hateful, harassing, sexual, violent or illegal, or content that targets people because of race, religion, ethnicity, gender or caste.</li>
<li>Post photos of other people without their permission, especially children, or share anyone's private details.</li>
<li>Post photos you don't own, spam, advertising or fake reviews.</li>
<li>Encourage dangerous or illegal behaviour, such as swimming above waterfalls, entering closed areas, disturbing wildlife or damaging heritage sites.</li>
</ul>
<h2>What happens if rules are broken</h2>
<p>Use Report on any post. Moderators may hide or remove content and, for serious or repeated problems, remove accounts. To appeal a decision, {c}.</p>"""
    return [("privacy.html", "Privacy policy", "How Sri Lanka Travel Map collects, uses and protects your information, and how to delete your account.", privacy),
            ("terms.html", "Terms of use", "The terms for using Sri Lanka Travel Map, the free travel map of Sri Lanka.", terms),
            ("community.html", "Community rules", "How to share photos and tips on Sri Lanka Travel Map, and what isn't allowed.", community)]
