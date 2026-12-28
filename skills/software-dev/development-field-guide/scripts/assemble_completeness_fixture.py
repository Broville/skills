#!/usr/bin/env python3
"""Build a synthetic complete baseline+delta and separately labeled private QA preview."""
import argparse,copy,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
from example_coverage import fixture_contract
from release_coverage import capture_ids,identity,resolve_release
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"templates/guide"

def build(root):
    c=json.loads((SRC/"reference-catalog.json").read_text());g=json.loads((SRC/"guide.json").read_text())
    for f in {v["asset"]["file"] for v in g["captures"].values()}:shutil.copyfile(SRC/f,root/f)
    def capture(cid,screen,ref,text,w,h,anchor=None):
        file=cid+".svg";svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 100 100"><rect width="100" height="100" fill="#162b31"/><rect x="12" y="22" width="76" height="52" rx="3" fill="#25454a" stroke="#77b0ad"/><text x="50" y="47" font-size="4.2" text-anchor="middle" fill="white">{text}</text><text x="50" y="63" font-size="2.7" text-anchor="middle" fill="#c0dad7">Illustrative Fixture</text></svg>'
        (root/file).write_text(svg);g["assetSizes"][file]=[w,h]
        cap={"screen":screen,"asset":{"file":file,"alt":text,"caption":"Illustrative synthetic example, not a real app capture.","sha256":hashlib.sha256(svg.encode()).hexdigest(),"privacyReview":"passed","viewport":{"width":w,"height":h,"input":"touch" if anchor else "keyboard/mouse"},"kind":"example","provenance":"Authored synthetic fixture for renderer tests."},"placements":{ref:{"bounds":[12,22,76,52],"verified":True,"geometryEvidence":"Exact illustrative SVG rectangle."}},"order":[ref]}
        if anchor:cap.update(legendParents={},legendOrderEvidence={"method":"Authored native-equivalent fixture","fullCaptureIds":[anchor],"parentEvidence":{}})
        g["captures"][cid]=cap
        return {"id":cid,"label":text}
    c["categories"]["WS"]={"name":"Workspace","next":2}
    c["chapters"].append({"id":"workspace","name":"Workspace","subtitle":"Illustrative workflow","screens":["WS000"]})
    c["screens"]["WS000"]={"id":"WS000","category":"WS","chapter":"workspace","name":"Workspace","variant":"Desktop","indexLabel":"Workspace","references":["WS001"]}
    c["references"]["WS000"]={"id":"WS000","screen":"WS000","kind":"screen","title":"Whole screen"}
    c["references"]["WS001"]={"id":"WS001","screen":"WS000","kind":"element","title":"Workspace Panel","desc":"Illustrative workflow panel."}
    c["categories"]["HM"]["next"]=14;c["screens"]["HM000"]["references"].append("HM013")
    c["references"]["HM013"]={"id":"HM013","screen":"HM000","kind":"element","title":"Final Page Panel","desc":"Illustrative final continuation."}
    last=capture("CAP-final-page-example","HM000","HM013","Final Page",1280,800)
    def workspace(s,prefix,text):
        full=capture(prefix+"-full","WS000","WS001",text,1280,800)
        s["captures"]["WS000"]=full["id"];s.setdefault("fullViews",{})["WS000"]=[full]
        for mode in ("Tablet","Mobile"):
            for o in ("landscape","portrait"):
                w,h=g["viewportProfiles"][mode][o]
                rec=capture(prefix+"-"+mode.lower()+"-"+o,"WS000","WS001",text,w,h,full["id"])
                s.setdefault("profileOrientationViews",{}).setdefault(mode,{}).setdefault(o,{})["WS000"]=rec
    for s in g["sets"][:2]:
        s["sections"].append("workspace")
        s["fullViews"]["HM000"].append(last)
        cov=s["listCoverage"]["HM000"];cov["references"].append("HM013");cov["observedCount"]=3;cov["pages"].append({"capture":last["id"],"references":["HM013"]})
        # Generate distinct semantically equivalent baseline evidence in each example environment.
        workspace(s,"CAP-workspace-"+s["environment"].lower(),"Workspace Baseline")
    fixture_contract(c,g)
    base=next(s for s in g["sets"] if s["environment"]=="Canary")
    delta={"id":"canary-1-2-1","environment":"Canary","version":"1.2.1","buildId":"illustrative-canary-next","label":"Canary · 1.2.1 · EXAMPLE","status":"example","detail":"Synthetic complete release plus one changed state.","note":"Illustrative delta only; baseline inventory retained.","sections":["home","workspace"],"baseSet":base["id"],"revalidatedScreens":["HM000","HM007"],"revalidationNote":"Fixture retained exact Home render path.","captures":{}}
    workspace(delta,"CAP-workspace-next","Workspace Ready")
    g["sets"].append(delta);g["currentSets"][1]=delta["id"]
    sets={s["id"]:s for s in g["sets"]};resolved=resolve_release(sets,delta["id"])
    old=g["releaseCoverage"]["releases"][base["id"]]
    proof={}
    for cid in sorted(capture_ids(resolved)):
        p={"targetIdentity":identity(delta),"verifiedAt":"2026-01-01T01:00:00Z","evidence":"Illustrative exact baseline/changed fixture; no real product."}
        if cid in old["captureEvidence"]:p.update(kind="revalidated",fromSet=base["id"],fromIdentity=identity(base),unchangedRenderPath="Identical authored Home fixture and unchanged gate.")
        else:p.update(kind="captured")
        proof[cid]=p
    g["releaseCoverage"]["releases"][delta["id"]]={"reviewEvidence":"Reviewed independent fixture inventory from full prior Canary.","baselineSet":base["id"],"reviewedChanges":{},"screens":copy.deepcopy(old["screens"]),"captureEvidence":proof}
    preview={"id":"qa-preview","environment":"Canary","version":"1.2.2","label":"Canary · Limited QA Preview · EXAMPLE","status":"preview","detail":"Targeted synthetic QA only.","note":"This is not a full release.","previewScope":"Workspace only; other screens are outside this targeted evidence.","sections":["workspace"],"captures":{"WS000":delta["captures"]["WS000"]}}
    g["sets"].append(preview)
    return c,g

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        r=Path(d);c,g=build(r)
        (r/"reference-catalog.json").write_text(json.dumps(c));(r/"guide.json").write_text(json.dumps(g))
        subprocess.run([sys.executable,str(ROOT/"scripts/assemble_catalog.py"),str(r/"reference-catalog.json"),str(r/"guide.json"),str(a.output.resolve()),"--allow-example"],check=True)
