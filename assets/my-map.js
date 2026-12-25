/* My Sri Lanka map: tap visited districts, then share a picture. Choices stay in this browser (localStorage lm_districts).
   A shared link carries only the districts, as a number after #v=, never the name. */
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var D = JSON.parse($("mmdata").textContent).d, KEY = "lm_districts", ALL = D.length;
  var paths = [].slice.call(document.querySelectorAll("#mm path")), labels = [].slice.call(document.querySelectorAll("#mm .lab text")), chips = [].slice.call($("chips").children);
  var LEVELS = [[25, "All of Sri Lanka!"], [20, "Nearly everywhere"], [15, "Road tripper"], [10, "Island explorer"], [5, "Weekend traveller"], [1, "Just getting started"], [0, "Where have you been?"]];
  var mine = {}, friend = null, blob = null, blobUrl = "", timer = 0;

  try { JSON.parse(localStorage.getItem(KEY) || "[]").forEach(function (n) { if (D.some(function (d) { return d[0] === n; })) mine[n] = 1; }); $("who").value = localStorage.getItem(KEY + "_name") || ""; } catch (_) {}

  function track(ev, extra) { window.dataLayer = window.dataLayer || []; var o = { event: ev, districts: count(mine) }; for (var k in extra) o[k] = extra[k]; window.dataLayer.push(o); }
  function count(set) { return Object.keys(set).length; }
  function level(n) { return LEVELS.filter(function (l) { return n >= l[0]; })[0][1]; }
  function encode(set) { var n = 0; D.forEach(function (d, i) { if (set[d[0]]) n += Math.pow(2, i); }); return n.toString(36); }
  function decode(s) { var n = parseInt(s, 36), out = {}; if (!(n > 0)) return null; D.forEach(function (d, i) { if (Math.floor(n / Math.pow(2, i)) % 2) out[d[0]] = 1; }); return out; }
  function link() { return location.origin + location.pathname + "#v=" + encode(mine); }
  function title() { var w = $("who").value.trim(); return w ? w + (/s$/i.test(w) ? "\u2019" : "\u2019s") + " Sri Lanka" : "My Sri Lanka"; }
  function text() { return "I have visited " + count(mine) + " of " + ALL + " districts in Sri Lanka. How many have you been to?"; }

  function paint() {
    var set = friend || mine, n = count(set);
    D.forEach(function (d, i) {
      var on = !!set[d[0]];
      paths[i].classList.toggle("on", on); labels[i].classList.toggle("on", on);
      chips[i].setAttribute("aria-pressed", String(!!mine[d[0]]));
    });
    $("n").textContent = n; $("lvl").textContent = level(n); $("bar").style.width = n / ALL * 100 + "%";
    var provs = {}; D.forEach(function (d) { if (set[d[0]]) provs[d[1]] = 1; });
    $("provs").textContent = n ? count(provs) + " of 9 provinces" : "Tap a district on the map, or pick it from the list below.";
    var none = !count(mine) || !!friend;
    $("share").disabled = $("save").disabled = none; $("wa").hidden = none; $("clear").hidden = none;
    $("wa").href = "https://wa.me/?text=" + encodeURIComponent(text() + " " + link());
    next(); clearTimeout(timer); blob = null; $("shot").hidden = none;
    if (!none) timer = setTimeout(draw, 250);
  }

  function next() {
    var left = D.filter(function (d) { return !mine[d[0]]; }), el = $("next"); el.textContent = "";
    if (friend || !count(mine) || !left.length) return;
    /* Suggest districts in provinces already started first: they are usually the nearest. */
    var seen = {}; D.forEach(function (d) { if (mine[d[0]]) seen[d[1]] = 1; });
    left.sort(function (a, b) { return (seen[b[1]] || 0) - (seen[a[1]] || 0); });
    var h = document.createElement("h2"), ul = document.createElement("ul"); h.textContent = "Where to next?";
    left.slice(0, 3).forEach(function (d) { var li = document.createElement("li"), a = document.createElement("a"); a.href = "../explore/" + d[2] + ".html"; a.textContent = "Places to visit in " + d[0]; li.appendChild(a); ul.appendChild(li); });
    el.appendChild(h); el.appendChild(ul);
  }

  function store() { try { localStorage.setItem(KEY, JSON.stringify(Object.keys(mine))); } catch (_) {} }
  function toggle(i) {
    if (friend) startOwn();
    var n = D[i][0]; if (mine[n]) delete mine[n]; else mine[n] = 1;
    $("msg").textContent = ""; store(); paint();
    if (count(mine) === 1 && mine[n]) track("my_map_start");
  }
  function startOwn() { friend = null; $("friend").hidden = true; history.replaceState(null, "", location.pathname); paint(); }

  /* ---------- the picture (1080 x 1350, fits Facebook, Instagram and WhatsApp) ---------- */
  function draw() {
    var c = document.createElement("canvas"), x = c.getContext("2d"), n = count(mine), W = 1080, H = 1350;
    c.width = W; c.height = H;
    var fonts = document.fonts ? Promise.all(['600 80px "Playfair Display"', "400 30px Lato", "700 30px Lato"].map(function (f) { return document.fonts.load(f); })).catch(function () {}) : Promise.resolve();
    return fonts.then(function () {
      x.fillStyle = "#16323a"; x.fillRect(0, 0, W, H);
      x.fillStyle = "#fffaf3"; x.textBaseline = "alphabetic";
      var t = title(), s = 88; do { x.font = '600 ' + s + 'px "Playfair Display", Georgia, serif'; s -= 4; } while (x.measureText(t).width > W - 128 && s > 40);
      x.fillText(t, 64, 142);
      /* map on the right */
      x.save(); x.translate(424, 196); x.scale(.62, .62); x.translate(-60, -60); x.lineJoin = "round";
      D.forEach(function (d) { var p = new Path2D(d[3]); x.fillStyle = mine[d[0]] ? "#ff9f43" : "#33545d"; x.fill(p); x.strokeStyle = "#16323a"; x.lineWidth = 4; x.stroke(p); });
      x.restore();
      /* score on the left */
      x.fillStyle = "#ff9f43"; x.font = '600 210px "Playfair Display", Georgia, serif'; if ("fontVariantNumeric" in c.style) c.style.fontVariantNumeric = "lining-nums";
      x.fillText(String(n), 56, 760);
      x.fillStyle = "#fffaf3"; x.font = "700 40px Lato, sans-serif"; x.fillText("of 25 districts", 64, 826);
      var provs = {}; D.forEach(function (d) { if (mine[d[0]]) provs[d[1]] = 1; });
      x.fillStyle = "#c9d6d8"; x.font = "400 34px Lato, sans-serif"; x.fillText(count(provs) + " of 9 provinces", 64, 878);
      x.fillStyle = "#fffaf3"; x.font = '600 46px "Playfair Display", Georgia, serif'; x.fillText(level(n), 64, 962);
      x.fillStyle = "#c8452a"; x.fillRect(0, H - 118, W, 118);
      x.fillStyle = "#fff"; x.font = "700 36px Lato, sans-serif"; x.fillText("Make yours at srilankatravelmap.com", 64, H - 47);
      x.fillStyle = "#c9d6d8"; x.font = "400 20px Lato, sans-serif"; x.textAlign = "right"; x.fillText("Borders © OpenStreetMap contributors", W - 40, H - 136);
      return new Promise(function (ok) { c.toBlob(function (b) { blob = b; if (blobUrl) URL.revokeObjectURL(blobUrl); blobUrl = URL.createObjectURL(b); $("pic").src = blobUrl; ok(b); }, "image/png"); });
    });
  }
  function ready() { clearTimeout(timer); return blob ? Promise.resolve(blob) : draw(); }
  function save() {
    return ready().then(function () {
      var a = document.createElement("a"); a.href = blobUrl; a.download = "my-sri-lanka-map.png"; document.body.appendChild(a); a.click(); a.remove();
      $("msg").textContent = "Picture saved. If nothing happened, press and hold the picture below."; track("my_map_save");
    });
  }

  $("share").addEventListener("click", function () {
    ready().then(function (b) {
      var data = { files: [new File([b], "my-sri-lanka-map.png", { type: "image/png" })], text: text() + " " + link() };
      if (navigator.canShare && navigator.canShare(data)) return navigator.share(data).then(function () { track("my_map_share", { share_method: "picture" }); });
      if (navigator.share) return navigator.share({ text: text(), url: link() }).then(function () { track("my_map_share", { share_method: "link" }); });
      return save();
    }).catch(function (err) { if (err && err.name === "AbortError") return; save(); });
  });
  $("save").addEventListener("click", save);
  $("wa").addEventListener("click", function () { track("my_map_share", { share_method: "whatsapp" }); });
  $("clear").addEventListener("click", function () { var old = mine; mine = {}; store(); paint(); var m = $("msg"), b = document.createElement("button"); m.textContent = "Map cleared. "; b.type = "button"; b.className = "btn lite"; b.textContent = "Undo"; b.onclick = function () { mine = old; store(); m.textContent = ""; paint(); }; m.appendChild(b); });
  $("who").addEventListener("input", function () { try { localStorage.setItem(KEY + "_name", this.value.trim()); } catch (_) {} blob = null; clearTimeout(timer); if (count(mine) && !friend) timer = setTimeout(draw, 400); });
  $("mm").addEventListener("click", function (e) { var p = e.target.closest("path"); if (p) toggle(+p.dataset.i); });
  $("chips").addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) toggle(+b.dataset.i); });

  /* Places marked "I've been here" on the main map can fill in their districts. */
  var been = []; try { been = JSON.parse(localStorage.getItem("lm_been") || "[]"); } catch (_) {}
  if (been.length) {
    $("been").hidden = false;
    $("been").addEventListener("click", function () {
      if (friend) startOwn();
      fetch("../places.json").then(function (r) { return r.json(); }).then(function (P) {
        var before = count(mine); P.forEach(function (p) { if (been.indexOf(p.id) > -1 && D.some(function (d) { return d[0] === p.district; })) mine[p.district] = 1; });
        store(); paint(); var k = count(mine) - before; $("msg").textContent = k ? "Added " + k + (k === 1 ? " district." : " districts.") : "Those districts are already on your map.";
      }).catch(function () { $("msg").textContent = "We could not load your places. Check your connection and try again."; });
    });
  }

  function fromLink() {
    var m = /^#v=([0-9a-z]+)$/.exec(location.hash), f = m && decode(m[1]);
    if (!f || (count(mine) && encode(mine) === m[1])) return;
    friend = f; var el = $("friend"), b = document.createElement("button"), n = count(f);
    el.textContent = "This traveller has visited " + n + " of " + ALL + " districts. "; b.type = "button"; b.textContent = count(mine) ? "Back to my map" : "Make my own map"; b.onclick = startOwn; el.appendChild(b); el.hidden = false; paint();
  }
  window.addEventListener("hashchange", fromLink);
  paint(); fromLink();
})();
