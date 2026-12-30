#!/usr/bin/env python3
"""Offline consistency check for independently collected Guide delivery receipts."""
import json
import sys
from pathlib import Path


def need(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def check(receipt):
    for key in ("project", "pr", "head", "policyEvidence"):
        need(text(receipt.get(key)), "missing exact " + key)
    stage = receipt.get("stage")
    need(stage in ("pr", "pm", "closed"), "unknown lifecycle stage")
    mode = receipt.get("mode")
    need(mode in ("guide", "no-guide", "source-only"), "explicit applicable Guide policy required")
    if stage=="closed":
        need(receipt.get("pmApprovedHead")==receipt["head"], "exact PM required before closure")
    if mode != "guide":
        need(text(receipt.get("exceptionReason")) and not receipt.get("guide"), "no-guide/source-only requires actual policy and no fabricated Guide")
        if stage=="closed":
            need(text(receipt.get("deliveryEvidence")), "verified delivery evidence required before closure")
        return
    guide = receipt.get("guide", {})
    need(text(guide.get("canonicalId")) and text(guide.get("url")), "one existing canonical Guide required")
    candidate = guide.get("candidate", {})
    need(candidate.get("head") == receipt["head"] and candidate.get("pr") == receipt["pr"], "PR must associate exact candidate immediately")
    need(candidate.get("state") in ("pending","qualified"), "actual candidate qualification state required")
    if stage == "pr":
        return
    for key in ("environment","version","immutable","sourceEvidence","inventoryEvidence","accessEvidence","coverageEvidence"):
        need(text(candidate.get(key)), "missing candidate " + key)
    need(candidate["state"]=="qualified" and candidate.get("complete") is True, "PM requires complete exact candidate Guide")
    need(candidate.get("captureKind") in ("captured","revalidated"), "actual capture proof required")
    if candidate["captureKind"]=="revalidated":
        for key in ("priorImmutable","unchangedRenderEvidence"):
            need(text(candidate.get(key)), "reuse requires exact prior source and unchanged render proof")
    if stage=="closed":
        production=guide.get("production")
        if receipt.get("productionRequired") is True:
            need(isinstance(production,dict) and production.get("liveVerified") is True, "actual live Production required")
            for key in ("environment","version","immutable","liveEvidence","coverageEvidence","archiveEvidence","accessEvidence"):
                need(text(production.get(key)), "missing Production " + key)
            need(production.get("guideId")==guide["canonicalId"] and production.get("complete") is True, "same complete current Production Guide required")
            need(production.get("approvedHead")==receipt["head"], "Production must bind approved candidate")
        else:
            need(receipt.get("productionRequired") is False and text(receipt.get("deliveryEvidence")), "explicit non-production delivery evidence required")


if __name__ == "__main__":
    check(json.loads(Path(sys.argv[1]).read_text()))
    print("Guide lifecycle receipt consistent (independent evidence still required).")
