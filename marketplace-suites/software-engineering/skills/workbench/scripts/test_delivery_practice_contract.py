"""Offline examples of the exact approved plan/behavior-proof rules; no provider writes."""
import copy
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
D="a"*64; D2="b"*64; C="a"*40; T="b"*40; H="c"*40; HT="d"*40
def need(ok,message):
    if not ok: raise ValueError(message)

def qualify(record):
    if record.get("evidenceOnly"):
        need(record.get("approved") and record.get("unchangedSource") and not record.get("pr"),"exact evidence-only no-PR audit")
        return
    need(record.get("approved") and record.get("planBeforePR") and record.get("planBeforeTests"),"exact approved plan before PR/tests")
    need(record["selected"]==[m["id"] for m in record["members"]],"exact ordered batch")
    for m in record["members"]:
        need(m["revision"]==m["approvedRevision"],"approved scope revision changed")
        literal=m["criteria"]
        need(set(literal)==set(m["taskCriteria"])==set(m["testCriteria"]),"each literal criterion mapped")
        seen=set()
        for task in m["tasks"]:
            need(task["id"] not in seen and set(task["dependsOn"])<=seen,"earlier task dependency");seen.add(task["id"])
        test=m["test"]; red=test["baseline"]; green=test["candidate"]
        need(red["source"]==record["baseline"] and red["tree"]==record["baselineTree"],"exact baseline")
        need(red["digest"]==green["digest"] and red["command"]==green["command"],"same exact baseline test identity")
        need(red["time"]>=record["planned"] and green["time"]>=red["time"] and green["time"]<=record["terminal"],"actual test order")
        if red["outcome"]=="failed":
            need(test["mode"]=="regression" and red.get("exit",0)!=0 and len(red.get("log",""))==64,"actual failing-first proof")
            need(green["source"]!=red["source"] and green["tree"]!=red["tree"],"genuine regression cannot pass unchanged source")
        else:
            need(red["outcome"] in ("not_applicable","baseline_unavailable","harness_change"),"passing baseline cannot be RED")
            need("exit" not in red and "log" not in red,"exception cannot invent exit/log")
            if red["outcome"]=="not_applicable":need(test["mode"]=="verification","not-applicable only verification")
            if red["outcome"]=="harness_change":need(test.get("earlierFailureDigest") and test["earlierFailureDigest"]!=red["digest"],"harness change needs prior failure and new digest")
        need(green["source"]==record["candidate"] and green["tree"]==record["candidateTree"] and green["outcome"]=="passed" and green.get("exit")==0 and len(green.get("log",""))==64,"actual exact passing candidate required")
    need(record["workerSucceeded"] and record["requiredChecksPassed"],"terminal and required CI checks")

class PracticeTests(unittest.TestCase):
    def setUp(self):
        self.r=dict(approved=True,planBeforePR=True,planBeforeTests=True,selected=["root"],baseline=C,baselineTree=T,candidate=H,candidateTree=HT,planned=1,terminal=4,workerSucceeded=True,requiredChecksPassed=True,members=[dict(id="root",revision=2,approvedRevision=2,criteria=["literal acceptance"],taskCriteria=["literal acceptance"],testCriteria=["literal acceptance"],tasks=[dict(id="plan",dependsOn=[]),dict(id="implement",dependsOn=["plan"])],test=dict(mode="regression",baseline=dict(source=C,tree=T,digest=D,command="test exact",time=2,outcome="failed",exit=1,log=D),candidate=dict(source=H,tree=HT,digest=D,command="test exact",time=3,outcome="passed",exit=0,log=D)))])
    def test_feature(self):qualify(self.r)
    def test_bug_reproduction(self):qualify(self.r)
    def verification(self):
        t=self.r["members"][0]["test"];t["mode"]="verification";r=t["baseline"];r["outcome"]="not_applicable";r.pop("exit");r.pop("log")
        return t
    def test_refactor(self):self.verification();qualify(self.r)
    def test_simple_change(self):self.verification();qualify(self.r)
    def test_documentation(self):self.verification();qualify(self.r)
    def test_evidence_only(self):
        qualify(dict(evidenceOnly=True,approved=True,unchangedSource=True,pr=None))
        with self.assertRaisesRegex(ValueError,"no-PR"):qualify(dict(evidenceOnly=True,approved=True,unchangedSource=True,pr="PR"))
    def test_batch(self):
        b=copy.deepcopy(self.r["members"][0]);b["id"]="second";self.r["members"].append(b);self.r["selected"].append("second");qualify(self.r)
        self.r["members"].reverse()
        with self.assertRaisesRegex(ValueError,"ordered batch"):qualify(self.r)
    def test_stale_plan(self):
        self.r["planBeforePR"]=False
        with self.assertRaisesRegex(ValueError,"before PR"):qualify(self.r)
    def test_material_revision(self):
        self.r["members"][0]["revision"]=3
        with self.assertRaisesRegex(ValueError,"revision changed"):qualify(self.r)
    def test_lost_criterion(self):
        self.r["members"][0]["testCriteria"]=[]
        with self.assertRaisesRegex(ValueError,"criterion mapped"):qualify(self.r)
    def test_forward_dependency(self):
        self.r["members"][0]["tasks"][0]["dependsOn"]=["implement"]
        with self.assertRaisesRegex(ValueError,"earlier task"):qualify(self.r)
    def test_wrong_candidate(self):
        self.r["members"][0]["test"]["candidate"]["tree"]="e"*40
        with self.assertRaisesRegex(ValueError,"exact passing candidate"):qualify(self.r)
    def test_wrong_digest(self):
        self.r["members"][0]["test"]["candidate"]["digest"]=D2
        with self.assertRaisesRegex(ValueError,"same exact"):qualify(self.r)
    def test_unchanged_red_green(self):
        self.r["members"][0]["test"]["candidate"].update(source=C,tree=T)
        with self.assertRaisesRegex(ValueError,"unchanged source"):qualify(self.r)
    def test_fake_exception(self):
        t=self.verification();t["baseline"]["exit"]=0
        with self.assertRaisesRegex(ValueError,"invent exit/log"):qualify(self.r)
    def test_harness_change(self):
        t=self.verification();t["baseline"]["outcome"]="harness_change"
        with self.assertRaisesRegex(ValueError,"prior failure"):qualify(self.r)
        t["earlierFailureDigest"]=D2;qualify(self.r)
    def test_unavailable_baseline(self):
        t=self.verification();t["baseline"]["outcome"]="baseline_unavailable";qualify(self.r)
    def test_missing_ci(self):
        self.r["requiredChecksPassed"]=False
        with self.assertRaisesRegex(ValueError,"required CI"):qualify(self.r)
    def test_actual_test_time(self):
        self.r["members"][0]["test"]["candidate"]["time"]=5
        with self.assertRaisesRegex(ValueError,"actual test order"):qualify(self.r)
    def test_documented_contract(self):
        text=(ROOT/"references/delivery-practice.md").read_text()
        for phrase in ("delivery.practice","deliveryPolicyVersion","not_applicable","baseline_unavailable","harness_change","two routine owner gates","before designating","do not fabricate timestamps","terminal worker success","exact candidate"):
            self.assertIn(phrase,text)

if __name__=="__main__":unittest.main()
