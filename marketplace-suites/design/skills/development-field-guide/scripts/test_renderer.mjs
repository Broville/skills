import assert from 'node:assert/strict';
import fs from 'node:fs';
const source=fs.readFileSync(new URL('../templates/guide/guide.js',import.meta.url),'utf8');
const resolver=fs.readFileSync(new URL('../templates/guide/catalog-resolver.js',import.meta.url),'utf8');
const {adaptCatalog,resolveRelease,pickReference}=await import('data:text/javascript;base64,'+Buffer.from(resolver).toString('base64'));
const manifest=JSON.parse(fs.readFileSync(new URL('../templates/guide/guide.json',import.meta.url))),catalog=JSON.parse(fs.readFileSync(new URL('../templates/guide/reference-catalog.json',import.meta.url)));
const data=adaptCatalog(catalog,manifest);assert.equal(data.sets.length,3);assert.equal(data.sets[0].fullViews.HM000.length,2);assert.equal(data.sets[0].fullViews.HM000[0].termOverrides.HM006.verified,false);assert.equal(data.sets[0].fullViews.HM000[1].termOverrides.HM006.verified,true);assert.equal(data.currentSets.length,2);assert.equal(Object.keys(data.sets[0].menuImages).length,2);
assert.equal(Object.keys(data.sets[0].menuImages)[0],Object.keys(data.sets[1].menuImages)[0]);
const delta=structuredClone(manifest);delta.sets.push({id:'new',baseSet:manifest.currentSets[0],environment:'Production',version:'1.2.1',label:'example next',detail:'test',note:'test',revalidationNote:'test only',captures:{},revalidatedScreens:['HM000','HM007']});assert.deepEqual(resolveRelease(delta,'new').captures,manifest.sets[0].captures);delta.sets.at(-1).revalidatedScreens=[];assert.throws(()=>resolveRelease(delta,'new'));
const termsFixture=Object.entries(manifest.captures[Object.keys(manifest.captures)[0]].placements).map(([id,t])=>({id,...t}));assert.equal(pickReference(termsFixture,60,50).id,'HM004');assert.equal(pickReference(termsFixture,94,84).id,'HM002');assert.equal(pickReference(termsFixture.map(t=>({...t,verified:false})),60,50),null);
const fn=name=>Function('return '+source.match(new RegExp('export (function '+name+'[\\s\\S]*?\\n})\\n'))[1])();
const key=Function('return '+source.match(/export (function scopeKey[^\n]+)\n/)[1])();
const toggle=fn('toggleReference'),add=fn('addReferences'),geometry=fn('outlineBoundary'),whole=fn('wholeScreenId'),distinct=fn('hasDistinctDescription');
assert.equal(whole('prod','deck'),whole('canary','deck'));assert.notEqual(whole('prod','deck'),whole('prod','mobile'));assert.equal(distinct('Panel heading','Panel heading'),false);assert.equal(distinct('Panel heading','Control label'),true);
assert.notEqual(key('prod','home','x'),key('canary','home','x'));assert.notEqual(key('prod','home','x'),key('prod','home','y'));
const state={selected:new Set,added:[],happened:'one',expected:'two'},other={selected:new Set,added:[],happened:'',expected:''},terms=new Map(Array.from({length:25},(_,i)=>['ID'+i,{id:'ID'+i,title:'Term '+i}]));
for(const id of terms.keys())toggle(state,id);add(state,terms);assert.equal(state.added.length,25);assert.equal(other.selected.size,0);toggle(state,'ID2');assert.equal(state.added.length,25);add(state,terms);assert.equal(state.added.length,24);assert.equal(state.happened,'one');assert.equal(state.expected,'two');
const zero=whole('prod','deck');terms.set(zero,{id:zero,title:'Whole screen'});toggle(state,zero);add(state,terms);assert.ok(state.added.some(t=>t.id===zero));assert.ok(state.added.some(t=>t.id==='ID1'));
const f={left:20,top:40,width:844,height:390},w={left:10,top:10};
for(const b of [[0,0,100,100],[31.75,49.74,33.41,40.51],[32.82,47.18,8.41,5.13],[52.42,65.25,45.08,34.75]]){
 const h=geometry(f,w,b,true),v=geometry(f,w,b,false);assert.deepEqual(h.rect,v.rect);assert.equal(h.endpoint[0],h.rect.x+h.rect.width);assert.equal(v.endpoint[1],v.rect.y+v.rect.height)
}
assert.ok(!/\.focus\(|scrollIntoView\(|\.select\(/.test(source));console.log('PASS renderer: catalog adaptation, delta reuse, verified nested target, same-screen 25-item selection, replace preserves text, scope isolation, outline geometry, no auto focus/scroll');

assert.match(source,/termCard\(t,source,screen,screenId\?\?t\.group,/,'Card scope must outrank capture hierarchy group');

assert.equal(data.sets[0].profileOrientationViews.Tablet.landscape.HM007.pages.length,2);assert.equal(data.sets[0].profileOrientationViews.Mobile.portrait.HM007.pages.length,2);assert.deepEqual(data.sets[0].profileOrientationViews.Mobile.portrait.HM007.nativeSize,[400,880]);assert.equal(data.sets[0].profileOrientationViews.Tablet.portrait.HM007.nativeSize[0],820);

const reserved={id:'COMPOSITE',verified:true,bounds:[1,1,30,30],hitTarget:false},direct={id:'DIRECT',verified:true,bounds:[1,1,30,30]};
assert.equal(pickReference([reserved,direct],15,15).id,'DIRECT');
assert.equal(pickReference([reserved],15,15),null);

// The copied source label must not repeat an ordinal already present in the
// verified native capture label. Keep the active page and descriptive label.
const sourceLabelBody=source.match(/(function sourceLabel[\s\S]*?\n})\n/)[1];
const a={captureId:'first',captureLabel:'Mobile Portrait'},b={captureId:'second',captureLabel:'Mobile Portrait · Page 2 of 2'};
const labelFor=(mode,v)=>Function('captureOptions','viewMode','return '+sourceLabelBody)(()=>[a,b],mode)('screen',v);
assert.equal(labelFor('Mobile',a),'Mobile Portrait · Page 1/2');
assert.equal(labelFor('Mobile',b),'Mobile Portrait · Page 2 of 2');
assert.equal(labelFor('Full',{captureId:'second',captureLabel:'Page 2 of 2'}),'Full Page 2/2');
console.log('PASS source labels: native page ordinal appears once');
