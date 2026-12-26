// Renders link-preview cards listed in tools/share_cards.json (written by build_pages.py) to img/share/<key>.jpg,
// plus the home card icons/share.jpg. Only changed cards are redrawn. Run from the repo root:
//   python3 tools/build_pages.py && node tools/share_cards.js && python3 tools/build_pages.py
const fs=require("fs"),path=require("path"),crypto=require("crypto");const {chromium}=require("playwright");
const root=process.cwd(),cards=JSON.parse(fs.readFileSync("tools/share_cards.json","utf8"));
const P=JSON.parse(fs.readFileSync("places.json","utf8")).filter(p=>!p.dup_of),n=Math.floor(P.length/50)*50;
const GRID=["img/2935aef0f0a5.jpg","img/a599d3e8a382.jpg","img/4cffa47da516.jpg","img/564bbf4bdad6.jpg"];
for(const k of ["plan","budget","stays","weather"])if(cards[k]&&!cards[k].img)cards[k].grid=GRID;/* trip tools show the same four photos as the home card */
cards.__home={title:`Discover ${n}+ Places to Visit in Sri Lanka`,kicker:"Free Travel Map",sub:"Waterfalls, beaches, hikes, wildlife and heritage",color:"#1a56a0",icon:"",
  grid:GRID,out:"icons/share.jpg"};
const doneF="tools/share_cards_done.json",done=fs.existsSync(doneF)?JSON.parse(fs.readFileSync(doneF,"utf8")):{};
const tpl=fs.readFileSync("tools/share_card.html","utf8");
(async()=>{fs.mkdirSync("img/share",{recursive:true});const b=await chromium.launch();
 let made=0;const todo=Object.entries(cards);
 // Four pages draw side by side: a full redraw is more than 900 cards
 await Promise.all(Array.from({length:4},async()=>{const pg=await b.newPage({viewport:{width:1200,height:630}});
  while(todo.length){const [k,d]=todo.shift(),out=d.out||`img/share/${k}.jpg`;
   const h=crypto.createHash("sha1").update(tpl+JSON.stringify(d)).digest("hex").slice(0,16);
   if(done[k]===h&&fs.existsSync(out))continue;
   await pg.goto("file://"+path.join(root,"tools/share_card.html"));await pg.evaluate(d=>window.fill(d),d);
   await pg.screenshot({path:out,type:"jpeg",quality:76});done[k]=h;made++}}));
 for(const k of Object.keys(done))if(!cards[k]){delete done[k];try{fs.unlinkSync(`img/share/${k}.jpg`)}catch(_){}}
 fs.writeFileSync(doneF,JSON.stringify(Object.fromEntries(Object.keys(cards).map(k=>[k,done[k]])),null,0).replace(/,"/g,',\n"'));await b.close();console.log(`${made} cards drawn, ${Object.keys(cards).length} in total`)})();
