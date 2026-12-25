# Sri Lanka travel map

An interactive map of 396 travel spots across Sri Lanka: waterfalls, beaches, hikes, camping, lakes, caves, wildlife, water sports, heritage and hill country.

- Street map: [OpenFreeMap](https://openfreemap.org) (free, no API key), rendered with MapLibre GL JS.
- Place data: `places.json` (built from OpenStreetMap and Wikidata, plus hand-written descriptions). Places marked `needs_check` have approximate details.
- Photos: Wikimedia Commons (free licences), with author and licence credited on each card and place page. See tools/photos/ for how they are found.

Static site, no build step. Served with GitHub Pages.

## Installable app (PWA) and store builds

- `manifest.webmanifest`, `sw.js` (offline cache) and `pwa.js` (registers the worker, runs every "Get the app" button: `data-act="install"`; one-tap install where the browser offers it, step-by-step instructions elsewhere) make the site installable on Android and iOS.
- Share https://srilankatravelmap.com/?install to open the install instructions directly.
- `offline.html` is shown for pages that were never opened while online.
- `store/` holds the App Store (1024 px) and Google Play (512 px) icons. Bump `VERSION` in `sw.js` when you change the precache list.

## Long weekend planner and festival calendar

- Content: `tools/planner_data.py` (gazetted holidays, trips, weekends, events). Pages: `tools/planner_pages.py`, called by `tools/build_pages.py`. They write `long-weekends/` (with `.ics` calendar files) and `events/`.
- Month pages: `tools/months_data.py` (climate averages, ratings, picks) and `tools/months_pages.py`. They write `months/` and `months/season.json`, which the "In season now" button on the map reads (from each place's `best_time`).
- The holiday list comes from the yearly gazette. Check moon-dependent dates and "expected" events again when the organisers announce them.
- `tools/plan_links.py` lists the links in the "Plan your trip" part of the side menu and footer.

## Printable maps and My Sri Lanka map

- `maps/` pages are written by `tools/map_pages.py` (part of `build_pages.py`). The PDF and picture files in `maps/files/` are drawn by `python3 tools/maps/print_maps.py`; run it after changing places, then rebuild the pages.
- `tools/maps/geo.json` holds the district borders, coast, roads and rivers. It is derived from OpenStreetMap and is available under the [ODbL](https://opendatacommons.org/licenses/odbl/). `tools/maps/prepare_geo.py` refreshes it.
- `assets/my-map.js` runs the visited districts map. Choices stay in the visitor's browser.
