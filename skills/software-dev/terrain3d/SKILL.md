---
name: terrain3d
description: Adopt and validate the Terrain3D Godot add-on for large editable heightfield worlds, terrain materials, collision, and navigation. Use when implementing outdoor Godot terrain, importing heightmaps, diagnosing region seams, or evaluating terrain rendering performance; route volumetric caves or digging to godot-voxel instead.
license: MIT
compatibility: "Godot 4 with compatible Terrain3D GDExtension and native library for the chosen platform. Reference release v1.1.0-stable supports Godot 4.5–4.8+; verify exact target platform and engine build before adoption."
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Godot outdoor terrain or heightmap import","Terrain3D region seams, terrain collision, or vegetation performance","Compare surface terrain with volumetric terrain"]'
  inputs: '[{"name":"project","description":"Godot project and exact engine/export versions","required":true},{"name":"terrain","description":"World dimensions, height data, collision and platform constraints","required":true}]'
  outputs: '[{"name":"terrain_plan","description":"Compatible add-on selection and implementation plan"},{"name":"terrain_verification","description":"Import, seam, collision and performance acceptance evidence"}]'
  tags: '["gamedev","godot","terrain","3d","heightmap"]'
  related-skills: '["godot-voxel","fastnoise2","performance-optimization","recast-navigation"]'
  source: "Original Broville workflow; based on official Terrain3D documentation and v1.1.0-stable release. Upstream software is MIT."
  source-url: "https://github.com/TokisanGames/Terrain3D"
  display-name: "Terrain3D"
---
# Terrain3D

## Description

Use Terrain3D to represent a broad outdoor surface as editable height, texture and control data, rendered with terrain-specific detail management. Use authored meshes for static caves or bridges and use volumetric terrain for editable overhangs, cave interiors or arbitrary holes. Do not replace an existing terrain system solely to introduce this add-on.

## Prerequisites

- Know the existing Godot editor, renderer, target export platforms, world units and frame-time budget. Confirm the compatible add-on release and native libraries before modifying the project.
- The reference is [Terrain3D v1.1.0-stable](https://github.com/TokisanGames/Terrain3D/releases/tag/v1.1.0-stable). Desktop releases are available; mobile and web support is experimental. Confirm the actual exported build, not only editor support.
- Use approved local dependencies or ask before acquisition/installation. Preserve existing terrain data and keep testing separate from the production scene.

## Steps

1. **Establish the terrain contract.** Decide the physical map dimensions, height range, grid spacing, terrain region layout, world origin, material set and required traversable slopes. Confirm existing import/export conventions. Choose a heightfield only where one surface elevation per horizontal position is appropriate.
2. **Test the pinned add-on.** Obtain the agreed release from an authorized source, review the archive/provenance, and use a disposable Godot project. For this reference release, copy its `addons/terrain_3d` directory and optionally its supplied demo; retain the upstream license. Enable Terrain3D in Project Settings > Plugins. Using the matching console executable:

   ```sh
   godot --version
   godot --headless --path . --editor --import
   godot --path . res://demo/Demo.tscn
   ```

   The third command requires the release demo and a display. The editor must import without native-library errors and the demo must show terrain, respond to movement and render its material. A Godot executable named differently on the host may be substituted. If the add-on is not already available, report the preflight result instead of installing it silently.
3. **Create a controlled map.** Add a Terrain3D node, assign a new data directory, and save terrain assets/material resources intentionally. Retain distinct data directories for independent maps; share common materials and texture asset resources only when intended. Pick region size and vertex spacing to match the planned world extent and runtime budgets.
4. **Import heights with known units.** Use the supplied `res://addons/terrain_3d/tools/importer.tscn` in an isolated editor scene. Prefer high-precision height data such as EXR with meaningful heights or r16 with recorded resolution and height range. Confirm source orientation and world origin. Set height scaling and offset (the scale is applied before offset) and the terrain horizontal sample spacing; do not substitute arbitrary node scaling. Align import positions to whole region boundaries and confirm the snapped position. Test a small tile with known heights before batch import. Preserve the source metadata and the imported data; confirm the configured region limit and bounds before promising a map extent.
5. **Materials and traversal.** Assign texture assets and a Terrain3D material; validate paint transitions, texture scale and vegetation placement at camera distance. Compare collision elevation to rendered elevation on flat ground, hills, region borders and deliberately unwalkable slopes. Use the documented collision and navigation workflows; collision and navigation are separate from rendering. Add static meshes/collision for cave geometry and overpasses. Bake or update navigation only where gameplay needs it.
6. **Integrate and profile.** Keep the imported test surface separate until accepted. Use a representative camera route spanning several regions and near/far detail, with normal foliage, lights and physics enabled. Compare CPU/GPU frame-time distributions, memory and collision cost to the baseline on each target platform. Back up terrain data before upgrades, consult migration notes for intermediate releases and test the new version on a copy before touching the main map.

## Pitfalls

- A heightmap is not a volume. Terrain holes do not provide a complete cave shell or cave collision; overlapping surface layers need separate geometry or voxel terrain.
- Importing 8-bit grayscale height images can quantize slopes into visible steps; track bit depth, units, range, orientation and scale. Terrain3D control maps have a distinct encoding; a generic splat map is not interchangeable.
- Independent height normalization and mismatched edge samples create cliffs at tile joins. Use one shared elevation mapping and validate border samples.
- Native GDExtension libraries and the selected Godot build must match on every target. Desktop success is not evidence of mobile or web readiness.
- Sharing a writable terrain data directory between unrelated maps means editing one may affect the other.
- Treat editor/preview frame rate as an observation, not a proof of game performance.

## Verification

In a disposable existing test project, after import, create `tests/check_terrain3d.gd` with this original preflight:

```gdscript
extends SceneTree

func _initialize() -> void:
    for type_name in ["Terrain3D", "Terrain3DData"]:
        if not ClassDB.class_exists(type_name):
            push_error("Missing native class: " + type_name)
            quit(1)
            return
    print("Terrain3D native classes present")
    quit(0)
```

Run `godot --headless --path . --script res://tests/check_terrain3d.gd`. Exit 0 and the printed marker demonstrate registration only. The scene still requires the following runtime checks:

- Compare at least three known imported elevations and one region edge against the documented fixture tolerance.
- Traverse the border in both directions; terrain, collision and navigation must not exhibit unexplained steps or gaps.
- Confirm materials and detail changes under near/far camera movement; test export on actual target.
- Record exact engine/add-on versions, renderer, fixture, commands, platform, metrics and failure details. If runtime/add-on is unavailable, mark dynamic checks unrun rather than claiming success.

## Cross-References

- [Terrain3D installation](https://terrain3d.readthedocs.io/en/stable/docs/installation.html), [heightmaps](https://terrain3d.readthedocs.io/en/stable/docs/heightmaps.html), [import/export](https://terrain3d.readthedocs.io/en/stable/docs/import_export.html)
- [Collision](https://terrain3d.readthedocs.io/en/stable/docs/collision.html), [navigation](https://terrain3d.readthedocs.io/en/stable/docs/navigation.html), [performance](https://terrain3d.readthedocs.io/en/stable/docs/performance.html)
- [Upstream repository and MIT license](https://github.com/TokisanGames/Terrain3D)
- Related skills: `godot-voxel`, `fastnoise2`, `performance-optimization`, `recast-navigation`.
