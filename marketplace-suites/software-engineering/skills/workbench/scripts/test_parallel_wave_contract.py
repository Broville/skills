"""Deterministic offline examples of the documented contract, not live product proof."""
import copy
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def require(condition, msg):
    if not condition:
        raise ValueError(msg)

def overlap(a, b):
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")

def plan(p):
    require(p["beforeCode"] and p["workerCount"] == 1, "prospective single root")
    c = p["constitution"]
    require(c["mode"] in ("existing","scoped") and c["baseline"] == p["baseline"]
            and c["digest"] == p["actualDigest"] and c["document"], "exact constitution")
    require(p["spec"] == p["approved"], "exact approved specification")
    tasks = copy.deepcopy(p["tasks"])
    order = p["order"]
    by = {t["id"]: t for t in tasks}
    require(len(by)==len(tasks) and set(order)==set(by) and len(order)==len(by), "exact planned tasks")
    require(len({t["worktree"] for t in tasks})==len(tasks) and len({t["branch"] for t in tasks})==len(tasks),"isolated tasks")
    require({t["criterion"] for t in tasks}==set(p["approved"]), "every criterion mapped")
    for t in tasks:
        require(t["constitutionId"] == c["id"] and t["test"] and t["member"] == t["criterion"].split(":")[0], "task scope and test trace")
        require(t["paths"] or t["modules"] or t["uncertain"],"unknown write scope")
        require(all(d in by and order.index(d)<order.index(t["id"]) for d in t["deps"]), "cycle or invalid dependency")
    for pos,a in enumerate(order):
        for b in order[pos+1:]:
            x,y=by[a],by[b]
            shared = x["owner"]==y["owner"] or x["uncertain"] or y["uncertain"] or set(x["resources"])&set(y["resources"])
            shared = shared or any(overlap(k,l) for key in ("paths","modules") for k in x[key] for l in y[key])
            if shared and a not in y["deps"]:
                y["deps"].append(a)
    waves=[]; done=set()
    while len(done)<len(by):
        wave=[a for a in order if a not in done and set(by[a]["deps"])<=done]
        require(wave,"cycle");waves.append(wave);done.update(wave)
    return by,waves

class Ledger:
    def __init__(self,p):
        self.tasks,self.waves=plan(p);self.order=p["order"];self.base=p["baseline"];self.state={x:"queued" for x in self.order};self.checkpoints={};self.proofs={};self.revision=1;self.updates=[]
    def claim(self,task,actual_base,owner):
        require(task in self.tasks and self.tasks[task]["owner"]==owner,"unplanned or wrong owner")
        require(self.state[task]=="queued" and actual_base==self.base and all(self.state[x]=="integrated" for x in self.tasks[task]["deps"]),"current base and integrated prerequisites")
        self.state[task]="running"
    def checkpoint(self,task,checkpoint,failed=False):
        require(self.state[task] in ("running","verified"),"retained task required")
        self.checkpoints[task]=checkpoint;self.state[task]="failed" if failed else "checkpointed"
    def recover(self,task,checkpoint,base):
        require(self.state[task] in ("failed","checkpointed") and self.checkpoints[task]==checkpoint and base==self.base
                and all(self.state[x]=="integrated" for x in self.tasks[task]["deps"]),"exact checkpoint and integrated base")
        self.state[task]="running"
    def replan(self,task,revision,before,after):
        require(revision==self.revision and self.state.get(task) in ("failed","checkpointed"),"exact checkpoint and plan revision")
        require(before in self.tasks and after in self.tasks and before!=after and task in (before,after)
                and self.state[after] in ("queued","failed","checkpointed") and before not in self.tasks[after]["deps"],"unintegrated affected dependency")
        tasks=copy.deepcopy(self.tasks);tasks[after]["deps"].append(before)
        completed=[t for t in self.order if self.state[t]=="integrated"]
        order=list(completed);done=set(order)
        while len(order)<len(tasks):
            next_task=next((t for t in self.order if t not in done and set(tasks[t]["deps"])<=done),None)
            require(next_task is not None,"cyclic discovered dependency")
            done.add(next_task);order.append(next_task)
        self.tasks=tasks;self.order=order;self.revision+=1
        self.updates.append((self.revision,task,before,after,self.checkpoints[task]))
    def verify(self,task,source,baseline_digest,candidate_digest,actual_pass):
        require(self.state[task]=="running" and baseline_digest==candidate_digest and actual_pass,"exact scoped baseline and passing result")
        self.state[task]="verified";self.proofs[task]=source
    def integrate(self,task,before,after,verified):
        require(self.state[task]=="verified" and next(x for x in self.order if self.state[x]!="integrated")==task
                and before==self.base and verified==self.proofs[task] and after!=before,"exact integration chain")
        self.state[task]="integrated";self.base=after
    def pm(self,final,tests,checks,guide,approvals):
        require(all(v=="integrated" for v in self.state.values()) and final==self.base and set(tests)==set(self.order)
                and checks and guide and approvals==2,"one exact combined candidate and two gates")

def fixture(n=5):
    order=list("ABCDE"[:n]);tasks=[]
    for k in order:
        tasks.append(dict(id=k,member=k,criterion=k+":one",owner="owner"+k,worktree="wt"+k,branch="task/"+k,paths=["src/"+k],modules=["module/"+k],resources=[],uncertain=False,constitutionId="rule",test="test"+k,deps={"D":["A"],"E":["B","C"]}.get(k,[])))
    return dict(beforeCode=True,workerCount=1,baseline="base",actualDigest="d"*64,constitution=dict(mode="existing",baseline="base",document="AGENTS.md",digest="d"*64,id="rule"),spec=[x["criterion"] for x in tasks],approved=[x["criterion"] for x in tasks],tasks=tasks,order=order)

class WaveContract(unittest.TestCase):
    def test_standalone_and_five_members(self):
        self.assertEqual(plan(fixture(1))[1],[["A"]])
        self.assertEqual(plan(fixture())[1],[["A","B","C"],["D","E"]])
    def test_conflict_safe_serialization(self):
        for key,value in (("paths",["src"]),("modules",["module"]),("resources",["migration"]),("owner","ownerA"),("uncertain",True)):
            p=fixture();p["tasks"][1][key]=value
            if key=="resources":p["tasks"][0][key]=value
            self.assertIn("A",plan(p)[0]["B"]["deps"])
    def test_missing_wrong_and_stale_constitution(self):
        for key,value in (("digest","bad"),("baseline","stale"),("mode","clarification_required"),("document","")):
            p=fixture();p["constitution"][key]=value
            with self.assertRaisesRegex(ValueError,"constitution"):plan(p)
    def test_scope_and_before_code(self):
        for key,value in (("beforeCode",False),("workerCount",2),("spec",[]),("order",["A","B"])):
            p=fixture();p[key]=value
            with self.assertRaises(ValueError):plan(p)
        for key,value in (("criterion","other"),("test",""),("member","wrong"),("constitutionId","bad"),("worktree","wtA"),("deps",["E"])):
            p=fixture();p["tasks"][1][key]=value
            with self.assertRaises(ValueError):plan(p)
    def test_unknown_paths_fail_closed(self):
        p=fixture();p["tasks"][1].update(paths=[],modules=[])
        with self.assertRaisesRegex(ValueError,"unknown"):plan(p)
        p["tasks"][1]["uncertain"]=True;self.assertIn("A",plan(p)[0]["B"]["deps"])
    def test_cross_wave_and_changed_base(self):
        l=Ledger(fixture())
        for task,base,owner in (("D","base","ownerD"),("A","old","ownerA"),("Z","base","ownerZ"),("A","base","ownerB")):
            with self.assertRaises(ValueError):l.claim(task,base,owner)
    def test_failure_blocks_dependents_not_independent_and_recovery(self):
        l=Ledger(fixture());l.claim("A","base","ownerA");l.claim("B","base","ownerB");l.checkpoint("A","cp",True)
        l.claim("C","base","ownerC")
        with self.assertRaises(ValueError):l.claim("D","base","ownerD")
        with self.assertRaises(ValueError):l.recover("A","wrong","base")
        l.recover("A","cp","base")
        with self.assertRaises(ValueError):l.verify("A","a","d","wrong",True)
        l.verify("A","a","d","d",True)
        l.checkpoint("A","conflict");l.recover("A","conflict","base");l.verify("A","a2","d","d",True)
        l.integrate("A","base","a2","a2");l.claim("D","a2","ownerD")
    def test_replan_checkpoint_stale_cycle_and_recovery(self):
        l=Ledger(fixture());l.claim("A","base","ownerA");l.checkpoint("A","cp")
        with self.assertRaisesRegex(ValueError,"revision"):l.replan("A",0,"B","A")
        with self.assertRaisesRegex(ValueError,"cyclic"):l.replan("A",1,"D","A")
        l.replan("A",1,"B","A")
        self.assertEqual(l.order,["B","A","C","D","E"])
        self.assertEqual(l.updates,[(2,"A","B","A","cp")])
        with self.assertRaises(ValueError):l.recover("A","cp","base")
        l.claim("B","base","ownerB");l.verify("B","b","d","d",True);l.integrate("B","base","b","b")
        l.recover("A","cp","b")
    def test_wrong_integration_order_and_no_fake_pass(self):
        l=Ledger(fixture());l.claim("A","base","ownerA");l.claim("B","base","ownerB")
        with self.assertRaises(ValueError):l.verify("A","a","d","d",False)
        l.verify("B","b","d","d",True)
        with self.assertRaisesRegex(ValueError,"chain"):l.integrate("B","base","b","b")
        with self.assertRaises(ValueError):l.pm("b",l.order,True,True,2)
    def test_single_integrated_final_and_no_extra_gate(self):
        l=Ledger(fixture())
        for task in l.order:
            before=l.base;l.claim(task,before,"owner"+task);l.verify(task,task,"d","d",True)
            l.integrate(task,before,task,task)
        l.pm("E",l.order,True,True,2)
        for args in (("bad",l.order,True,True,2),("E",["A"],True,True,2),("E",l.order,False,True,2),("E",l.order,True,False,2),("E",l.order,True,True,3)):
            with self.assertRaises(ValueError):l.pm(*args)
    def test_documented_real_contract(self):
        d=(ROOT/"references/delivery-practice.md").read_text()
        for phrase in ("deliveryWaveVersion: 1","constitutionIds","planTaskId","integrationOrder","phase `task`","expectedPlanRevision","dependencyEdges","beforeCommit/beforeTree","no individual taskId","one exact PR","Proportionate reuse","original provenance"):
            self.assertIn(phrase,d)
        self.assertIn("queue.batch_group",(ROOT/"references/batches.md").read_text())

if __name__=="__main__":unittest.main()
