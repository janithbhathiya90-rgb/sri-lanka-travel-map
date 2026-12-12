/* Installable app support: service worker, "Install the app" menu link, app-mode flags for CSS and analytics. */
(function () {
  var standalone = matchMedia("(display-mode: standalone)").matches || matchMedia("(display-mode: fullscreen)").matches || navigator.standalone === true || document.referrer.indexOf("android-app://") === 0;
  var root = document.documentElement;
  if (standalone) root.classList.add("app");
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({ event: "display_mode", display_mode: standalone ? (document.referrer.indexOf("android-app://") === 0 ? "twa" : "standalone") : "browser" });

  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    addEventListener("load", function () {
      navigator.serviceWorker.register("sw.js").catch(function () {});
    });
  }

  var deferred = null;
  var ua = navigator.userAgent;
  var ios = /iphone|ipad|ipod/i.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var iosSafari = ios && /safari/i.test(ua) && !/crios|fxios|edgios/i.test(ua);
  addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; });
  addEventListener("appinstalled", function () {
    deferred = null;
    window.dataLayer.push({ event: "app_installed" });
    var a = document.querySelector("[data-act=install]"); if (a) a.remove();
  });

  function addLink() {
    var nav = document.getElementById("dnav");
    if (!nav || standalone || nav.querySelector("[data-act=install]") || !(deferred || iosSafari)) return;
    var a = document.createElement("a");
    a.href = "#"; a.dataset.act = "install"; a.textContent = "Install the app";
    var h = nav.querySelectorAll("h3")[1];
    h ? nav.insertBefore(a, h) : nav.appendChild(a);
  }

  /* Capture phase so the map app's own menu handler never sees the install link. */
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("#menu")) setTimeout(addLink, 0);
    var a = e.target.closest && e.target.closest("[data-act=install]");
    if (!a) return;
    e.preventDefault(); e.stopPropagation();
    var x = document.querySelector("#drawer [data-close].dx"); if (x) x.click();
    window.dataLayer.push({ event: "install_click" });
    if (deferred) { deferred.prompt(); deferred.userChoice.then(function () { deferred = null; }); }
    else if (window.LM && LM.toast) LM.toast('Tap the Share button, then "Add to Home Screen".');
  }, true);
})();
