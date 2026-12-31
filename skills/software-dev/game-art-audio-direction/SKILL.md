---
name: game-art-audio-direction
description: "Lead human-reviewable style, representative asset and audio choices through native scene handoff, grounding, anchors, scale, motion and gameplay A/B with documented rights and bounded iteration."
license: MIT
compatibility: "Open Agent Skills format. Use the project's authorized supported runtime; Python 3.10+ runs the optional synthetic example. No mandatory engine, external service or paid tool."
metadata:
  author: "Broville"
  version: "1.0.0"
  platforms: "[\"linux\",\"macos\",\"windows\"]"
  triggers: "[\"Define art or audio direction for game assets and environments\",\"Compare representative visual asset or gameplay audio options before batch production\",\"Diagnose scene grounding, sprite pivot, animation scale or audio feedback mismatch\"]"
  inputs: "[{\"name\":\"style_brief\",\"description\":\"Approved art/audio direction, gameplay roles and representative references\",\"required\":true},{\"name\":\"scene\",\"description\":\"Exact target game asset/runtime contract, scale, camera/input and output constraints\",\"required\":true}]"
  outputs: "[{\"name\":\"asset_receipt\",\"description\":\"Human selection, source provenance, dimensions/pivots/contacts and native verification\"},{\"name\":\"audio_receipt\",\"description\":\"Comparable actual gameplay audio checks, rights and known limits\"}]"
  tags: "[\"game-development\",\"art-direction\",\"audio-direction\",\"asset-production\",\"grounding\",\"provenance\"]"
  related-skills: "[\"sprite-asset-production\",\"game-visual-polish\",\"game-combat-feel-lab\",\"game-playtesting\"]"
  display-name: "Game Art And Audio Direction"
---
# Game Art And Audio Direction

## Description

Use to guide creative choices and native integration rather than produce a giant asset batch blindly. Human director approves representative look and sound; the asset owner records exact handoff contract and verified native fit. Use only authorized user-provided, independently created or explicitly licensed material.

## Steps

1. Pin approved style brief, palette/shape/material cues, read distance, animation intent, scene lighting, camera and performance target. Define sound role (feedback, ambience, material/footstep, variation, cue) and acceptable loudness/clipping/sync in context. Establish budget, attempt cap, source rights, access and destination; no automatic paid generation or third-party acquisition.
2. Produce a small set of meaningfully different representative options using authorized local/existing methods. Keep original source and version records, compare same camera/scene/input, capture target-size motion and audible gameplay A/B where applicable. Human chooses the style, not a scoring formula. Stop batches on failed representative checks or budget.
3. Use the [Asset And Audio Handoff](templates/asset-audio-handoff.md): asset IDs/revisions/approved option, source rights and permitted use, dimensions/units, pivot/anchor, contact plane, orientation, native scene/material/animation contract, audio gain/timing/variation, source hashes and dependencies. Inspect exact relevant front/side/back or direction states, and actual target-size motion; compare grounded feet/base against native terrain and collision, consistent scale/orientation and occlusion.
4. Keep artwork and gameplay geometry distinct. For 2D/atlas details use sprite-asset-production; for 3D or rendering polish use the project's actual geometry pipeline and game-visual-polish. When appropriate, runtime motion of layers or stills is valid if actual animation and approved style are proven; rendering screenshots alone are insufficient.
5. Compare audio in real gameplay with identical action, material and listening conditions: onset/sync, variation, feedback clarity, relative gain, clipping, ambient balance and overlapping events. Measure applicable device/game timing without claiming synthetic waveform analysis proves perception. Use authorized original or licensed clips only; preserve documented rights and do not reconstruct protected recordings.
6. Once the human approves the representative option, integrate by exact IDs and compatible import settings, then reuse unchanged verified assets/information with original provenance; regenerate only changed or uncertain pieces. Archive rejected revisions as authorized, avoid deleting user assets, and recheck native gameplay across relevant orientations, states and target scale after batch import.

## Pitfalls

- A concept image can be visually attractive but have wrong anchors, scale, contact plane or animation at real gameplay size.
- Do not produce hundreds of unapproved variants, publish or obtain licenses without authority, or reuse stale assets based on filename only.
- Music/audio rights and paid services require separate authority; no copying soundtracks or implying synthesized clips establish actual game audio.
- Audio clipping, masked cues or repeated identical footsteps can harm readability; compare in the same actual scene with target input.

## Verification

- Each accepted representative has an exact source/rights record, owner selection, import parameters and actual scene fit. Verify grounding, anchors, scale and direction/motion at target size.
- Compare gameplay audio timing/gain/clipping and variation where relevant; record listening/device limitations. Batch fails closed on rights/budget/representative mismatch.
- Run `python -B scripts/test_example.py` for fictional asset receipt validation (contact plane, dimensions, rights, variation, budget); it is not native visual or audio evidence.

## Cross-References

[Asset And Audio Handoff](templates/asset-audio-handoff.md); sprite-asset-production for atlas/export and game-visual-polish for renderer implementation.
