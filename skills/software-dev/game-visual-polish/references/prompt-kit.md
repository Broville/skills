# Original implementation prompts

These are independent Broville prompts based on common rendering techniques, **not** the creator's separately offered ten prompts. Replace brackets with measured project facts. Choose a single relevant prompt and share actual baseline evidence; don't feed them as a blanket engine rewrite.

1. **Instances:** “In [engine/backend/version], improve the repeated [asset] field using its existing batch/instance feature. Preserve exact gameplay collisions, state, origin scale and art. Generate deterministic transforms with varied rotations/approved colors, partition by visibility, keep LOD and dynamic exceptions. Show same-seed before/after, draw calls and frame-time percentiles on [device]. Restore the prior rendering path with [toggle].”
2. **Surfaces:** “Improve the authored [material] on [asset] with physically meaningful base color, roughness, normal and metalness where appropriate. Keep original form/style, define real-world or texel scale, source license, linear-vs-color import and channel mapping; show a fixed camera under two authorized lighting setups. Check seams/tangent orientation and texture memory. Do not use a photo as a baked all-in-one lighting texture.”
3. **Reflective surface:** “Prototype one bounded planar reflection for [flat material] in the existing renderer, correct reflected camera/clip and exclude its own geometry to prevent recursive rendering. Match known visible marker geometry and camera motion; cap target resolution/update rate to [budget]. Provide an off or probe-only mode. Do not claim SSR/probes are exact planar.”
4. **Glow:** “Add restrained emission and selective bloom to [intended elements]. Maintain silhouette, recognizable UI and hostile warning colors; test bright and dark backgrounds and a crowded gameplay frame. Control light source intensity, threshold, radius and exposure as a unit; off/low raster halo fallback. No changes to damage, collision, pickups or gameplay.”
5. **Atmosphere:** “Add [bounded fog/beam] with existing supported light scattering or an honest low-tier visual approximation. Keep navigation/readability, avoid animated ghosting, show actual light occlusion behavior, and measure high and low tier GPU cost. No engine migration or blanket atmosphere across the HUD.”
6. **Grade:** “Grade the unchanged scene toward [approved palette/mood] using the actual engine's linear-to-output pipeline. Set neutral exposure first, keep highlight/shadow detail, avoid double gamma/tonemap, and preserve UI, team, loot and event-warning semantic colors. Compare same light/camera/state and check on target screens.”

## Comparison receipt (fill actual results only)

- Target: current build/commit, engine version/backend, original source and asset licenses.
- View/scene/seed/path, actual device or emulation, resolution/quality, selected pass and toggle.
- Budget: [fps / CPU time / GPU time / texture/render-target memory]. Measurement duration and warm-up; baseline and changed p50/p95/p99, calls and memory; note if GPU time unavailable.
- Evidence: matching before/after stills, actual motion when needed, bright/dark/busy cases, low-tier fallbacks, affected player cues and unchanged controls/gameplay assertions.
- Decision: pass / revise / reject and why; known limitations and revert; no publication without project release authorization.

## Source observation

Adilet's 27.9-second public reel (December 26, 2026) displayed a six-part driving-scene before/after: procedural instancing, PBR textures, planar reflections, emissive bloom, volumetric light and color grading. The final caption offered ten prompts via a comment request; those ten texts were not visible. No external comment was needed for this independently authored kit.
