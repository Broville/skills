"""Offline examples: existing exact PM handoff, terminal alerts and local closure-only recovery."""
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def next_step(r):
    if r.get("actualReleaseVerified"):
        return "verify_provider_closure"
    if r.get("approval")!="authenticated-instance-owner" or not r.get("currentReview"):
        return "retain_unapproved"
    if not r.get("sameHead") or not r.get("sameTree") or not r.get("sameTarget"):
        return "requalify_changed_scope"
    if not r.get("normalDelivery") or r.get("promotionRestricted"):
        return "explicit_restriction"
    if not r.get("checksPassed"):
        return "verify_checks"
    if not r.get("supportedAuthority"):
        return "actual_platform_blocker"
    return "guarded_normal_delivery"

def alert(r):
    if not r.get("terminalSucceeded"):return None
    if r.get("manualRecovery")=="awaiting_reconciliation":kind="manual_reconciliation"
    elif r.get("pm") in ("pending","changes_requested","superseded"):return None
    elif r.get("pm")=="approved":
        if r.get("release")=="verified" and r.get("guideRequired") and not r.get("productionGuide"):kind="production_guide"
        elif not r.get("releasePlan") and not r.get("evidenceOnly"):kind="release_target"
        elif r.get("release")=="blocked":kind="release_blocked"
        elif r.get("release")=="verified" or not r.get("releasePlan"):kind="provider_closure"
        else:return None
    elif r.get("pr"):
        if r.get("deliveryPolicy")==1 and not r.get("plan"):kind="missing_plan"
        elif r.get("guideRequired") and not r.get("candidateGuide"):kind="candidate_guide"
        else:kind="missing_pm"
    else:kind="evidence_scope"
    return (r["project"],r["root"],r["generation"],r.get("candidate","no-code"),kind)

def recover(r):
    if not all(r.get(k) for k in ("selected","singleRoot","approvedScope","terminalSucceeded","providerClosedCompleted","exactCandidateTree","mergedParents","checksPassed","healthyRelease","dataPreserved","accessPreserved","candidateGuide","productionGuide","priorOwnerDecision","freshEvidence")):
        return "retain_blocker"
    if r.get("existingPM") or r.get("existingRelease") or r.get("sourceOnly") or not r.get("ownerConfirmedExact"):
        return "retain_blocker"
    return {"closureOnly":True,"mergeAuthorized":False,"productionAuthorized":False,"executionPermit":False}

class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.r=dict(approval="authenticated-instance-owner",currentReview=True,sameHead=True,sameTree=True,sameTarget=True,normalDelivery=True,promotionRestricted=False,checksPassed=True,supportedAuthority=True)
        self.a=dict(terminalSucceeded=True,project="fictional",root="root",generation=2,candidate="head",pr=True,deliveryPolicy=1,plan=True,guideRequired=True,candidateGuide=True,releasePlan=True)
        self.rec=dict(selected=True,singleRoot=True,approvedScope=True,terminalSucceeded=True,providerClosedCompleted=True,exactCandidateTree=True,mergedParents=True,checksPassed=True,healthyRelease=True,dataPreserved=True,accessPreserved=True,candidateGuide=True,productionGuide=True,priorOwnerDecision=True,freshEvidence=True,ownerConfirmedExact=True)
    def test_actual_route_pattern(self):self.assertEqual(next_step(self.r),"guarded_normal_delivery")
    def test_stale_review(self):self.r["currentReview"]=False;self.assertEqual(next_step(self.r),"retain_unapproved")
    def test_changed_head(self):self.r["sameHead"]=False;self.assertEqual(next_step(self.r),"requalify_changed_scope")
    def test_changed_tree_or_target(self):self.r["sameTree"]=False;self.assertEqual(next_step(self.r),"requalify_changed_scope")
    def test_unsupported_delegate(self):self.r["supportedAuthority"]=False;self.assertEqual(next_step(self.r),"actual_platform_blocker")
    def test_scheduled_resume_requires_current_read(self):self.r["currentReview"]=False;self.assertEqual(next_step(self.r),"retain_unapproved")
    def test_no_repeat_release(self):self.r["actualReleaseVerified"]=True;self.assertEqual(next_step(self.r),"verify_provider_closure")
    def test_required_checks(self):self.r["checksPassed"]=False;self.assertEqual(next_step(self.r),"verify_checks")
    def test_explicit_restriction(self):self.r["promotionRestricted"]=True;self.assertEqual(next_step(self.r),"explicit_restriction")
    def test_terminal_missing_pm_agent_owned(self):self.assertEqual(alert(self.a)[-1],"missing_pm")
    def test_existing_pending_pm_no_duplicate(self):self.a["pm"]="pending";self.assertIsNone(alert(self.a))
    def test_missing_plan(self):self.a["plan"]=False;self.assertEqual(alert(self.a)[-1],"missing_plan")
    def test_missing_candidate_guide(self):self.a["candidateGuide"]=False;self.assertEqual(alert(self.a)[-1],"candidate_guide")
    def test_production_guide(self):self.a.update(pm="approved",release="verified",productionGuide=False);self.assertEqual(alert(self.a)[-1],"production_guide")
    def test_release_blocked(self):self.a.update(pm="approved",release="blocked");self.assertEqual(alert(self.a)[-1],"release_blocked")
    def test_provider_closure(self):self.a.update(pm="approved",release="verified",productionGuide=True);self.assertEqual(alert(self.a)[-1],"provider_closure")
    def test_stable_key_only_changes_with_actual_condition(self):
        k=alert(self.a);self.assertEqual(k,alert(self.a));self.a["generation"]+=1;self.assertNotEqual(k,alert(self.a))
    def test_evidence_scope(self):self.a["pr"]=False;self.assertEqual(alert(self.a)[-1],"evidence_scope")
    def test_manual_reconciliation_precedence(self):self.a.update(pm="pending",manualRecovery="awaiting_reconciliation");self.assertEqual(alert(self.a)[-1],"manual_reconciliation")
    def test_closure_only(self):self.assertEqual(recover(self.rec),dict(closureOnly=True,mergeAuthorized=False,productionAuthorized=False,executionPermit=False))
    def test_recovery_rejects_missing_facts(self):
        for key in self.rec:
            with self.subTest(key=key):self.assertEqual(recover({**self.rec,key:False}),"retain_blocker")
    def test_recovery_not_source_or_batch(self):
        self.assertEqual(recover({**self.rec,"sourceOnly":True}),"retain_blocker")
        self.assertEqual(recover({**self.rec,"singleRoot":False}),"retain_blocker")
    def test_recovery_not_existing_review_or_release(self):
        self.assertEqual(recover({**self.rec,"existingPM":True}),"retain_blocker")
        self.assertEqual(recover({**self.rec,"existingRelease":True}),"retain_blocker")
    def test_actual_documentation(self):
        s=(ROOT/"references/approval-handoff-recovery.md").read_text()
        for phrase in ("Skills PR121","originating authorized route","deliveryAlerts","recover_observe","issue.reconcile_completed","not a prospective","No provider closure","no new ordinary","prior decision","no app"):
            self.assertIn(phrase.lower(),s.lower())

if __name__=="__main__":unittest.main()
