import copy
import unittest
from check_release_lifecycle import check


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.receipt = {"project":"fictional-app","pr":"PR-1","head":"source-a","policyEvidence":"approved fixture policy","mode":"guide","stage":"closed","pmApprovedHead":"source-a","productionRequired":True,
            "guide":{"canonicalId":"guide-1","url":"https://guide.example.invalid","candidate":{"pr":"PR-1","head":"source-a","state":"qualified","environment":"Canary (QA)","version":"1.2.3","immutable":"source-a","sourceEvidence":"exact source/build receipt","inventoryEvidence":"inventory","accessEvidence":"access","coverageEvidence":"full coverage","complete":True,"captureKind":"captured"},
                     "production":{"guideId":"guide-1","approvedHead":"source-a","liveVerified":True,"environment":"Production","version":"1.2.3","immutable":"merge-a","liveEvidence":"live","coverageEvidence":"full","archiveEvidence":"archive","accessEvidence":"access","complete":True}}}
    def test_valid(self):
        check(self.receipt)
    def test_open_pending(self):
        self.receipt["stage"]="pr"
        self.receipt["guide"]["candidate"]={"head":"source-a","pr":"PR-1","state":"pending"}
        check(self.receipt)
        self.receipt["stage"]="pm"
        with self.assertRaises(ValueError): check(self.receipt)
    def test_wrong_head(self):
        self.receipt["guide"]["candidate"]["head"]="old"
        with self.assertRaisesRegex(ValueError,"exact candidate"):check(self.receipt)
    def test_delta(self):
        self.receipt["guide"]["candidate"]["complete"]=False
        with self.assertRaisesRegex(ValueError,"complete exact"):check(self.receipt)
    def test_reuse(self):
        c=self.receipt["guide"]["candidate"];c["captureKind"]="revalidated"
        with self.assertRaisesRegex(ValueError,"reuse requires"):check(self.receipt)
        c.update(priorImmutable="old",unchangedRenderEvidence="verified render path")
        check(self.receipt)
    def test_production_not_live(self):
        self.receipt["guide"]["production"]["liveVerified"]=False
        with self.assertRaisesRegex(ValueError,"actual live"):check(self.receipt)
    def test_duplicate_guide(self):
        self.receipt["guide"]["production"]["guideId"]="other"
        with self.assertRaisesRegex(ValueError,"same complete"):check(self.receipt)
    def test_exact_pm(self):
        self.receipt["pmApprovedHead"]="old"
        with self.assertRaisesRegex(ValueError,"exact PM"):check(self.receipt)
    def test_no_guide(self):
        self.receipt.update(mode="source-only",exceptionReason="library source only")
        with self.assertRaisesRegex(ValueError,"fabricated Guide"):check(self.receipt)
        self.receipt.pop("guide")
        with self.assertRaisesRegex(ValueError,"verified delivery"):check(self.receipt)
        self.receipt["deliveryEvidence"]="source verified";check(self.receipt)
        self.receipt["pmApprovedHead"]="old"
        with self.assertRaisesRegex(ValueError,"exact PM"):check(self.receipt)

if __name__=="__main__":unittest.main()
