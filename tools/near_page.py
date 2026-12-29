"""The /near-me/ page: tourist places near the visitor, nearest first. The place list is near-me/places.json.
The visitor's position is used only inside their browser and is never sent anywhere."""
import json, os

# Towns in the table that works without a location. Names match TOWNS in seo_data.py.
TABLE = ["Colombo", "Negombo", "Kandy", "Nuwara Eliya", "Ella", "Haputale", "Badulla", "Galle", "Hikkaduwa", "Bentota", "Mirissa", "Matara", "Tangalle", "Hambantota", "Tissamaharama", "Ratnapura", "Kitulgala", "Kegalle", "Kurunegala", "Matale", "Dambulla", "Sigiriya", "Polonnaruwa", "Anuradhapura", "Trincomalee", "Batticaloa", "Arugam Bay", "Jaffna", "Mannar", "Kalpitiya"]
GUIDE = {"Ella": "blog/things-to-do-in-ella.html", "Mirissa": "blog/things-to-do-in-mirissa.html", "Sigiriya": "blog/places-to-visit-in-sigiriya-and-dambulla.html", "Dambulla": "blog/places-to-visit-in-sigiriya-and-dambulla.html"}
CSS = "<style>.nm-bar{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin:18px 0 8px}.nm-bar label{display:grid;gap:5px;font-weight:700;font-size:15px}.nm-bar select{font:inherit;font-size:16px;font-weight:400;padding:11px 12px;border:1px solid #c9d3df;border-radius:10px;background:#fff;color:inherit;max-width:240px}.nm-bar .btn{border:0;cursor:pointer;font:inherit;font-weight:700}#nm-say{min-height:1.5em}</style>\n"
JS = r"""<script>(function(){
var $=function(i){return document.getElementById(i)},go=$("nm-go"),town=$("nm-town"),cat=$("nm-cat"),out=$("nm-list"),say=$("nm-say"),more=$("nm-more"),DATA=null,at=null,from="",n=12;
function km(a,b){var r=Math.PI/180,x=Math.sin((b[0]-a[0])*r/2),y=Math.sin((b[1]-a[1])*r/2);return 12742*Math.asin(Math.sqrt(x*x+Math.cos(a[0]*r)*Math.cos(b[0]*r)*y*y))}
function load(){return DATA?Promise.resolve(DATA):fetch("places.json").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){return DATA=d})}
function show(){if(!at)return;load().then(function(d){
 var L=d.filter(function(p){return !cat.value||p.c===cat.value}).map(function(p){return[km(at,[p.a,p.o]),p]}).sort(function(x,y){return x[0]-y[0]});
 out.textContent="";
 L.slice(0,n).forEach(function(x){var p=x[1],a=document.createElement("a"),s=document.createElement("span"),b=document.createElement("b"),m=document.createElement("small"),t;
  a.className="card";a.href="../place/"+p.s+".html";
  if(p.i){t=document.createElement("img");t.src="../"+p.i;t.alt="";t.loading="lazy";t.width=84;t.height=66;t.className="th"}else{t=document.createElement("span");t.className="th np"}
  b.textContent=p.n;m.textContent=p.t+" · "+(x[0]<10?x[0].toFixed(1):Math.round(x[0]))+" km";s.append(b,m);a.append(t,s);out.append(a)});
 more.hidden=L.length<=n;
 say.textContent=L[0]&&L[0][0]>400?"You seem to be outside Sri Lanka, so these places are far away. Choose a town instead.":"Places near "+from+", nearest first. Distances are straight lines.";
}).catch(function(){say.textContent="The list did not load. Check your internet and try again."})}
go.addEventListener("click",function(){
 if(!navigator.geolocation){say.textContent="Your browser cannot share a location. Choose a town instead.";return}
 say.textContent="Finding you...";
 navigator.geolocation.getCurrentPosition(function(g){at=[g.coords.latitude,g.coords.longitude];from="you";n=12;town.value="";show();(window.dataLayer=window.dataLayer||[]).push({event:"near_me_used",near_by:"location"})},
  function(){say.textContent="We could not get your location. Allow it in your browser, or choose a town."},{timeout:12000,maximumAge:300000})});
town.addEventListener("change",function(){if(!town.value)return;at=town.value.split(",").map(Number);from=town.options[town.selectedIndex].text;n=12;show();(window.dataLayer=window.dataLayer||[]).push({event:"near_me_used",near_by:"town"})});
cat.addEventListener("change",function(){n=12;show()});
more.addEventListener("click",function(){n+=12;show()});
})();</script>"""

def build(g):
    e, crumbs, faq_html, faq_ld, layout, write, pages, BASE, SITE, INDEXED, CATS, TOWNS, TOWN_GUIDES, DSLUG, km, tc = (g[k] for k in
        ("e", "crumbs", "faq_html", "faq_ld", "layout", "write", "pages", "BASE", "SITE", "INDEXED", "CATS", "TOWNS", "TOWN_GUIDES", "DSLUG", "km", "tcase"))
    at = {t: (a, o) for t, a, o in TOWNS}
    guide = {t["town"]: f"explore/{DSLUG[d]}.html" for d, t in TOWN_GUIDES.items()} | GUIDE
    os.makedirs("near-me", exist_ok=True)
    json.dump([{"n": p["name"], "s": p["slug"], "c": p["category"], "t": tc(p["subcategory"] or p["category"]), "a": round(p["lat"], 4), "o": round(p["lon"], 4), **({"i": p["img"]} if p.get("img") else {})} for p in INDEXED],
              open("near-me/places.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    rows = ""
    for t in TABLE:
        L = sorted((p for p in INDEXED if p["subcategory"] != "Hill town"), key=lambda p: km(*at[t], p["lat"], p["lon"]))[:4]
        name = f'<a href="../{guide[t]}">{e(t)}</a>' if t in guide else e(t)
        rows += f'<tr><th scope="row">{name}</th><td>' + ", ".join(f'<a href="../place/{p["slug"]}.html">{e(p["name"])}</a> ({max(1, round(km(*at[t], p["lat"], p["lon"])))} km)' for p in L) + "</td></tr>"
    faq = [("How do I find tourist places near me in Sri Lanka?", f"Open this page on your phone, tap \"Use my location\" and allow it. {SITE} then lists the closest waterfalls, beaches, viewpoints, temples and parks, with the distance to each one."),
           ("Is my location saved?", "No. Your location stays in your browser. It is only used to sort the list, and we do not store it or send it anywhere."),
           ("Can I find places near a town I plan to visit?", "Yes. Choose the town from the list instead of using your location. You can also pick one kind of place, such as waterfalls or beaches."),
           ("Are the distances by road?", "No, they are straight lines, so the road is longer, often twice as long in the hills. Open a place and tap Get directions for the real driving time.")]
    cr_html, cr_ld = crumbs([("Places near me", None)], 1)
    body = f"""<article class="wrap post">
{cr_html}
<h1>Tourist places near me in Sri Lanka</h1>
<p class="lead">See the closest places to visit from where you are now, or from any town. The list covers {len(INDEXED)} waterfalls, beaches, viewpoints, temples, parks and lakes, each with a page of its own.</p>
<div class="nm-bar"><button class="btn go" id="nm-go" type="button">Use my location</button>
<label>Or choose a town<select id="nm-town"><option value="">Choose a town</option>{''.join(f'<option value="{at[t][0]},{at[t][1]}">{e(t)}</option>' for t in sorted(at))}</select></label>
<label>Kind of place<select id="nm-cat"><option value="">All places</option>{''.join(f'<option value="{e(c)}">{e(tc(c))}</option>' for c, _ in CATS)}</select></label></div>
<p class="small" id="nm-say" role="status">Your location stays on your phone or computer. We never see it.</p>
<div class="grid" id="nm-list"></div>
<p><button class="btn" id="nm-more" type="button" hidden>Show more places</button></p>
<h2>Closest places to each town</h2>
<p>No phone signal, or planning from home? These are the nearest places to {len(TABLE)} popular towns, measured in a straight line from the centre.</p>
<div class="tblwrap"><table class="tbl"><caption>Nearest tourist places by town</caption><thead><tr><th scope="col">Town</th><th scope="col">Closest places to visit</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Going a little further?</h2>
<ul class="more"><li><a href="../blog/places-to-visit-near-colombo.html">Places to visit near Colombo for a one-day trip</a></li><li><a href="../blog/hidden-places-in-kandy.html">Hidden places in Kandy</a></li><li><a href="../blog/waterfalls-near-nuwara-eliya.html">Waterfalls near Nuwara Eliya</a></li><li><a href="../blog/places-to-visit-in-sri-lanka.html">The best places to visit in Sri Lanka</a></li></ul>
<div class="cta"><strong>Rather see it on a map?</strong><span>Open the live map and tap the location button to see everything around you.</span><a class="btn go" href="../">Open the map</a></div>
<h2>Frequently asked questions</h2>
{faq_html(faq)}
<p class="small">Last updated %%UPDATED%%</p>
</article>{JS}"""
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Tourist places near me in Sri Lanka", "url": BASE + "near-me/", "applicationCategory": "TravelApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "LKR"}, "publisher": {"@id": BASE + "#org"}}
    write("near-me/index.html", layout("Tourist places near me in Sri Lanka: nearest first", f"Find tourist places near you in Sri Lanka. Use your location or pick a town to see the closest of {len(INDEXED)} waterfalls, beaches, temples and viewpoints.", "near-me/", body, 1, None, [app, cr_ld, faq_ld(faq)], head=CSS,
          card={"title": "Tourist places near me in Sri Lanka", "kicker": "Nearest first", "sub": "Use your location or choose a town", "color": "#1a56a0", "icon": ""}))
    pages.append(("near-me/", None))
