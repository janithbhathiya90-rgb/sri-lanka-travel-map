/* Hotjar (by Contentsquare): heatmaps and session recordings. Loaded on every public page.
   Outside Europe it loads straight away. In the EEA, UK and Switzerland it waits until the visitor
   accepts in Google's consent message, the same rule our Google tags follow (Consent Mode v2). */
(function () {
  var SRC = "https://t.contentsquare.net/uxa/998331281bf80.js", loaded = false;

  function load() {
    if (loaded) return;
    loaded = true;
    var s = document.createElement("script");
    s.defer = true; s.src = SRC;
    /* After the page itself has loaded, so it never slows the first view */
    if (document.readyState === "complete") document.head.appendChild(s);
    else addEventListener("load", function () { document.head.appendChild(s); });
  }

  /* The site is static, so the device's time zone stands in for the country. Unknown counts as Europe. */
  function inEurope() {
    try {
      var tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      return !tz || /^(Europe\/|Arctic\/|Atlantic\/(Azores|Canary|Faeroe|Faroe|Jan_Mayen|Madeira|Reykjavik)$|Asia\/(Nicosia|Famagusta)$|Africa\/Ceuta$|(CET|EET|MET|WET|GB|Eire|Iceland|Poland|Portugal)$)/.test(tz);
    } catch (_) { return true; }
  }

  if (!inEurope()) return load();

  /* Pages without Google's consent message (legal pages, 404) never run this, so Hotjar stays off there. */
  var fc = window.googlefc = window.googlefc || {};
  fc.callbackQueue = fc.callbackQueue || [];
  function check() {
    var st = fc.ConsentModePurposeStatusEnum || {}, v = fc.getGoogleConsentModeValues().analyticsStoragePurposeConsentStatus;
    if (v === (st.GRANTED || 1) || v === (st.NOT_APPLICABLE || 3)) load();
    else if (loaded && v === (st.DENIED || 2)) (window._uxa = window._uxa || []).push(["optout"]);
  }
  fc.callbackQueue.push({ CONSENT_MODE_DATA_READY: check });
  /* Runs again when the visitor changes their choice through "Cookie settings". */
  fc.callbackQueue.push({ CONSENT_DATA_READY: check });
})();
