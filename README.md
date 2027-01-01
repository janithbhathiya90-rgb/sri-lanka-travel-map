# Sri Lanka travel map

An interactive map of 396 travel spots across Sri Lanka: waterfalls, beaches, hikes, camping, lakes, wildlife and heritage.

- Street map: [OpenFreeMap](https://openfreemap.org) (free, no API key), rendered with MapLibre GL JS.
- Place data: `places.json` (built from OpenStreetMap and Wikidata, plus hand-written descriptions). Places marked `needs_check` have approximate details.
- Nearby services (ATMs, hospitals, fuel, toilets and more): `services.json`, built from OpenStreetMap by `python3 tools/services/build.py --fetch`, shown by `services.js`. Link straight to one with `/#s=fuel` (keys: bank, hospital, pharmacy, shop, fuel, police, info, toilet, parking).
- Photos: Wikimedia Commons (free licences), with author and licence credited on each card and place page. See tools/photos/ for how they are found.

Static site, no build step. Served with GitHub Pages.

## Installable app (PWA) and store builds

- `manifest.webmanifest`, `sw.js` (offline cache) and `pwa.js` (registers the worker, runs every "Get the app" button: `data-act="install"`; one-tap install where the browser offers it, step-by-step instructions elsewhere) make the site installable on Android and iOS.
- Share https://srilankatravelmap.com/?install to open the install instructions directly.
- `offline.html` is shown for pages that were never opened while online.
- `store/` holds the App Store (1024 px) and Google Play (512 px) icons. Bump `VERSION` in `sw.js` when you change the precache list.
- Links to our own css and js carry `?v=<hash of the file>`, written by `tools/build_pages.py` in every page and in `sw.js`. Run it after changing any css or js: without a new version, returning visitors get the old file first.

## Long weekend planner and festival calendar

- Content: `tools/planner_data.py` (gazetted holidays, trips, weekends, events). Pages: `tools/planner_pages.py`, called by `tools/build_pages.py`. They write `long-weekends/` (with `.ics` calendar files) and `events/`.
- Month pages: `tools/months_data.py` (climate averages, ratings, picks) and `tools/months_pages.py`. They write `months/`; the places listed as in season come from each place's `best_time`.
- The holiday list comes from the yearly gazette. Check moon-dependent dates and "expected" events again when the organisers announce them.
- `tools/plan_links.py` lists every trip tool, in groups. It feeds the Plan tab of the map app (`/#plan`), the side menu, the `plan/` page, the footer and the "Keep planning" links under each tool (`tools/plan_page.py`). Add a new tool to the group it belongs to.

## Printable maps and My Sri Lanka map

- `maps/` pages are written by `tools/map_pages.py` (part of `build_pages.py`). The PDF and picture files in `maps/files/` are drawn by `python3 tools/maps/print_maps.py`; run it after changing places, then rebuild the pages.
- `tools/maps/geo.json` holds the district borders, coast, roads and rivers. It is derived from OpenStreetMap and is available under the [ODbL](https://opendatacommons.org/licenses/odbl/). `tools/maps/prepare_geo.py` refreshes it.
- `assets/my-map.js` runs the visited districts map. Choices stay in the visitor's browser.

## Viator tours (affiliate links)

- `tools/tours_data.py` lists the bookable tours on the `experiences/` pages. Links carry our partner codes; never remove `pid`, `mcid` or `medium`. Every block shows the commission note, and links use `rel="sponsored"`.
- The click event is `tour_click` in the data layer.
- `.github/workflows/tours.yml` runs `tools/check_tours.py` every Monday. It asks the Viator API (secret `VIATOR_API_KEY`) whether each tour can still be booked, and opens an issue only if one cannot.

## Trip quiz

`trip-quiz/` is built by `tools/quiz.py`. `tools/quiz_plans.py` maps every answer (interest, style, days) to a list of days taken from `routes.json`, plus linking days of its own; the build stops if two days no longer join up or a place has gone. The page logic is in `assets/quiz.js`. Link straight to a result with `trip-quiz/#beach.relax.budget.family.7`.

## Accommodation finder

- `stays/` is built by `tools/stays_page.py`; the page logic is in `assets/stays.js`. The list, `stays.json`, comes from OpenStreetMap ([ODbL](https://opendatacommons.org/licenses/odbl/)): run `python3 tools/stays/build.py fetch`, then `python3 tools/stays/build.py`, then rebuild the pages.
- Budget levels are a guide from the property type and star rating, never a stay's own price. Keep the wording that says so.
- Owners add their own prices, facilities and photos on `stays/owner.html` (`assets/owner.js`). Everything waits in `stay_submissions` until a moderator approves it in the Stays tab of `admin.html`; approved details go to `stay_public`, which the finder reads and shows in place of the map's details. Tables, limits and rules are in `supabase/stays.sql`. Listings point at a stay by its OpenStreetMap id, the last column of `stays.json`.
- Each new or changed listing emails info@srilankatravelmap.com through the Edge Function `supabase/functions/stay-alert` (`supabase/stay-alerts.sql`). It needs the secret `MAIL_PASSWORD`, an app password of that mailbox, set in Supabase.
- Link straight to a search with `stays/#near=ella&t=homestay.guest&b=1&f=wifi&km=5` or `stays/#place=W-001`. Always use `#`, not `?`: with `?` Google finds a copy of the page for every search (764 copies in December 2026). The same goes for `stays/owner.html#stay=n123`.
- `stay/<name>-<town>.html` are pages for stays we know enough about. The quality bar is `good()` in `tools/stay_pages.py`: contact details, enough facts, a recent map entry and enough around it. `tools/stay_open.json` lists them; a page once opened stays open. `tools/stay_slugs.json` keeps the address of every stay for good. Commit both. The room enquiry opens WhatsApp or SMS on the visitor's phone; nothing is sent to us.
- The enquiry form on the light stay pages emails info@srilankatravelmap.com through the Edge Function `supabase/functions/stay-enquiry` (limits: `supabase/stay-enquiries.sql`, same `MAIL_PASSWORD` secret). Enquiries are not stored in the database. The forms on full pages open WhatsApp or SMS instead.
- `tools/stays/extra.json` holds the extra facts for those pages (rooms, address, nearest beach, places to eat, stations): `python3 tools/stays/build.py fetch`, then `python3 tools/stays/build.py extra`. The free Overpass servers are often busy; finished parts are kept, so run it again.
- `python3 tools/stays/overture.py` adds phone numbers, websites and addresses from Overture Maps (open data) to stays that have none, in `stays.json` and `tools/stays/overture.json`. Run it after every run of `tools/stays/build.py`. It only accepts a match when both the position and the name agree.
- Photos of a stay come from `tools/stays/photos.json` (stay id, then its photos, best first), all free licences from Wikimedia Commons with author and licence shown on the page. Only add a photo that shows that stay. The pictures under "What to See" are of the places nearby and always carry the place's name.
- Every other stay has a light page at the same kind of address: name, type and town are written in, and `assets/stay-details.js` fills in the rest from `stays.json` and `stay/near.json`. Light pages are noindexed and not in the sitemap. When a stay passes the bar, the full page takes over the same address. `stay/details.html#<id>` is the old address and sends people on. In lists, a stay shows only its linked name and "Find Out More"; call, website, directions and prices belong on the property page.
- "Where to stay in Ella" and the other town pages (`stays/<town>.html`) take their text from `tools/stay_towns.py` and their numbers and names from `stays.json`.

## Travel assistant and saved itineraries

- `assistant.js` is the chat panel; `assistant-core.js` works out the answers from `places.json`, `routes.json`, `budget/prices.json` and `assistant-data.json` (well-known places, written by `tools/build_pages.py`). It runs in the browser with no AI service, so it costs nothing.
- Any element with `data-ask` (or a link ending `?ask`) opens it. `data-ask="question"` or `/?ask=question` asks straight away.
- `trips.js` keeps itineraries in My trips and syncs them to the `trips` table (`supabase/trips.sql`). Other pages can hand over an itinerary with `/#trip=<base64url JSON>`; the format is described at the top of the file.

## Traveller photos

- `social.js` asks for a photo after "I've Been Here" (`#askphoto` in the place panel) and lists visited places without your photo in My Trips (`#myphotos`).
- First-photo credits, photo badges, the Top Photographers board and the Photo of the Month are all worked out in the browser from the `feed` and `likes` tables. Nothing is seeded: empty rows say "Open spot". Never add invented people, photos or numbers.
- Photo of the Month: most liked photo posted that month, Sri Lanka time. Likes on your own photo don't count, and it needs at least one.
- `loadShots()` reads every photo post (1,000 per request, at most 20,000). Past a few thousand photos, replace it with database views.
- dataLayer events: `photo_picked`, `photo_posted`.

## Things to do (experiences)

`experiences/` is built by `tools/experience_pages.py` from `tools/experiences_data.py` (ten activities, their places, good months, questions to ask and safety notes). The same data fills "Things to do nearby" on place pages, district pages and in the map's place panel (`XP` in `index.html`). `now` notes and `CHECKED` need a look every three weeks; pages warn readers by themselves after 21 days.

## Hotel prices (Stay22)

`tools/hotel_blocks.py` writes the hotel price maps, the hotel links and the tag for Stay22's script; `assets/stay22.js` runs them in the browser. The partner ID and script ID are at the top of the Python file. The script is not on the home page, legal pages, single stays or the owner form. Stay22's "Nova" feature (opens new tabs) is switched off in `assets/stay22.js`.

Hotels and tours in one box (`tools/book_blocks.py`): guides, months, weather, trains, buses, ticket prices, budget, events and district pages. A template holds `%%BOOK%%` where the box belongs, and `PAGES` and `GUIDES` say which towns and tours it shows. A new guide needs an entry there. Long weekend trips use `SLEEP` and `TRIP_TOURS` in `tools/planner_data.py`.
