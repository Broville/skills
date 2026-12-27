---
name: recast-navigation
description: Generate and query navigation meshes using Recast, Detour, DetourCrowd, or DetourTileCache, and diagnose walkability, pathfinding, crowd avoidance and streamed navmesh failures. Use for chosen native integration or a game's built-in navmesh system; not for physics collision, a general purpose AI brain, or an engine replacement.
license: MIT
compatibility: Open Agent Skills format. Requires a target engine's navigation APIs or a project-approved native C++ toolchain with CMake and a compatible Recast Navigation revision.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User asks to build or improve a Recast or Detour navmesh","NPCs using navigation fail to path around obstacles or across terrain","User needs crowd steering or tiled navigation with Recast Navigation"]'
  inputs: '[{"name":"navigation_geometry","description":"Engine/runtime, walkable geometry, agent dimensions and dynamic obstacles","required":true},{"name":"acceptance_case","description":"Expected reachability, crowd load, and performance budgets","required":true}]'
  outputs: '[{"name":"navigation_integration","description":"Navigation mesh or scoped navigation fix with reproducible route and crowd checks"}]'
  tags: '["game-development","navigation","ai","pathfinding","navmesh","cpp"]'
  related-skills: '["jolt-physics","terrain3d","godot-voxel","performance-optimization","verification-before-completion"]'
  source: "Original Broville workflow referencing recastnavigation/recastnavigation v1.6.0 (Zlib)"
  source-url: "https://github.com/recastnavigation/recastnavigation"
  display-name: "Recast Navigation"
---
# Recast Navigation

## Description

Recast builds navigable surface polygons from geometry; Detour queries and follows them; DetourCrowd plans local agent velocities and avoidance; DetourTileCache supports incremental tile obstacle updates. These are low-level C++ libraries, not a complete NPC decision or physics system. Prefer existing engine navigation (e.g. Godot NavigationServer3D/NavigationRegion3D or Unreal NavMesh) when it already covers the requirement.

## Prerequisites

- Establish current engine navigation ownership, character radius/height, step/climb and slope limits, collision geometry, world units/axes, transform boundaries, terrain changes and NPC count.
- Take a minimal representative map and known start/end positions. Include a corridor, wall or closed door, separate unreachable island, and climbable/unclimbable transitions.
- Use the existing dependency lock or approved upstream revision; example tag `v1.6.0` is an inspected reference, not a mandate to upgrade.

## Steps

1. Inspect current systems and measure the reproducible case. From the target project root:

   ```bash
   rg --files | rg '(project\.godot|\.uproject|CMakeLists\.txt|Navigation|navigation|navmesh|NavMesh|agent)'
   ```

   Expected result: relevant engine settings, navigation resources, test maps and NPC controller sources are located. Capture baseline path length, failed requests and profiler evidence, not only a screenshot of the mesh.

2. Route to the existing engine's supported navigation APIs or native library. Build an offline static navmesh when geometry is fixed. Use tiled meshes to bound memory/streaming, and tile cache or localized rebakes only when changing obstacles alter reachability. Use local avoidance for agent-agent interactions; avoid rebuilding the world when an NPC moves.

3. For approved native standalone source of the reference tag, verify its libraries and bundled tests from the existing Recast checkout root. CMake 3.x (e.g. 3.20 or newer in the 3.x series) avoids the older minimum-version policy mismatch with CMake 4; use the target project's toolchain and the pinned revision's CMake options.

   ```bash
   git rev-parse HEAD
   cmake -S . -B build-check -DCMAKE_BUILD_TYPE=Debug -DRECASTNAVIGATION_DEMO=OFF -DRECASTNAVIGATION_EXAMPLES=OFF -DRECASTNAVIGATION_TESTS=ON
   cmake --build build-check --config Debug --parallel 2
   ctest --test-dir build-check -C Debug --output-on-failure
   ```

   Expected result: source identity recorded, C++ navigation targets built without optional graphical demo/SDL dependency, tests actually selected and pass. Stop when source or toolchain is not available; do not fetch or install unapproved dependencies.

4. Prepare world-space navigation geometry.

   - Convert authored collision/ground triangles to one coordinate convention; use actual walkable surfaces, not decorations or arbitrary render geometry. Keep slope thresholds and semantic areas distinct so off-limits surfaces never turn walkable by accident.
   - Select horizontal and vertical voxel resolution (`cs`, `ch`) based on memory and narrowest expected passage. Recast's `rcConfig.walkableHeight`, `walkableRadius` and `walkableClimb` are voxel counts: derive from world units using `ceil(height/ch)`, `ceil(radius/cs)` and `floor(climb/ch)` respectively. Choose the slope threshold in degrees using locomotion capabilities. Preview eroded mesh margins against actual collider footprints.
   - Use the version-matched solo or tiled sample as a reference for rasterizing surfaces, filtering and eroding traversable spans, forming regions/contours, generating polygon and detail meshes, then converting to Detour data. Verify seams before enabling runtime streaming; agree on tile dimensions and border padding. Store the mesh artifact along with agent configuration, geometry revision and format version.

5. Query and consume paths carefully.

   - Native Detour: initialize `dtNavMesh` and `dtNavMeshQuery`; use `findNearestPoly` with bounded search extents and nonzero polygon refs for both endpoints. Filter walkability with `dtQueryFilter` area flags/costs. Call `findPath` for a polygon corridor and `findStraightPath` for corners; check `dtStatus`, output count, out-of-nodes/buffer limits, and whether the final corridor reaches the goal. A partial result is not successful arrival.
   - Recast Crowd: select its maximum agent count and radius, assign per-agent movement constraints, feed move requests to the simulation once per meaningful target change, and step on a stable update. Choose either crowd simulation or the game's locomotion as transform authority, then synchronize the other. Avoid double-steering a physics body. Use a controlled, bounded replan queue for dynamic obstacles; invalidate paths that depend on rebuilt tiles.
   - Engine adapters: bake through the supported editor/runtime API, wait for navmesh/map synchronization before querying, and feed route/avoidance results into the engine's existing locomotion controller rather than replacing unrelated movement and combat.

6. Verify from the actual gameplay entry point and a small automated scene. Assert reachable corridor success and wall detour; block unwalkable island access; test door closure, tile-edge stitching, different agent dimensions and crowded passage. Run the project's actual test command and `git diff --check`.

7. For a standalone Godot built-in navigation sanity check, copy the included [fixture](templates/godot-smoke/) into a **new empty scratch directory**. From the local skill package using an already installed compatible Godot 4.x:

   ```bash
   mkdir recast-smoke-check
   cp templates/godot-smoke/project.godot templates/godot-smoke/run.gd recast-smoke-check/
   godot --headless --path recast-smoke-check --script run.gd
   ```

   Expected result: exit 0 with `PASS Recast baked polygons=...` (at least one polygon), `detour_points=...` (at least three), `route_max_z=...` (at least 1.75), and `island_unreachable=true`. The original fixture was executed on Godot 4.8 stable; repeat with your project version. It verifies the engine's Recast-backed geometry bake, map synchronization, reachable detour and disconnected island, not a standalone native Detour build, dynamic tile changes or crowd avoidance. Keep this fixture separate from the game; use equivalent file operations for other shells.

## Pitfalls

- Navmeshes describe where agents can move, not solid collision. Use the existing physics layer for actual contacts and boundaries, and synchronize animated/dynamic obstacles when they should affect reachability.
- A corridor successful for a small radius may disappear for a larger agent. Slope and cell quantization can erase thin platforms or allow false connections when units are wrong.
- Partial paths, empty path lists, exceeded node pools, off-mesh link directions, stale tile refs and failed endpoint snapping require explicit fallback (stop/retry within bounded policy), not straight-line movement through walls.
- DebugUtils/Recast baking and DetourCrowd runtime need not all ship in the game. Keep ABI options (including polygon reference width) consistent with serialized mesh formats and consumer builds.
- Crowd avoidance is local steering, not proof of collision-free motion under all load. Benchmark route success, deadlock/stall rates, and update latency under real density.

## Verification

- With known geometry and agent dimensions, report endpoint polygon refs, path status, last corridor position, route length, and positive/negative reachability assertions. Render a navmesh and path overlay where available.
- Verify dynamic obstacle and tile updates do not create unreachable islands or path references into removed geometry; assert the intended route after each update.
- Compare baseline and result crowd/mesh memory, path and tick p50/p95 latency at a specified number of agents; keep movement, collision, and other game systems unchanged except the requested behavior.
- Note which tests ran in native/game/engine simulation versus only source inspection. Record pinned upstream version and Zlib license; preserve upstream notices for any approved redistribution.

## Cross-References

- [Recast Navigation v1.6.0 release](https://github.com/recastnavigation/recastnavigation/releases/tag/v1.6.0)
- [Pinned README with module boundaries](https://github.com/recastnavigation/recastnavigation/blob/v1.6.0/README.md) and [build options](https://github.com/recastnavigation/recastnavigation/blob/v1.6.0/CMakeLists.txt)
- [Solo mesh sample](https://github.com/recastnavigation/recastnavigation/blob/v1.6.0/RecastDemo/Source/Sample_SoloMesh.cpp), [Detour query sample](https://github.com/recastnavigation/recastnavigation/blob/v1.6.0/RecastDemo/Source/NavMeshTesterTool.cpp), [official API reference](https://recastnav.com/)
- [Godot: navigation mesh baking and synchronization](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_using_navigationmeshes.html) and [Recast-backed generator](https://docs.godotengine.org/en/stable/classes/class_navigationmeshgenerator.html)
- [Pinned Zlib license](https://github.com/recastnavigation/recastnavigation/blob/v1.6.0/License.txt)
- `jolt-physics` for physical obstacles, `terrain3d` and `godot-voxel` for world geometry, `performance-optimization` and `verification-before-completion` for evidence.
