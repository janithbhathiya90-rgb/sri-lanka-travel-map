/* Sri Lanka Travel Map service worker.
   - App shell is precached so the map app opens offline and in store wrappers (TWA / Capacitor).
   - Pages: network first; the cached copy if the network fails or takes over 2.5 seconds; then offline.html.
   - Same-origin files (places.json, scripts, css, icons, photos): serve cached, refresh in the background.
   - Map style, fonts and map tiles: cached as you browse (capped), so areas you viewed work offline.
   - Supabase (accounts, posts) and analytics are never cached. */
/* Saved copies are matched by full address, so every css and js link carries ?v=<hash of the file>. tools/build_pages.py writes
   the versions here and in every page: run it after changing any css or js, or returning visitors see the old one first. */
const VERSION = "v43";
const SHELL = "lm-shell-" + VERSION, PAGES = "lm-pages-" + VERSION, TILES = "lm-tiles-" + VERSION, MEDIA = "lm-media-" + VERSION;
const KEEP = [SHELL, PAGES, TILES, MEDIA];
const PRECACHE = [
  "./", "index.html", "offline.html", "manifest.webmanifest", "places.json",
  "maplibre-gl.js", "maplibre-gl.css", "assets/fonts/lato-400.woff2", "assets/fonts/lato-700.woff2", "supabase.js?v=54aa9c3d", "social.js?v=f7ee9403", "trips.js?v=7d9bfd51", "assistant.js?v=3684f2db", "assistant-core.js?v=25d1d76b", "assistant-data.json", "services.js?v=423e3eac", "assets/weather.js?v=5d7b116a", "map-weather.js?v=f10b4751", "pwa.js?v=9ebefa8e", "assets/site.css?v=88e3781b",
  "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "icons/favicon-32.png", "icons/icon.svg", "icons/assistant.svg", "map-style.json", "map-style-app.json"
];
const LIMITS = { [PAGES]: 80, [TILES]: 2500, [MEDIA]: 300 };
const TILE_HOSTS = ["tiles.openfreemap.org", "fonts.googleapis.com", "fonts.gstatic.com"];
const MEDIA_HOSTS = ["upload.wikimedia.org"];

/* no-cache: ask whether each file changed, instead of downloading again what the page has just loaded. */
self.addEventListener("install", e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(PRECACHE.map(u => new Request(u, { cache: "no-cache" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith("lm-") && !KEEP.includes(k)) await caches.delete(k);
    if (self.registration.navigationPreload) await self.registration.navigationPreload.enable();
    await self.clients.claim();
  })());
});

async function trim(name) {
  const max = LIMITS[name]; if (!max) return;
  const c = await caches.open(name), keys = await c.keys();
  for (let i = 0; i < keys.length - max; i++) await c.delete(keys[i]);
}

async function put(name, req, res) {
  /* Opaque (no-CORS) responses are skipped: browsers count each one as several MB of storage. */
  if (!res || !res.ok) return;
  const c = await caches.open(name);
  await c.put(req, res);
  trim(name);
}

const SLOW = 2500;   /* ms to wait for the network before showing a saved copy of a page */

async function page(e) {
  const req = e.request;
  const net = (async () => {
    const res = (await e.preloadResponse) || await fetch(req);
    if (res.ok) e.waitUntil(put(PAGES, req, res.clone()));
    return res;
  })();
  e.waitUntil(net.catch(() => null));   /* a slow answer still updates the saved copy */
  try {
    const first = await Promise.race([net, new Promise(ok => setTimeout(ok, SLOW))]);
    if (first) return first;
    return (await (await caches.open(PAGES)).match(req, { ignoreSearch: true })) || await net;
  } catch (_) {
    return (await caches.match(req, { ignoreSearch: true })) ||
      (/^\/(index\.html)?$/.test(new URL(req.url).pathname) ? await caches.match("index.html") : null) ||
      await caches.match("offline.html");
  }
}

async function staleWhileRevalidate(e, name) {
  const req = e.request;
  const hit = await caches.match(req);
  const net = fetch(req).then(res => { e.waitUntil(put(name, req, res.clone())); return res; }).catch(() => null);
  if (hit) { e.waitUntil(net); return hit; }
  /* offline: any saved version of the file beats none */
  return (await net) || (await caches.match(req, { ignoreSearch: true })) || new Response("", { status: 504, statusText: "Offline" });
}

async function cacheFirst(e, name) {
  const hit = await caches.match(e.request);
  if (hit) return hit;
  try { const res = await fetch(e.request); e.waitUntil(put(name, e.request, res.clone())); return res; }
  catch (_) { return new Response("", { status: 504, statusText: "Offline" }); }
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (req.mode === "navigate" && url.origin === location.origin) return e.respondWith(page(e));
  if (url.origin === location.origin) {
    if (url.pathname.endsWith("sw.js")) return;
    if (url.pathname.startsWith("/forecast/")) return;   /* weather must be fresh */
    if (/^\/img\/(t\/)?\w+\.\w+$/.test(url.pathname)) return e.respondWith(cacheFirst(e, MEDIA));   /* a new photo gets a new name, so these never change */
    const name = /\.(jpe?g|png|webp|gif|avif)$/i.test(url.pathname) && !url.pathname.includes("/icons/") ? MEDIA : SHELL;
    return e.respondWith(staleWhileRevalidate(e, name));
  }
  if (TILE_HOSTS.includes(url.hostname)) {
    /* Tiles and font files never change at a given URL; the style JSON does, so refresh it. */
    return e.respondWith(/\.(pbf|mvt|png|woff2?|ttf)$/.test(url.pathname) || url.hostname === "fonts.gstatic.com" ? cacheFirst(e, TILES) : staleWhileRevalidate(e, TILES));
  }
  if (MEDIA_HOSTS.includes(url.hostname)) return e.respondWith(cacheFirst(e, MEDIA));
  /* Everything else (Supabase, Google Tag Manager, analytics) goes straight to the network. */
});

self.addEventListener("message", e => { if (e.data === "skipWaiting") self.skipWaiting(); });
