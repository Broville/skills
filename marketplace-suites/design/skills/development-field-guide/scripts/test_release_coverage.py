#!/usr/bin/env python3
import copy,json,tempfile,unittest
from pathlib import Path
from assemble_completeness_fixture import build
from validate_catalog import validate
from release_coverage import capture_ids,resolve_release,validate_coverage

class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.c,self.i=build(self.root);self.cp=self.root/"reference-catalog.json";self.ip=self.root/"guide.json"
        self.sets={s["id"]:s for s in self.i["sets"]};self.latest=self.sets["canary-1-2-1"]
        self.record=self.i["releaseCoverage"]["releases"][self.latest["id"]]
    def tearDown(self):self.temp.cleanup()
    def save(self):self.cp.write_text(json.dumps(self.c));self.ip.write_text(json.dumps(self.i))
    def valid(self,**kw):self.save();return validate(self.cp,self.ip,True,**kw)
    def invalid(self,pattern,**kw):
        self.save()
        with self.assertRaisesRegex((ValueError,KeyError),pattern):validate(self.cp,self.ip,True,**kw)
    def test_complete_delta(self):
        self.valid();r=resolve_release(self.sets,self.latest["id"])
        self.assertEqual(set(r["captures"]),{"HM000","HM007","WS000"});self.assertEqual(len(r["fullViews"]["HM000"]),3)
        self.assertEqual(set(r["sections"]),{"home","workspace"});self.assertEqual(capture_ids(r),set(self.record["captureEvidence"]))
    def test_complete_delta_with_prior_manifest(self):
        prior=copy.deepcopy(self.i)
        prior["currentSets"][1]="canary-1-2-0"
        prior["sets"]=[s for s in prior["sets"] if s["id"] not in ("canary-1-2-1","qa-preview")]
        prior["releaseCoverage"]["releases"].pop("canary-1-2-1")
        prior["captures"]={k:v for k,v in prior["captures"].items() if not k.startswith("CAP-workspace-next")}
        prior_path=self.root/"previous.json";prior_path.write_text(json.dumps(prior))
        self.i["guideVersion"]="1.2.3";self.valid(previous_index=prior_path)
        self.record["baselineSet"]=None;self.invalid("last complete current baseline",previous_index=prior_path)
    def test_delta_only_current(self):
        self.latest.pop("baseSet");self.latest["sections"]=["workspace"]
        self.invalid("complete stable screen inventory mismatch")
    def test_equal_count_substitution(self):
        # A real different valid state with valid capture replaces expected HM007.
        base=self.sets["canary-1-2-0"];cap=copy.deepcopy(self.i["captures"][base["captures"]["HM007"]])
        self.c["categories"]["WS"]["next"]=4
        self.c["references"]["WS002"]={"id":"WS002","screen":"WS002","kind":"screen","title":"Whole screen"}
        self.c["references"]["WS003"]={"id":"WS003","screen":"WS002","kind":"element","title":"Other state"}
        self.c["screens"]["WS002"]={"id":"WS002","category":"WS","chapter":"workspace","name":"Other state","references":["WS003"]}
        self.c["chapters"][1]["screens"].append("WS002")
        cap["screen"]="WS002";cap["placements"]={"WS003":next(iter(cap["placements"].values()))};cap["placements"]["WS003"].pop("parent",None);cap["order"]=["WS003"]
        self.i["captures"]["CAP-valid-other"]=cap
        self.latest["removeScreens"]=["HM007"];self.latest["captures"]["WS002"]="CAP-valid-other"
        self.assertEqual(len(resolve_release(self.sets,self.latest["id"])["captures"]),3)
        self.invalid("complete stable screen inventory mismatch")
    def test_duplicate_valid_screen_key(self):
        self.save();raw=self.ip.read_text().replace('"WS000": "CAP-workspace-next-full"','"WS000": "CAP-workspace-next-full", "WS000": "CAP-workspace-next-full"')
        self.ip.write_text(raw)
        with self.assertRaisesRegex(ValueError,"duplicate JSON key"):validate(self.cp,self.ip,True)
    def test_healthy_production_partial_canary(self):
        self.latest["removeScreens"]=["HM000","HM007"];self.latest["sections"]=["workspace"]
        self.invalid("complete stable screen inventory mismatch")
    def test_missing_designated_canary(self):
        self.i["currentSets"]=["prod-1-2-0"];self.invalid("every designated current environment")
    def test_category_disappears_with_same_screens(self):
        self.latest["sections"]=["workspace"];self.invalid("complete category inventory mismatch")
    def test_scope_preview(self):
        self.valid();self.i["currentSets"][1]="qa-preview";self.invalid("independent expected inventory missing")
    def test_public_preview_forbidden(self):
        self.i["audience"]="public";self.i["audienceAuthorized"]=True
        resolved={sid:resolve_release(self.sets,sid) for sid in self.sets}
        with self.assertRaisesRegex(ValueError,"partial QA preview"):validate_coverage(self.c,self.i,self.sets,resolved)
        self.invalid("example capture requires explicit local")
    def test_revalidation_exact_source_and_render(self):
        cid=next(k for k,p in self.record["captureEvidence"].items() if p["kind"]=="revalidated")
        p=self.record["captureEvidence"][cid];p["fromIdentity"]["immutable"]="wrong";self.invalid("exact origin")
    def test_relabel_existing_capture_fresh(self):
        cid=next(k for k,p in self.record["captureEvidence"].items() if p["kind"]=="revalidated")
        p=self.record["captureEvidence"][cid];p["kind"]="captured";p.pop("fromSet")
        self.invalid("claimed fresh")
    def test_inventory_changed_without_review(self):
        self.latest["removeScreens"]=["HM007"];self.record["screens"].pop("HM007")
        self.invalid("require explicit reviewed stable IDs")
    def test_legitimate_reviewed_removal(self):
        self.latest["removeScreens"]=["HM007"];self.latest["profilePairs"]={}
        self.record["screens"].pop("HM007")
        self.record["reviewedChanges"]["HM007"]="Illustrative reviewed removal of obsolete native state."
        remaining=capture_ids(resolve_release(self.sets,self.latest["id"]))
        self.record["captureEvidence"]={k:p for k,p in self.record["captureEvidence"].items() if k in remaining}
        self.valid()
        self.record["reviewedChanges"].pop("HM007");self.invalid("reviewed stable IDs")
    def test_no_bypass_prior_contract(self):
        self.valid();prior=self.root/"prior.json";prior.write_text(self.ip.read_text())
        self.i["guideVersion"]="1.2.3";self.record["reviewEvidence"]="changed"
        self.invalid("reviewed release inventory/evidence changed",previous_index=prior)
    def test_legitimate_unavailable_not_hidden(self):
        # Deliberate unsupported portrait on changed Workspace, with reviewed reason.
        self.latest["profileOrientationViews"]["Mobile"].pop("portrait")
        view=self.record["screens"]["WS000"];view["views"].remove("Mobile.portrait");view["unavailable"]["Mobile.portrait"]="Illustrative native portrait unavailable; explicit reviewed exclusion."
        self.record["reviewedChanges"]["WS000"]="Reviewed orientation restriction."
        self.latest.setdefault("profileOrientationUnavailable",{}).setdefault("Mobile",{}).setdefault("portrait",{})["WS000"]="Illustrative native portrait unavailable."
        self.record["captureEvidence"].pop("CAP-workspace-next-mobile-portrait")
        self.valid()
        view["unavailable"].pop("Mobile.portrait");self.invalid("explicitly unavailable")

if __name__=="__main__":unittest.main()
