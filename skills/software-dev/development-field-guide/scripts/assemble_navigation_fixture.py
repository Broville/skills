#!/usr/bin/env python3
"""Create a local illustrative one vs two category browser fixture; no app/hosting changes."""
import argparse,copy,json,shutil,subprocess,sys,tempfile
from pathlib import Path
from example_coverage import fixture_contract
p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
root=Path(__file__).resolve().parents[1];src=root/"templates/guide"
with tempfile.TemporaryDirectory() as d:
 r=Path(d);c=json.loads((src/"reference-catalog.json").read_text());g=json.loads((src/"guide.json").read_text())
 c["categories"]["WS"]={"name":"Project Workspace","next":2}
 c["chapters"].append({"id":"workspace","name":"Project Workspace","subtitle":"Illustrative second category","screens":["WS000"]})
 s=copy.deepcopy(c["screens"]["HM000"]);s.update(id="WS000",category="WS",chapter="workspace",name="Project Workspace",indexLabel="Workspace",references=["WS001"]);s.pop("legacyKey",None);c["screens"]["WS000"]=s
 c["references"]["WS000"]={"id":"WS000","kind":"screen","screen":"WS000","title":"Whole screen"}
 c["references"]["WS001"]={"id":"WS001","kind":"element","screen":"WS000","title":"Application title","desc":"Illustrative distinct workspace label"}
 canary=next(s for s in g["sets"] if s["environment"]=="Canary");canary["sections"].append("workspace");canary["criticalWarning"]="Illustrative critical task warning: verify the active release."
 g["sets"][0]["releaseNotes"]=["Illustrative single change."];canary["releaseNotes"]=["Illustrative first change.","Illustrative second change."];old=g["captures"][canary["captures"]["HM000"]];cap=copy.deepcopy(old);cap["screen"]="WS000";cap["placements"]={"WS001":copy.deepcopy(old["placements"]["HM001"])};cap["order"]=["WS001"];cap.pop("legendParents",None);cap.pop("legendOrderEvidence",None);cap["asset"]["caption"]="Illustrative workspace category fixture, not real app evidence"
 new="CAP-workspace-category-example";g["captures"][new]=cap;canary["captures"]["WS000"]=new
 for f in {v["asset"]["file"] for v in g["captures"].values()}:shutil.copyfile(src/f,r/f)
 fixture_contract(c,g)
 (r/"reference-catalog.json").write_text(json.dumps(c));(r/"guide.json").write_text(json.dumps(g))
 subprocess.run([sys.executable,str(root/"scripts/assemble_catalog.py"),str(r/"reference-catalog.json"),str(r/"guide.json"),str(a.output.resolve()),"--allow-example"],check=True)
