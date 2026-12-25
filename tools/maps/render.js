// Used by print_maps.py: turns each map page into a PDF and a large PNG. Argument: JSON list of [html, pdf, png].
const {chromium}=require("playwright");
(async()=>{const b=await chromium.launch(),pg=await b.newPage({viewport:{width:794,height:1122},deviceScaleFactor:2.5});
 for(const [src,pdf,png] of JSON.parse(process.argv[2])){await pg.goto("file://"+src);await pg.evaluate(()=>document.fonts.ready);
  await pg.pdf({path:pdf,preferCSSPageSize:true,printBackground:true});await pg.screenshot({path:png})}
 await b.close()})();
