/* Installable app support: service worker, "Get the app" buttons, app-mode flags for CSS and analytics. */
(function () {
  var standalone = matchMedia("(display-mode: standalone)").matches || matchMedia("(display-mode: fullscreen)").matches || navigator.standalone === true || document.referrer.indexOf("android-app://") === 0;
  var root = document.documentElement;
  if (standalone) root.classList.add("app");
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({ event: "display_mode", display_mode: standalone ? (document.referrer.indexOf("android-app://") === 0 ? "twa" : "standalone") : "browser" });

  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    addEventListener("load", function () {
      /* A few seconds later, so saving the app for offline use doesn't compete with the first map tiles */
      setTimeout(function () { navigator.serviceWorker.register("sw.js").catch(function () {}); }, 4000);
    });
  }

  var deferred = null, refresh = null;
  var ua = navigator.userAgent;
  var ios = /iphone|ipad|ipod/i.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var android = /android/i.test(ua);
  /* Facebook, Instagram and similar open links in their own browser, which can't install apps. */
  var inApp = /FBAN|FBAV|FB_IAB|Instagram|Line\/|musical_ly|BytedanceWebview|Twitter|LinkedInApp|Snapchat|; wv\)/i.test(ua);
  function track(name, how) { window.dataLayer.push({ event: name, install_method: how }); }
  function flag(on) {
    root.classList.toggle("installed", on);
    try { on ? localStorage.setItem("lm_app", "1") : localStorage.removeItem("lm_app"); } catch (_) {}
  }
  /* Only trust the saved flag on Android/desktop Chromium: there the browser tells us when the app was removed. */
  try { if (localStorage.getItem("lm_app")) root.classList.add("installed"); } catch (_) {}
  addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; flag(false); if (refresh) refresh(); });
  addEventListener("appinstalled", function () {
    deferred = null; flag(true);
    window.dataLayer.push({ event: "app_installed" });
    var o = document.querySelector(".smodal.inst .sx"); if (o) o.click();
    if (window.LM && LM.toast) LM.toast("Installed. Look for LK Travel Map with your other apps.");
  });

  function nativePrompt() {
    var d = deferred; deferred = null; /* a prompt can only be used once */
    track("install_click", "prompt");
    d.prompt();
    d.userChoice.then(function (c) { track("install_choice", c && c.outcome); if (refresh) refresh(); });
  }

  var SHARE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2"/></svg>';
  function guide() {
    if (inApp) return ["copy", "This app's built-in browser can't install it. Open the site in " + (ios ? "Safari" : "Chrome") + " first.",
      ["Tap <b>Copy link</b> below", "Open <b>" + (ios ? "Safari" : "Chrome") + "</b> and paste the link", "Follow the steps shown there"]];
    if (deferred) return ["prompt", "Add it to your " + (android ? "phone" : "device") + " in one tap. It opens full screen, and places you've viewed still work with no signal.", []];
    if (ios) return ["ios", "iPhones only let you install a website from the Share menu. It takes three taps:",
      ["Tap <b>Share</b> " + SHARE + "<small>Can't see it? Tap the ••• button first.</small>", "Tap <b>Add to Home Screen</b><small>You may need to scroll down or tap View More.</small>", "Tap <b>Add</b><small>If you see Open as Web App, keep it on.</small>"]];
    if (android) return ["android", "Add it to your phone from the browser menu. It opens full screen, like any other app.",
      ["Open the <b>browser menu</b><small>Usually ⋮ or ☰ in a corner of the screen.</small>", "Tap <b>Install app</b> or <b>Add to Home screen</b>", "Tap <b>Install</b> or <b>Add</b>"]];
    if (/firefox/i.test(ua)) return ["copy", "Firefox on computers may not install web apps. Open the site in Chrome or Edge, or on your phone.", []];
    if (/safari/i.test(ua) && !/chrome|chromium|edg/i.test(ua)) return ["mac", "Add it to your Dock from Safari.", ["Open the <b>File</b> menu", "Choose <b>Add to Dock</b>", "Click <b>Add</b>"]];
    return ["desktop", "Install it from your browser, or open srilankatravelmap.com on your phone.",
      ["Look for the <b>install icon</b> at the right of the address bar<small>Or open the browser menu and look for Install.</small>", "Click <b>Install</b>"]];
  }

  function dialog() {
    if (document.querySelector(".smodal.inst")) return;
    var back = document.activeElement, w = document.createElement("div");
    w.className = "smodal inst"; w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true"); w.setAttribute("aria-labelledby", "insth");
    w.innerHTML = '<div><button class="sx" type="button" aria-label="Close">×</button><div class="ihd"><img src="icons/icon-192.png" alt="" width="60" height="60"><h2 id="insth">Get the Sri Lanka Travel Map App</h2></div><div class="ibd"></div></div>';
    var kind;
    refresh = function () {
      var g = guide(); kind = g[0];
      w.querySelector(".ibd").innerHTML = "<p>" + g[1] + "</p>" + (g[2].length ? "<ol>" + g[2].map(function (s, i) { return "<li><i>" + (i + 1) + "</i><span>" + s + "</span></li>"; }).join("") + "</ol>" : "") +
        '<button class="igo" type="button">' + (kind === "prompt" ? "Install now" : kind === "copy" ? "Copy link" : "Got it") + "</button>";
    };
    function close() {
      refresh = null; w.remove(); document.removeEventListener("keydown", key, true);
      if (back && back.isConnected && back.focus) back.focus({ preventScroll: true });
    }
    function key(e) {
      if (e.key === "Escape") { e.stopPropagation(); close(); }
      else if (e.key === "Tab") {
        e.stopPropagation(); e.preventDefault();
        var x = w.querySelector(".sx"), g = w.querySelector(".igo"); (document.activeElement === g ? x : g).focus();
      }
    }
    w.addEventListener("click", function (e) {
      if (e.target === w || e.target.closest(".sx")) return close();
      var b = e.target.closest(".igo"); if (!b) return;
      if (kind === "prompt" && deferred) return nativePrompt();
      if (kind !== "copy") return close();
      var url = "https://srilankatravelmap.com/?install", done = function () { b.textContent = "Link copied"; };
      var manual = function () { b.outerHTML = '<p style="user-select:all;-webkit-user-select:all;margin:0;color:var(--ink);font-weight:700">' + url + "</p>"; w.querySelector(".sx").focus(); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, manual); else manual();
    });
    refresh();
    document.addEventListener("keydown", key, true);
    document.body.appendChild(w);
    w.querySelector(".igo").focus({ preventScroll: true });
    track("install_help", kind);
  }
  if (!standalone && /[?&]install\b/.test(location.search)) {
    var q = location.search.replace(/([?&])install\b(=[^&]*)?&?/, "$1").replace(/[?&]$/, "");
    history.replaceState(history.state, "", location.pathname + q + location.hash);
    dialog();
  }

  /* Phone back button / back swipe closes the open menu, dialog or photo instead of leaving the page. */
  function overlay() { return document.querySelector(".slight") || document.querySelector(".smodal") || document.querySelector(".tview") || document.querySelector("#assistant.open") || document.querySelector("#drawer.open"); }
  function shut(o) {
    if (o.classList.contains("slight")) o.click();
    else if (o.classList.contains("smodal")) { var x = o.querySelector(".sx"); if (x) x.click(); }
    else if (o.classList.contains("tview")) o.querySelector(".tx").click();
    else if (o.id === "assistant") o.querySelector(".ax").click();
    else { var d = o.querySelector(".dx"); if (d) d.click(); }
  }
  var marked = null;
  function sync() {
    var o = overlay();
    if (o) { if (!marked) history.pushState({ lmOverlay: 1 }, "", location.href); marked = o; }
    else if (marked) { marked = null; if (history.state && history.state.lmOverlay) history.back(); }
  }
  addEventListener("popstate", function (e) {
    var o = overlay();
    if (o && !(history.state && history.state.lmOverlay)) { marked = null; shut(o); e.stopImmediatePropagation(); }
  }, true);
  new MutationObserver(function () { setTimeout(sync, 0); }).observe(document.body, { childList: true, subtree: false });
  /* lm:app: the map app's other files have run, so the assistant's panel exists */
  document.addEventListener("lm:app", function () {
    ["drawer", "assistant"].forEach(function (id) {
      var d = document.getElementById(id);
      if (d) new MutationObserver(function () { setTimeout(sync, 0); }).observe(d, { attributes: true, attributeFilter: ["class"] });
    });
  });

  /* Capture phase so the map app's own menu and welcome handlers never see the install buttons. */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-act=install]");
    if (!a) return;
    e.preventDefault(); e.stopPropagation();
    if (a.tagName === "SPAN" && !e.target.closest("a")) return; /* welcome line: only its link opens the dialog */
    var x = document.querySelector("#drawer.open .dx"); if (x) x.click();
    if (deferred && !inApp) nativePrompt(); else dialog();
  }, true);
})();
