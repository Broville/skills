---
name: meshoptimizer
description: Optimize existing indexed triangle meshes or glTF/GLB assets using meshoptimizer and gltfpack. Use for cache/fetch locality, mesh simplification and LODs, storage compression, or validating geometric and rendering fidelity before adopting optimized assets.
license: MIT
compatibility: Open Agent Skills format. Uses an approved meshoptimizer C/C++ source or library, gltfpack executable when working with glTF, and the target renderer/importer for fidelity checks. Reference v1.3. Bundled CPU smoke fixture requires C++11 or newer.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Optimize a 3D mesh index or vertex buffer for rendering","Use gltfpack to reduce glTF/GLB asset transfer or loading cost","Generate static mesh LODs, validate simplification, or diagnose mesh compression/import regressions"]'
  inputs: '[{"name":"mesh_or_scene","description":"Authorized source mesh or glTF/GLB asset and original rendering contract","required":true},{"name":"budget","description":"Target platform, quality limits, asset/load/frame performance goals","required":true}]'
  outputs: '[{"name":"optimized_asset_or_pipeline","description":"Verified optimized candidate with source preserved and before/after quality/size/performance evidence"}]'
  tags: '["game-development","meshes","gltf","lod","optimization","graphics"]'
  related-skills: '["the-forge","material-maker","ozz-animation","performance-optimization"]'
  source: "Original Broville workflow and CPU fixture informed by zeux/meshoptimizer v1.3 (9e1f07b159d3cb777f1c67ed31fc11fd117986f4; upstream MIT). No upstream source or assets bundled."
  source-url: "https://github.com/zeux/meshoptimizer/tree/9e1f07b159d3cb777f1c67ed31fc11fd117986f4"
  display-name: "meshoptimizer"
---
# meshoptimizer

## Description

Use meshoptimizer as a geometry processing library or its gltfpack CLI to reduce geometry bytes, work or draw overhead. It is not a modeling suite, graphics engine or universal decimator. Choose between lossless buffer reordering, lossy simplification/quantization and serialization/compression; each changes different invariants. Retain the canonical authored asset and preserve game behavior (especially collision, attachment points, rigs, morph targets and identifiers).

## Prerequisites

- Inspect the project importer and whether its engine already uses meshoptimizer or has working LOD/optimization tools. Record current library/tool version, extension support, asset license, target GPU, mesh topology and attribute contract, including game-specific data. Do not add or update dependencies without the project's approval.
- Use an already installed compatible version, approved local source or project dependency. v1.3 is a reference; pin a release and exact commit/checksum, not a moving branch. Use a scratch output, not the source asset. The library and gltfpack are MIT; separately respect mesh and texture rights.
- Establish baseline triangle/index/vertex counts, material/draw-call grouping, asset bytes and representative runtime; define permitted quality loss, deformation and metadata preservation.

## Steps

1. **Route by requirement.** If input is glTF/GLB and the destination loader supports the relevant glTF extensions, use gltfpack for a staging candidate. Use the C/C++ library for engine-native buffers, exact attribute control, LOD or meshlet processing. Never use a meshlet or remeshing path for an ordinary renderer that cannot consume its data. Keep render mesh and collision/navigation mesh independent; do not simplify collision implicitly.

2. **For glTF, begin with an uncompressed optimized asset.** From an approved installed executable for the pinned version:

   ```bash
   gltfpack -h
   gltfpack -i source.glb -o candidate.glb
   ls -lh source.glb candidate.glb
   ```

   Expected: supported input processes successfully to a non-empty candidate, with tool-reported options and both sizes recorded. Even the default gltfpack output may quantize vertices and merge or prune nodes, so it is not guaranteed semantically identical. Confirm support for `KHR_mesh_quantization` and applicable texture transforms. Preserve named movable nodes, named materials and extras with `-kn -km -ke` when the application relies on them; compare actual scene hierarchies and attributes because unknown extension data or custom attributes may still be discarded. Reject the pipeline if required semantics cannot be preserved.

   Once the uncompressed candidate passes the target scene checks, choose `-c` or `-cc` only if the loader supports `EXT_meshopt_compression`; with v1.3 `-ce khr` or `-cz` may target a distinct `KHR_meshopt_compression` extension, so verify the actual emitted extension and loader. For a separate LOD test, use `-si 0.5` as an example starting reduction goal, not an exact guarantee. Test one change at a time. Texture Basis/KTX2 or WebP compression additionally requires the matching loader extension and tool build support; do not enable by default.

3. **For native buffers, order the operations and protect the semantic streams.** Validate index count multiples of three, finite attributes, bounds, winding, topology and material/submesh ranges. Use `meshopt_generateVertexRemap` (or the documented multi-stream remap) to eliminate only equivalent vertices, then remap both index and vertex buffers, including skin/morph/custom attributes. Zero padding before binary equality comparisons. Optimize the index order for vertex-cache locality with `meshopt_optimizeVertexCache` per order-independent draw range. Consider `meshopt_optimizeOverdraw` immediately afterward only when measurements show a gain; transparent or intentionally ordered triangles are not generally safe to reorder. Finalize vertex order with `meshopt_optimizeVertexFetch` or obtain a remap for *every* vertex stream. Quantization and redundant triangle filtering are separate, explicitly reviewed steps; preserve intentional duplicates, seams, hard normals and side-specific materials.

4. **For LOD, bound actual loss rather than demanding a triangle count.** Start from the full-quality render mesh. Select a target/error budget tied to camera distance, check all material boundaries, UV seams and silhouettes (and animation where present). Use the pinned version's `meshopt_simplify` or attribute-aware API when needed; use its returned count/error rather than truncating an output array to the requested count. Some boundaries legitimately limit reductions. After simplification re-optimize cache/fetch and rebuild dependent bounds. Preserve separate skinned/morphed or collision assets when the chosen simplifier cannot maintain their semantics. Use meshlets only when rendering backend actually supports matching cluster limits, data stream and culling scheme.

5. **Run the bundled CPU smoke before trusting a new integration.** `scripts/meshopt-smoke.cpp` is an original small test of remapping, cache and fetch ordering: three triangles, one deliberately duplicated attribute-complete vertex and one same-position/different-UV vertex. It requires the approved matching header/source; it does not install or fetch anything. From a scratch copy of this skill's directory, with a separately provisioned local meshoptimizer checkout alongside it:

   ```bash
   export MESHOPT_SRC=../meshoptimizer/src
   c++ -std=c++11 -O2 -I"$MESHOPT_SRC" scripts/meshopt-smoke.cpp \
     "$MESHOPT_SRC/allocator.cpp" "$MESHOPT_SRC/indexgenerator.cpp" \
     "$MESHOPT_SRC/vcacheoptimizer.cpp" "$MESHOPT_SRC/vfetchoptimizer.cpp" \
     -o meshopt-smoke
   ./meshopt-smoke
   ```

   Substitute the actual approved source path and write the binary to a scratch workspace if the skill directory is read-only. In v1.3 these four files implement the tested subset; alternatively link the matching approved compiled library. Expected: exit zero, `PASS: 3 triangles, 5 unique vertices, UV seam and winding preserved`. Nonzero means the fixture failed; do not use as performance or GPU evidence.

6. **Accept only after target verification.** Re-import candidate using the real game importer, not a generic viewer that may support unsupported extensions. Render same camera/light/animation steps as baseline, compare silhouette, UVs, normal/tangent discontinuities, transparency, skin/morph animation and material appearance. Record output size, decoded bytes/resident memory, parse/decode/load times and representative CPU/GPU time on the actual target. Keep baseline and fallback so a regression can be reversed.

## Pitfalls

- Reordering triangles across draw/material ranges or transparency ordering can alter rendering even when triangle counts match.
- Deduplicating positions alone can weld seams, change UVs or drop rig/morph differences. Uninitialized struct padding also defeats binary equivalence.
- Reusing indices after vertex fetch/remap while forgetting a secondary stream or inverse bind-related semantics corrupts data. Apply compatible remaps to all dependent per-vertex data.
- gltfpack may merge nodes, quantize positions, resample animation or omit unsupported extension/custom data. Flags can limit these effects; they do not guarantee preservation.
- A tiny asset on disk might require extra decoder or upload costs. Check actual load, runtime memory and graphics metrics rather than size alone.
- Remeshing and simplification are destructive, distinct operations; preserve canonical source and avoid editing physics or navigation geometry without a separate decision.

## Verification

- CPU fixture passes against the chosen version. For exact native reordering, verify referenced index bounds and full vertex-attribute triangle equivalence with winding preserved per submesh; for lossy paths, report observed target ratio, measured error and in-engine acceptance.
- For glTF, validate the output with the project-approved glTF validator and inspect extension requirements and name/material/extras/joint/morph/animation contracts. Confirm it actually loads in all claimed destination loaders and no app-owned identity or attachment behavior vanished.
- Compare source and candidate in the actual engine and on target hardware with the same viewport, quality, scene and workload. Report counts/bytes and timing evidence separately; do not claim an FPS gain from a CPU fixture or an asset-size comparison.
- If tool or target runtime is unavailable, stop at verified source/API and identify the missing checks. Do not substitute an unapproved tool or claim a runtime win.

## Cross-References

- [v1.3 pinned library guide](https://github.com/zeux/meshoptimizer/blob/9e1f07b159d3cb777f1c67ed31fc11fd117986f4/README.md), [gltfpack guide](https://github.com/zeux/meshoptimizer/blob/9e1f07b159d3cb777f1c67ed31fc11fd117986f4/gltf/README.md), [release](https://github.com/zeux/meshoptimizer/releases/tag/v1.3) and [MIT license](https://github.com/zeux/meshoptimizer/blob/9e1f07b159d3cb777f1c67ed31fc11fd117986f4/LICENSE.md).
- [Bundled CPU smoke fixture](scripts/meshopt-smoke.cpp).
- Use `ozz-animation` for separate skeletal animation integration, `material-maker` for authoring texture channels and `the-forge` for a deliberately selected custom renderer.
