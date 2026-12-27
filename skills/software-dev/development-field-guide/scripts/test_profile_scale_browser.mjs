/** Real browser common physical scale test for an assembled authorized guide. */
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),{chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const url=process.argv[2];assert(url,'Provide approved preview URL');const base=new URL(url);
assert(['localhost','127.0.0.1','[::1]'].includes(base.hostname)||process.env.ALLOW_APPROVED_GUIDE_URL==='1');
const load=async f=>{const r=await fetch(new URL(f,base));assert(r.ok);return r.json()};
const [d,c]=await Promise.all([load('guide.json'),load('reference-catalog.json')]);
const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--no-sandbox']});
const close=(a,b)=>Math.abs(a-b)<=2;
function compare(a,b){assert(close(a.width,b.height)&&close(a.height,b.width),'native rotated displayed sides must swap within 2 CSS pixels: '+JSON.stringify({a,b}))}
let captures=0,pairs=0,hits=0,negative=0,feedback=0;
try{for(const width of [1366,820,400]){
 const height=width===400?880:900,touch=width<900,ctx=await browser.newContext({viewport:{width,height},hasTouch:touch,isMobile:touch,permissions:['clipboard-read','clipboard-write']});
 const page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(url);await page.waitForFunction(()=>document.querySelector('#guideBadge')?.textContent.startsWith('Guide '));
 assert.equal(await page.locator('.orientation-modes').count(),0);
 for(const set of d.sets.filter(s=>d.currentSets.includes(s.id)))for(const mode of ['Tablet','Mobile']){
  const modes=set.profileOrientationViews?.[mode];if(!modes?.landscape||!modes?.portrait)continue;
  for(const sid of Object.keys(modes.landscape).filter(id=>modes.portrait[id])){
   const measured={landscape:[],portrait:[]};
   await page.selectOption('#build',set.id);
   if(await page.locator('#navigation').isVisible())await page.locator('#navigation').getByRole('button',{name:c.chapters.find(ch=>ch.id===c.screens[sid].chapter).name,exact:true}).click();
   await page.getByRole('button',{name:mode,exact:true}).click();
   let selectedReference=null;
   for(const orientation of ['landscape','portrait']){
    await page.locator('.orientation-modes').getByRole('button',{name:orientation==='landscape'?'Landscape':'Portrait',exact:true}).click();
    await page.locator('[data-screen="screen:'+sid+'"]').click();
    const v=modes[orientation][sid];
    for(const [i,rec] of (v.pages||[v]).entries()){
     const cap=d.captures[rec.id],box=page.locator('#screen-'+sid),frame=box.locator('[data-reference-frame]'),img=frame.locator('img');
     if(v.pages?.length>1)await box.locator('.capture-page-select').selectOption(rec.id);
     await img.evaluate(e=>e.decode());await frame.scrollIntoViewIfNeeded();
     const r=await frame.boundingBox(),im=await img.boundingBox(),size=d.assetSizes[cap.asset.file];
     assert(close(r.height,r.width*size[1]/size[0])&&close(r.width,im.width)&&close(r.height,im.height)&&close(r.x,im.x)&&close(r.y,im.y),'display preserves natural geometry');
     measured[orientation].push({width:r.width,height:r.height});captures++;
     // Find a genuinely addressable direct target and its native reverse hit witness.
     const hit=await frame.evaluate(async(f,cap)=>{const {pickReference}=await import('./catalog-resolver.js');const b=f.getBoundingClientRect(),terms=Object.entries(cap.placements).map(([id,t])=>({id,...t}));for(const t of [...terms].reverse()){if(t.hitTarget===false||!t.verified)continue;for(const q of t.segments||[t.bounds])for(const u of [.5,.25,.75])for(const v of [.5,.25,.75]){const x=q[0]+q[2]*u,y=q[1]+q[3]*v;if(pickReference(terms,x,y)?.id===t.id)return{id:t.id,x:b.x+b.width*x/100,y:b.y+b.height*y/100}}}return null},cap);
     assert(hit,'native direct witness');const row=box.locator('#term-'+hit.id);const before=await row.getAttribute('aria-pressed');
     if(!touch){await page.mouse.move(hit.x,hit.y);await page.waitForTimeout(60);assert(await row.evaluate(e=>e.classList.contains('reference-hover')),'reverse hover')}
     if(touch)await page.touchscreen.tap(hit.x,hit.y);else await page.mouse.click(hit.x,hit.y);
     assert.notEqual(await row.getAttribute('aria-pressed'),before,'reverse select');hits++;if(before==='true'){if(touch)await page.touchscreen.tap(hit.x,hit.y);else await page.mouse.click(hit.x,hit.y);assert.equal(await row.getAttribute('aria-pressed'),'true')}
     await row.scrollIntoViewIfNeeded();await page.waitForTimeout(60);
     if(await row.getAttribute('aria-pressed')==='true'){
      assert(await box.locator('svg rect[data-reference="'+hit.id+'"]').count(),'selected outline');assert(await box.locator('svg path[data-reference="'+hit.id+'"]').count(),'selected leader');
      selectedReference=hit.id;
     }
     if(orientation==='portrait'&&selectedReference){await box.locator('.add-feedback').click();await box.locator('.copy-feedback').click();const copy=await page.evaluate(()=>navigator.clipboard.readText());assert(copy.includes(selectedReference)&&copy.includes(rec.label),'feedback includes actual reference and page label');feedback++}
    }
   }
   for(const a of measured.landscape)for(const b of measured.portrait){compare(a,b);pairs++}
   // An independent portrait width fit is a deliberate detectable regression.
   if(!negative){const frame=page.locator('#screen-'+sid+' [data-reference-frame]');const original=await frame.evaluate(f=>f.style.width);await frame.evaluate(f=>f.style.width='100%');const b=await frame.boundingBox();assert.throws(()=>compare(measured.landscape[0],b));await frame.evaluate((f,v)=>f.style.width=v,original);negative++}
  }
 }
 assert.deepEqual(errors,[]);await ctx.close();console.log('PASS common physical scale',width,'CSS viewer width');
}
assert(captures>0&&pairs>0&&hits>0&&feedback>0&&negative===1);console.log(JSON.stringify({captures,pairs,hits,feedback,negative}));
}finally{await browser.close()}
