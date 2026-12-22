// node shot.js WxH outdir t,t,t | from-to@fps
const {chromium}=require('playwright');const fs=require('fs');const [,,sz,dir,ts]=process.argv;const [w,h]=sz.split('x').map(Number);fs.mkdirSync(dir,{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:8124/film.html');await p.evaluate(()=>ready);
if(fs.existsSync('/tmp/v/web/tap.json'))await p.evaluate(d=>setTap(d),JSON.parse(fs.readFileSync('/tmp/v/web/tap.json')));
let L;if(ts.includes('@')){const [r,f]=ts.split('@');const [a,z]=r.split('-').map(Number);L=[];for(let i=a;i<z;i++)L.push([i,i/f])}else L=ts.split(',').map((t,i)=>[i,+t]);
const c=await p.context().newCDPSession(p);
for(const [i,t] of L){await p.evaluate(t=>seek(t),t);const r=await c.send('Page.captureScreenshot',{format:'jpeg',quality:93});fs.writeFileSync(`${dir}/${String(i).padStart(5,'0')}.jpg`,Buffer.from(r.data,'base64'))}
await b.close()})();
