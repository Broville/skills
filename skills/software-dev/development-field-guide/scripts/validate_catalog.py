#!/usr/bin/env python3
"""Validate version-neutral catalog + release/capture index. No hosting."""
import argparse,json,re,sys,math,struct
from pathlib import Path
from datetime import datetime
from validate_guide import capture_asset,sha,require,when
from release_coverage import resolve_release,validate_coverage
def load(p):
 def pairs(items):
  result={}
  for key,value in items:
   require(key not in result,'duplicate JSON key: '+key)
   result[key]=value
  return result
 return json.loads(Path(p).read_text(),object_pairs_hook=pairs)
def guide_version(index):
 value=index.get('guideVersion','');require(isinstance(value,str) and re.fullmatch(r'\d+\.\d+\.\d+',value) is not None,'guideVersion must be independent numeric semver')
 parts=tuple(map(int,value.split('.')))
 active=[s for s in index['sets'] if s['id'] in index['currentSets']]
 prod=[s for s in active if s['environment'].lower()=='production']
 if prod:
  require(len(prod)==1,'one current Production release');m=re.match(r'^(\d+)\.(\d+)\.',prod[0]['version']);require(m is not None,'Production game version must contain major/minor');require(parts[:2]==tuple(map(int,m.groups())),'guide major/minor must match current Production')
 return parts
def check_guide_revision(old,new):
 a,b=guide_version(old),guide_version(new)
 if a[:2]==b[:2]:require(b[2]==a[2]+1,'every game release or guide-only publication increments guide patch exactly once')
 else:require(b[2]==0,'Production major/minor change resets independent guide patch to zero')
def validate_hit_roles(cap):
 # A disabled direct hit is never an unexplained escape hatch. Existing legacy
 # captures retain immutable history; apply this gate to active capture pages.
 placements={r:t for r,t in cap["placements"].items() if t.get("verified") and t.get("bounds")}
 def boxes(t):return t.get("segments") or [t["bounds"]]
 def area(t):return sum(a[2]*a[3] for a in boxes(t))
 def key(r):return (area(placements[r]),r.rstrip("0123456789"),int(re.search(r"\d+$",r).group()))
 def contains(t,x,y):return any(a<=x<=a+w and b<=y<=b+h for a,b,w,h in boxes(t))
 direct={r for r,t in placements.items() if t.get("hitTarget") is not False}
 for r,t in placements.items():
  if r in direct:continue
  role=t.get("hitRole")
  require(role in ("parent","alias") and bool(t.get("hitReason")),"excluded verified target requires explicit parent or alias reason: "+r)
  if role=="alias":
   target=t.get("hitAliasOf")
   require(target in direct and boxes(placements[target])==boxes(t) and placements[target].get("hitCanonical") is True and bool(placements[target].get("hitCanonicalReason")),"alias needs exact equal-box canonical enabled target: "+r)
  else:
   # Parent retains legend target, but may not mask an independently reachable pixel.
   order=sorted(direct|{r},key=key)
   for a,b,w,h in boxes(t):
    for i in range(1,40):
     for j in range(1,40):
      x=a+w*i/40;y=b+h*j/40
      winner=next((k for k in order if contains(placements[k],x,y)),None)
      require(winner!=r,"parent has independently addressable measured geometry; enable direct hit: "+r)
 # Equal-box active duplicates are ambiguous: preserve the old reference as
 # explicit alias and give the actual specific direct target the hit.
 seen={}
 for r in direct:
  shape=tuple(tuple(b) for b in boxes(placements[r]))
  require(shape not in seen,"ambiguous equal-box direct targets: "+r+" / "+str(seen.get(shape)))
  seen[shape]=r
 # Every enabled target must have a deterministic independent hit according
 # to the same smallest-area ordering as the browser resolver.
 order=sorted(direct,key=key)
 steps=sorted(range(1,40),key=lambda n:abs(n-20))
 for r in direct:
  earlier=order[:order.index(r)]
  reachable=any(not any(contains(placements[k],a+w*x/40,b+h*y/40) for k in earlier)
                for a,b,w,h in boxes(placements[r]) for x in steps for y in steps)
  require(reachable,"enabled reference has no independently addressable hit: "+r)

def validate_legend_order(cap,captures,allowed_sources):
 p=cap["placements"];order=cap.get("order");parents=cap.get("legendParents");ev=cap.get("legendOrderEvidence")
 require(isinstance(order,list) and set(order)==set(p) and len(order)==len(p),"profile legend order must explicitly cover visible refs")
 require(isinstance(parents,dict) and isinstance(ev,dict) and bool(ev.get("method")),"profile legend hierarchy and ordering evidence required")
 source_ids=ev.get("fullCaptureIds",[]);reasons=ev.get("parentEvidence",{})
 require(isinstance(source_ids,list) and len(source_ids)==len(set(source_ids)) and set(source_ids)<=set(allowed_sources),"legend anchors must be corresponding actual Full captures")
 require(source_ids or bool(ev.get("nativeOrderReason")),"profile legend needs Full anchors or native order evidence")
 require(set(reasons)==set(parents) and all(str(x).strip() for x in reasons.values()),"legend parent relationship needs evidence")
 pos={r:n for n,r in enumerate(order)}
 for child,parent in parents.items():
  require(child in p and parent in p and pos[parent]<pos[child],"legend parent must precede child")
 # Native semantic ancestor chains are nearest-first, independent of catalog allocation.
 for child,t in p.items():
  if "semanticAncestorIds" not in t:continue
  chain=t["semanticAncestorIds"]
  require(isinstance(chain,list) and len(chain)==len(set(chain)) and child not in chain,"native semantic ancestor chain")
  nearest=next((r for r in chain if r in p and p[r].get("verified") and p[r].get("bounds")),None)
  require(parents.get(child)==nearest,"legend must use nearest visible measured native semantic ancestor")

 for r in order:
  descendants=[]
  for child in order:
   q=child
   while q in parents:
    q=parents[q]
    if q==r:descendants.append(pos[child]);break
  require(descendants==list(range(pos[r]+1,pos[r]+1+len(descendants))),"legend parent subtree must remain contiguous")
 anchors=[]
 for cid in source_ids:
  src=captures[cid]
  require(src["screen"]==cap["screen"],"legend anchors must belong to same logical screen")
  for rid in src.get("order",list(src["placements"])):
   if rid not in anchors:anchors.append(rid)
   par=src.get("legendParents",{}).get(rid) or src["placements"][rid].get("parent")
   if rid in p and par in p:
    q=rid;chain=[]
    while q in parents:q=parents[q];chain.append(q)
    require(par in chain or bool(ev.get("responsiveOrderReason")),"profile must retain measured Full semantic ancestry")
 if not ev.get("responsiveOrderReason"):
  for parent in {None,*parents.values()}:
   shared=[r for r in anchors if r in p and parents.get(r)==parent]
   require(shared==sorted(shared,key=pos.get),"profile sibling order must preserve Full anchor order")
def validate(cpath,ipath,example=False,previous_catalog=None,previous_index=None):
 c,i=load(cpath),load(ipath); require(c.get('schemaVersion')==1 and i.get('schemaVersion')==2,'schema versions')
 guide_version(i)
 profiles=i.get("viewportProfiles")
 if profiles is not None:
  require(i.get("viewOrder")==["Full","Tablet","Mobile"] and i.get("defaultView")=="Full","current mode order and default")
  require(set(profiles)=={"Full","Tablet","Mobile"},"viewport profile registry")
  for mode in ("Tablet","Mobile"):
   v=profiles[mode];land=v.get("landscape");portrait=v.get("portrait")
   require(isinstance(land,list) and len(land)==2 and all(isinstance(n,int) and not isinstance(n,bool) and n>0 for n in land) and land[0]>land[1] and portrait==land[::-1] and v.get("input")=="touch" and bool(v.get("description")),"representative CSS profile dimensions/orientation/input")
 require(bool(i.get('project')) and i.get('audience') in ('local','private','public'),'project/audience')
 require(i['audience']!='public' or i.get('audienceAuthorized') is True,'public authority')
 refs,screens,cats=c['references'],c['screens'],c['categories']
 for p,cat in cats.items():
  require(re.fullmatch('[A-Z]+',p) is not None and bool(cat['name']),'category prefix/name')
  n=sorted(int(r[len(p):]) for r in refs if re.fullmatch(re.escape(p)+r'\d{3,}',r))
  require(n==list(range(cat['next'])),'allocation must be monotonic and append-only: '+p)
 for r,v in refs.items():
  require(v['id']==r and re.fullmatch('[A-Z]+[0-9]{3,}',r) is not None and v['screen'] in screens,'reference ID/screen')
  require(r.startswith(screens[v['screen']]['category']) and bool(v['title']),'reference parent/title')
  require(all(a not in refs for a in v.get('aliases',[])),'legacy alias conflicts with stable ID')
 for sid,s in screens.items():
  require(s['id']==sid and refs[sid]['kind']=='screen' and refs[sid]['screen']==sid and refs[sid]['title']=='Whole screen','whole screen identity')
  require(len(s['references'])==len(set(s['references'])) and all(refs[r]['kind']=='element' and refs[r]['screen']==sid for r in s['references']),'element membership')
  require(sum(sid in ch['screens'] for ch in c['chapters'])==1,'chapter membership')
 require(set(refs)==set(screens)|{r for s in screens.values() for r in s['references']},'orphan reference')
 for cid,cap in i['captures'].items():
  require(cap['screen'] in screens,'capture screen')
  a=cap['asset'];ex=a.get('kind')=='example';require(not ex or example and i['audience']=='local','example capture requires explicit local illustrative flag')
  require(a.get('privacyReview')=='passed' and all(a.get(k) for k in ['alt','caption','kind','provenance','sha256','viewport']),'capture evidence/privacy')
  v=a['viewport'];require(v['width']>0 and v['height']>0 and bool(v['input']),'viewport provenance')
  path=capture_asset(Path(ipath).parent,a['file'],ex);require(sha(path)==a['sha256'],'asset digest mismatch')
  size=i.get('assetSizes',{}).get(a['file']);require(isinstance(size,list) and len(size)==2 and all(isinstance(x,int) and not isinstance(x,bool) and x>0 for x in size),'capture needs actual intrinsic size')
  if path.suffix.lower()=='.png':
   hdr=path.read_bytes()[:24];require(hdr[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',hdr[16:24]))==size,'PNG intrinsic size mismatch')
  if a.get('sourceSize'):require(a['sourceSize']==size,'crop source size mismatch')
  placements=cap['placements'];require(set(placements).issubset(screens[cap['screen']]['references']),'placement scope')
  order=cap.get('order',list(placements));require(len(order)==len(placements) and set(order)==set(placements),'order exact')
  for rid,t in placements.items():
   b=t.get('bounds')
   if b is not None:require(len(b)==4 and all(isinstance(x,(float,int)) and math.isfinite(x) for x in b) and b[0]>=0 and b[1]>=0 and b[2]>0 and b[3]>0 and b[0]+b[2]<=100.05 and b[1]+b[3]<=100.05,'invalid normalized bounds')
   if t.get('verified'):require(b is not None and bool(t.get('geometryEvidence')),'verified rectangle requires evidence')
   for q in t.get('segments',[]):require(len(q)==4 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in q) and min(q[:2])>=0 and min(q[2:])>0 and q[0]+q[2]<=100.05 and q[1]+q[3]<=100.05,'invalid exact rendered text fragment')
   if t.get('parent'):require(t['parent'] in placements and order.index(t['parent'])<order.index(rid),'parent must precede child')
 sets={s['id']:s for s in i['sets']};require(len(sets)==len(i['sets']) and i['defaultSet'] in i['currentSets'] and set(i['currentSets']).issubset(sets),'release selection')
 resolved={sid:resolve_release(sets,sid) for sid in sets}
 for sid,s in resolved.items():
  require(all(s.get(k) for k in ['environment','version','label','detail','note','sections']),'release metadata')
  require(set(s['sections'])<={ch['id'] for ch in c['chapters']},'unknown category')
  if 'releaseNotes' in s:
   notes=s['releaseNotes'];require(isinstance(notes,list) and bool(notes) and all(isinstance(n,str) and bool(n.strip()) for n in notes),'releaseNotes must be a nonempty array of meaningful strings')
   require(len({n.strip() for n in notes})==len(notes),'duplicate releaseNotes')
  if 'criticalWarning' in s:require(isinstance(s['criticalWarning'],str) and bool(s['criticalWarning'].strip()),'critical warning must be explicit meaningful text')
  require(example or s.get('status')!='example','example release requires flag')
  if s.get('commitTime'):require(re.fullmatch('[0-9a-f]{40,64}',s.get('sourceCommit','')) is not None,'commit time requires exact full hash');when(s,'commitTime',sid)
  for k,v in s['captures'].items():require(v in i['captures'] and i['captures'][v]['screen']==k,'capture mapping mismatch')
 validate_coverage(c,i,sets,resolved,load(previous_index) if previous_index else None)
 checked_hit_caps=set()
 for sid in sets:
  b=resolved[sid]; mapping=b['captures']
  for screen,views in b.get("captureViews",{}).items():
   require(len(views)>=2 and views[0]["id"]==mapping.get(screen),"default capture view must come first")
   require(len({v["id"] for v in views})==len(views) and len({v["label"] for v in views})==len(views),"duplicate capture view")
   require(all(v.get("label") and i["captures"][v["id"]]["screen"]==screen for v in views),"capture view scope")
  for screen,views in b.get('fullViews',{}).items():
   require(screen in mapping and len(views)>=1 and len({v['id'] for v in views})==len(views),'Full pages must be unique and same logical screen')
   require(all(v.get('label') and i['captures'][v['id']]['screen']==screen for v in views),'Full page scope')
  for screen,cov in b.get('listCoverage',{}).items():
   expected=cov['references'];require(cov.get('scope') and cov['observedCount']==len(expected)==len(set(expected)),'observed list identities/count/scope')
   pageids={v['id'] for v in b['fullViews'][screen]};seen=set()
   for page in cov['pages']:
    require(page['capture'] in pageids,'coverage page must be actual Full capture')
    for r in page['references']:
     require(r in expected and i['captures'][page['capture']]['placements'][r].get('verified') is True,'visible list row must have verified capture geometry')
     seen.add(r)
   require(seen==set(expected),'Full list coverage has missing or extra entries')
  if sid in i["currentSets"]:
   if profiles is not None:
    expected=set(b.get("profileScreenIds",[screen for screen in mapping if "mobile" in screens[screen].get("variant","").lower()]))
    require(expected<=set(mapping),"profile screens must belong to release")
    for mode in ("Tablet","Mobile"):
     orientations=b.get("profileOrientationViews",{}).get(mode)
     if orientations is not None:
      require(set(orientations)<={"landscape","portrait"},"supported profile orientation")
      choices=[(o,orientations.get(o,{}),b.get("profileOrientationUnavailable",{}).get(mode,{}).get(o,{})) for o in ("landscape","portrait")]
     else:choices=[(None,b.get("profileViews",{}).get(mode,{}),b.get("profileUnavailable",{}).get(mode,{}))]
     for orientation,actual,unavailable in choices:
      require(set(actual)<=set(mapping) and expected<=set(actual)|set(unavailable) and all(str(q).strip() for q in unavailable.values()),"missing native profile requires explicit unavailable evidence")
      for screen,v in actual.items():
       records=v.get('pages') or [v]
       require(records[0]['id']==v['id'] and len({q['id'] for q in records})==len(records),'profile pages must start with primary and be unique')
       for v in records:
        cap=i["captures"][v["id"]];require(cap["screen"]==screen and bool(v.get("label")),"profile capture scope")
        port=cap["asset"]["viewport"];size=[port["width"],port["height"]]
        valid=[profiles[mode][orientation]] if orientation else [profiles[mode]["landscape"],profiles[mode]["portrait"]]
        require(size in valid and i["assetSizes"][cap["asset"]["file"]]==size,"profile asset must match declared actual CSS viewport and ordered orientation; no stretched historical image")
        require("touch" in port["input"].lower(),"profile input provenance")
        require(not cap["asset"].get("cropBox") and not cap["asset"].get("crop"),"active profile must be a complete native viewport image, not a crop or stretched Full page")
        require(example or cap["asset"]["file"].lower().endswith(".png"),"active production profile evidence must be native PNG for intrinsic header check")
        validate_legend_order(cap,i["captures"],[mapping[screen],*[q["id"] for q in b.get("fullViews",{}).get(screen,[]) if q["id"]!=v["id"]]])
        if any(t.get("partial") for t in cap["placements"].values()):
         require(bool(b.get("fullViews",{}).get(screen)) or screen in b.get("profilePairs",{}).values(),"partial native target needs Full continuation")
    for a,z in b.get("profilePairs",{}).items():require(a in mapping and z in mapping,"Full/profile logical counterpart scope")
   for screen,cid in mapping.items():
    pages=[cid]+[v["id"] for key in ("captureViews","fullViews") for v in b.get(key,{}).get(screen,[])]+[q["id"] for views in b.get("profileViews",{}).values() if screen in views for q in (views[screen].get("pages") or [views[screen]])]+[q["id"] for modes in b.get("profileOrientationViews",{}).values() for views in modes.values() if screen in views for q in (views[screen].get("pages") or [views[screen]])]
    for page in pages:
     if page not in checked_hit_caps:validate_hit_roles(i["captures"][page]);checked_hit_caps.add(page)
    measured={r for page in pages for r,t in i['captures'][page]['placements'].items() if t.get('verified') and t.get('bounds')}
    absent=set(screens[screen]['references'])-measured
    explicit=set(b.get('unavailableReasons',{}))|set(b.get('referenceAliasOverrides',{}))
    require(absent<=explicit,'current reference lacks verified visible capture or explicit unavailable/alias reason: '+screen)
 if previous_catalog:
  old=load(previous_catalog)
  for k,v in old['categories'].items():require(k in cats and cats[k]['name']==v['name'] and cats[k]['next']>=v['next'],'category changed')
  for k,v in old['references'].items(): require(k in refs and {**refs[k],'aliases':v['aliases']}==v and refs[k]['aliases'][:len(v['aliases'])]==v['aliases'],'historic reference changed')
  for k,v in old['screens'].items():require(k in screens and {**screens[k],'references':v['references']}==v and screens[k]['references'][:len(v['references'])]==v['references'],'historic screen changed')
 if previous_index:
  old=load(previous_index);check_guide_revision(old,i)
  for k,v in old['captures'].items():require(i['captures'].get(k)==v,'prior capture changed')
  supplement_keys={"profileViews","profileOrientationViews","profileOrientationUnavailable","profilePairs","profileScreenIds","profileUnavailable",'captures','captureViews','fullViews','listCoverage','viewportOmissions','fullSupplementScreens','fullStandaloneScreens','referenceAliasOverrides','unavailableReasons'}
  for v in old['sets']:
   now=sets.get(v['id']);require(now is not None,'prior release removed')
   # A first-time reviewed presentation supplement may be added to any release,
   # but the original note and previously supplied structured entries remain immutable.
   comparable=({k:x for k,x in now.items() if k!='releaseNotes'} if 'releaseNotes' not in v else now)
   if v['id'] in old['currentSets'] and v['id'] in i['currentSets']:require({k:x for k,x in comparable.items() if k not in supplement_keys}=={k:x for k,x in v.items() if k not in supplement_keys},'current release provenance changed')
   else:require(comparable==v,'prior release changed')
 return c,i
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('index',type=Path);p.add_argument('--allow-example',action='store_true');p.add_argument('--previous-catalog',type=Path);p.add_argument('--previous-index',type=Path);a=p.parse_args()
 try:
  c,i=validate(a.catalog,a.index,a.allow_example,a.previous_catalog,a.previous_index);print(f"PASS: {len(c['references'])} references, {len(c['screens'])} screens, {len(i['sets'])} releases, {len(i['captures'])} captures")
 except (ValueError,KeyError,TypeError) as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
