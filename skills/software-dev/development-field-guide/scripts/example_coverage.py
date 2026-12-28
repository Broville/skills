"""Test-only synthetic inventory/provenance helpers; never run on real releases."""
from release_coverage import VIEWS, actual_views, capture_ids, identity, resolve_release

def fixture_contract(c,i):
    assert i["audience"]=="local" and all(s.get("status")=="example" for s in i["sets"])
    sets={s["id"]:s for s in i["sets"]}
    for s in sets.values():s.setdefault("buildId","illustrative-"+s["id"])
    result={"version":1,"currentEnvironments":[sets[r]["environment"] for r in i["currentSets"]],"releases":{}}
    owners={}
    for sid in i["currentSets"]:
        s=resolve_release(sets,sid)
        inventory={}
        for screen in s["captures"]:
            views=actual_views(s,screen,i["captures"])
            inventory[screen]={"section":c["screens"][screen]["chapter"],"views":sorted(views),
                               "unavailable":{v:"Illustrative fixture intentionally has no separate native "+v+" state for this screen." for v in sorted(VIEWS-views)}}
        proof={}
        for cid in sorted(capture_ids(s)):
            p={"targetIdentity":identity(sets[sid]),"verifiedAt":"2026-01-01T00:00:00Z","evidence":"Synthetic example only: authored test fixture."}
            if cid in owners:
                origin=owners[cid];p.update(kind="revalidated",fromSet=origin,fromIdentity=identity(sets[origin]),unchangedRenderPath="Synthetic fixture intentionally uses identical authored visual path.")
            else:p.update(kind="captured");owners[cid]=sid
            proof[cid]=p
        result["releases"][sid]={"reviewEvidence":"Independent authored fixture screen/state inventory, not real app verification.","screens":inventory,"captureEvidence":proof}
    i["releaseCoverage"]=result
    return result
