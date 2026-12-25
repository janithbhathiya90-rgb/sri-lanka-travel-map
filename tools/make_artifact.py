"""Port index.html to the Claude artifact build in /home/user/site2 (offline map tiles, no outside requests)."""
import re, json, shutil, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/site2"
LIVE = "https://srilankatravelmap.com/"
s = open("index.html", encoding="utf-8").read()
def r(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b, 1)
L = json.load(open(OUT + "/map/layers-light.json")); D = json.load(open(OUT + "/map/layers-dark.json"))
r('style:"https://tiles.openfreemap.org/styles/liberty"', 'style:{version:8,glyphs:"lkg://{fontstack}/{range}",sprite:ABS+"map/sprites/"+(DARK?"dark":"light"),sources:{protomaps:{type:"vector",tiles:["lk://{z}/{x}/{y}"],maxzoom:12,bounds:[79.4,5.8,82.1,10]}},layers:DARK?LAYERS_D:LAYERS_L},maxZoom:16')
r('customAttribution:"Places:', 'customAttribution:"Map: © OpenStreetMap contributors, Protomaps · Places:')
r(' map.addLayer({id:"cluster-n",type:"symbol",source:"places",filter:["has","point_count"],layout:{"text-field":["get","point_count_abbreviated"],"text-font":["Noto Sans Bold"],"text-size":13,"text-allow-overlap":true},paint:{"text-color":"#fff"}});\n', '')
r(' ready=true;render();', ' map.on("render",counts);\n ready=true;render();')
r('const RM=', 'const DARK=matchMedia("(prefers-color-scheme: dark)").matches;\nconst RM=')
r('/* ---------- Map ---------- */', '''const ABS=location.href.split("#")[0].split("?")[0].replace(/[^/]*$/,"");
const IDX=fetch("map/idx.json").then(r=>r.json()),CH={};
const b64=t=>{const s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u.buffer};
let GL;maplibregl.addProtocol("lkg",async p=>{GL??=fetch("map/glyphs.json").then(r=>r.json());const k=decodeURIComponent(p.url.slice(6)),g=(await GL)[k];return{data:g?b64(g):new ArrayBuffer(0)}});
maplibregl.addProtocol("lk",async p=>{const i=(await IDX)[p.url.slice(5)];if(!i)return{data:new ArrayBuffer(0)};
 const buf=await(CH[i[0]]??=fetch("map/c"+i[0]+".txt").then(r=>r.text()).then(b64));return{data:buf.slice(i[1],i[1]+i[2])}});
const LAYERS_L=''' + json.dumps(L, separators=(",", ":")) + ',LAYERS_D=' + json.dumps(D, separators=(",", ":")) + ''';
/* ---------- Map ---------- */''')
r('/* ---------- Filtering & list ---------- */', '''const CM={};function counts(){if(!map.isSourceLoaded("places"))return;const seen={};for(const f of map.querySourceFeatures("places")){const p=f.properties;if(!p.cluster)continue;const k=p.cluster_id;if(seen[k])continue;seen[k]=1;if(!CM[k]){const el=document.createElement("div");el.className="cn";el.textContent=p.point_count_abbreviated;CM[k]=new maplibregl.Marker({element:el}).setLngLat(f.geometry.coordinates)}if(!CM[k]._map)CM[k].addTo(map)}for(const k in CM)if(!seen[k]){CM[k].remove();delete CM[k]}}
/* ---------- Filtering & list ---------- */''')
r('}else{await navigator.clipboard.writeText(url);toast("Link copied")}}catch(_){}}', '}else throw 0}catch(_){try{await navigator.clipboard.writeText(url);toast("Link copied")}catch(__){toast("Sharing works on the live site")}}}')
r('},()=>toast("Location permission was declined")', '},()=>toast("Location is blocked in this preview. Near me works on the live site.")')
r('.maplibregl-ctrl-attrib{', '.cn{pointer-events:none;color:#fff;font:800 13px "Lato",sans-serif}\n.maplibregl-ctrl-attrib{')
r('href="blog/"', f'href="{LIVE}blog/"'); r('href="explore/"', f'href="{LIVE}explore/"')
s = re.sub(r'<link rel="canonical"[^>]*>', '', s)
s = re.sub(r'<script src="(supabase|social|services|trips|assistant)\.js(\?v=\d+)?" defer></script>', '', s)
s = s.replace('<script defer src="assets/hotjar.js"></script>\n', '')
s = s.replace('const SITEB="";', f'const SITEB="{LIVE}";')
s = s.replace('</title>', '</title>\n<meta name="claude:search" content="An interactive map of Sri Lanka travel places: waterfalls, beaches, hikes, camping, heritage sites and more. Search or filter by category, save places, mark where you have been and earn badges. Full-screen road map with a draggable bottom sheet on phones.">', 1)
open(OUT + "/index.html", "w", encoding="utf-8").write(s)
shutil.copy("places.json", OUT + "/places.json")
print("ok", len(s))
