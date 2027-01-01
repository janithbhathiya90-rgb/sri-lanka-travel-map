/* Stay22: hotel prices and affiliate links (tools/hotel_blocks.py). Two jobs:
   1. Shows Stay22's hotel map in every .s22map box, when the visitor gets near it.
   2. Loads Stay22's own script, after the page. It adds hotel links to the text and turns links to booking sites into affiliate links.
   In the EEA, UK and Switzerland the map waits for a tap, and the script waits until the visitor accepts ads cookies in Google's
   consent message, like our Google tags. Pages without that message don't load the script there. */
(function () {
  var me = document.currentScript, LMA = me.getAttribute("data-lma"), loaded = false;

  function script() {
    if (loaded) return;
    loaded = true;
    window.Stay22 = window.Stay22 || {};
    /* nova: Stay22 can open a hotel search in a new tab when somebody taps anywhere on the page. Off on every device:
       visitors didn't ask for it, and AdSense does not allow pop-ups that get in the way. Stay22 adds its own settings to this list, never removes from it. */
    window.Stay22.params = { lmaID: LMA, nova: { disabledDevices: ["desktop", "tablet", "mobile"] } };
    function add() { var s = document.createElement("script"); s.async = true; s.src = "https://lma.stay22.com/letmeallez.js"; document.head.appendChild(s); }
    if (document.readyState === "complete") add(); else addEventListener("load", add);
  }

  /* The same rule as assets/hotjar.js: the time zone stands in for the country, and unknown counts as Europe. */
  function inEurope() {
    try {
      var tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      return !tz || /^(Europe\/|Arctic\/|Atlantic\/(Azores|Canary|Faeroe|Faroe|Jan_Mayen|Madeira|Reykjavik)$|Asia\/(Nicosia|Famagusta)$|Africa\/Ceuta$|(CET|EET|MET|WET|GB|Eire|Iceland|Poland|Portugal)$)/.test(tz);
    } catch (_) { return true; }
  }

  function show(box) {
    if (box.querySelector("iframe")) return;
    var f = document.createElement("iframe");
    f.src = box.getAttribute("data-src"); f.title = box.getAttribute("data-title");
    box.textContent = ""; box.appendChild(f); box.classList.add("on");
    (window.dataLayer = window.dataLayer || []).push({ event: "hotel_map_shown", page: location.pathname });
  }
  var europe = inEurope();
  [].forEach.call(document.querySelectorAll(".s22map"), function (box) {
    box.querySelector("a").addEventListener("click", function (ev) { ev.preventDefault(); ev.stopImmediatePropagation(); show(box); });
    if (europe || !("IntersectionObserver" in window)) return;
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); show(box); } }, { rootMargin: "300px" });
    io.observe(box);
  });

  if (!LMA) return;
  if (!europe) return script();
  var fc = window.googlefc = window.googlefc || {};
  fc.callbackQueue = fc.callbackQueue || [];
  function check() {
    var st = fc.ConsentModePurposeStatusEnum || {}, v = fc.getGoogleConsentModeValues().adStoragePurposeConsentStatus;
    if (v === (st.GRANTED || 1) || v === (st.NOT_APPLICABLE || 3)) script();
  }
  fc.callbackQueue.push({ CONSENT_MODE_DATA_READY: check });
  fc.callbackQueue.push({ CONSENT_DATA_READY: check });
})();
