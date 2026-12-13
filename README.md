# Sri Lanka travel map

An interactive map of 396 travel spots across Sri Lanka: waterfalls, beaches, hikes, camping, lakes, caves, wildlife, water sports, heritage and hill country.

- Street map: [OpenFreeMap](https://openfreemap.org) (free, no API key), rendered with MapLibre GL JS.
- Place data: `places.json` (built from OpenStreetMap and Wikidata, plus hand-written descriptions). Places marked `needs_check` have approximate details.
- Photos: Wikimedia Commons (free licences), with author and licence credited on each card and place page. See tools/photos/ for how they are found.

Static site, no build step. Served with GitHub Pages.

## Installable app (PWA) and store builds

- `manifest.webmanifest`, `sw.js` (offline cache) and `pwa.js` (registers the worker, adds "Install the app" to the menu) make the site installable on Android and iOS.
- `offline.html` is shown for pages that were never opened while online.
- `store/` holds the App Store (1024 px) and Google Play (512 px) icons. Bump `VERSION` in `sw.js` when you change the precache list.
