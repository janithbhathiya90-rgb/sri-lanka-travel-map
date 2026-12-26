/* Sri Lanka Travel Map: the travel assistant's brain. Pure functions, no DOM and no network.
   assistant.js runs it in the visitor's browser: it understands the question with rules, not an AI model.
   answer(q, P, opt) -> {text, places:[ids], plan:{title,days}|null, chips:[follow-up questions], slots} */

/* ---------- towns people stay in ---------- */
const B=(name,lat,lon,region,al=[])=>({name,lat,lon,region,al:[name.toLowerCase(),...al]});
export const BASES=[
 B("Colombo",6.927,79.861,"west"),B("Negombo",7.209,79.838,"west"),B("Kalpitiya",8.23,79.76,"west"),
 B("Bentota",6.421,79.998,"south",["beruwala"]),B("Hikkaduwa",6.14,80.1,"south"),B("Galle",6.033,80.217,"south",["galle fort"]),B("Unawatuna",6.01,80.249,"south"),
 B("Weligama",5.974,80.43,"south",["ahangama","midigama"]),B("Mirissa",5.948,80.458,"south"),B("Matara",5.949,80.535,"south"),B("Tangalle",6.024,80.794,"south",["tangalla","hiriketiya","dickwella"]),
 B("Tissamaharama",6.279,81.287,"south",["tissa","yala","kataragama"]),B("Hambantota",6.124,81.119,"south"),B("Udawalawe",6.44,80.89,"south",["udawalawa","uda walawe"]),B("Deniyaya",6.343,80.56,"south",["sinharaja"]),
 B("Kandy",7.293,80.64,"hills"),B("Nuwara Eliya",6.97,80.77,"hills",["nuwaraeliya","nuwara-eliya","horton plains"]),B("Hatton",6.86,80.6,"hills",["dalhousie","nallathanniya","maskeliya"]),B("Haputale",6.768,80.958,"hills"),B("Ella",6.867,81.047,"hills"),
 B("Badulla",6.99,81.055,"hills"),B("Bandarawela",6.83,80.99,"hills"),B("Kitulgala",6.99,80.41,"hills"),B("Ratnapura",6.683,80.4,"hills"),B("Belihuloya",6.717,80.767,"hills"),
 B("Matale",7.467,80.623,"hills",["knuckles","riverston"]),B("Wellawaya",6.737,81.103,"hills"),
 B("Sigiriya",7.957,80.76,"culture",["dambulla","habarana","cultural triangle"]),B("Anuradhapura",8.33,80.4,"culture"),B("Polonnaruwa",7.94,81.0,"culture"),B("Kurunegala",7.487,80.365,"culture"),
 B("Trincomalee",8.587,81.215,"east",["trinco","nilaveli","uppuveli"]),B("Pasikudah",7.93,81.56,"east",["pasikuda","passikudah","kalkudah"]),B("Batticaloa",7.717,81.7,"east"),B("Arugam Bay",6.84,81.836,"east",["arugambay","pottuvil"]),
 B("Jaffna",9.661,80.025,"north"),B("Mannar",8.98,79.91,"north"),B("Vavuniya",8.754,80.498,"north"),B("Mullaitivu",9.267,80.814,"north"),B("Kilinochchi",9.396,80.398,"north")
];
const BY=Object.fromEntries(BASES.map(b=>[b.name,b]));

/* ---------- words people use ---------- */
const CATW=[
 ["Waterfalls",/water ?falls?|\bfalls\b|cascades?/],
 ["Beaches",/beach(es)?|seaside|coast(al|line)?|swim(ming)? in the sea|\bsea\b|sunbath/],
 ["Hikes & viewpoints",/hik(e|es|ing)|trek(s|king)?|climb(s|ing)?|view ?points?|\bviews?\b|mountains?|peaks?|sunrise|sunset/],
 ["Camping",/camp(s|ing|site|sites)?\b|\btents?\b/],
 ["Lakes, rivers & springs",/\blakes?\b|\brivers?\b|hot ?(water )?springs?|natural pools?|\btanks?\b|lagoons?/],
 ["Caves",/\bcaves?\b/],
 ["Wildlife",/wild ?life|animals?|safaris?|elephants?|leopards?|national parks?|birds?|birding|whales?|dolphins?|turtles?|\bnature\b/],
 ["Water sports",/surf(ing|ers?)?|snorkel(l?ing)?|div(e|ing)\b|scuba|raft(ing)?|kayak(ing)?|kite ?surf(ing)?|water ?sports?/],
 ["Heritage",/heritage|histor(y|ic|ical)|cultur(e|al)|temples?|kovils?|ruins?|ancient|museums?|\bforts?\b|stupas?|unesco|churches|religious|archaeolog/],
 ["Hill country",/\btea\b|hill country|train rides?|\btrains?\b|botanic|gardens?|plantations?/]
];
/* Caves, water sports and hill country are no longer categories on the map, but people still ask for them */
const kind=p=>{const t=p.subcategory;return /^cave$/i.test(t)?"Caves":/^(surf spot|kitesurfing|water sports|rafting|diving|kayaking|snorkelling)$/i.test(t)&&p.category!=="Wildlife"?"Water sports":/^(scenic train|tea estate|botanical garden|hill town|mountain pass)$/i.test(t)?"Hill country":p.category};
/* a finer word inside a category: "surfing" shouldn't list diving */
const SUBW=[[/(?<!kite ?)surf/,/\bsurf/i,"surf spots"],[/snorkel/,/snorkel/i,"snorkelling spots"],[/div(e|ing)\b|scuba/,/diving/i,"dive spots"],[/raft/,/rafting/i,"rafting spots"],[/kayak/,/kayak/i,"kayaking spots"],[/whales?|dolphins?/,/whale/i,"whale and dolphin spots"],[/turtles?/,/turtle/i,"turtle hatcheries"],[/birds?|birding/,/bird/i,"birdwatching spots"],[/\btea\b/,/tea estate/i,"tea estates"],[/trains?/,/train/i,"train rides"],[/botanic|gardens?/,/botanic/i,"botanic gardens"],[/hot ?(water )?springs?/,/hot spring/i,"hot springs"],[/museums?/,/museum/i,"museums"],[/kovils?/,/kovil|hindu/i,"kovils"],[/\bforts?\b/,/fort/i,"forts"],[/national parks?|safaris?|elephants?|leopards?/,/national park|wildlife centre/i,"wildlife parks"],[/kite ?surf/,/kite/i,"kitesurfing spots"]];
const NUM={one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,twelve:12,fourteen:14,fifteen:15,twenty:20,a:1,an:1,couple:2,"a couple of":2};
const MONTHS=["january","february","march","april","may","june","july","august","september","october","november","december"];
const norm=t=>String(t||"").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[’‘`]/g,"'").replace(/\s+/g," ").trim();
const wb=w=>new RegExp("(^|[^a-z0-9])"+w.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+"(?![a-z0-9])");
export const km=(a,b)=>{const r=Math.PI/180,x=(b.lon-a.lon)*r*Math.cos((a.lat+b.lat)/2*r),y=(b.lat-a.lat)*r;return Math.sqrt(x*x+y*y)*6371};
const list=a=>a.length<2?a[0]||"":a.slice(0,-1).join(", ")+" and "+a[a.length-1];
const usd=n=>"USD "+Math.round(n).toLocaleString("en-US"),lkr=n=>"LKR "+Math.round(n).toLocaleString("en-US");

/* Name lookup, cached per place list. Generic one-word names would match ordinary sentences, so they are skipped. */
const cache=new WeakMap();
function names(P){let c=cache.get(P);if(c)return c;const m=[];
 for(const p of P){if(p.dup_of)continue;const full=norm(p.name),base=norm(p.name.replace(/\s*\([^)]*\)/g,"")),inn=(p.name.match(/\(([^)]+)\)/)||[])[1];
  for(const n of new Set([full,base,inn&&norm(inn),base.replace(/ (national park|forest reserve|beach|falls|ella)$/,m=>/ella|falls/.test(m)?m:"")])){if(n&&n.length>4&&(n.includes(" ")||n.length>6)&&!BASES.some(b=>b.al.includes(n)))m.push([n,p])}}
 m.sort((a,b)=>b[0].length-a[0].length);
 const towns={};for(const p of P){const t=norm(p.nearest_town);if(t.length>3)(towns[t]=towns[t]||[]).push(p)}
 c={m,towns,dist:[...new Set(P.map(p=>p.district).filter(Boolean))]};cache.set(P,c);return c}

/* ---------- understanding the question ---------- */
export function parse(q,P,prev){
 const t=norm(q),s={q:t,days:0,cats:[],subs:[],sublab:[],boost:[],family:false,easy:false,month:-1,budget:0,cur:"USD",people:0,perPerson:false,towns:[],base:null,place:null,near:false,plan:false,province:null};
 let m;
 const n=x=>NUM[x]||+x||0,W="(\\d{1,2}|"+Object.keys(NUM).sort((a,b)=>b.length-a.length).join("|")+")";
 if(m=t.match(new RegExp("\\b"+W+"[ -]?(?:full |whole )?(days?|nights?|weeks?)\\b"))){const v=n(m[1]);s.days=/week/.test(m[2])?v*7:/night/.test(m[2])?v+1:v}
 else if(/long weekend/.test(t))s.days=3;else if(/\bweekend\b/.test(t))s.days=2;else if(/\bday ?trips?\b|\btoday\b|\btomorrow\b/.test(t))s.days=1;else if(/fortnight/.test(t))s.days=14;
 s.days=Math.min(s.days,21);
 if(m=t.match(/(?:usd|us\$|\$|dollars?)\s*([\d,.]+)\s*(k)?|([\d,.]+)\s*(k)?\s*(?:usd|us\$|\$|dollars?)/)){s.budget=parseFloat((m[1]||m[3]).replace(/,/g,""))*(m[2]||m[4]?1e3:1)}
 else if(m=t.match(/(?:lkr|rs\.?|rupees)\s*([\d,.]+)\s*(k|lakhs?)?|([\d,.]+)\s*(k|lakhs?)?\s*(?:lkr|rs\b|rupees)/)){const u=m[2]||m[4];s.budget=parseFloat((m[1]||m[3]).replace(/,/g,""))*(u?u==="k"?1e3:1e5:1);s.cur="LKR"}
 if(!(s.budget>0))s.budget=0;
 if(m=t.match(new RegExp("\\b(?:for|of|we are|we're)\\s+"+W+"\\s*(people|persons?|adults?|of us|friends|travell?ers|pax)?\\b(?! ?-?(?:days?|nights?|weeks?))")))s.people=Math.min(n(m[1]),20)*(m[2]||n(m[1])<1?1:0);
 if(!s.people&&/\bcouple\b|honeymoon|my (wife|husband|partner|girlfriend|boyfriend)/.test(t))s.people=2;if(!s.people&&/\b(solo|alone|by myself)\b/.test(t))s.people=1;
 s.perPerson=/per person|each|per head|pp\b/.test(t);
 s.family=/famil(y|ies)|kids?|child(ren)?|toddlers?|parents|grand(ma|pa|parents)|elderly/.test(t);
 s.easy=/\beasy\b|gentle|short walk|not (too )?(hard|difficult)|relax/.test(t);
 s.month=MONTHS.findIndex(x=>wb(x).test(t)&&(x!=="may"||/\b(in|during|of|early|late|mid) may\b/.test(t)));
 s.plan=/itinerar|\bplan\b|\btrip\b|\bjourney\b|\broute\b|\btour\b|schedule/.test(t);
 s.near=/\bnear(by|est)?\b|close to|around|within|from\b/.test(t);
 const N=names(P);
 /* a named place: longest match wins */
 for(const[nm,p]of N.m)if(wb(nm).test(t)){s.place=p.id;s.pname=nm;break}
 const rest=s.pname?t.replace(s.pname," "):t;
 let hit=null;for(const b of BASES)for(const a of b.al){const x=wb(a).exec(rest);if(x&&(!hit||a.length>hit.l))hit={b,l:a.length,a}}
 /* several towns: "Kandy to Ella", "5 days in Kandy, Nuwara Eliya and Ella" */
 const seq=[];for(const b of BASES){let at=-1;for(const a of b.al){const x=wb(a).exec(rest);if(x&&(at<0||x.index<at))at=x.index}if(at>=0)seq.push([at,b.name])}
 s.towns=seq.sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
 if(hit)s.base={name:hit.b.name,lat:hit.b.lat,lon:hit.b.lon,said:hit.a};
 if(!s.base&&!s.place){let best="";for(const tn in N.towns)if(tn.length>best.length&&wb(tn).test(t)&&!["sri lanka","national park"].includes(tn))best=tn;
  if(best){const L=N.towns[best];s.base={name:L[0].nearest_town,lat:L.reduce((a,p)=>a+p.lat,0)/L.length,lon:L.reduce((a,p)=>a+p.lon,0)/L.length,said:best}}}
 if(!s.base&&!s.place){const d=N.dist.find(d=>wb(d.toLowerCase()).test(t));if(d){const L=P.filter(p=>p.district===d);s.base={name:d,lat:L.reduce((a,p)=>a+p.lat,0)/L.length,lon:L.reduce((a,p)=>a+p.lon,0)/L.length,said:d,district:d}}}
 s.region=/\bnorth(ern)?\b/.test(t)?"north":/\beast(ern)?( coast)?\b/.test(t)&&!/south ?-?east/.test(t)?"east":/\bsouth(ern)?( coast)?\b/.test(t)?"south":/hill ?country|\bhills\b/.test(t)?"hills":/cultural triangle/.test(t)?"culture":"";
 for(const[c,r]of CATW)if(r.test(rest.replace(/hill country/,c==="Hill country"?"hill country":"")))s.cats.push(c);
 for(const[r,x,l]of SUBW)if(r.test(rest)){s.subs.push(x);s.sublab.push(l)}
 if(s.cats.includes("Water sports")&&!/beach/.test(rest))s.cats=s.cats.filter(c=>c!=="Beaches");
 s.famous=/\b(best|top|famous|popular|must[- ]see)\b/.test(t);s.hidden=/hidden|less(er)? (known|crowded)|off the beaten|quiet|secret/.test(t);
 s.stay=/hotels?|accommodation|places? to stay|where (to|can i|should (i|we)) stay|hostels?|guest ?houses?|villas?|resorts?|homestays?|\bstays?\b/.test(t);
 /* follow-ups such as "make it 3 days" or "add beaches" keep what was said before */
 const thin=!s.base&&!s.place&&!s.region,fu=/^(and|also|add|make|change|what about|how about|only|just|instead|more|with|without|can you|for|in|but|less|cheaper|near|now|ok|okay|yes)\b/.test(t)||t.split(" ").length<=4;
 if(prev&&fu&&!/sri lanka|whole island/.test(t)){
  if(thin)s.towns=prev.towns||[];if(thin&&(s.days||s.cats.length||s.budget||s.family||s.easy||s.month>=0||s.people||/\bmore\b/.test(t))){s.base=prev.base;s.region=prev.region;s.place=s.days?null:prev.place;s.pname=prev.pname}
  if(!s.days&&prev.days&&(prev.plan||prev.days))s.days=prev.days;
  const add=/^(and|also|add|with)\b/.test(t)&&s.cats.length;
  /* "add waterfalls" to a general plan means some waterfalls, not only waterfalls */
  if(add){if(prev.cats.length){s.cats=[...new Set([...prev.cats,...s.cats])]}else{s.boost=[...new Set([...(prev.boost||[]),...s.cats])];s.cats=[]}s.subs=[];s.sublab=[]}else if(!s.cats.length){s.cats=prev.cats;s.subs=prev.subs;s.sublab=prev.sublab;s.boost=prev.boost||[]}
  if(!s.budget){s.budget=prev.budget;s.cur=prev.cur;s.perPerson=prev.perPerson}
  s.family=s.family||prev.family;s.easy=s.easy||prev.easy;if(s.month<0)s.month=prev.month;s.people=s.people||prev.people;s.plan=s.plan||prev.plan;
  s.more=/\bmore\b|other|else/.test(t);if(s.more)s.skip=(prev.shown||[]).concat(prev.skip||[]);
 }
 return s;
}

/* ---------- choosing places ---------- */
/* the sights most first-time visitors come for */
const FLAG=new Set(["HE-001","HE-013","HE-012","HE-010","HE-002","HE-056","HE-058","HE-043","H-030","H-006","H-007","H-001","WL-001","WL-002","WL-014","B-025","B-017","B-040","B-052","W-002","W-011"]);
const HARD=/peak|hike/i,FAR=/national park|forest reserve|rainforest|rafting|scenic train|safari/i;
const FAMCAT={Beaches:3,Wildlife:3,"Hill country":2,"Lakes, rivers & springs":1,Heritage:1};
function ok(p,s){
 if(p.dup_of)return false;
 if(s.cats.length&&!s.cats.includes(kind(p))&&!s.subs.some(r=>r.test(p.subcategory)))return false;
 if(s.subs.length){const sub=s.subs.some(r=>r.test(p.subcategory)||r.test(p.name)),plain=s.cats.length>1&&!["Water sports","Wildlife","Hill country","Lakes, rivers & springs","Heritage"].includes(kind(p));if(!sub&&!plain)return false}
 if((s.family||s.easy)&&(HARD.test(p.subcategory)&&!/little adam|lipton|pitawala/i.test(p.name)||kind(p)==="Camping"&&!s.cats.includes("Camping")||/diving|rafting|surf spot|kitesurf/i.test(p.subcategory)&&!s.cats.includes("Water sports")))return false;
 return true;
}
function score(p,s,pop){
 let v=(pop.has(p.id)?5:0)+(p.img?2:0)+(p.needs_check?0:2);
 if(s.hidden)v=(p.needs_check?1:3)+(pop.has(p.id)?-3:1)+(p.img?1:0);
 if(FLAG.has(p.id)&&!s.hidden)v+=3;
 if(s.boost&&s.boost.includes(kind(p)))v+=6;
 if(s.family)v+=FAMCAT[kind(p)]||0;
 if(s.month>=0||s.now!=null)v+=season(p,s.month>=0?s.month:s.now);
 return v;
}
/* South and west coasts are calm about November to April, the east about April to September. */
export const coast=p=>p.lon>81.1&&p.lat>6.5||p.lat>8.4&&p.lon>80.9?"east":p.lat<6.6||p.lon<80.05&&p.lat<8.5?"southwest":"";
function season(p,m){if(!/Beaches|Water sports/.test(kind(p))&&!/whale/i.test(p.subcategory))return 0;const c=coast(p);
 if(c==="east")return m>=3&&m<=8?2:m>=10||m<=1?-4:0;if(c==="southwest")return m>=10||m<=3?2:m>=4&&m<=8?-4:0;return 0}
export function rank(P,s,pop,at,radius){
 let L=P.filter(p=>ok(p,s));
 if(s.skip)L=L.filter(p=>!s.skip.includes(p.id));
 if(at)L=L.map(p=>[p,km(at,p)]).filter(x=>x[1]<=radius).map(([p,d])=>[p,score(p,s,pop)-d/radius*4]);
 else L=L.map(p=>[p,score(p,s,pop)]);
 return L.sort((a,b)=>b[1]-a[1]).map(x=>x[0]);
}
/* Popular sights are often listed twice in different ways (Horton Plains / World's End); skip near-duplicates. */
function distinct(L,n,mix,k=3){const out=[],cnt={};for(const p of L){if(out.length>=n)break;
 if(out.some(o=>km(o,p)<.15||norm(o.name).split(" (")[0]===norm(p.name).split(" (")[0]))continue;
 if(mix&&(cnt[kind(p)]||0)>=Math.ceil(n/k))continue;cnt[kind(p)]=(cnt[kind(p)]||0)+1;out.push(p)}return out}

/* ---------- itineraries ---------- */
/* Overnight stops in travel order: [town, fewest days, most days, how important]. */
const ROUTES={
 classic:[["Anuradhapura",1,1,5],["Sigiriya",1,2,1],["Polonnaruwa",1,1,8],["Trincomalee",2,2,9],["Kandy",1,2,2],["Nuwara Eliya",1,2,6],["Ella",1,3,1.5],["Tissamaharama",1,1,5.5],["Mirissa",1,3,4],["Galle",1,2,4.5],["Bentota",1,2,10],["Colombo",1,1,7]],
 culture:[["Colombo",1,1,8],["Anuradhapura",1,2,3],["Sigiriya",1,3,1],["Polonnaruwa",1,1,2],["Kandy",1,3,2.5],["Galle",1,2,5],["Jaffna",2,3,9]],
 hills:[["Kandy",1,3,2],["Kitulgala",1,1,7],["Hatton",1,2,5],["Nuwara Eliya",1,3,3],["Haputale",1,2,4],["Ella",1,4,1]],
 beachsw:[["Bentota",1,2,4],["Hikkaduwa",1,3,3],["Unawatuna",1,3,2],["Mirissa",1,4,1],["Tangalle",1,3,5]],
 beache:[["Trincomalee",1,5,1],["Pasikudah",1,3,2],["Batticaloa",1,2,4],["Arugam Bay",1,5,1.5]],
 wild:[["Anuradhapura",1,1,6],["Sigiriya",1,2,2],["Deniyaya",1,1,5],["Udawalawe",1,2,1],["Tissamaharama",1,2,1.5],["Mirissa",1,2,3],["Nuwara Eliya",1,1,4]],
 north:[["Anuradhapura",1,2,3],["Mannar",1,2,4],["Jaffna",1,4,1]],
 south:[["Bentota",1,2,5],["Hikkaduwa",1,2,4],["Galle",1,2,1],["Mirissa",1,3,2],["Tangalle",1,2,4.5],["Tissamaharama",1,2,3]],
 hub:[]
};
function pickRoute(s,now){
 const m=s.month>=0?s.month:now,e=m>=3&&m<=8,c=s.cats,has=x=>c.includes(x),R=s.region;
 if(R==="north")return["north","the north"];if(R==="south")return["south","the south coast"];if(R==="east")return["beache","the east coast"];if(R==="hills")return["hills","the hill country"];if(R==="culture")return["culture","the Cultural Triangle"];
 if(c.length&&c.length<3){
  if(has("Beaches")&&c.every(x=>/Beaches|Water sports/.test(x))||c.length===1&&has("Water sports"))return e?["beache","the east coast"]:["beachsw","the south coast"];
  if(c.every(x=>/Waterfalls|Hikes|Hill country|Camping/.test(x)))return["hills","the hill country"];
  if(c.length===1&&has("Heritage"))return["culture","Sri Lanka's heritage sites"];
  if(c.length===1&&has("Wildlife"))return["wild","the best wildlife parks"];
 }
 return["classic","Sri Lanka"];
}
function allocate(route,days){
 let L=ROUTES[route].map(([n,a,b,p],i)=>({n,a,b,p,i,d:0}));const pr=[...L].sort((x,y)=>x.p-y.p);let left=days;
 let stops=0;const maxStops=Math.max(1,Math.ceil(days*.65));/* no more than about two moves every three days */
 for(const x of pr)if(left>=x.a&&stops<maxStops){stops++;x.d=x.a;left-=x.a;if(days<=4&&pr.indexOf(x)>=Math.min(1,Math.ceil(days/2)-1)&&left){for(const y of pr)while(y.d&&y.d<y.b&&left){y.d++;left--}}}
 for(let go=true;go&&left;){go=false;for(const x of pr)if(x.d&&x.d<x.b&&left){x.d++;left--;go=true}}
 L=L.filter(x=>x.d);if(left&&L.length)[...L].sort((x,y)=>x.p-y.p)[0].d+=left;
 return L.map(x=>({base:BY[x.n],days:x.d}));
}
/* Group what is around one town into days: strongest sight first, then its neighbours. */
function fill(P,s,pop,at,days,used,firstLight,route){
 /* on a moving trip each sight belongs to the stop it is closest to */
 if(route&&route.length>1)P=P.filter(p=>{const d=km(at,p);return!route.some(b=>b!==at&&km(b,p)<d-1)});
 const got={},want=p=>s.cats.length>1?score(p,s,pop)-4*(got[kind(p)]||0):score(p,s,pop);
 const out=[],own=s.cats.length?s:null;let radius=32;
 const pool=()=>rank(P,{...s,skip:null},pop,at,radius).filter(p=>!used.has(p.id));
 let L=pool();if(L.length<days*2){radius=60;L=pool()}
 /* interests come first; other sights only top up a thin day */
 let extra=own?rank(P,{...s,cats:[],subs:[],skip:null},pop,at,32).filter(p=>!used.has(p.id)&&!L.includes(p)&&(pop.has(p.id)||p.img||!p.needs_check)):[];
 L=distinct(L,Math.max(days*5,8),!s.cats.length||s.cats.length>2,2.5);
 for(let d=0;d<days;d++){
  const room=d===0&&firstLight?2:3,day=[];let w=0,hard=0;
  const take=p=>{const ww=FAR.test(p.subcategory)?2:HARD.test(p.subcategory)?1.5:1,h=HARD.test(p.subcategory)?1:0;if(w+ww>room+.01||hard+h>1||day.some(o=>km(o,p)<.15))return false;day.push(p);used.add(p.id);got[kind(p)]=(got[kind(p)]||0)+1;w+=ww;hard+=h;return true};
  const seed=L.filter(p=>!used.has(p.id)).map((p,i)=>[p,s.cats.length>1?want(p)-km(at,p)/8:-i]).sort((a,b)=>b[1]-a[1]).map(x=>x[0])[0];if(seed)take(seed);
  if(day.length){const near=L.filter(p=>!used.has(p.id)).map(p=>[p,km(day[0],p)]).filter(x=>x[1]<18).sort((a,b)=>a[1]/6-want(a[0])-(b[1]/6-want(b[0])));for(const[p]of near)if(w<room)take(p)}
  if(w<room-.5){const ref=day[0]||at;for(const p of extra.filter(p=>!used.has(p.id)&&km(ref,p)<22))if(w<room)take(p)}
  out.push(day);
 }
 const o=days>1?out.sort((a,b)=>(a[0]?km(at,a[0]):99)-(b[0]?km(at,b[0]):99)):out;
 /* walk each day from the town outwards */
 return o.map(day=>{const r=[];let c=at,l=[...day];while(l.length){l.sort((a,b)=>km(c,a)-km(c,b));c=l.shift();r.push(c)}return r});
}
/* Straight-line distance turned into a rough road estimate; hill roads wind more and are slower. */
const drive=(a,b)=>{const hill=a.region==="hills"&&b.region==="hills",k=km(a,b)*(hill?1.7:1.4),h=Math.max(1,Math.round(k/(hill?28:36)));return`about ${Math.max(10,Math.round(k/10)*10)} km, roughly ${h} hour${h>1?"s":""} by road`};
const dayTitle=(b,L)=>L.length?list(L.slice(0,2).map(p=>p.name.replace(/\s*\([^)]*\)/g,""))):`A free day in ${b}`;
/* One of our hand-made routes (routes.json) when it is exactly what was asked for. */
const THEME={culture:"culture",hills:"hills",south:"south",north:"north",wild:"wildlife"};
function ready(P,s,routes,now){
 if(!routes||s.base||s.place||s.towns.length||s.boost.length||s.family||s.easy||s.hidden||s.month>=0)return null;
 const[k,label]=pickRoute(s,now);if(k==="classic"&&s.cats.length)return null;
 const r=routes.find(r=>r.days===s.days&&Array.isArray(r.plan)&&(k==="classic"?r.kind==="days":r.theme&&r.theme===THEME[k]));if(!r)return null;
 const ids=new Set(P.map(p=>p.id));
 return{title:r.title,where:label,url:r.url,days:r.plan.map(d=>({title:d.title||"",base:d.base||"",stops:(d.stops||[]).filter(i=>ids.has(i)),note:d.text?first(d.text):""}))};
}
export function plan(P,s,pop,now){
 const used=new Set(),days=[];
 const many=(s.towns||[]).length>1&&s.days>=s.towns.length;
 if((s.base||s.place)&&!many){
  const pl=s.place&&P.find(p=>p.id===s.place),at=s.base||{name:pl.nearest_town||pl.name,lat:pl.lat,lon:pl.lon};
  const legs=s.days>5&&BY[at.name]?null:[{at,n:s.days}];
  if(legs){fill(P,s,pop,at,s.days,used,false).forEach(L=>days.push({title:dayTitle(at.name,L),base:at.name,stops:L.map(p=>p.id),note:""}));
   return{title:`${s.days} day${s.days>1?"s":""} in ${at.name}`,days,where:at.name}}
 }
 const[r,label]=many?["hub",list(s.towns)]:pickRoute(s,now);
 let alloc=many?s.towns.map((n,i,a)=>({base:BY[n],days:Math.floor(s.days/a.length)+(i>=a.length-s.days%a.length?1:0)})):allocate(r,s.days);
 /* a long trip that names a town: make sure the town is on the route */
 if(!many&&s.base&&BY[s.base.name]&&!alloc.some(x=>x.base.name===s.base.name)){const b=BY[s.base.name];alloc.sort((x,y)=>y.days-x.days);const big=alloc.find(x=>x.days>1);if(big)big.days--;else alloc.pop();
  const ord=ROUTES[r].map(x=>x[0]);alloc.sort((x,y)=>ord.indexOf(x.base.name)-ord.indexOf(y.base.name));let bi=0,bd=1e9;alloc.forEach((x,i)=>{const d=km(x.base,b);if(d<bd){bd=d;bi=i}});alloc.splice(bi+1,0,{base:b,days:1})}
 let last=null;
 for(const{base,days:n}of alloc){const mv=last&&km(last,base)>15;
  fill(P,s,pop,base,n,used,!!mv,alloc.map(x=>x.base)).forEach((L,i)=>days.push({title:i===0&&last?`${last.name} to ${base.name}`:dayTitle(base.name,L),base:base.name,stops:L.map(p=>p.id),note:i===0&&mv?`Travel day: ${drive(last,base)}.`:""}));last=base}
 return{title:`${s.days} days in ${label}`,days,where:label};
}

/* ---------- answers ---------- */
const first=t=>{const m=String(t||"").match(/^.*?[.!?](?=\s|$)/);return m?m[0]:String(t||"")};
/* Costs use budget/prices.json, the data behind the budget calculator, with the same sums as calc() in assets/budget.js. */
const LEVELS=[["hostel","low","bus","hostel beds, local food, buses and trains"],["guest","low","bus","guesthouses, local food, buses and trains"],["mid","mid","ac","mid-range hotels, a mix of food, and reserved trains and AC buses"],["mid","mid","driver","mid-range hotels, a mix of food, and a car with a driver"],["comfort","high","driver","comfortable hotels, restaurants and a car with a driver"]];
export function cost(D,lv,s,stops){
 const g=(L,k)=>L.find(x=>x.k===k),n=s.people||1,st=g(D.stay,lv[0]),m=g(D.move,lv[2]),pace=s.pace||"round",kmt=g(D.pace,pace).km*s.days,a=s.cur==="LKR"?"l":"f",up=Math.ceil,acts=D.acts.filter(x=>x.id&&stops.includes(x.id));
 const stay=st.rate*(s.days-1)*(st.per==="bed"?n:up(n/2)),food=g(D.food,lv[1]).rate*n*s.days,
  move=m.k==="driver"?s.days*(n<=m.seats?m.veh_day:m.big_day*up(n/m.big_seats)):m.pp_km*kmt*n+m.tuk*s.days*up(n/3),
  tick=acts.reduce((t,x)=>t+x[a]*n+(x[a+"g"]||0)*up(n/6),0);
 return{total:stay+food+move+tick,acts,url:`budget/?who=${s.cur==="LKR"?"lk":"fx"}&days=${s.days}&people=${n}&stay=${lv[0]}&food=${lv[1]}&move=${lv[2]}&pace=${pace}${acts.length?"&acts="+acts.map(x=>x.k).join("."):""}`};
}
function money(s,D,stops){
 if(!s.budget||!s.days)return{text:""};
 const n=s.people||1,f=s.cur==="LKR"?lkr:usd,tot=s.perPerson?s.budget*n:s.budget,who=n===1?"one person":`${n} people`,rd=v=>Math.round(v/(s.cur==="LKR"?1000:10))*(s.cur==="LKR"?1000:10);
 if(!D||!D.stay)return{text:`${f(s.budget)} over ${s.days} days is about ${f(tot/n/s.days)} a day${n>1?" per person":""}.`};
 const k=s.cur==="LKR"?1:D.usd,opts=LEVELS.map(l=>{const c=cost(D,l,s,stops);return{l,c,v:c.total/k}}),fit=opts.filter(o=>o.v<=tot).sort((a,b)=>b.v-a.v)[0],lo=opts.reduce((a,b)=>b.v<a.v?b:a);
 const tk=o=>o.c.acts.length?", including tickets where we have a price":"";
 return fit?{text:`Your ${f(s.budget)}${s.perPerson&&n>1?" per person":""} should cover it for ${who} with ${fit.l[3]}: about ${f(rd(fit.v))} in total by our budget calculator${tk(fit)}. Flights are extra.`,link:fit.c.url}
  :{text:`${f(s.budget)} looks too tight for ${who}: even ${lo.l[3]} come to about ${f(rd(lo.v))} by our budget calculator${tk(lo)}. Fewer days or fewer ticketed sights would help.`,link:lo.c.url};
}
export function answer(q,P,opt={}){
 const pop=opt.pop instanceof Set?opt.pop:new Set(opt.pop||[]),now=opt.month!=null?opt.month:new Date().getMonth(),s=parse(q,P,opt.prev);s.now=now;
 const byId=Object.fromEntries(P.map(p=>[p.id,p])),out=(text,places,pl,chips)=>{s.shown=(places||[]).map(p=>p.id);return{text,places:s.shown,plan:pl||null,chips:chips||[],slots:s}};
 if(!s.q)return out("Ask me anything about places to visit in Sri Lanka.",[],null,START);
 const said=s.cats.length||s.base||s.place||s.region||s.days||s.budget||s.family||s.famous||s.hidden||s.more||s.stay||s.plan;
 if(!said){
  if(/^(hi|hello|hey|ayubowan|good (morning|afternoon|evening)|thanks?|thank you)\b/.test(s.q))return out(/^thank/.test(s.q)?"You're welcome. Ask me for another place or a different plan any time.":"Hello! Tell me where you're going, how many days you have, or what you enjoy, and I'll suggest places from our map.",[],null,START);
  if(!/sri lanka|visit|travel|go|see|do\b|place|where|holiday|vacation/.test(s.q))return out("I can only help with places and trips in Sri Lanka. Try naming a town, a number of days, or something you enjoy such as waterfalls or beaches.",[],null,START);
 }
 /* "best time to visit Yala": a fact about one place, even when the name is also a town */
 if(/best time|when (to|should|is)|how (do|can|to|far|high|tall|much)|ticket|entry|entrance|tell me about|what is|where is|open/.test(s.q)&&s.base&&!s.place&&!s.days){const sd=norm(s.base.said),L=P.filter(p=>norm(p.name).startsWith(sd)&&!p.dup_of).sort((a,b)=>(pop.has(b.id)?1:0)-(pop.has(a.id)?1:0));if(L[0]&&pop.has(L[0].id)){s.place=L[0].id;s.near=false;s.cats=[]}}
 if(/best time|when (to|should|is)|which month/.test(s.q)&&!s.base&&!s.place&&!s.days)return out("December to March suits the south and west coasts and the hill country. April to September is better for the east coast around Trincomalee and Arugam Bay. The cultural sites around Sigiriya and Anuradhapura can be visited all year. Tell me your month and I'll suggest places.",[],null,["Beaches in "+cap(MONTHS[now]),"Plan a 7-day trip","Best beaches in July"]);
 if(!s.days&&!s.cats.length&&/\bsafe(ty)?\b|\bvisas?\b|weather|\brain|currency|exchange rate|vaccin|sim card|flights?\b|insurance|police|scams?/.test(s.q))return out(`That isn't something our map data covers, so I'd rather not guess. I can suggest places and plan days${s.base?` around ${s.base.name}`:""} instead.`,[],null,s.base?[`Plan 2 days in ${s.base.name}`,`What can I visit near ${s.base.name}?`]:START);
 if(!s.days&&s.towns.length===2&&/between|\bfrom\b.*\bto\b|on the way|stops?\b/.test(s.q)){const[a,b]=s.towns.map(n=>BY[n]),D=km(a,b);
  const L=distinct(rank(P,s,pop).filter(p=>{const x=km(a,p),y=km(p,b);return x+y<D*1.22+4&&x>D*.12&&y>D*.12}),6,!s.cats.length).sort((x,y)=>km(a,x)-km(a,y));
  if(L.length)return out(`Here are ${L.length} places between ${a.name} and ${b.name}, in order from ${a.name}. They may need a short detour from the main road or railway.`,L,null,[`Plan 4 days from ${a.name} to ${b.name}`,`What can I visit near ${b.name}?`])}
 if(s.stay&&!s.days){const at=s.place?byId[s.place]:s.base,w=at?` near ${at.name}`:"",L=at?distinct(rank(P.filter(p=>p.id!==at.id),{...s,cats:[],subs:[]},pop,at,25),4,true):[];
  const T=[["boutique",/boutique/],["homestay",/home ?stay/],["hostel",/hostel/],["guest",/guest ?house/],["villa",/villa|bungalow/],["eco",/eco.?lodge/],["hotel",/hotel|resort/]].filter(x=>x[1].test(s.q)).map(x=>x[0]).filter((k,i,a)=>k!=="hotel"||!a.includes("boutique"));
  const url="stays/?"+(s.place?"place="+s.place+"&":at?`near=${encodeURIComponent(at.name)}&at=${at.lat},${at.lon}&`:"")+(T.length?"t="+T.join("."):"");
  return{...out(`Our places to stay page lists hotels, villas, guesthouses and homestays${w}, and you can filter it by type, budget and facilities. I can't recommend one over another.${L.length?` Here is what you'd have close by if you stay near ${at.name}:`:" I can also help you choose which town to stay in: tell me what you'd like to see."}`,L,null,at?[`What can I visit near ${at.name}?`]:START),links:[["See stays"+w,url.replace(/[?&]$/,"")]]}}
 /* an itinerary */
 if(s.days>1||s.days===1&&(s.base||s.place||s.plan)||s.plan&&!s.place&&(s.base||s.region||s.cats.length||s.budget||/plan|itinerar/.test(s.q))){
  const guess=!s.days;if(guess)s.days=s.base?2:7;s.plan=true;
  if(s.region==="culture"&&s.base&&s.base.said==="cultural triangle"){s.base=null;s.towns=[]}/* the whole triangle, not only Sigiriya */
  const pl=ready(P,s,opt.routes,now)||plan(P,s,pop,now),n=pl.days.reduce((a,d)=>a+d.stops.length,0),bits=[];
  if(!n)return out(`We don't have enough places on the map around ${pl.where} for that yet. Try a nearby town or fewer filters.`,[],null,START);
  bits.push(`Here is a ${s.days}-day plan ${s.base&&pl.where===s.base.name?`based in ${pl.where}`:`for ${pl.where}`}, using ${n} places from our map${guess?` (you didn't say how long, so I used ${s.days} days)`:""}.`);
  if(!s.pace)s.pace=pl.days.some(d=>/^Travel day/.test(d.note))?(pl.days.length>5?"round":"some"):"near";
  const mo=money(s,opt.prices,pl.days.flatMap(d=>d.stops));if(mo.text)bits.push(mo.text);
  if(s.family)bits.push("I left out steep hikes and rougher water sports.");
  const wet=pl.days.flatMap(d=>d.stops).map(i=>byId[i]).filter(p=>p&&season(p,s.month>=0?s.month:now)<0);
  const want=[...s.cats,...s.boost].filter(c=>!pl.days.some(d=>d.stops.some(i=>byId[i]&&(kind(byId[i])===c||c==="Water sports"&&/surf|snorkel/i.test(byId[i].subcategory)))));
  if(want.length)bits.push(`I couldn't find ${list(want.map(c=>LABEL[c]))} close enough to this route.`);
  if(wet.length)bits.push(`The sea is often rough around ${list([...new Set(wet.map(p=>p.nearest_town))].slice(0,2))} in ${cap(MONTHS[s.month>=0?s.month:now])}, so check before swimming.`);
  const ch=[];if(s.days<21)ch.push(`Make it ${s.days+(s.days<4?1:2)} days`);const has=c=>pl.days.some(d=>d.stops.some(i=>byId[i]&&kind(byId[i])===c)),can=c=>!has(c)&&![...s.cats,...s.boost].includes(c)&&(!s.base||P.some(p=>kind(p)===c&&km(s.base,p)<32));
  for(const c of["Beaches","Waterfalls","Wildlife"])if(can(c)&&ch.length<3)ch.push("Add "+LABEL[c].replace(" spots",""));if(!s.family)ch.push("Make it family-friendly");
  return{...out(bits.join(" "),pl.days.flatMap(d=>d.stops).map(i=>byId[i]).filter(Boolean),{title:pl.title,source:"assistant",days:pl.days},ch.slice(0,4)),links:[...(mo.link?[["Check the costs",mo.link]]:[]),...(pl.url?[["Read the full route",pl.url]]:[])]};
 }
 /* one place */
 if(s.place&&!s.near&&!s.cats.some(c=>c!==byId[s.place].category)&&!s.more){const p=byId[s.place],t=[first(p.description),p.access&&"Getting there: "+first(p.access),p.best_time&&"Best time: "+first(p.best_time),p.entry_fee&&!/^see/i.test(p.entry_fee)&&"Entry: "+p.entry_fee+"."].filter(Boolean).join(" ");
  return out(`${p.name} is in ${p.district} District, near ${p.nearest_town}. ${t}${p.needs_check?" Some of these details are still approximate.":""}`,[p],null,[`What can I visit near ${p.name}?`,`Plan 2 days near ${p.nearest_town}`])}
 /* a list, near somewhere or across the island */
 const pp=s.place&&byId[s.place],at=pp?{name:pp.name,lat:pp.lat,lon:pp.lon}:s.base,PX=pp?P.filter(p=>p.id!==pp.id):P;
 let L=[],r=0;
 if(at){for(r of s.district?[60]:[25,45,80]){L=distinct(rank(PX,s,pop,at,r),6,!s.cats.length);if(L.length>=4)break}L.sort((a,b)=>km(at,a)-km(at,b))}
 else{const reg=s.region&&BASES.filter(b=>b.region===s.region),PR=reg?P.filter(p=>{let b=null,d=1e9;for(const x of BASES){const k=km(x,p);if(k<d){d=k;b=x}}return b.region===s.region}):P;L=distinct(rank(PR,s,pop),6,!s.cats.length||s.cats.length>1)}
 const what=s.sublab.length?list([...new Set(s.sublab)]):s.cats.length?list(s.cats.map(c=>LABEL[c])):"places to visit",fam=s.family?"family-friendly ":s.easy?"easy ":"",where=at?` near ${at.name}`:s.region?` in ${({north:"the north",east:"the east",south:"the south",hills:"the hill country",culture:"the Cultural Triangle"})[s.region]}`:" in Sri Lanka";
 if(!L.length)return out(`I couldn't find ${s.more?"any more ":""}${fam}${what}${where} on our map.`,[],null,at?[`What can I visit near ${at.name}?`]:START);
 const far=at?Math.round(km(at,L[L.length-1])):0,sea=s.month>=0||L.some(p=>season(p,now)<0)?seaNote(L,s.month>=0?s.month:now):"";
 const chips=at?[`Plan 2 days in ${at.name}`,`More near ${at.name}`,s.cats.includes("Waterfalls")?`Beaches near ${at.name}`:`Waterfalls near ${at.name}`]:["Show me more",`Plan a 7-day trip`,s.family?"What can I do in Ella for two days?":"Find family-friendly activities"];
 return out(`Here are ${L.length} ${fam}${what}${where}${at&&far>1?`, all within ${far} km in a straight line`:""}.${sea}`,L,null,pp?chips.filter(c=>!/^Plan/.test(c)):chips);
}
const cap=t=>t[0].toUpperCase()+t.slice(1);
function seaNote(L,m){const b=L.filter(p=>/Beaches|Water sports/.test(kind(p)));if(!b.length)return"";const bad=b.filter(p=>season(p,m)<0);if(bad.length===b.length)return` The sea there is often rough in ${cap(MONTHS[m])}, so check before swimming.`;return bad.length?` Some of these have rough seas in ${cap(MONTHS[m])}.`:` ${cap(MONTHS[m])} is usually a good month for the sea here.`}
const LABEL={"Waterfalls":"waterfalls","Beaches":"beaches","Hikes & viewpoints":"hikes and viewpoints","Camping":"camping spots","Lakes, rivers & springs":"lakes, rivers and springs","Caves":"caves","Wildlife":"wildlife spots","Water sports":"water sports spots","Heritage":"heritage sites","Hill country":"tea estates, gardens and hill country sights"};
export const START=["What can I do in Ella for two days?","Find beaches near Galle","Plan a seven-day trip under USD 1,000","Find family-friendly activities","What can I visit near Kandy?"];
