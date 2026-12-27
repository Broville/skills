---
name: ozz-animation
description: Integrate ozz-animation's C++ skeletal animation runtime and offline conversion tools, including clip playback, blending, hierarchy transforms, root motion and animation optimization. Use for explicitly chosen ozz pipelines or troubleshooting an existing integration; do not replace a working engine animation system or use it as an asset generator or renderer.
license: MIT
compatibility: Open Agent Skills format. Native runtime requires the selected ozz-animation revision's supported C++ toolchain; reference 0.17.0 requires CMake 3.30+. Optional glTF converter and licensed source rigs/clips; graphics samples and FBX SDK are separate optional dependencies.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User chooses ozz-animation for game skeletal animation","Existing ozz clip conversion, skinning, blending, runtime sampling or root motion is incorrect","User requests lower skeletal animation CPU or memory cost with a measurable budget"]'
  inputs: '[{"name":"animation_project","description":"Existing engine/runtime, target platform, compatible licensed rig and clips, importer and coordinate convention","required":true},{"name":"acceptance_case","description":"Expected clip, transition, accuracy and performance checks","required":true}]'
  outputs: '[{"name":"animation_integration","description":"Verified skeletal animation conversion or runtime integration with reproducible pose, transition and performance checks"}]'
  tags: '["game-development","skeletal-animation","rigging","cpp","animation","gltf"]'
  related-skills: '["meshoptimizer","performance-optimization","systematic-debugging","verification-before-completion"]'
  source: "Original Broville workflow referencing guillaumeblanc/ozz-animation 0.17.0 (MIT)"
  source-url: "https://github.com/guillaumeblanc/ozz-animation"
  display-name: "ozz-animation"
---
# ozz-animation

## Description

ozz-animation supplies engine-independent skeletal clip conversion, compressed runtime playback and data-oriented animation operations. It does not create a character mesh, auto-rig a model, render it, or decide gameplay states. Existing native engine skeletal animation should remain in place unless ozz solves a measured, explicitly chosen requirement.

## Prerequisites

- Confirm the existing animation import, skeleton hierarchy, joint order, coordinate/handedness, unit scale, inverse bind matrices, clip durations, root-motion policy, skinning implementation and target budgets.
- Load only authorized source rigs/animations and retain originals. Match offline converter and runtime revisions; recorded reference tag `0.17.0` is an inspected option, not an instruction to upgrade.
- Choose permitted dependency installation/build workflow. Runtime-only builds need no optional viewer, samples or FBX SDK. A glTF converter can be built separately as an offline tool; use the game's approved content pipeline as appropriate.

## Steps

1. Inventory current assets and code from the target project root.

   ```bash
   rg --files | rg '(CMakeLists\.txt|project\.godot|\.uproject|\.gltf$|\.glb$|\.ozz$|[Aa]nimation|[Ss]keleton)'
   ```

   Expected result: existing asset source, importer/converter settings, runtime, and tests are identified. Record baseline clip alignment, playback/transition behavior, frame timing and memory. Keep the engine's existing route if no concrete need for ozz is demonstrated.

2. Confirm the approved native source and build only necessary targets. For an already acquired ozz-animation `0.17.0` checkout, the following is a host-side headless test configuration, separate from the game's runtime build:

   ```bash
   git rev-parse HEAD
   cmake -S . -B build-check -DCMAKE_BUILD_TYPE=Debug -Dozz_build_tools=OFF -Dozz_build_samples=OFF -Dozz_build_howtos=OFF -Dozz_build_tests=ON
   cmake --build build-check --config Debug --parallel 2
   ctest --test-dir build-check -C Debug --output-on-failure
   ```

   Expected result: revision identity, compiled required runtime and unit test targets, at least one test selected, passing exit code. Inspect the pinned CMake options and use another approved version if the project's CMake cannot satisfy 3.30; don't loosen constraints or install an unapproved runtime.

3. Convert source rigs and clips **offline**, only when necessary. The upstream glTF tool target is `gltf2ozz`; configure a separate build with `ozz_build_tools=ON`, `ozz_build_gltf=ON`, `ozz_build_fbx=OFF`, `ozz_build_samples=OFF`, `ozz_build_howtos=OFF`, and `ozz_build_tests=OFF`. With the same approved checkout and host CMake:

   ```bash
   cmake -S . -B build-tools -DCMAKE_BUILD_TYPE=Release -Dozz_build_tools=ON -Dozz_build_gltf=ON -Dozz_build_fbx=OFF -Dozz_build_samples=OFF -Dozz_build_howtos=OFF -Dozz_build_tests=OFF
   cmake --build build-tools --config Release --target gltf2ozz --parallel 2
   ```

   Expected result: converter target is produced for the build platform. Invoke its `--help` from the actual executable path reported by the build (platform/configuration-dependent). Use the converter flags and configuration schema of that revision, not guesses copied from another version. Convert an approved representative rig and clip into versioned derived skeleton/animation archives, using a consistent skeleton, transform convention and measured optimization tolerance; preserve source assets. Record source hash, input settings, tool version and output hashes. Avoid packaging importer dependencies with the game.

4. Establish runtime object ownership and buffers.

   - Load typed archives with `ozz::io::OArchive`; validate `TestTag<T>()` and expected archive types before deserialization. Reject invalid/incompatible assets through the game's normal error handling. Check skeleton joint count, animation track count and skin mapping before playback.
   - Use `SamplingJob` with a playback ratio in the supported normalized range, a reusable context per actively sampled clip/instance, and a local pose buffer sized for `Skeleton::num_soa_joints()`. Reuse buffers rather than reallocating during each frame. Sample clips from game time; context must correspond to the animation and not be raced by another instance.
   - Blend local transforms with `BlendingJob` (including skeleton rest pose fallback and normalized transition weights). Compute model-space matrices with `LocalToModelJob` sized by logical joint count. Its output is not necessarily the final skinning palette: apply inverse bind transforms and mesh joint remapping in the renderer's consistent convention.
   - Keep animation state machine/control, events and hit timing in the existing authoritative game update. If root motion is extracted offline or computed using ozz motion utilities, apply it exactly once in the character controller and reconcile with collision; otherwise leave the clip in place. Treat IK as a deliberate layer, preserve hierarchy ordering and model/local transforms after any corrections.

5. Verify a minimal representative scene. Play a rest pose, a known single-joint motion and one real blended transition. Check first/mid/last samples, loop boundaries, pause/resume, and independent instances. Assert expected translations/rotations within tolerance and a stable joint-to-skin mapping; inspect visual deformation at rest and during motion. Test a rooted movement with collision if root motion is used. Run the target project's actual test/build command and `git diff --check`.

## Pitfalls

- Model-space matrices alone do not establish correct vertex skinning. Wrong inverse-bind order, handedness, matrix convention or joint map creates visible stretching/collapses even when a skeleton looks correct.
- Four-wide SoA local pose sizing differs from logical joint count; use the skeleton's exact buffer dimensions. Track count mismatch or stale sampling context is a content error rather than a reason to overrun buffers.
- Do not mix offline and runtime serialized revisions without compatibility proof. Regenerate derived assets reproducibly from licensed originals, not from already compressed archives.
- Root motion applied by both animation and locomotion doubles travel. Applying transitions to model-space transforms rather than intended local pose space can break skeletal hierarchy.
- Optimization tolerances must preserve end-effectors, silhouette and deformation, not simply minimize file size. Benchmark with representative animation and actual character counts.
- Do not treat native ozz as a rigging service, renderer, GPU skinning implementation, or automatic replacement for an existing engine's animation graph.

## Verification

- Validate archive tag and skeleton/track/joint mapping, output finite transforms, rest pose, loop/transition timing and actual skinned mesh deformation.
- Compare optimized vs source-derived pose errors with agreed joint/end-effector tolerances; preserve locomotion, event and root-motion correctness.
- Report per-character sampling CPU and memory plus representative multi-character p50/p95 measurements if requested. Label headless pose tests vs native onscreen rendering vs hardware profiling accurately.
- Record upstream pin, tool/artifact versions, license and source asset provenance; upstream runtime is MIT, but FBX SDK and model/clip licenses are separate.

## Cross-References

- [ozz-animation 0.17.0 release](https://github.com/guillaumeblanc/ozz-animation/releases/tag/0.17.0)
- [Pinned build options](https://github.com/guillaumeblanc/ozz-animation/blob/0.17.0/CMakeLists.txt) and [glTF converter target](https://github.com/guillaumeblanc/ozz-animation/blob/0.17.0/src/animation/offline/gltf/CMakeLists.txt)
- [Pinned playback reference](https://github.com/guillaumeblanc/ozz-animation/blob/0.17.0/samples/playback/README.md) and [blending reference](https://github.com/guillaumeblanc/ozz-animation/blob/0.17.0/samples/blend/README.md)
- [Pinned MIT license](https://github.com/guillaumeblanc/ozz-animation/blob/0.17.0/LICENSE.md)
- `meshoptimizer` for a distinct mesh-compression/optimization stage, `performance-optimization`, `systematic-debugging`, and `verification-before-completion` for measured regression checks.
