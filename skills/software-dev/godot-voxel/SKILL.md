---
name: godot-voxel
description: Build and verify Godot Voxel Tools worlds with streamed chunks, editable block or smooth volumetric terrain, deterministic generators, caves, and save persistence. Use when adopting Zylann's Voxel Tools or diagnosing chunk seams, LOD transitions, streaming or terrain editing; prefer ordinary surface terrain when volume is unnecessary.
license: MIT
compatibility: "Godot 4 with matching Voxel Tools engine module or GDExtension and target native/export support. Reference v1.7 custom Godot 4.7.2; the separate extension is documented for Godot 4.4.1+, but verify the chosen release and platform."
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Godot voxel worlds, caves or digging","Voxel Tools blocky meshing or smooth LOD terrain","Deterministic chunk streaming, seams or saved edits"]'
  inputs: '[{"name":"project","description":"Existing Godot engine, language, target export platforms and renderer","required":true},{"name":"world","description":"Terrain style, world seed, editing and persistence requirements","required":true}]'
  outputs: '[{"name":"voxel_plan","description":"Edition, terrain node, generation, streaming and save architecture"},{"name":"voxel_verification","description":"Boundary, editing, persistence and target performance checks"}]'
  tags: '["gamedev","godot","voxel","3d","procedural-generation"]'
  related-skills: '["terrain3d","fastnoise2","performance-optimization","systematic-debugging"]'
  source: "Original Broville workflow; based on official Voxel Tools documentation and v1.7 release. Upstream software is MIT."
  source-url: "https://github.com/Zylann/godot_voxel"
  display-name: "Godot Voxel Tools"
---
# Godot Voxel Tools

## Description

Use Voxel Tools (Godot Voxel by Zylann) for worlds that need actual three-dimensional terrain data: caves, overhangs, editing or block-based landscapes. Voxel generation, meshing, rendering, collision and persistence have different responsibilities. Adopt only the capability the project requires.

## Prerequisites

- Confirm whether the project can use a custom engine or requires the standard Godot distribution. Preserve its existing language/runtime unless a migration is approved.
- [Voxel Tools v1.7](https://github.com/Zylann/godot_voxel/releases/tag/v1.7) references a custom Godot 4.7.2 build. Its module edition requires the matching editor and export templates; the separate GDExtension edition uses the supported stock engine and appropriate native extension libraries. Consult release compatibility before selecting either.
- Do not combine the module and GDExtension implementations in one runtime. Feature parity and language bindings differ: the documented GDExtension edition does not include the module's FastNoise2 integration.
- Acquire dependencies only with authorization. Use a disposable project/save slot for the initial checks.

## Steps

1. **Pick the world model.** For block environments use `VoxelTerrain`, `VoxelMesherBlocky` and a `VoxelBlockyLibrary`. For smooth volumetric LOD use `VoxelLodTerrain` with `VoxelMesherTransvoxel` and a compatible signed-distance-field (SDF) generator. Prefer Terrain3D or existing surface terrain for worlds that never need volumetric geometry.
2. **Prove compatibility.** Follow [the documented installation path](https://voxel-tools.readthedocs.io/en/latest/getting_the_module/) for the chosen edition. For a prebuilt module, use the paired editor and export templates. For the GDExtension, use the selected release's addon and verify `addons/zylann.voxel/voxel.gdextension` native entries for the target. Enable required project setup according to that release; do not assume stock Godot has the module classes. Check:

   ```sh
   godot --version
   godot --headless --path . --editor --import
   ```

   Substitute the actual approved editor executable if the module uses a different binary. Confirm native registration using the Verification fixture.
3. **Build a small authored smoke scene.** In a new scene `res://world/voxel_smoke.tscn`, add a terrain node and lighting, a camera, and a `VoxelViewer` child of the camera. For the blocky case set `VoxelGeneratorNoise2D` to generate the TYPE channel; create a blocky library with empty model at index 0 and cube at index 1, assign a material and compatible vertex color handling, and attach its mesher. For a smooth case set `VoxelGeneratorNoise` to generate the SDF channel and assign `VoxelMesherTransvoxel`. Save the scene and run it:

   ```sh
   godot --path . res://world/voxel_smoke.tscn
   ```

   With a display, confirm terrain streams around the viewer and respond to moving it. Do not confuse a visible mesh with verified collision.
4. **Define procedural coordinates.** Generate every block using global sample coordinates, declared world seed and the block's LOD sample stride. Use one coherent field across positive and negative coordinates. For caves, combine surface height and three-dimensional density using the mesher's documented SDF sign convention. Generate a known fully solid sample, empty sample and cave opening before adding noise layers. Never independently normalize neighboring blocks or assume 2D height noise alone creates editable caves.
5. **Design editing and persistence.** Decide which generation/version/seed and material identifiers must survive game upgrades. Use a distinct per-world save path (for example `user://worlds/<world-id>/...`) and a suitable stream; `VoxelStreamSQLite` supports voxel and instancing persistence. Avoid editing blocks not loaded or authorized by the existing terrain tool. Let stream workers finish required writes before closing or declaring data saved; use the matching release's modified-block save and shutdown APIs. Verify a create/edit/leave/reload cycle, including edits spanning more than one block. Never overwrite an existing world for a smoke test.
6. **Tune and integrate.** Set viewing/collision distance and terrain LOD based on actual player speed, memory and frame budgets. Keep generator input immutable while generating in worker threads; do not modify scene nodes in generation callbacks. Profile streaming and collision updates, edits burst and camera movement on representative hardware. Integrate only after the selected runtime and export platform pass.

## Pitfalls

- A module build is not a drop-in plugin for arbitrary stock Godot. Confirm export templates, target ABI and extension support independently.
- The SDF is an implicit surface, not a texture map or voxel block ID. Mixing TYPE and SDF data with the wrong mesher produces empty or invalid geometry.
- Chunk-local noise origins or mismatched LOD stride produce repetitive blocks, cracks and incorrect terrain.
- Neighbor-dependent generators must use the same boundary samples and stable global inputs; do not mutate shared generators concurrently.
- Asynchronous stream writes, empty viewers, missing collision and incorrect library indices may cause apparent data loss or invisible terrain.
- Godot's built-in FastNoiseLite is not FastNoise2. The module's historical bundled FastNoise2 implementation also need not match standalone FastNoise2's current API.

## Verification

Create `tests/check_voxel_tools.gd` in the test project after importing the selected runtime:

```gdscript
extends SceneTree

func _initialize() -> void:
    for type_name in ["VoxelTerrain", "VoxelViewer", "VoxelLodTerrain"]:
        if not ClassDB.class_exists(type_name):
            push_error("Missing native class: " + type_name)
            quit(1)
            return
    print("Voxel Tools native classes present")
    quit(0)
```

Run `godot --headless --path . --script res://tests/check_voxel_tools.gd`. Exit 0 confirms only registration. In the saved smoke scene:

- Move the viewer across positive and negative chunk boundaries and LOD transitions; inspect for unexplained cracks, holes, or collision jumps.
- For identical seed/generator version, compare shared boundary samples numerically and regenerate the same chunk after unload. Test at least one different seed.
- Dig or place material on a chunk boundary, walk away, return, restart the process and re-open its isolated save. Compare the edited voxels and collision, including removed surfaces.
- Make one export per actual target and repeat the scene checks using matching runtime libraries. Measure worst-frame streaming/edit spikes, frame-time percentiles and memory against project budgets.
- Record package edition, release, engine/export versions, test seed, fixture path, exact commands, seam and persistence observations. Mark unrun platform or addon checks explicitly.

## Cross-References

- [Official repository and MIT license](https://github.com/Zylann/godot_voxel), [v1.7 release](https://github.com/Zylann/godot_voxel/releases/tag/v1.7)
- [Getting the module/extension](https://voxel-tools.readthedocs.io/en/latest/getting_the_module/), [quick start](https://voxel-tools.readthedocs.io/en/latest/quick_start/), [generators](https://voxel-tools.readthedocs.io/en/latest/generators/), [streams](https://voxel-tools.readthedocs.io/en/latest/streams/)
- Related skills: `terrain3d`, `fastnoise2`, `performance-optimization`, `systematic-debugging`.
