"""Independent reviewed inventory and exact capture provenance."""
from copy import deepcopy
from validate_guide import require, when

VIEWS={"Full","Tablet.landscape","Tablet.portrait","Mobile.landscape","Mobile.portrait"}
def meaningful(x):return isinstance(x,str) and bool(x.strip())

def resolve_release(sets,sid,seen=frozenset()):
    require(sid in sets and sid not in seen,"release cycle/unknown base")
    s=sets[sid]
    if "baseSet" not in s:return deepcopy(s)
    base=resolve_release(sets,s["baseSet"],seen|{sid})
    inherited={k:v for k,v in base["captures"].items() if k not in s.get("removeScreens",[])}
    changed=s["captures"];unchanged=set(inherited)-set(changed)
    require(meaningful(s.get("revalidationNote")) and unchanged<=set(s.get("revalidatedScreens",[])),"delta missing explicit revalidation")
    result={**base,**s,"captures":{**inherited,**changed}}
    for key in ("captureViews","fullViews","listCoverage"):
        result[key]={**{k:v for k,v in base.get(key,{}).items() if k in unchanged},**s.get(key,{})}
    for key in ("profileViews","profileUnavailable"):
        modes={m:{k:v for k,v in a.items() if k in unchanged} for m,a in base.get(key,{}).items()}
        for m,a in s.get(key,{}).items():modes.setdefault(m,{}).update(a)
        result[key]=modes
    for key in ("profileOrientationViews","profileOrientationUnavailable"):
        modes={m:{o:{k:v for k,v in a.items() if k in unchanged} for o,a in orientations.items()} for m,orientations in base.get(key,{}).items()}
        for m,orientations in s.get(key,{}).items():
            for o,a in orientations.items():modes.setdefault(m,{}).setdefault(o,{}).update(a)
        result[key]=modes
    return result

def capture_ids(s):
    ids=set(s["captures"].values())
    for key in ("captureViews","fullViews"):ids.update(v["id"] for pages in s.get(key,{}).values() for v in pages)
    for maps in [s.get("profileViews",{}),*s.get("profileOrientationViews",{}).values()]:
        for profiles in maps.values():
            for rec in profiles.values():ids.update(p["id"] for p in rec.get("pages",[rec]))
    return ids

def identity(s):
    token=s.get("sourceCommit") or s.get("artifactDigest") or s.get("buildId")
    require(meaningful(token),"coverage release requires exact immutable source/build identity: "+s["id"])
    return {"environment":s["environment"],"version":s["version"],"immutable":token,**{k:s[k] for k in ("sourceCommit","artifactDigest","buildId","featureGates") if k in s}}

def actual_views(s,screen,captures):
    out={"Full"}
    for mode in ("Tablet","Mobile"):
        orients=s.get("profileOrientationViews",{}).get(mode)
        if orients is not None:
            for orientation,records in orients.items():
                if screen in records:out.add(mode+"."+orientation)
        elif screen in s.get("profileViews",{}).get(mode,{}):
            rec=s["profileViews"][mode][screen];vp=captures[rec["id"]]["asset"]["viewport"]
            out.add(mode+(".landscape" if vp["width"]>vp["height"] else ".portrait"))
    return out

def changed_inventory(before,after):
    return {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}

def validate_coverage(c,i,sets,resolved,previous=None):
    contract=i.get("releaseCoverage")
    require(isinstance(contract,dict) and contract.get("version")==1,"complete current-release inventory contract required; delta-only is a QA preview, not Current")
    envs=contract.get("currentEnvironments");records=contract.get("releases")
    require(isinstance(envs,list) and envs and len(envs)==len(set(envs)) and all(meaningful(x) for x in envs) and isinstance(records,dict),"designated current environments/inventory required")
    current=i["currentSets"]
    require(current and len(current)==len(set(current)) and len(current)==len(envs) and set(sets[s]["environment"] for s in current)==set(envs),"every designated current environment requires its own complete current release")
    require(set(current)<=set(records) and set(records)<=set(sets),"independent expected inventory missing for a current release")
    if "Production" in envs:require(sets[i["defaultSet"]]["environment"]=="Production","default current release must be Production when designated")
    old_contract=(previous or {}).get("releaseCoverage")
    if old_contract:
        require(old_contract["currentEnvironments"]==envs,"designated environments changed; review and preserve prior environment inventory")
        for sid,old in old_contract["releases"].items():require(records.get(sid)==old,"reviewed release inventory/evidence changed; add a new reviewed set")
        prior_current={x["environment"]:x["id"] for x in previous["sets"] if x["id"] in previous["currentSets"]}
        for sid in current:
            old_sid=prior_current[sets[sid]["environment"]]
            if sid!=old_sid:require(records[sid].get("baselineSet")==old_sid,"new current release must compare against last complete current baseline")
    chapters={ch["id"]:set(ch["screens"]) for ch in c["chapters"]}
    for sid,s in sets.items():
        if s.get("status")=="preview":
            require(i["audience"] in ("local","private") and sid not in current and sid not in records and meaningful(s.get("previewScope")) and "preview" in s["label"].lower(),"partial QA preview cannot be a complete Current/Legacy release or public")
    for sid,r in records.items():
        s=resolved[sid]
        require(s.get("status")!="preview","preview cannot form a full-release baseline")
        require(meaningful(r.get("reviewEvidence")) and isinstance(r.get("screens"),dict) and r["screens"],"independent reviewed screen/state inventory required: "+sid)
        expected=r["screens"]
        require(set(expected)==set(s["captures"]),"complete stable screen inventory mismatch: "+sid)
        require(len(s["sections"])==len(set(s["sections"])) and set(s["sections"])=={v["section"] for v in expected.values()},"complete category inventory mismatch: "+sid)
        for screen,rec in expected.items():
            require(rec["section"] in chapters and screen in chapters[rec["section"]],"inventory category/screen mismatch: "+screen)
            views=rec.get("views");missing=rec.get("unavailable")
            require(isinstance(views,list) and len(views)==len(set(views)) and "Full" in views and isinstance(missing,dict) and set(views).isdisjoint(missing) and set(views)|set(missing)==VIEWS and all(meaningful(x) for x in missing.values()),"each native view/orientation must be captured or explicitly unavailable: "+screen)
            require(set(views)==actual_views(s,screen,i["captures"]),"current native profile inventory mismatch: "+screen)
        base=r.get("baselineSet")
        if base is not None:
            require(base!=sid and base in records and sets[base]["environment"]==sets[sid]["environment"],"baseline must be independently reviewed same-environment full release")
            require(set(r.get("reviewedChanges",{}))==changed_inventory(records[base]["screens"],expected) and all(meaningful(v) for v in r.get("reviewedChanges",{}).values()),"inventory additions/removals/profile changes require explicit reviewed stable IDs: "+sid)
        else:require(not r.get("reviewedChanges"),"initial independent inventory has no baseline delta")
        chain={sid};cursor=base
        while cursor is not None:
            require(cursor in records and cursor not in chain,"inventory baseline cycle")
            chain.add(cursor);cursor=records[cursor].get("baselineSet")
        if sid in current:require({k for k in records if sets[k]["environment"]==sets[sid]["environment"]}<=chain,"current inventory must retain its reviewed same-environment baseline chain")
        if "baseSet" in sets[sid]:require(base==sets[sid]["baseSet"],"capture delta must use exact full inventory baseline")
        proofs=r.get("captureEvidence");used=capture_ids(s)
        require(isinstance(proofs,dict) and set(proofs)==used,"complete exact capture provenance required: "+sid)
        for cid,p in proofs.items():
            require(p.get("targetIdentity")==identity(sets[sid]) and meaningful(p.get("evidence")),"capture evidence must bind exact current identity: "+cid)
            when(p,"verifiedAt",cid)
            if p.get("kind")=="revalidated":
                origin=p.get("fromSet")
                require(origin in sets and origin!=sid and cid in capture_ids(resolved[origin]) and p.get("fromIdentity")==identity(sets[origin]) and meaningful(p.get("unchangedRenderPath")),"reused capture requires exact origin and unchanged UI/render path evidence: "+cid)
            else:
                require(p.get("kind")=="captured" and not p.get("fromSet"),"capture kind requires fresh or revalidated evidence: "+cid)
                require(not any(other!=sid and cid in other_record.get("captureEvidence",{}) and other_record["captureEvidence"][cid].get("kind")=="captured" for other,other_record in records.items()),"same capture identity claimed fresh in multiple releases: "+cid)
                if previous and sid not in {x["id"] for x in previous["sets"]}:require(cid not in previous["captures"],"existing capture requires explicit revalidation, not fresh relabel: "+cid)
            seen={sid};origin=p.get("fromSet")
            while origin in records:
                require(origin not in seen,"capture revalidation provenance cycle: "+cid)
                seen.add(origin)
                origin=records[origin]["captureEvidence"].get(cid,{}).get("fromSet")
