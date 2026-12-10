const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const root='file:///home/claude/nodit/site/';
const errs=[];
for (const [name,w,h] of [['index.html',1440,900],['deportistas.html',1440,900],['index.html',390,844],['contacto.html',390,844]]){
 const p=await b.newPage({viewport:{width:w,height:h}});
 p.on('pageerror',e=>errs.push(name+': '+e.message));
 await p.goto(root+name); await p.waitForTimeout(500);
 await p.screenshot({path:`shots/${name}-${w}.png`});
 if(w===390){ const btn=await p.$('[data-act="toggleMenu"]'); if(btn){await btn.click(); await p.waitForTimeout(200); await p.screenshot({path:`shots/${name}-${w}-menu.png`});} }
 await p.close();}
// form flow on contacto desktop
const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto(root+'contacto.html'); await p.waitForTimeout(300);
await p.click('[data-act="pickDeportista"] >> nth=0').catch(e=>errs.push('pick '+e.message));
await p.click('[data-act="submit"]').catch(e=>errs.push('submit '+e.message));
await p.waitForTimeout(300);
const f=await p.$('#diagnostico'); await f.screenshot({path:'shots/form-sent.png'});
console.log(JSON.stringify(errs));
await b.close();})();
