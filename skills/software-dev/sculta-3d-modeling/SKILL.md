---
name: sculta-3d-modeling
description: Author, revise, inspect, render and export dimensioned solid models or hard-surface game props using Sculta's headless modeling language. Use for explicit geometry, Boolean modeling, printable enclosures, reproducible GLB handoffs, STL, 3MF and STEP; not a complete game engine or full DCC replacement.
license: MIT
compatibility: Open Agent Skills format. Requires separately authorized Sculta CLI or MCP. Reference v0.5.1 native Rust 1.82+ or sculta-3d npm/WASM on Node 18+. Python 3.10+ for the offline fixture checker. Exact format features vary by runtime and release.
metadata:
  author: Broville
  version: "1.0.0"
  display-name: "Sculta 3D Modeling"
  platforms: '["linux","macos","windows"]'
  triggers: '["Create or modify hard-surface 3D game assets through headless procedural modeling","Design a dimensioned printable enclosure, tray, bracket or inert mechanical part","Generate a manifold solid and exchange it as GLB, OBJ, STL, 3MF or STEP","Evaluate or integrate Sculta (formerly Forma) with the selected agent environment"]'
  inputs: '[{"name":"brief","description":"Original artifact requirements, reference dimensions and style","required":true},{"name":"destination","description":"Target renderer, slicer or CAD reader, expected axes and units","required":true},{"name":"workspace","description":"Approved scratch and artifact export locations, locally available modeling runtime","required":true}]'
  outputs: '[{"name":"source","description":"Editable original Sculta-Pipe source and dimension/assumption record"},{"name":"assets","description":"Requested mesh or CAD exports plus a preview and verification evidence"}]'
  tags: '["sculta","headless","3d-modeling","game-development","cad","3d-printing","csg","glb","stl","3mf","step"]'
  related-skills: '["material-maker","meshoptimizer","jolt-physics","ozz-animation","the-forge"]'
  source: "Original Broville instructions and test fixture informed by wrong-nebula/sculta v0.5.1 (6b63c235f32a2a57ebeb0b914f04cd6b4e6692080; GPL-3.0-or-later upstream). No upstream code, binaries or skill text bundled."
  source-url: "https://github.com/wrong-nebula/sculta/tree/v0.5.1"
---

# Sculta 3D Modeling

## Description

Sculta (formerly Forma) is a small headless Rust-based polyhedral modeler. Its declarative language is particularly useful for reproducible solid geometry: cases, architectural pieces, rigid props, fixtures, and dimensioned print parts. It can also produce CPU-rendered previews, free of GPU requirements. Prefer the existing project's DCC and renderer where they satisfy the need; Sculta is not a replacement for all Blender functions, character sculpting, full material/shader authoring, animation, or a game engine. Do not infer performance from vendor benchmarks; compare actual task, hardware, runtime, model quality and toolchain before asserting gains.

## Prerequisites

- Approved input assets, agreed target format, units, axes, tolerances, visual references and write location. Keep source editable and make staging exports rather than overwriting approved assets.
- A separately provisioned Sculta v0.5.1 or another deliberately chosen compatible version. The official native build needs Rust 1.82+; npm package `sculta-3d@0.5.1` ships a JS/WASM CLI and MCP server for Node >=18. These have different command coverage. Neither runtime is bundled or installed by this skill.
- Python 3.10+ only for the original offline export checker. Actual game, CAD or slicer acceptance requires the destination program.

## Steps

1. **Choose the runtime and bound its scope.** Inspect the chosen installed runtime before starting:

   ```bash
   sculta --version
   sculta --help
   sculta spec
   sculta spec --topic limits
   ```

   The pinned versions report `sculta 0.5.1`, with Sculta-Pipe syntax from the actual loaded runtime. The Node/WASM executable can alternatively be run as `node package/bin/sculta.mjs --version` from an approved extraction; replace every `sculta` invocation below with the corresponding executable prefix. Do not automatically run npx, install dependencies, fetch scripts, or edit host agent configuration. Any missing tool requires a separately approved acquisition, pinned release, integrity and license review. On Node, a fresh restricted process with filesystem permissions limited to the extracted runtime and staging directory is preferable.

   For persistent editing, an already approved **local** MCP server can serve the same goal. Start it with an explicit root (for example `sculta-mcp --root ./model-work` after creating the directory) and no public remote listener. Inspect the current host's advertised `eval`, `inspect`, `tx`, and `export` schemas instead of assuming provider-specific calls. Pass strict evaluation, choose explicit part or scene, use scoped paths and request files rather than unnecessary embedded image bytes. Confirm the returned observation itself reports success and valid geometry, not merely transport-level success; failure or rollback can leave a previous session model. Keep the project root private from concurrent writers; path checks are not a replacement for OS isolation. Never allow an untrusted script's load/include/import to traverse outside the authorized project. Use the CLI for a reproducible fresh-session build rather than relying solely on MCP session state.

2. **Model from a measurable brief.** Declare the unit at the top of the source; otherwise geometry defaults to metres. Internal coordinates are right-handed Z-up. Use named parameters, sub-parts and semantic selectors instead of brittle mesh indices. Evaluate one primitive and its bounding box before adding cuts. Make subtractive tools cross the entire required opening; avoid exact tangency and accidental coplanar unions. Model the correct outer silhouette first, then recesses, bevels and appropriate detail. Distinguish separate functional components from parts that should be unioned. Names beginning with an underscore are available for temporary helpers; do not export cutters or merge independently movable components just for display.

   For game assets, set practical scale, pivot, named materials, visible silhouette at intended camera distance, and collision/LOD budget before decorating. Import into the actual engine for gameplay-camera review. Use material work, UV checks, animation and optimization as separate measured passes as appropriate.

   For print or CAD, define mating gaps, wall/base thickness, holes, print orientation and target tolerances in the declared unit. Use dimensional or volume assertions where meaningful, and inspect the interior as well as outside. A mathematical clearance is not an allowance for real-world manufacturing. Validate the slicer settings, material, nozzle/support constraints and critical physical fit separately before any print.

3. **Do a strict smoke/export in an isolated folder.** Copy [the original tray source](templates/storage-tray.sculta) and [checker](scripts/check-tray-exports.py) into disposable staging. Run from that folder (use only the files needed for the intended deliverable in real work):

   ```bash
   sculta eval --strict --out tray.glb --out tray.stl --out tray.3mf \
     --out tray.obj --out tray.step --render tray.png --draw tray.svg \
     --size 768 --view quad storage-tray.sculta
   python check-tray-exports.py .
   sculta inspect --unit mm tray.glb
   ```

   On v0.5.1, the strict source should produce one 64 × 42 × 18 mm tray, 3 mm walls and floor, 58 × 36 × 15 mm cavity and nominal 17,064 mm³ material volume. Expect `WT=ok NM=0 B=0`. The checker tests actual exported geometry in STL, physical scale and axis conversion in GLB, declared unit in 3MF, plus basic format signatures for supplemental artifacts. The GLB re-import should recover the original size and volume within floating-point error. This fixture exercises the pinned npm/WASM CLI; native assertions/build and target slicer or CAD acceptance must be separately verified. Check return codes before trusting any files; even failed evaluation can leave individual staging artifacts, and exports are not an atomic transaction.

4. **Refine visually instead of accepting the first successful build.** Review the actual rendered PNG from front, right, top and isometric directions. Use `--view top` or `--view iso` for closer inspection. Use the source's live spec and native-only `--mode section|wire|scale` where supported for tricky cross sections and dimensions. Check object proportions, intended silhouette, visible recesses and contacts (especially small details), faceting and material contrast under representative game lighting. Make localized source edits and rerun strict evaluation; retain comparisons until satisfied. For assemblies, pass `--scene` (MCP `scene: true`) only when the entire group is requested, and verify exported named objects and pivots. Without it, the most recently modified part may be the only one exported.

5. **Deliver the correct exchange format and preserve its contract.** See the pinned format matrix before converting. CLI `convert` is native in v0.5.1; npm/WASM v0.5.1 has `eval`, `inspect`, render and direct exports but no `convert` subcommand. A native conversion example on a copy, if supported:

   ```bash
   sculta convert --from-unit mm --to-unit mm input.stl -o candidate.3mf
   ```

   For STEP inputs use the separate native `sculta-cad convert` where approved and available. Do not assume the optional CAD or Blender bridge is installed. The pinned format matrix and actual help take precedence over old examples.

   | Format | Contract to check |
   |---|---|
   | GLB | glTF is metre-scaled and Y-up; Sculta exports internal (x,y,z) as (x,z,-y). Test bounding box, pivot, named nodes, normals, UVs and PBR factors in target engine; no second axis flip or unit conversion. |
   | OBJ | Raw unitless values; generally Z-up from Sculta; verify orientation, material/normal/UV support and document scale explicitly. |
   | STL | Raw unitless triangles; confirm slicer interprets intended mm. No guaranteed material/color or assembly semantics. Check manifold closure and orientation. |
   | 3MF | Preserve declared length unit; verify all objects, transforms, component and material mapping in destination slicer. |
   | STEP | AP214 export can encode analytic primitive surfaces; other geometry may become faceted planar surfaces. Geometry exchange is not parametric feature history. Check actual CAD reader or require higher-fidelity modeling if needed. |

   Preserve the original source and immutable acceptance data (version, effective parameters, units, axis mapping, output filenames, verification). For GLB import/re-export, set the original model unit before loading. Re-import can reconstruct normals or omit unsupported accessories; independently check any required scene hierarchy/rig/morph/texture extension instead of assuming lossless round-trip conversion.

## Pitfalls

- A visually plausible surface can have invalid geometry or zero-width contacts. Strict evaluation, operative clearance measurements and independent topology checks matter.
- Default metres interpreted as millimetres, or manual axis changes applied on top of glTF conversion, cause wrong-sized or sideways meshes.
- An apparently successful export can omit other named parts unless scene export was explicitly requested.
- Increasing subdivision, segment counts and wall complexity can hit the engine's face/iteration limits, inflate files or lose sharp CAD detail. Read the current spec limits; do not lower strictness to hide a failure.
- A manifold mesh is not proof of mechanical strength, manufacturing safety, slicer acceptance, valid game collision or usable UVs. A preview is not proof of exact CAD surfaces.
- Sculta's own published speed, memory and token measurements are vendor-specific comparisons, not results for your model or runtime. Benchmark only what was actually measured.
- Upstream Sculta is GPL-3.0-or-later. The Broville skill and original fixture are MIT, not a relicensing of the engine. Review upstream terms separately before redistribution, embedding or bundling. No upstream engine or dependent binary ships here.

## Verification

- Confirm strict success and the expected named objects, dimensions, volume, wall thickness and topology. The original fixture checker must print `PASS: tray exports; STL manifold, dimensions and volume; GLB scale/axes; 3MF unit`. Compare source and destination geometry in independently verified programs.
- Inspect the image itself, not just PNG existence. For game props, verify actual engine import, camera-scale silhouette, pivot, material/UV appearance, collision and asset budget. For printing, load the actual 3MF/STL in the chosen slicer and inspect preview layers, dimensions, wall count and fit tolerances.
- For STEP, validate in the chosen CAD program, including face/surface and dimension fidelity; the fixture only checks a STEP signature, not analytic topology or CAD-reader interoperability.
- Record precisely which runtime was exercised. The reference fixture passed model generation and export with v0.5.1 WASM; the WASM MCP entry point also passed tool discovery, strict model creation, inspect, scoped GLB export and rejection of an outside-root export. CLI strict assertion failure returned code 3. Native CLI/MCP and manufacturing acceptance remain independently unverified. Any missing verification is a disclosed limitation, not a reason to change the selected stack without approval.

## Cross-References

- [Official v0.5.1 source](https://github.com/wrong-nebula/sculta/tree/6b63c235f32a2a57ebeb0b914f04cd6b4e6692080), [CLI options](https://github.com/wrong-nebula/sculta/blob/6b63c235f32a2a57ebeb0b914f04cd6b4e6692080/docs/reference/cli.md), [language and format matrix](https://github.com/wrong-nebula/sculta/blob/6b63c235f32a2a57ebeb0b914f04cd6b4e6692080/docs/reference/language-and-formats.md), [API reference](https://github.com/wrong-nebula/sculta/blob/6b63c235f32a2a57ebeb0b914f04cd6b4e6692080/docs/reference/apis.md), [upstream license](https://github.com/wrong-nebula/sculta/blob/6b63c235f32a2a57ebeb0b914f04cd6b4e6692080/LICENSE).
- [Original storage tray model](templates/storage-tray.sculta) and [offline export checker](scripts/check-tray-exports.py).
- Use `material-maker` for authored PBR texture maps, `meshoptimizer` for validated runtime mesh/LOD optimization, `jolt-physics` for selected collision physics, and `ozz-animation` for a project already using skeletal animation; `the-forge` only for intentionally selected native rendering work.
