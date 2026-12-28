/** Actual local browser: full current inventories, exact continuation and scoped feedback. */
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
const {chromium}=createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const url=process.argv[2],origin=new URL(url);assert(['localhost','127.0.0.1','[::1]'].includes(origin.hostname));
const index=await(await fetch(new URL('guide.json',origin))).json();
const evidence=process.env.SCREENSHOT_DIR;if(evidence)await fs.mkdir(evidence,{recursive:true});
const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--no-sandbox']});
try{
 for(const [name,width,height,touch] of [['Desktop',1366,900,false],['Tablet',820,1180,true],['Mobile',400,880,true]]){
  const context=await browser.newContext({viewport:{width,height},hasTouch:touch,isMobile:touch,permissions:['clipboard-read','clipboard-write']});
  const p=await context.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
  const activate=loc=>touch?loc.tap():loc.click();
  await p.goto(url);await p.locator('#screen-HM000').waitFor();
  assert.deepEqual(await p.locator('#build option:not([disabled])').evaluateAll(o=>o.map(x=>x.value)),['prod-1-2-0','canary-1-2-1']);
  assert.equal(await p.locator('#legacy option[value="qa-preview"]').count(),0);
  for(const release of index.currentSets){
   await p.selectOption('#build',release);
   assert.deepEqual(await p.locator('#navigation button').allTextContents(),['Home','Workspace']);
   await activate(p.locator('#navigation').getByRole('button',{name:'Workspace',exact:true}));
   await p.locator('#screen-WS000').waitFor();if(evidence&&release==='canary-1-2-1')await p.screenshot({path:path.join(evidence,name+'-complete-current.png')});
   for(const mode of ['Tablet','Mobile']){
    await activate(p.getByRole('button',{name:mode,exact:true}));
    for(const orientation of ['Landscape','Portrait']){
     await activate(p.locator('.orientation-modes').getByRole('button',{name:orientation,exact:true}));
     await p.locator('#screen-WS000 img').waitFor();
    }
   }
   await activate(p.getByRole('button',{name:'Full',exact:true}));
   await activate(p.locator('#navigation').getByRole('button',{name:'Home',exact:true}));
   // Search while Mobile selected must discover a target only measured on middle Full page.
   await activate(p.getByRole('button',{name:'Mobile',exact:true}));
   await p.locator('#search').fill('HM006');await activate(p.locator('#term-HM006'));
   const screen=p.locator('#screen-HM000'),term=screen.locator('#term-HM006');
   await term.waitFor();assert.equal(await p.getByRole('button',{name:'Full',exact:true}).getAttribute('aria-pressed'),'true');
   assert.equal(await screen.locator('.capture-page-select').inputValue(),'CAP-64f0bf6c93c65c490725135b');
   assert.equal(await screen.locator('.capture-page-select option').count(),3);
   assert.equal(await term.getAttribute('aria-pressed'),'true');
   await screen.locator('.target-outline[data-reference="HM006"]').waitFor({state:'attached'});
   assert.equal(await screen.locator('.target-outline[data-reference="HM006"]').count(),1);
   const frame=screen.locator('[data-reference-frame]');
   await frame.evaluate(el=>el.querySelector('img').decode());await frame.scrollIntoViewIfNeeded();
   const b=index.captures['CAP-64f0bf6c93c65c490725135b'].placements.HM006.bounds;
   await p.waitForFunction(()=>{const x=document.querySelector('#screen-HM000 .target-outline[data-reference="HM006"]');return x?.getBoundingClientRect().width>0});
   const measured=await screen.evaluate(e=>{const f=e.querySelector('[data-reference-frame]').getBoundingClientRect(),o=e.querySelector('.target-outline[data-reference="HM006"]').getBoundingClientRect();return {frame:{x:f.x,y:f.y,width:f.width,height:f.height},outline:{x:o.x,y:o.y,width:o.width,height:o.height}}});
   const {frame:f,outline}=measured,x=f.x+f.width*(b[0]+b[2]/2)/100,y=f.y+f.height*(b[1]+b[3]/2)/100;
   assert(Math.abs(outline.x-(f.x+f.width*b[0]/100))<=3&&Math.abs(outline.y-(f.y+f.height*b[1]/100))<=3,'outline does not match actual rendered target '+JSON.stringify({name,release,measured,b}));
   if(touch)await p.touchscreen.tap(x,y);else{await p.mouse.move(x,y);await p.mouse.click(x,y)}
   assert.equal(await term.getAttribute('aria-pressed'),'false','reverse screenshot hit toggles same stable ID');
   if(!touch){await p.mouse.move(x,y);await screen.locator('.target-outline[data-reference="HM006"].active-outline').waitFor({state:'attached'});await term.hover();await screen.locator('.target-outline[data-reference="HM006"].active-outline').waitFor({state:'attached'});await screen.locator('.leader-line[data-reference="HM006"]').waitFor({state:'attached'});await p.mouse.move(x,y);}
   const rf=await frame.boundingBox();const rx=rf.x+rf.width*(b[0]+b[2]/2)/100,ry=rf.y+rf.height*(b[1]+b[3]/2)/100;if(touch)await p.touchscreen.tap(rx,ry);else await p.mouse.click(rx,ry);
   assert.equal(await term.getAttribute('aria-pressed'),'true');
   if(evidence&&release==='canary-1-2-1'){await term.scrollIntoViewIfNeeded();await p.waitForTimeout(150);await p.screenshot({path:path.join(evidence,name+'-middle-page.png')});}
   await activate(screen.locator('.add-feedback'));
   await activate(screen.locator('.copy-feedback'));await screen.getByText('Copied.',{exact:true}).waitFor();
   const copied=await p.evaluate(()=>navigator.clipboard.readText());
   assert(copied.includes('HM006')&&copied.includes('Full Page 2/3')&&copied.includes('CAP-64f0bf6c93c65c490725135b'));
   assert(copied.includes(index.sets.find(s=>s.id===release).version));
   await p.selectOption('#build',release); // reset screen state without changing saved draft
  }
  await p.selectOption('#preview','qa-preview');
  assert.equal(await p.locator('#build').inputValue(),'');assert.equal(await p.locator('#legacy').inputValue(),'');
  assert.match(await p.locator('.warning').innerText(),/Limited QA Preview.*Workspace only/);
  await p.selectOption('#build','prod-1-2-0');assert.equal(await p.locator('#navigation button').count(),2);
  assert.deepEqual(errors,[]);console.log('PASS',name,'both current releases / complete categories / native profiles / exact middle page search + reverse + copy / isolated preview');await context.close();
 }
}finally{await browser.close()}
