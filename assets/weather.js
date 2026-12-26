/* Live weather: conditions this hour and a 5-day forecast, on weather/, the town guides and the district pages. Data: MET Norway Locationforecast 2.0 (CC BY 4.0), one plain request per town
   when the copy on this site (forecast/) is missing or old,
   only for towns on screen, at most 4 at a time,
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

  /* The hour we are in now. MET's figures are model estimates for the hour, not a thermometer reading, and the pages say so. */
  function current(json, now) {
    var ts = json.properties.timeseries, x = null, i;
    for (i = 0; i < ts.length && Date.parse(ts[i].time) <= now; i++) x = ts[i];
    x = x || ts[0]; if (!x || now - Date.parse(x.time) > 6 * H) return null;
    var d = x.data.instant.details, b = x.data.next_1_hours || x.data.next_6_hours || {}, c = b.summary && b.summary.symbol_code || "", one = !!x.data.next_1_hours;
    var night = /_night/.test(c) || hour(now) < 6 || hour(now) >= 18, r = { temp: d.air_temperature, wind: (d.wind_speed || 0) * 3.6, hum: d.relative_humidity, mm: one && b.details ? b.details.precipitation_amount || 0 : null, hour: hour(Date.parse(x.time)) };
    var k = c.replace(/_.*/, "");
    if (/thunder/.test(k)) { r.icon = "storm"; r.text = "Thunderstorms"; }
    else if (/rain|sleet|snow/.test(k)) { /* worded by the amount: MET calls 1 mm an hour heavy, which is a light shower here */
      r.icon = "rain"; r.text = r.mm === null ? "Rain" : r.mm < 1 ? "Light rain" : r.mm < 7 ? "Rain" : "Heavy rain";
    }
    else if (k === "fog") { r.icon = "cloud"; r.text = "Mist or fog"; }
    else if (k === "clearsky") { r.icon = night ? "moon" : "sun"; r.text = night ? "Clear" : "Sunny"; }
    else if (k === "fair") { r.icon = night ? "moon" : "sun"; r.text = night ? "Mostly clear" : "Mostly sunny"; }
    else if (k === "partlycloudy") { r.icon = night ? "cloud" : "part"; r.text = "Partly cloudy"; }
    else { r.icon = "cloud"; r.text = "Cloudy"; }
    return r;
  }
  function clock(h) { return (h % 12 || 12) + (h < 12 ? " am" : " pm"); }

  var SUN = '<circle cx="24" cy="24" r="9" fill="#f5a623"/><path d="M24 5v6M24 37v6M5 24h6M37 24h6M10.6 10.6l4.2 4.2M33.2 33.2l4.2 4.2M10.6 37.400l4.2-4.2M33.2 14.800l4.2-4.2" stroke="#f5a623" stroke-width="3" stroke-linecap="round"/>',
    CLOUD = '<path d="M14 33a8 8 0 0 1-.6-16A11 11 0 0 1 34.5 19 7.2 7.2 0 0 1 35 33z" fill="#8fa9b3"/>',
    PEEK = '<circle cx="33" cy="15" r="8" fill="#f5a623"/>', DROPS = '<path d="M16 37l-2 5M24.5 37l-2 5M33 37l-2 5" stroke="#1f7fd6" stroke-width="3" stroke-linecap="round"/>',
    BOLT = '<path d="M25 30l-6 9h5l-2 7 8-10h-5l3-6z" fill="#e08a12"/>',
    MOON = '<path d="M31 33A15 15 0 0 1 20 9a16 16 0 1 0 19 21 15 15 0 0 1-8 3z" fill="#8fa9b3"/>',
    ART = { sun: SUN, moon: MOON, part: PEEK + CLOUD, cloud: CLOUD, shower: PEEK + CLOUD + DROPS, rain: CLOUD + DROPS, storm: CLOUD + BOLT };
  function icon(k) { return '<svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">' + ART[k] + "</svg>"; }
  function mm(v) { return v < 0.5 ? "No rain" : v < 1 ? "Under 1 mm" : Math.round(v) + " mm rain"; }
  function name(D, i) {
    if (D.today) return "Today";
    var d = new Date(D.k + "T00:00:00Z"); return DAYS[d.getUTCDay()] + " " + d.getUTCDate() + " " + MON[d.getUTCMonth()];
  }

  var running = 0, queue = [], flying = {};
  function slot(job) { return new Promise(function (ok, no) { queue.push(function () { running++; job().then(ok, no).then(function () { running--; pump(); }); }); pump(); }); }
  function pump() { while (running < 4 && queue.length) queue.shift()(); }
  function load(lat, lon, alt) {
    var k = lat + "," + lon;
    return flying[k] || (flying[k] = get(lat, lon, alt).then(function (s) { delete flying[k]; return s; }, function (e) { delete flying[k]; throw e; }));
  }
  function get(lat, lon, alt) {
    var k = "lmw2:" + lat + "," + lon, saved = null, now = Date.now();
    try { saved = JSON.parse(localStorage.getItem(k)); } catch (_) {}
    if (saved && saved.exp > now) return Promise.resolve(saved);
    return ours(lat, lon, now).then(function (o) { return o || direct(lat, lon, alt, k, saved, now); });
  }
  /* The copy saved on this site every few hours (tools/fetch_forecast.py); null when it is missing or old. */
  var HOME = ((document.currentScript || {}).src || "").replace(/assets\/weather\.js.*$/, "") || "/";
  function ours(lat, lon, now) {
    return fetch(HOME + "forecast/" + lat + "_" + lon + ".json").then(function (r) { return r.ok ? r.json() : null; }).then(function (f) {
      if (!f || now - f.at * 1000 > 9 * H) return null;
      return { exp: 0, at: f.at * 1000, up: f.up, j: { properties: { timeseries: f.rows.map(function (r) {
        function b(s, mm, hi, lo) { return s || mm !== null ? { summary: { symbol_code: s }, details: { precipitation_amount: mm, air_temperature_max: hi, air_temperature_min: lo } } : undefined; }
        return { time: new Date(r[0] * H).toISOString(), data: { instant: { details: { air_temperature: r[1], cloud_area_fraction: r[2], wind_speed: r[3], relative_humidity: r[4] } }, next_1_hours: b(r[5], r[6]), next_6_hours: b(r[7], r[8], r[9], r[10]) } };
      }) } } };
    }).catch(function () { return null; });
  }
  function direct(lat, lon, alt, k, saved, now) {
    return slot(function () { return fetch("https://api.met.no/weatherapi/locationforecast/2.0/complete?lat=" + lat + "&lon=" + lon + (alt ? "&altitude=" + alt : ""), { credentials: "omit" }); }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      var exp = Date.parse(r.headers.get("Expires")) || 0;
      return r.json().then(function (j) {
        /* keep only what summarise() reads, for 6 days */
        var out = { exp: Math.max(exp, now + 30 * 60e3), at: now, up: j.properties.meta && j.properties.meta.updated_at, j: { properties: { timeseries: j.properties.timeseries.filter(function (x) { return Date.parse(x.time) < now + 6.5 * 24 * H; }).map(function (x) {
          var i = x.data.instant.details, a = x.data.next_1_hours, b = a && x.time.slice(11, 13) % 6 ? null : x.data.next_6_hours;
          function s(n) { return n && { summary: { symbol_code: n.summary && n.summary.symbol_code }, details: n.details && { precipitation_amount: n.details.precipitation_amount, air_temperature_max: n.details.air_temperature_max, air_temperature_min: n.details.air_temperature_min } }; }
          return { time: x.time, data: { instant: { details: { air_temperature: i.air_temperature, cloud_area_fraction: i.cloud_area_fraction, wind_speed: i.wind_speed, relative_humidity: i.relative_humidity } }, next_1_hours: s(a), next_6_hours: s(b) } };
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
  function track(ev, name) { (window.dataLayer = window.dataLayer || []).push({ event: ev, weather_town: name }); }
  function strip(s, name) {
    var c = current(s.j, Date.now()); if (!c) return "";
    return '<div class="wnow">' + icon(c.icon) + '<p><b>Now in ' + name + '</b><span class="wbig">' + Math.round(c.temp) + "°C</span> " + c.text + "</p><dl>" +
      (c.mm === null ? "" : "<div><dt>Rain This Hour</dt><dd>" + (c.mm < 0.1 ? "None" : (Math.round(c.mm * 10) / 10) + " mm") + "</dd></div>") +
      "<div><dt>Wind</dt><dd>" + Math.round(c.wind) + " km/h</dd></div>" + (c.hum ? "<div><dt>Humidity</dt><dd>" + Math.round(c.hum) + "%</dd></div>" : "") +
      "</dl><small>Estimate for " + clock(c.hour) + ", Sri Lanka time. Updates every hour.</small></div>";
  }
  function week(days) {
    return '<ol class="wdays">' + days.map(function (D, i) {
      var v = verdict(D);
      return "<li><b>" + name(D, i) + "</b>" + icon(v.icon) + '<span class="wt"><strong>' + Math.round(D.hi) + "°</strong> " + Math.round(D.lo) + '°</span><span class="wv">' + v.text + "</span><small>" + mm(v.mm) + "</small></li>";
    }).join("") + "</ol>";
  }
  var HEAVY = '<p class="note"><b>Heavy rain expected.</b> Avoid waterfalls, rivers and hill trails, and check the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a> for warnings before you travel.</p>';
  function tips(o, days) {
    var pick = days[0].over && days[1] ? days[1] : days[0], v = verdict(pick), when = pick.today ? "today" : "tomorrow", tip;
    if (!o.dry) return v.heavy ? HEAVY : "";
    if (v.kind === "dry") tip = "<p>" + o.dryTip + "</p><p><b>Try:</b> " + links(o.dry.slice(0, 4)) + ".</p>";
    else if (v.kind === "wet") tip = "<p>" + o.rainTip + "</p><p><b>Try:</b> " + links(o.rain.slice(0, 4)) + ".</p>";
    else tip = "<p><b>" + (v.kind === "am" ? "Morning, while it is dry" : "Morning, during the rain") + ":</b> " + links((v.kind === "am" ? o.dry : o.rain).slice(0, 3)) + ".</p><p><b>" + (v.kind === "am" ? "Afternoon, when rain is likely" : "Afternoon, once it clears") + ":</b> " + links((v.kind === "am" ? o.rain : o.dry).slice(0, 3)) + ".</p>";
    return '<div class="wgood"><h2>Good for ' + when + " in " + o.town + "<small> " + v.text.toLowerCase() + "</small></h2>" + (v.heavy ? HEAVY : "") + tip + "</div>";
  }

  /* data-w: current conditions and five days, plus ideas for the day when the page gives places. */
  function town(box) {
    var o = JSON.parse(box.getAttribute("data-w")), first = !box.lmDone;
    return load(o.lat, o.lon, o.alt).then(function (s) {
      var days = summarise(s.j, Date.now()); if (!days.length) throw new Error("empty");
      if (JSON.parse(box.getAttribute("data-w")).town !== o.town) return; /* another town was picked meanwhile */
      box.style.minHeight = ""; box.innerHTML = strip(s, o.town) + week(days) + tips(o, days);
      box.lmDone = true; if (first) track("weather_shown", o.town);
    }).catch(function () {
      if (box.lmDone) return; /* a failed refresh keeps what is there */
      /* search engines also land here: MET's robots.txt keeps them away from the forecast, so point to what the page does have */
      box.style.minHeight = 0;
      box.innerHTML = '<p class="note">The live forecast for ' + o.town + " is not available right now. " + (document.getElementById("wusual") ? "The usual weather for every month is below. " : "") + 'For official forecasts, see the <a href="https://meteo.gov.lk/" rel="noopener">Department of Meteorology</a>.</p>';
      track("weather_failed", o.town);
    });
  }
  /* data-wn: one line at the top of a town guide */
  function line(el) {
    var o = JSON.parse(el.getAttribute("data-wn"));
    return load(o.lat, o.lon, o.alt).then(function (s) {
      var c = current(s.j, Date.now()); if (!c) throw new Error("old");
      el.innerHTML = icon(c.icon) + "<span><b>Now in " + o.town + (o.near ? " (" + o.near + ")" : "") + ": " + Math.round(c.temp) + "°C, " + c.text.toLowerCase() + "</b> 5-Day Forecast</span>"; el.lmDone = true;
    }).catch(function () { if (!el.lmDone) el.textContent = "Weather in " + o.town; });
  }
  /* data-wm: a town on the weather list */
  function mini(el) {
    var o = JSON.parse(el.getAttribute("data-wm"));
    return load(o.lat, o.lon, o.alt).then(function (s) {
      var c = current(s.j, Date.now()), D = summarise(s.j, Date.now())[0]; if (!c || !D) throw new Error("old");
      el.innerHTML = icon(c.icon) + "<span><strong>" + Math.round(c.temp) + "°</strong> " + c.text + "<br>" + (D.over ? verdict(D).text : "Today: " + verdict(D).text.toLowerCase()) + "</span>"; el.lmDone = true;
    }).catch(function () { if (!el.lmDone) el.textContent = "5-Day Forecast"; });
  }

  window.LMWeather = { summarise: summarise, verdict: verdict, current: current, load: load, icon: icon };
  try { Object.keys(localStorage).forEach(function (k) { if (k.indexOf("lmw:") === 0) localStorage.removeItem(k); }); } catch (_) {}
  var shown = [];
  function start(el, fn) { shown.push(function () { fn(el); }); fn(el); }
  var io = window.IntersectionObserver && new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { io.unobserve(x.target); start(x.target, x.target.lmFn); } }); }, { rootMargin: "200px" });
  [["data-w", town], ["data-wn", line], ["data-wm", mini]].forEach(function (t) {
    [].forEach.call(document.querySelectorAll("[" + t[0] + "]"), function (el) { el.lmFn = t[1]; if (io) io.observe(el); else start(el, t[1]); });
  });
  /* Keep an open page current: redraw every 10 minutes, which asks MET again only after the saved copy expires. */
  function again() { if (!document.hidden) shown.forEach(function (f) { f(); }); }
  setInterval(again, 10 * 60e3);
  document.addEventListener("visibilitychange", again);

  /* weather/#ella opens that town's forecast above the list */
  var panel = document.getElementById("wpanel");
  function open(ev) {
    var a = panel && location.hash.length > 1 && document.querySelector('.wtown[href="#' + location.hash.slice(1).replace(/[^a-z-]/g, "") + '"]'); if (!a) return;
    var o = JSON.parse(a.querySelector("[data-wm]").getAttribute("data-wm")), g = a.getAttribute("data-guide"), box = panel.querySelector(".wbox");
    o.town = a.querySelector("b").textContent; panel.hidden = false;
    panel.querySelector("h2").textContent = o.town + " weather now";
    panel.querySelector(".wguide").innerHTML = g ? '<a class="btn" href="' + g + '">Places to Visit Near ' + o.town + "</a>" : "";
    if (!box.lmOn) { box.lmOn = true; shown.push(function () { town(box); }); }
    box.lmDone = false; box.setAttribute("data-w", JSON.stringify(o)); box.innerHTML = '<p class="small" role="status">Loading the weather for ' + o.town + "...</p>"; town(box);
    panel.scrollIntoView({ block: "start" }); panel.querySelector("h2").focus({ preventScroll: true });
  }
  if (panel) { window.addEventListener("hashchange", open); open();
    panel.parentNode.addEventListener("click", function (ev) { var a = ev.target.closest && ev.target.closest('.wtown[href="' + location.hash + '"]'); if (a) open(); }); }
})();
