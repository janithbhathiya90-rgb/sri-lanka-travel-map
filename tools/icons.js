// Draws every app icon size from icons/icon.svg. Run from the repo root: node tools/icons.js
const fs=require("fs"),{chromium}=require("playwright");
const svg=fs.readFileSync("icons/icon.svg","utf8");
// Phones cut these to their own shape, so they are full squares with a smaller pin
const square=k=>svg.replace(' rx="112"',"").replace(/(<\/defs><rect[^>]*>)(.*)<\/svg>/s,`$1<g transform="translate(256 256) scale(${k}) translate(-256 -256)">$2</g></svg>`);
const L=[["icons/favicon-32.png",32,svg],["icons/icon-192.png",192,svg],["icons/icon-512.png",512,svg],["icons/icon-maskable-192.png",192,square(.82)],["icons/icon-maskable-512.png",512,square(.82)],
 ["icons/apple-touch-icon.png",180,square(.9)],["store/play-store-icon-512.png",512,square(.9)],["store/app-store-icon-1024.png",1024,square(.9)]];
(async()=>{const b=await chromium.launch(),p=await b.newPage();
 for(const [out,n,s] of L){await p.setViewportSize({width:n,height:n});await p.setContent(`<style>*{margin:0}svg{display:block;width:${n}px;height:${n}px}</style>${s}`);await p.screenshot({path:out,omitBackground:s===svg})}
 await b.close()})();
