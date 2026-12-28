#!/usr/bin/env python3
import copy,json,tempfile,unittest,shutil
from pathlib import Path
from validate_catalog import validate,check_guide_revision,validate_hit_roles
from example_coverage import fixture_contract
from release_coverage import capture_ids, identity, resolve_release
ROOT=Path(__file__).resolve().parents[1]/'templates'/'guide'
class CatalogTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.r=Path(self.t.name);self.cp=self.r/'reference-catalog.json';self.ip=self.r/'guide.json'
  self.c=json.loads((ROOT/self.cp.name).read_text());self.i=json.loads((ROOT/self.ip.name).read_text());shutil.copyfile(ROOT/'example-screen.svg',self.r/'example-screen.svg');shutil.copyfile(ROOT/'example-screen-lower.svg',self.r/'example-screen-lower.svg');shutil.copyfile(ROOT/'example-screen-mobile.svg',self.r/'example-screen-mobile.svg');shutil.copyfile(ROOT/'example-tablet-profile.svg',self.r/'example-tablet-profile.svg');shutil.copyfile(ROOT/'example-mobile-profile.svg',self.r/'example-mobile-profile.svg');shutil.copyfile(ROOT/'example-tablet-portrait.svg',self.r/'example-tablet-portrait.svg');shutil.copyfile(ROOT/'example-mobile-portrait.svg',self.r/'example-mobile-portrait.svg');shutil.copyfile(ROOT/'example-tablet-landscape-page2.svg',self.r/'example-tablet-landscape-page2.svg');shutil.copyfile(ROOT/'example-mobile-portrait-page2.svg',self.r/'example-mobile-portrait-page2.svg')
 def tearDown(self):self.t.cleanup()
 def save(self):self.cp.write_text(json.dumps(self.c));self.ip.write_text(json.dumps(self.i))
 def valid(self):self.save();return validate(self.cp,self.ip,True)
 def invalid(self):self.save();self.assertRaises((ValueError,KeyError),validate,self.cp,self.ip,True)
 def test_example(self):self.valid();self.assertRaises(ValueError,validate,self.cp,self.ip)
 def test_collision(self):self.c['categories']['HM']['next']=8;self.invalid()
 def test_invalid_bounds(self):next(iter(self.i['captures'].values()))['placements']['HM004']['bounds']=[50,50,100,20];self.invalid()
 def test_parent_first(self):next(iter(self.i['captures'].values()))['order'].reverse();self.invalid()
 def test_verified_requires_evidence(self):next(iter(self.i['captures'].values()))['placements']['HM004'].pop('geometryEvidence');self.invalid()
 def test_digest(self):(self.r/'example-screen.svg').write_text('bad');self.invalid()
 def test_alias_scope(self):self.c['references']['HM004']['aliases']=['HM000'];self.invalid()
 def test_delta(self):
  self.i['sets'].append(dict(id='test',baseSet=self.i['defaultSet'],environment='Production',version='1.2.1',label='example',detail='example',note='example',sections=['home'],captures={},revalidationNote='test only',revalidatedScreens=['HM000','HM007'],status='example'));self.valid();self.i['sets'][-1]['revalidatedScreens']=[];self.invalid()
 def test_history(self):
  self.save();pc=self.r/'previous-c.json';pi=self.r/'previous-i.json';shutil.copyfile(self.cp,pc);shutil.copyfile(self.ip,pi)
  self.c['references']['HM004']['title']='Changed meaning';self.save();self.assertRaises(ValueError,validate,self.cp,self.ip,True,pc,pi)
 def test_capture_views(self):
  self.valid();self.i["sets"][0]["fullViews"]["HM000"].append(self.i["sets"][0]["fullViews"]["HM000"][0]);self.invalid()
 def test_guide_revision(self):
  old=copy.deepcopy(self.i);self.i['guideVersion']='1.2.3';check_guide_revision(old,self.i)
  self.i['sets'][1]['version']='1.3.0';fixture_contract(self.c,self.i);self.valid();check_guide_revision(old,self.i)
  self.i['guideVersion']='1.2.2';self.assertRaises(ValueError,check_guide_revision,old,self.i)
  self.i['guideVersion']='1.3.0';self.invalid()
  self.i['sets'][0]['version']='1.3.0';fixture_contract(self.c,self.i);self.valid();check_guide_revision(old,self.i)
  self.i['guideVersion']='1.3.1';self.assertRaises(ValueError,check_guide_revision,old,self.i)
 def test_missing_size(self):
  self.i['assetSizes']={};self.invalid()
 def test_full_coverage_gap(self):
  self.i['sets'][0]['listCoverage']['HM000']['pages'].pop();self.invalid()
 def test_unmeasured_current_ref(self):
  for cap in self.i['captures'].values():
   if 'HM004' in cap['placements']:cap['placements']['HM004']['verified']=False
  self.invalid()
 def test_public_gate(self):self.i['audience']='public';self.invalid()
 def test_hit_exclusion_requires_reason(self):
  self.assertRaises(ValueError,validate_hit_roles,{"placements":{"HM001":{"verified":True,"bounds":[1,1,5,5],"hitTarget":False}}})
 def test_hit_alias_names_exact_enabled_target(self):
  base={"verified":True,"bounds":[1,1,5,5]};cap={"placements":{"HM001":dict(base,hitTarget=False,hitRole="alias",hitAliasOf="HM002",hitReason="Generic duplicate"),"HM002":dict(base,hitCanonical=True,hitCanonicalReason="Specific visible actual control")}}
  validate_hit_roles(cap);cap["placements"]["HM002"]["bounds"]=[2,2,5,5];self.assertRaises(ValueError,validate_hit_roles,cap)
 def test_parent_residual_must_remain_enabled(self):
  p={"verified":True,"bounds":[0,0,10,10],"hitTarget":False,"hitRole":"parent","hitReason":"Covered by children"}
  a={"verified":True,"bounds":[0,0,5,10]};b={"verified":True,"bounds":[5,0,5,10]}
  cap={"placements":{"HM001":p,"HM002":a,"HM003":b}}
  validate_hit_roles(cap);b["bounds"]=[8,0,2,10];self.assertRaises(ValueError,validate_hit_roles,cap)
 def test_duplicate_direct_geometry_rejected(self):
  t={"verified":True,"bounds":[1,1,5,5]};self.assertRaises(ValueError,validate_hit_roles,{"placements":{"HM001":t,"HM002":t}})
 def test_full_default_profile_order(self):
  self.i["viewOrder"]=["Mobile","Full","Tablet"];self.invalid()
 def test_profile_exact_dimensions(self):
  self.i["viewportProfiles"]["Tablet"]["landscape"]=[1200,800];self.i["viewportProfiles"]["Tablet"]["portrait"]=[800,1200];self.invalid()
 def test_missing_actual_profile(self):
  self.i["sets"][0]["profileOrientationViews"]["Mobile"]["landscape"]={};self.invalid()
 def test_partial_needs_full_continuation(self):
  self.i["sets"][0]["profilePairs"]={};self.i["sets"][0]["fullViews"].pop("HM007");self.invalid()
 def test_profile_hierarchy_required(self):
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Mobile"]["HM007"]["id"]];cap.pop("legendOrderEvidence");self.invalid()
 def test_profile_catalog_insertion_is_not_layout(self):
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Mobile"]["HM007"]["id"]]
  cap["order"]=["HM008","HM011","HM009","HM010","HM012"];self.invalid()
 def test_profile_full_anchor_order(self):
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Mobile"]["HM007"]["id"]]
  cap["order"]=["HM008","HM009","HM011","HM010","HM012"];self.invalid()
 def test_profile_crop_rejected(self):
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Mobile"]["HM007"]["id"]];cap["asset"]["crop"]="game-plate";self.invalid()
 def test_profile_corrupted_viewport_dimensions(self):
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Tablet"]["HM007"]["id"]];cap["asset"]["viewport"]["width"]=820;self.invalid()
 def test_profile_png_header_mismatch(self):
  import struct,zlib,hashlib
  cap=self.i["captures"][self.i["sets"][0]["profileViews"]["Tablet"]["HM007"]["id"]];asset=cap["asset"]
  def chunk(k,v):return struct.pack(">I",len(v))+k+v+struct.pack(">I",zlib.crc32(k+v)&0xffffffff)
  def png(w,h):return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+chunk(b"IDAT",zlib.compress((b"\0"*(w+1))*h))+chunk(b"IEND",b"")
  # One capture, valid intrinsic native ratio, then corrupt both declaration and assetSizes without changing pixels.
  fn="native-test.png";payload=png(1180,820);(self.r/fn).write_bytes(payload)
  asset["file"]=fn;asset["sha256"]=hashlib.sha256(payload).hexdigest();self.i["assetSizes"][fn]=[1180,820];self.valid()
  self.i["viewportProfiles"]["Tablet"]["landscape"]=[1200,820];self.i["viewportProfiles"]["Tablet"]["portrait"]=[820,1200];asset["viewport"]["width"]=1200;self.i["assetSizes"][fn]=[1200,820];self.invalid()
 def test_orientation_exact_order(self):
  view=self.i["sets"][0]["profileOrientationViews"]["Tablet"];view["portrait"]=copy.deepcopy(view["landscape"]);self.invalid()
 def test_orientation_unavailable_documented(self):
  for b in self.i["sets"][:2]:b["profileOrientationViews"]["Mobile"].pop("portrait");b.setdefault("profileOrientationUnavailable",{}).setdefault("Mobile",{})["portrait"]={"HM007":"Native orientation locked"}
  fixture_contract(self.c,self.i);self.valid();self.i["sets"][0]["profileOrientationUnavailable"]["Mobile"]["portrait"]={};self.invalid()
 def test_profile_page_order(self):
  view=self.i["sets"][0]["profileOrientationViews"]["Tablet"]["landscape"]["HM007"];view["pages"].reverse();self.invalid()
 def test_profile_page_orientation_mismatch(self):
  view=self.i["sets"][0]["profileOrientationViews"]["Tablet"]["landscape"]["HM007"];view["pages"][1]=self.i["sets"][0]["profileOrientationViews"]["Mobile"]["portrait"]["HM007"]["pages"][1];self.invalid()
 def test_equal_image_bytes_distinct_capture_ids(self):
  v=self.i["sets"][0]["profileOrientationViews"]["Tablet"]["landscape"]["HM007"];newid="CAP-distinct-semantic-page"
  self.i["captures"][newid]=copy.deepcopy(self.i["captures"][v["id"]])
  v["pages"].append({"id":newid,"label":"Distinct semantic page with identical pixels"});fixture_contract(self.c,self.i);self.valid()
  v["pages"][-1]["id"]=v["id"];self.invalid()
 def test_nearest_semantic_ancestor(self):
  cap=self.i["captures"][self.i["sets"][0]["profileOrientationViews"]["Mobile"]["portrait"]["HM007"]["id"]]
  cap["placements"]["HM011"]["semanticAncestorIds"]=["HM009"];self.valid()
  cap["legendParents"].pop("HM011");cap["legendOrderEvidence"]["parentEvidence"].pop("HM011");self.invalid()
 def test_structured_release_notes(self):
  s=self.i["sets"][0];s["releaseNotes"]=["One confirmed change"];self.valid()
  s["releaseNotes"].append("Another confirmed change");self.valid()
  for bad in [[],[" "],["same","same "],"not an array",[1]]:
   s["releaseNotes"]=bad;self.invalid()
 def test_release_note_presentation_supplement(self):
  self.save();prior=self.r/'prior-index.json';shutil.copyfile(self.ip,prior)
  self.i['guideVersion']='1.2.3'
  for s in self.i['sets']:s['releaseNotes']=['Verified presentation supplement']
  self.save();validate(self.cp,self.ip,True,previous_index=prior)
  self.i['sets'][0]['note']='tampered raw note';self.save();self.assertRaises(ValueError,validate,self.cp,self.ip,True,previous_index=prior)
  self.i['sets'][0]['note']=json.loads(prior.read_text())['sets'][0]['note']
  self.save();shutil.copyfile(self.ip,prior);self.i['guideVersion']='1.2.4'
  self.i['sets'][0]['releaseNotes']=['Replaced historical supplement'];self.save();self.assertRaises(ValueError,validate,self.cp,self.ip,True,previous_index=prior)
 def test_critical_warning_text(self):
  self.i["sets"][0]["criticalWarning"]="Essential task warning";self.valid()
  self.i["sets"][0]["criticalWarning"]=" ";self.invalid()
if __name__=='__main__':unittest.main()
