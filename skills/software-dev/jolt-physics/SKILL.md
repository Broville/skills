---
name: jolt-physics
description: Integrate, configure, or diagnose Jolt Physics for a game's rigid bodies, collision detection, contact handling, and physics performance. Use for an existing Jolt backend, Godot's built-in 3D Jolt backend, or an explicitly chosen native C++ integration; do not switch a working engine or treat Jolt as a full game engine.
license: MIT
compatibility: Open Agent Skills format. Requires the target game's supported physics backend; optional native Jolt C++17 or newer, CMake 3.20+, and the project-approved compiler/toolchain for the selected release.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User requests Jolt Physics integration or configuration","A game using Jolt has contact, collision, simulation, or physics performance defects","User wants to compare Jolt with the game engine native 3D physics backend"]'
  inputs: '[{"name":"project","description":"Existing game engine/runtime, platform and physics behavior","required":true},{"name":"acceptance_case","description":"Observable collision or simulation case and project budget","required":true}]'
  outputs: '[{"name":"integration","description":"Engine-appropriate physics integration or scoped fix with reproducible behavior and compatibility evidence"}]'
  tags: '["game-development","physics","collision","cpp","godot","simulation"]'
  related-skills: '["recast-navigation","performance-optimization","systematic-debugging","verification-before-completion"]'
  source: "Original Broville workflow referencing jrouwe/JoltPhysics v5.7.0 (MIT); Godot stable documentation"
  source-url: "https://github.com/jrouwe/JoltPhysics"
  display-name: "Jolt Physics"
---
# Jolt Physics

## Description

Jolt is a native 3D rigid-body simulation and collision library. Choose it only if the selected engine already integrates it or the project explicitly needs a native C++ physics subsystem. It does not supply game scenes, rendering, networking, audio, or navigation.

## Prerequisites

- Identify engine version, current physics backend, collision layer matrix, world scale, fixed tick cadence, target CPU architecture, and current reproducible failure/performance budget.
- Prefer the engine's own supported adapter. A project that already uses a 2D or custom physics system does not need Jolt simply because Jolt is available.
- Record approved dependency version, immutable commit, architecture/build options, license, and rollback plan. The example tag below is a verified reference release, not an instruction to upgrade.

## Steps

1. Inventory the existing project and establish a baseline before changing physics:

   ```bash
   rg --files | rg '(^|/)(project\.godot|CMakeLists\.txt|CMakePresets\.json|vcpkg\.json|conanfile\.txt|physics[^/]*\.(gd|cpp|h))$'
   ```

   Expected result: the existing engine, dependency/build integration and relevant physics sources are identified. Run its current collision tests and measure a representative scene; retain replay inputs and screenshots if useful.

2. Route to the correct backend.

   - **Godot 4.4+**: Jolt is built into Godot. Inspect the existing Project Settings → Physics → 3D → Physics Engine and version-specific documentation. For an authorized backend change, select Jolt Physics, save, and restart the editor. Do not add a second Jolt extension to a project already using the built-in backend. Keep public Godot APIs, e.g. bodies, joints, and collision layers, instead of writing direct C++ bindings unless required.
   - **Native C++**: keep one physics world, registered type lifecycle, stable app-owned handles, and a thin game-entity adapter. Use the project's existing dependency manager rather than mixing incompatible binaries. Pin the selected revision and check its API and license before building.
   - **Other engines**: use their maintained adapter or document a supported integration path. No dependency or configuration change without project authorization.

3. For an approved, already acquired native source checkout of reference release `v5.7.0`, use the headless upstream test suite as a toolchain gate. From the Jolt checkout root:

   ```bash
   git rev-parse HEAD
   cmake -S Build -B build-check -DCMAKE_BUILD_TYPE=Debug -DTARGET_UNIT_TESTS=ON -DTARGET_HELLO_WORLD=OFF -DTARGET_SAMPLES=OFF -DTARGET_VIEWER=OFF -DTARGET_PERFORMANCE_TEST=OFF -DOVERRIDE_CXX_FLAGS=OFF -DJPH_USE_DX12=OFF -DJPH_USE_VK=OFF -DJPH_USE_MTL=OFF
   cmake --build build-check --config Debug --target UnitTests --parallel 2
   ctest --test-dir build-check -C Debug --output-on-failure -R '^UnitTests$'
   ```

   Expected result: recorded source revision, a compiler-generated CPU-only unit test target, at least one test selected and exit 0. Adapt options to the selected release; stop if source, compiler or authorized dependencies are missing. A headless test says nothing about rendering, shipping target CPU or platform determinism.

4. Integrate simulation deliberately.

   - In a native adapter, include `Jolt/Jolt.h` before other Jolt headers. Establish allocator/type registration and factory lifetime, initialize `PhysicsSystem` using explicit broadphase and collision filters, and use `BodyInterface` to create/remove bodies. Pair destruction and unregistration in reverse lifetime order.
   - Separate static scenery, dynamic bodies, triggers, and character controllers into tested collision layers. Favor simple convex shapes for moving bodies, authored static collision meshes for scenery, and an explicit character controller where appropriate.
   - Step at the game's fixed simulation cadence with a bounded accumulator; synchronize transforms after the physics step, interpolate visual transforms separately, and queue contact-driven gameplay effects for the authoritative game update rather than mutating the physics world from concurrent contact callbacks. Do not make render frames change damage/contacts or other gameplay counts.
   - Establish explicit tunneling cases for small/fast objects; select applicable continuous collision/motion quality on a per-body basis instead of increasing the entire world's solver budget. Compare collider shapes, layers, and broadphase first when diagnosing missing contacts.

5. Verify in the existing engine's real runtime. Make a small fixture with a floor, a falling sphere and a solid wall, a nonblocking trigger and layer-filtered object. Advance fixed ticks (not arbitrary wall-clock sleeps), repeat at two render cadences, measure rest positions and capture contact begin/end. Run through the real game's entry point as well as the fixture. For a Godot test project with a known automated test scene:

   ```bash
   godot --version
   godot --headless --path . res://tests/physics_smoke.tscn
   ```

   Here `res://tests/physics_smoke.tscn` must be a real scene created or already present in the target project, with assertions and a finite exit; use its actual path otherwise. Expected result: the test reports the configured backend, a passing collision matrix, and exits 0. Also check `git diff --check` for the scoped project change.

6. For a standalone Godot built-in backend sanity check, copy the included [fixture](templates/godot-smoke/) into a **new empty scratch directory**. Run the following from the local skill package using Godot 4.4+ already installed (replace the executable name if needed).

   ```bash
   mkdir jolt-smoke-check
   cp templates/godot-smoke/project.godot templates/godot-smoke/run.gd jolt-smoke-check/
   godot --headless --path jolt-smoke-check --script run.gd
   ```

   Expected result: exit 0 with `PASS Jolt backend=Jolt Physics ... ticks=180` and a resting sphere center within 0.15 units of 0.5. The original fixture was executed on Godot 4.8 stable; repeat with your project version. It tests the built-in engine backend, not a standalone upstream Jolt build. It does not test the full collision matrix, trigger, CCD or performance cases listed below. Keep this fixture separate from the game; copy the two files using equivalent file operations on other shells.

## Pitfalls

- Godot's Jolt backend replaces the 3D physics implementation, not all physics. Joint semantics, margins, and contact behavior can differ from Godot Physics. Verify the specific engine release and migrated scenes before claiming equivalence.
- Collision queries and simulation contacts may require different filters. A render mesh is not proof that its collider exists; use debug collision shapes.
- Contact callbacks can run concurrently. Avoid unsafely touching gameplay state or releasing bodies inside callbacks; transfer events to the owning update thread.
- A CPU build tuned for an unsupported SIMD instruction set may compile but crash on older hardware. Match architecture, runtime/ABI, precision, RTTI/exception and LTO options across dependency and consumer. Do not weaken project security checks for a third-party build.
- Determinism settings are not proof of multiplayer lockstep. Verify reproducibility across the actual target builds or keep simulation authoritative/snapshot-based.
- Do not install or compile all optional samples and graphics SDKs for a headless physics integration.

## Verification

- Pass an asserted positive collision, noncollision and trigger case, resting-height tolerance, repeat on multiple fixed-tick schedules, and no tunneling for the agreed test speed.
- Record engine/backend version, source commit, compiler/architecture and test results; report only observed proof (native, emulated, or source-reviewed).
- If performance is the goal, compare baseline and new CPU physics tick p50/p95, memory and active body counts at the actual target content density. Keep collision fidelity and gameplay parity.
- Check the target's locked dependency and distribution notices against its selected revision; Jolt upstream is MIT, not a license grant for game assets.

## Cross-References

- [Jolt Physics v5.7.0 release](https://github.com/jrouwe/JoltPhysics/releases/tag/v5.7.0)
- [Pinned build options](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Build/CMakeLists.txt) and [native initialization example](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/HelloWorld/HelloWorld.cpp)
- [Upstream MIT license](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/LICENSE)
- [Godot: using Jolt Physics](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html)
- `recast-navigation` for path planning/crowds; `performance-optimization`, `systematic-debugging`, and `verification-before-completion` for evidence and regression checks.
