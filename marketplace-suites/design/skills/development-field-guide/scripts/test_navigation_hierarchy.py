import unittest
from check_navigation_hierarchy import check

class HierarchyTests(unittest.TestCase):
    def setUp(self):
        items=[("P000","Upgrades",None,0),("P001","Armor","P000",0),("P002","Items","P000",1),("P003","Item Details","P002",0),("P004","Effects","P000",2),("P005","Settings",None,1)]
        self.r={"source":"example-head","environment":"Canary (QA)","inventoryEvidence":"fixture independent walk","renderedEvidence":"fixture browser observation","inventory":[],"rendered":[]}
        for i,label,parent,order in items:
            profiles={p:{"captureId":f"{i}:{p}"} for p in ("Full.1","Mobile.portrait.1")}
            profiles["Tablet.landscape.1"]={"unavailable":"fixture unsupported", "evidence":"fixture orientation check"}
            self.r["inventory"].append(dict(id=i,label=label,parent=parent,order=order,profiles=profiles))
            path=[i];current=parent
            while current is not None:
                path.insert(0,current);current=next(row["parent"] for row in self.r["inventory"] if row["id"]==current)
            r=dict(id=i,label=label,parent=parent,path=path,directId=i,visible=True,source=self.r["source"],environment=self.r["environment"],navigationEvidence="fixture navigation",probes={})
            if parent:r.update(parentLinkId=parent,parentLinkEvidence="fixture parent link")
            for p,v in profiles.items():
                if "captureId" not in v:continue
                c=dict(id=i,profile=p,captureId=v["captureId"],source=self.r["source"],environment=self.r["environment"])
                r["probes"][p]=dict(c,idSearch=i,nameSearch=i,openId=i,copyContext=c,geometryVerified=True,evidence="fixture rendered proof")
            self.r["rendered"].append(r)
    def test_valid(self):check(self.r)
    def test_missing_capture_is_not_discoverable(self):
        self.r["rendered"].pop(2)
        with self.assertRaisesRegex(ValueError,"missing, unindexed"):check(self.r)
    def test_hidden_tab(self):
        self.r["rendered"][2]["visible"]=False
        with self.assertRaisesRegex(ValueError,"unreachable or unindexed"):check(self.r)
    def test_interleaved_unrelated_panel(self):
        self.r["rendered"].insert(2,self.r["rendered"].pop())
        with self.assertRaisesRegex(ValueError,"contiguous"):check(self.r)
    def test_duplicate_label(self):
        self.r["inventory"][2]["label"]="Armor"
        with self.assertRaisesRegex(ValueError,"ambiguous sibling"):check(self.r)
    def test_wrong_parent(self):
        self.r["rendered"][3]["parent"]="P004"
        with self.assertRaisesRegex(ValueError,"wrong label or parent"):check(self.r)
    def test_wrong_source(self):
        self.r["rendered"][2]["probes"]["Full.1"]["source"]="old"
        with self.assertRaisesRegex(ValueError,"wrong native capture"):check(self.r)
    def test_wrong_profile(self):
        self.r["rendered"][2]["probes"]["Full.1"]["captureId"]="P002:Mobile.portrait.1"
        with self.assertRaisesRegex(ValueError,"wrong native capture"):check(self.r)
    def test_wrong_copy_context(self):
        self.r["rendered"][2]["probes"]["Full.1"]["copyContext"]["id"]="P001"
        with self.assertRaisesRegex(ValueError,"wrong feedback copy"):check(self.r)
    def test_wrong_search(self):
        self.r["rendered"][2]["probes"]["Full.1"]["nameSearch"]="P001"
        with self.assertRaisesRegex(ValueError,"ambiguous ID/name"):check(self.r)
    def test_unavailable_requires_evidence(self):
        self.r["inventory"][2]["profiles"]["Tablet.landscape.1"].pop("evidence")
        with self.assertRaisesRegex(ValueError,"unavailable reason"):check(self.r)
    def test_missing_probe(self):
        self.r["rendered"][2]["probes"].pop("Full.1")
        with self.assertRaisesRegex(ValueError,"missing or wrong-profile"):check(self.r)
    def test_unreachable_cycle(self):
        self.r["inventory"][0]["parent"]="P001"
        with self.assertRaisesRegex(ValueError,"unreachable navigation"):check(self.r)
    def test_cross_link(self):
        self.r["rendered"][2].pop("parentLinkId")
        with self.assertRaisesRegex(ValueError,"parent cross-link"):check(self.r)
    def test_missing_reachable_capture(self):
        self.r["inventory"][2]["profiles"]["Full.1"]={}
        with self.assertRaisesRegex(ValueError,"reachable profile must"):check(self.r)
if __name__=="__main__":unittest.main()
