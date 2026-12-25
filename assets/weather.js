/* Live 5-day forecast on weather/*.html. Data: MET Norway Locationforecast 2.0 (CC BY 4.0), one plain request per town,
   kept in the browser until the Expires time MET sends (their terms ask for this). Low-traffic use only: if these pages
   grow to thousands of visits a day, move the request behind a small caching proxy. */
(function () {
  "use strict";
  var TZ = 5.5 * 3600e3, H = 3600e3, DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
    MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function key(t) { return new Date(t + TZ).toISOString().slice(0, 10); }
  function hour(t) { return new Date(t + TZ).getUTCHours(); }

  /* Raw timeseries -> one summary per Sri Lankan day. Rain in mm for morning (6 to 12), afternoon (12 to 18), evening and night. */
  function summarise(json, now) {
    var ts = json.properties.timeseries, days = {}, order = [];
    ts.forEach(function (x, i) {
      var t = Date.parse(x.time), d = x.data, next = ts[i + 1] ? Date.parse(ts[i + 1].time) : t + 6 * H;
      var span = d.next_1_hours && next - t <= H ? 1 : 6, block = span === 1 ? d.next_1_hours : d.next_6_hours;
      if (!block) return;
      var mid = t + span * H / 2, k = key(mid), h = hour(mid), D = days[k];
      if (!D) { D = days[k] = { k: k, hi: -99, lo: 99, rain: [0, 0, 0, 0], has: [0, 0, 0, 0], cloud: [], thunder: false, wind: 0 }; order.push(k); }
      var part = h < 6 ? 3 : h < 12 ? 0 : h < 18 ? 1 : 2, now_ = d.instant.details, six = span === 6 && block.details || {};
      D.rain[part] += block.details && block.details.precipitation_amount || 0; D.has[part] += span;
      [now_.air_temperature, six.air_temperature_max, six.air_temperature_min].forEach(function (v) {
        if (typeof v === "number") { D.hi = Math.max(D.hi, v); D.lo = Math.min(D.lo, v); }
      });
      if (part < 2 && typeof now_.cloud_area_fraction === "number") D.cloud.push(now_.cloud_area_fraction);
      if (part < 3 && /thunder/.test(block.summary && block.summary.symbol_code || "")) D.thunder = true;
      D.wind = Math.max(D.wind, now_.wind_speed || 0);
    });
    var today = key(now), late = hour(now) >= 17;
    return order.filter(function (k) { return k >= today; }).map(function (k) {
      var D = days[k]; D.today = k === today; D.over = D.today && late; return D;
    }).filter(function (D) { return D.has[1] >= 1 || D.today; }).slice(0, 5);
  }

  /* kind: dry (go outside), am (dry until noon), pm (drier after noon), wet */
  function verdict(D) {
    var a = D.rain[0], p = D.rain[1], e = D.rain[2], sum = a + p + e, cloud = D.cloud.length ? D.cloud.reduce(function (x, y) { return x + y; }, 0) / D.cloud.length : 60, r = {};
    if (D.over || !D.has[0] && !D.has[1]) r = e >= 1 ? { kind: "wet", icon: "rain", text: "Rain this evening" } : { kind: "dry", icon: cloud > 75 ? "cloud" : "part", text: "Mostly dry evening" };
    else if (!D.has[0]) r = p >= 1 ? { kind: "wet", icon: "rain", text: p >= 10 ? "Heavy rain this afternoon" : "Showers this afternoon" } : { kind: "dry", icon: "", text: "Dry afternoon" };
    else if (a < 1 && p < 1) r = { kind: "dry", icon: "", text: e >= 1 ? "Dry day, rain in the evening" : "Mostly dry" };
    else if (a < 1) r = { kind: "am", icon: "shower", text: "Dry morning, rain after noon" };
    else if (p < 1) r = { kind: "pm", icon: "shower", text: "Wet morning, drier afternoon" };
    else r = { kind: "wet", icon: "rain", text: a + p >= 15 ? "Rainy day" : "Showers on and off" };
    if (!r.icon) r.icon = cloud < 35 ? "sun" : cloud < 80 ? "part" : "cloud";
    if (D.thunder) { r.icon = "storm"; r.text += ", chance of thunder"; }
    r.mm = sum; r.heavy = sum + D.rain[3] >= 50; return r;
  }

  var SUN = '<circle cx="24" cy="24" r="9" fill="#ff9f43"/><path d="M24 5v6M24 37v6M5 24h6M37 24h6M10.6 10.6l4.2 4.2M33.2 33.2l4.2 4.2M10.6 37.400l4.2-4.2M33.2 14.800l4.2-4.2" stroke="#ff9f43" stroke-width="3" stroke-linecap="round"/>',
    CLOUD = '<path d="M14 33a8 8 0 0 1-.6-16A11 11 0 0 1 34.5 19 7.2 7.2 0 0 1 35 33z" fill="#8fa9b3"/>',
    PEEK = '<circle cx="33" cy="15" r="8" fill="#ff9f43"/>', DROPS = '<path d="M16 37l-2 5M24.5 37l-2 5M33 37l-2 5" stroke="#1f7fd6" stroke-width="3" stroke-linecap="round"/>',
    BOLT = '<path d="M25 30l-6 9h5l-2 7 8-10h-5l3-6z" fill="#e08a12"/>',
    ART = { sun: SUN, part: PEEK + CLOUD, cloud: CLOUD, shower: PEEK + CLOUD + DROPS, rain: CLOUD + DROPS, storm: CLOUD + BOLT };
  function icon(k) { return '<svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">' + ART[k] + "</svg>"; }
  function mm(v) { return v < 0.5 ? "No rain" : v < 1 ? "Under 1 mm" : Math.round(v) + " mm rain"; }
  function name(D, i) {
    if (D.today) return "Today";
    var d = new Date(D.k + "T00:00:00Z"); return DAYS[d.getUTCDay()] + " " + d.getUTCDate() + " " + MON[d.getUTCMonth()];
  }

  function load(lat, lon, alt) {
    var k = "lmw:" + lat + "," + lon, saved = null, now = Date.now();
    try { saved = JSON.parse(localStorage.getItem(k)); } catch (_) {}
    if (saved && saved.exp > now) return Promise.resolve(saved);
    return fetch("https://api.met.no/weatherapi/locationforecast/2.0/complete?lat=" + lat + "&lon=" + lon + "&altitude=" + alt, { credentials: "omit" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      var exp = Date.parse(r.headers.get("Expires")) || 0;
      return r.json().then(function (j) {
        /* keep only what summarise() reads, for 6 days */
        var out = { exp: Math.max(exp, now + 30 * 60e3), at: now, up: j.properties.meta && j.properties.meta.updated_at, j: { properties: { timeseries: j.properties.timeseries.filter(function (x) { return Date.parse(x.time) < now + 6.5 * 24 * H; }).map(function (x) {
          var i = x.data.instant.details, a = x.data.next_1_hours, b = x.data.next_6_hours;
          function s(n) { return n && { summary: { symbol_code: n.summary && n.summary.symbol_code }, details: n.details && { precipitation_amount: n.details.precipitation_amount, air_temperature_max: n.details.air_temperature_max, air_temperature_min: n.details.air_temperature_min } }; }
          return { time: x.time, data: { instant: { details: { air_temperature: i.air_temperature, cloud_area_fraction: i.cloud_area_fraction, wind_speed: i.wind_speed } }, next_1_hours: s(a), next_6_hours: s(b) } };
        }) } } };
        try { localStorage.setItem(k, JSON.stringify(out)); } catch (_) {}
        return out;
      });
    }).catch(function (e) {
      if (saved && now - saved.at < 12 * H) return saved; /* a forecast from earlier today beats none */
      throw e;
    });
  }

  function links(list) { return list.map(function (p) { return '<a href="' + p[1] + '">' + p[0] + "</a>"; }).join(", "); }
  function town(box) {
    var o = JSON.parse(box.getAttribute("data-w"));
    load(o.lat, o.lon, o.alt).then(function (s) {
      var days = summarise(s.j, Date.now()); if (!days.length) throw new Error("empty");
      var html = '<ol class="wdays">' + days.map(function (D, i) {
        var v = verdict(D);
        return "<li><b>" + name(D, i) + "</b>" + icon(v.icon) + '<span class="wt"><strong>' + Math.round(D.hi) + "°</strong> " + Math.round(D.lo) + '°</span><span class="wv">' + v.text + "</span><small>" + mm(v.mm) + "</small></li>";
      }).join("") + "</ol>";
      var pick = days[0].over && days[1] ? days[1] : days[0], v = verdict(pick), when = pick.today ? "today" : "tomorrow", tip;
      if (v.kind === "dry") tip = "<p>" + o.dryTip + "</p><p><b>Try:</b> " + links(o.dry.slice(0, 4)) + ".</p>";
      else if (v.kind === "wet") tip = "<p>" + o.rainTip + "</p><p><b>Try:</b> " + links(o.rain.slice(0, 4)) + ".</p>";
      else tip = "<p><b>" + (v.kind === "am" ? "Morning, while it is dry" : "Morning, during the rain") + ":</b> " + links((v.kind === "am" ? o.dry : o.rain).slice(0, 3)) + ".</p><p><b>" + (v.kind === "am" ? "Afternoon, when rain is likely" : "Afternoon, once it clears") + ":</b> " + links((v.kind === "am" ? o.rain : o.dry).slice(0, 3)) + ".</p>";
      if (v.heavy) tip = '<p class="note"><b>Heavy rain expected.</b> Avoid waterfalls, rivers and hill trails, and check the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a> for warnings before you travel.</p>' + tip;
      box.innerHTML = html + '<div class="wgood"><h2>Good for ' + when + " in " + o.town + '<small> ' + v.text.toLowerCase() + "</small></h2>" + tip + "</div>";
      (window.dataLayer = window.dataLayer || []).push({ event: "weather_shown", weather_town: o.town });
    }).catch(function () {
      box.innerHTML = '<p class="note">The live forecast could not load just now. Check your connection and reload, or see the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a>. The usual weather for each month is below.</p>';
      (window.dataLayer = window.dataLayer || []).push({ event: "weather_failed", weather_town: o.town });
    });
  }
  function mini(el) {
    var o = JSON.parse(el.getAttribute("data-wm"));
    load(o.lat, o.lon, o.alt).then(function (s) {
      var days = summarise(s.j, Date.now()), D = days[0]; if (!D) return;
      var v = verdict(D); el.innerHTML = icon(v.icon) + "<span><strong>" + Math.round(D.hi) + "°</strong> " + Math.round(D.lo) + "°<br>" + v.text + "</span>";
    }).catch(function () { el.textContent = "Open for the month by month weather"; });
  }
  window.LMWeather = { summarise: summarise, verdict: verdict };
  [].forEach.call(document.querySelectorAll("[data-w]"), town);
  [].forEach.call(document.querySelectorAll("[data-wm]"), mini);
})();
