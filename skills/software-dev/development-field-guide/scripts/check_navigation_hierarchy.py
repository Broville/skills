#!/usr/bin/env python3
"""Check independent actual navigation inventory against rendered Guide traversal."""
import json
import sys
from pathlib import Path

def need(ok, message):
    if not ok: raise ValueError(message)

def present(x):
    return isinstance(x,str) and bool(x.strip())

def index(rows):
    need(isinstance(rows,list) and bool(rows), "nonempty navigation inventory required")
    ids=[x.get("id") for x in rows]
    need(all(present(x) for x in ids) and len(ids)==len(set(ids)), "duplicate or missing navigation ID")
    return dict(zip(ids,rows))

def check(receipt):
    source, env = receipt.get("source"), receipt.get("environment")
    need(present(source) and present(env) and present(receipt.get("inventoryEvidence")) and present(receipt.get("renderedEvidence")),"exact source and independent evidence required")
    inventory=index(receipt.get("inventory")); rendered=index(receipt.get("rendered"))
    need(set(inventory)==set(rendered),"missing, unindexed or unexpected reachable state")
    children={}
    for i,x in inventory.items():
        parent=x.get("parent")
        need(parent is None or parent in inventory and parent!=i, "invalid actual parent")
        need(present(x.get("label")) and type(x.get("order")) is int and x["order"]>=0,"actual label and reading order required")
        children.setdefault(parent,[]).append(i)
    for siblings in children.values():
        labels=[inventory[i]["label"].casefold().strip() for i in siblings]
        orders=[inventory[i]["order"] for i in siblings]
        need(len(labels)==len(set(labels)) and len(orders)==len(set(orders)),"ambiguous sibling label or order")
        siblings.sort(key=lambda i:inventory[i]["order"])
    visited=[]
    def walk(parent):
        for i in children.get(parent,[]):
            need(i not in visited,"navigation cycle")
            visited.append(i);walk(i)
    walk(None)
    need(set(visited)==set(inventory),"unreachable navigation parent or cycle")
    need(list(rendered)==visited,"siblings must remain contiguous under actual parent in native order")
    for i,x in inventory.items():
        r=rendered[i]
        need(r.get("source")==source and r.get("environment")==env,"rendered wrong source or environment")
        need(r.get("label")==x["label"] and r.get("parent")==x.get("parent"),"rendered wrong label or parent")
        path=[i]; parent=x.get("parent")
        while parent is not None:
            path.insert(0,parent);parent=inventory[parent].get("parent")
        need(r.get("path")==path and r.get("directId")==i and r.get("visible") is True and present(r.get("navigationEvidence")),"unreachable or unindexed Guide child")
        if x.get("parent") is not None:
            need(r.get("parentLinkId")==x["parent"] and present(r.get("parentLinkEvidence")),"missing parent cross-link")
        profiles=x.get("profiles"); probes=r.get("probes")
        need(isinstance(profiles,dict) and bool(profiles) and isinstance(probes,dict),"missing native profile inventory or observations")
        available={}
        for profile,p in profiles.items():
            need(present(profile) and isinstance(p,dict),"invalid profile/page")
            if p.get("unavailable") is not None:
                need(present(p["unavailable"]) and present(p.get("evidence")) and not p.get("captureId"),"actual unavailable reason and evidence required")
            else:
                need(present(p.get("captureId")),"reachable profile must have exact capture");available[profile]=p["captureId"]
        need(bool(available),"no verified applicable capture for reachable state")
        need(set(probes)==set(available),"missing or wrong-profile rendered probe")
        for profile,cap in available.items():
            q=probes[profile]
            need(q.get("idSearch")==i and q.get("nameSearch")==i and q.get("openId")==i,"wrong or ambiguous ID/name navigation")
            need(q.get("profile")==profile and q.get("captureId")==cap and q.get("source")==source and q.get("environment")==env,"wrong native capture, profile/page or source")
            need(q.get("copyContext")=={"id":i,"profile":profile,"captureId":cap,"source":source,"environment":env},"wrong feedback copy context")
            need(q.get("geometryVerified") is True and present(q.get("evidence")),"actual geometry and browser proof required")

if __name__=="__main__":
    check(json.loads(Path(sys.argv[1]).read_text()))
    print("Navigation hierarchy receipt consistent (independent native/browser evidence still required).")
