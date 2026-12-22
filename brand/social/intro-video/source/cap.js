// node cap.js <outdir> <real|local>
const {chromium}=require('playwright');const fs=require('fs');const out=process.argv[2],real=process.argv[3]==='real';fs.mkdirSync(out,{recursive:true});
const isl=JSON.parse(fs.readFileSync('/tmp/v/isl.json'))[0].geojson;
const style={version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',sources:{i:{type:'geojson',data:isl}},layers:[{id:'b',type:'background',paint:{'background-color':'#a0bfff'}},{id:'l',type:'fill',source:'i',paint:{'fill-color':'#f8f4f0'}}]};
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2.5,isMobile:true,hasTouch:true,serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('lm_intro',Date.now());localStorage.setItem('lm_chint','1')});
const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('**/*',r=>{const u=r.request().url();if(u.startsWith('http://localhost')||/fonts\.(googleapis|gstatic)\.com/.test(u))return r.continue();if(u.includes('openfreemap')){if(real)return r.continue();if(u.includes('/styles/'))return r.fulfill({json:style})}return r.abort()});
await p.goto('http://localhost:8123/index.html');const w=real?9000:3000;await p.waitForTimeout(w);
await p.screenshot({path:out+'/a.png'});
await p.click('.chip:has-text("Waterfalls")');await p.waitForTimeout(w/2);await p.screenshot({path:out+'/b.png'});
await p.evaluate(()=>openPlace('W-010'));await p.waitForTimeout(w);await p.screenshot({path:out+'/c.png'});
console.log(JSON.stringify(await p.evaluate(()=>{const s=document.querySelector('#sheet').getBoundingClientRect();const o={sheet:s.y};document.querySelectorAll('.chip').forEach((x,i)=>{if(i<2)o['chip'+i]=x.getBoundingClientRect()});document.querySelectorAll('#sheet button,#sheet a').forEach(x=>{if(/Directions/.test(x.textContent))o.dir=x.getBoundingClientRect()});return o})));
await b.close()})();
