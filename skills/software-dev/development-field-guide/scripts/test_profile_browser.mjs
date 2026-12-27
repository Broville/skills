/** Verify actual assembled guide profile viewport + displayed annotation frame; no install/publication. */
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const url=process.argv[2];assert(url,'Usage: node scripts/test_profile_browser.mjs <approved local guide URL>');
const base=new URL(url);
assert(['localhost','127.0.0.1','[::1]'].includes(base.hostname)||process.env.ALLOW_APPROVED_GUIDE_URL==='1','Only local or explicitly approved guide URL');
function verifyGeometry(o,expected){
 assert.deepEqual(o.native,expected,'actual decoded image must match declared viewport');
 assert.deepEqual(o.declared,expected,'reserved image dimensions must match declared viewport');
 const ratio=expected[0]/expected[1];
 for(const [name,b] of Object.entries({frame:o.frame,image:o.image})){
  assert(b.width>0&&b.height>0,name+' visible');
  assert(Math.abs(b.height-b.width/ratio)<=1.1,name+' does not preserve true native aspect');
 }
 for(const k of ['x','y','width','height'])assert(Math.abs(o.frame[k]-o.image[k])<=1.1,'image and annotation frame do not coincide: '+k);
}
const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--no-sandbox']});
let count=0,negatives=0;
try{
 const read=async f=>{const r=await fetch(new URL(f,base));assert(r.ok);return r.json()};
 const [d,c]=await Promise.all([read('guide.json'),read('reference-catalog.json')]);
 for(const mode of ['Tablet','Mobile']){
  const declared=d.viewportProfiles[mode];
  // Exercise the guide on its actual representative viewport; test portrait where that capture exists.
  for(const orientation of ['landscape','portrait']){
   const [width,height]=declared[orientation];
   const context=await browser.newContext({viewport:{width,height},hasTouch:true,isMobile:true});
   const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(url);await page.waitForFunction(()=>document.querySelector('#guideBadge')?.textContent.startsWith('Guide '));
   assert.deepEqual(await page.locator('.view-modes button').allTextContents(),['Full','Tablet','Mobile']);
   assert.equal(await page.getByRole('button',{name:'Full',exact:true}).getAttribute('aria-pressed'),'true');assert.equal(await page.locator('.orientation-modes').count(),0);
   for(const set of d.sets.filter(s=>d.currentSets.includes(s.id))){
    for(const [sid,v] of Object.entries(set.profileOrientationViews?.[mode]?.[orientation]||(!set.profileOrientationViews?.[mode]?set.profileViews?.[mode]:{})||{})){
     for(const [pageNumber,rec] of (v.pages||[v]).entries()){
     const cap=d.captures[rec.id],expected=[cap.asset.viewport.width,cap.asset.viewport.height];
     if((expected[0]>expected[1]?'landscape':'portrait')!==orientation)continue;
     assert.deepEqual(expected,declared[orientation]);
     assert.deepEqual(d.assetSizes[cap.asset.file],expected);
     await page.selectOption('#build',set.id);
     const chapter=c.chapters.find(ch=>ch.id===c.screens[sid].chapter);
     if(await page.locator('#navigation').isVisible())await page.locator('#navigation').getByRole('button',{name:chapter.name,exact:true}).click();
     await page.getByRole('button',{name:mode,exact:true}).click();
     const choice=page.locator('.orientation-modes').getByRole('button',{name:orientation==='landscape'?'Landscape':'Portrait',exact:true});if(await choice.count())await choice.click();
     await page.locator('[data-screen="screen:'+sid+'"]').click();
     const box=page.locator('#screen-'+sid);if(pageNumber)await box.locator('.capture-page-select').selectOption(rec.id);const frame=box.locator('[data-reference-frame]'),img=frame.locator('img');
     await img.evaluate(e=>e.decode());
     const measure=()=>frame.evaluate(f=>{const im=f.querySelector('img');const rect=e=>{const {x,y,width,height}=e.getBoundingClientRect();return{x,y,width,height}};return{native:[im.naturalWidth,im.naturalHeight],declared:[Number(im.getAttribute('width')),Number(im.getAttribute('height'))],frame:rect(f),image:rect(im)}});
     verifyGeometry(await measure(),expected);
     assert.deepEqual(await box.locator('.legend .term').evaluateAll(rows=>rows.map(r=>r.dataset.term)),[sid,...cap.order]);
     // Deliberate bad-layout negatives, only in disposable browser DOM; then restore.
     if(negatives===0){
      const initial=await measure();assert.throws(()=>verifyGeometry(initial,[expected[0]+17,expected[1]]));negatives++;
      await frame.evaluate(f=>{f.style.height=f.getBoundingClientRect().width+'px'});const square=await measure();assert.throws(()=>verifyGeometry(square,expected));negatives++;
      await frame.evaluate(f=>f.style.removeProperty('height'));verifyGeometry(await measure(),expected);
      await img.evaluate(im=>{im.style.height=im.getBoundingClientRect().width+'px'});const stretched=await measure();assert.throws(()=>verifyGeometry(stretched,expected));negatives++;
      await img.evaluate(im=>im.style.removeProperty('height'));verifyGeometry(await measure(),expected);
     }
     count++;assert.deepEqual(errors,[]);
     }
    }
   }
   await context.close();
  }
 }
 assert(count>0,'no native current profile tested');assert.equal(negatives,3);console.log('PASS profile viewport + decoded image + display frame + legend order',count,'captures; 3 corruption negatives');
}finally{await browser.close()}
