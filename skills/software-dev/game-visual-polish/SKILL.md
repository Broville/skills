---
name: game-visual-polish
description: Improve existing game visuals with measured, style-preserving procedural instancing, PBR materials, planar reflections, emissive bloom, volumetric light and color grading. Use for gameplay-scale graphics polish and renderer-aware comparison; not for engine migration, blanket photorealism or authoring UI.
license: MIT
compatibility: Open Agent Skills format. Works with an existing 2D or 3D game and its installed renderer. Optional isolated resource smoke fixture uses Godot 4.x (tested 4.8); actual visual/GPU checks require a supported graphical device. No mandatory third-party plugin, network or paid service.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Improve existing game graphics or environment readability","Add instancing, PBR material depth, reflections, bloom, lighting atmosphere or color grading without switching renderer","Compare game visuals across desktop and mobile performance tiers"]'
  inputs: '[{"name":"visual_brief","description":"Approved art direction, baseline game view and target devices/frame budget","required":true},{"name":"renderer","description":"Actual engine, version, backend and asset pipeline","required":true},{"name":"candidate","description":"Existing isolated preview if available","required":false}]'
  outputs: '[{"name":"visual_candidate","description":"Scoped native rendering change with toggles/fallback and preserved game rules"},{"name":"evidence","description":"Comparable captures, representative gameplay and frame-time measurements, limitations and rollback"}]'
  tags: '["game-development","rendering","instancing","pbr","lighting","post-processing","visual-polish","performance"]'
  related-skills: '["material-maker","meshoptimizer","terrain3d","sculta-3d-modeling","the-forge","performance-optimization"]'
  source: "Original Broville guidance; inspired by the six publicly displayed techniques in Adilet's Dec 26, 2026 driving demonstration, not the creator's separately offered ten prompts. No third-party video, assets, prompts or code bundled. Engine recipes independently verified against official documentation."
  source-url: "https://www.instagram.com/reel/DhZ-atpKWaC/"
  display-name: "Game Visual Polish"
---
# Game Visual Polish

## Description

Polish a real game view while preserving art direction, readability, player controls and gameplay. The six techniques are a selective toolbox, not a checklist to enable everything. For pixel art or a top-down action game, a readable restrained effect often beats simulated realism. Never switch engines or introduce a dependency just because it appears in a demonstration.

## Prerequisites

Identify the exact installed renderer and version; inspect project art, shader, asset provenance and performance conventions. Choose a representative scene and repeatable camera/path/seed. Obtain permission for asset licensing, paid services, new dependencies, publication or changes outside the project scope. The bundled fixture is original, optional and must run in a disposable copy, not the game or an existing world.

## Steps

1. **Baseline.** Record build/commit, renderer, quality settings, resolution, device, camera, scene seed and typical/worst case. Capture actual game output before touching it; identify the specific visual issue (repetition, flat lighting, surface response, unreadable effect, haze or tone). Keep HUD and gameplay geometry unchanged.
2. **Choose one intervention.** Use the matching row and only the relevant [engine recipes](references/engine-recipes.md) or [original prompt kit](references/prompt-kit.md). Use native controls first, with an explicit feature-off path. Do not apply six costly effects simultaneously.
3. **Implement isolated A/B.** Same scene state/camera/time, before/after, comparable graphics settings and assets. Maintain source maps/masters and licensed provenance. For effects, use physically coherent linear values, correct texture channels, and a single defined exposure/output color transform. Adjust artistically rather than guessing magic numbers.
4. **Budget.** Set a target frame rate and CPU/GPU time on actual target hardware (e.g. 60 Hz means 16.67 ms frame period; 30 Hz 33.33 ms). Measure warm p50/p95/p99 frame times, draw calls, texture/render-target memory and worst-case crowd/lighting/overdraw against the baseline. Record methodology, run count and device; an emulator does not establish physical-device performance. Lower precision/resolution/quality, chunk counts, update frequency or disable the effect if budget fails.
5. **Gameplay check.** Move through scene transitions, bright/dark backgrounds, camera extremes, combat/interaction or equivalent; confirm silhouettes, pickups, hostile telegraphs, UI text and input remain readable. Capture labeled A/B screenshots and a short actual silent motion clip if relevant. Preserve the lower-tier fallback. Record exact source/build, evidence, limits and rollback; do not imply preview is deployed.

| Technique | Use when | Prefer / fallback |
|---|---|---|
| Procedural instancing | Many repeated props share geometry/material; CPU draw-call overhead | Spatially chunked instances, deterministic transforms, LODs; keep gameplay colliders/IDs distinct. In 2D, tile/atlas batches or existing sprite pipeline. |
| PBR textures | Smooth/flat 3D surfaces lack material response | Author aligned base color, normal and roughness/metallic maps; no baked directional light. For 2D, approved raster sprite variation and optional existing normal-lit sprite path. |
| Planar reflections | A dominant flat mirror/water/wet surface warrants an extra scene pass | Reflected camera with clip plane, layer exclusions, bounded resolution; probes/cubemap/SSR are alternatives, not exact planar reflections. In 2D, only justified masked raster reflection. |
| Emissive bloom | Bright sources need controlled soft glow | Threshold/select intended emissive elements; preserve highlight detail, never blanket-blur HUD, targets or warnings. Raster additive halo where post-process unsupported. |
| Volumetric light | Light beams through fog establish depth and mood | Bounded native fog/light scattering; low-tier static cones/alpha raster/light cards or simple distance fog. Keep sightlines and threat cues clear. |
| Color grading | Scene palette/exposure lacks cohesion | Neutral baseline then controlled contrast, curves/LUT or renderer adjustments in correct color space; prevent double tone mapping, preserve UI colors and accessibility. |

## Pitfalls

- Instancing is not random uncontrolled generation: preserve collision, lighting, transforms, bounds, per-instance identity and spatial culling; compare actual draw calls and fill rate.
- Roughness is not smoothness; noncolor maps must not receive sRGB correction. Validate normal-map handedness, channel packing and mip/edge seams. Use licensed surfaces, not screen-scraped assets.
- SSR misses off-screen/occluded objects; a reflection probe is not mathematically planar. Extra pass costs, mirror clipping, render-layer recursion and dynamic objects can break the result.
- Emission alone is not GI. Bloom threshold and exposure interact; do not exaggerate brightness to hide weak art. Fog and bloom cannot substitute for legible signals.
- Grade after lighting but avoid double gamma/tonemapping; keep UI and gameplay-coded colors readable. Compare disabled effect on all quality tiers.
- Do not announce a screenshot mockup, structural headless test, synthetic benchmark or editor preview as a rendered game or actual hardware result.

## Verification

- Baseline/candidate pair uses same camera, seed, state and output dimensions, with changed pass isolated.
- Verify determinism/instance bounds, maps and channel assignment, reflection geometry and clipping, controlled emission, fog depth and color-space order as applicable.
- Inspect actual target-renderer gameplay captures including motion and dark/bright/busy cases; compare identical path input/collision/damage or equivalent unaffected rules. Low tier must work and retain necessary cues. Report visual defects before calling it ready.
- Compare warm measured CPU/GPU/total frame timing and memory against budget on representative devices. If unavailable, explicitly report missing measurements rather than infer performance.
- The [Godot smoke fixture](references/godot-smoke/README.md) demonstrates real native resource construction and numeric reflection invariants without external assets. It is not a GPU benchmark or proof of every renderer's visual quality.

## Cross-References

- [Engine recipes and primary documentation](references/engine-recipes.md)
- [Original prompt kit and comparison receipt](references/prompt-kit.md)
- `material-maker` for procedural map authoring; `meshoptimizer` for mesh optimization; `terrain3d` for terrain; `sculta-3d-modeling` for source geometry; `the-forge` only for already-custom renderer projects; `performance-optimization` for measurement.
