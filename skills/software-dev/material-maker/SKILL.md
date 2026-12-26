---
name: material-maker
description: Author and export reproducible procedural PBR textures or paint an existing UV-mapped 3D asset with Material Maker. Use for tileable materials, surface variation, channel packing, texture baking, and engine-specific material import; not mesh generation or runtime terrain simulation.
license: MIT
compatibility: Open Agent Skills format. Workflow requires an appropriate Material Maker desktop release on Linux, macOS, or Windows and the target engine or DCC for visual import tests. Reference release 1.8; Python 3 is optional for PNG inspection.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Create or revise procedural PBR surface textures in Material Maker","Paint a UV-mapped 3D asset or export texture maps for a game engine","Diagnose texture seams, packed channels, normal orientation or material import"]'
  inputs: '[{"name":"material_brief","description":"Surface, visual references, destination renderer and texture budget","required":true},{"name":"source_graph_or_mesh","description":"Existing graph or authorized UV-mapped mesh when painting or revising","required":false}]'
  outputs: '[{"name":"material_package","description":"Editable source graph, exported textures, channel mapping and verification evidence"}]'
  tags: '["game-development","materials","pbr","textures","procedural","godot"]'
  related-skills: '["terrain3d","meshoptimizer","the-forge","performance-optimization"]'
  source: "Original Broville workflow informed by RodZill4/material-maker release 1.8 (7d6daae3c74c09720afe4138ce09699ab3591ce1; upstream MIT unless otherwise specified). No upstream code, models, or graphs bundled."
  source-url: "https://github.com/RodZill4/material-maker/tree/7d6daae3c74c09720afe4138ce09699ab3591ce1"
  display-name: "Material Maker"
---
# Material Maker

## Description

Use Material Maker to author deterministic, editable texture graphs or paint an existing model. It is an offline content authoring tool built with Godot; exported maps can be used in another engine. It is not a general-purpose mesh retopology tool, and baking a material into images is distinct from shipping a dynamic shader.

## Prerequisites

- Check the installed version and inspect existing material import conventions, color spaces, platform limits, UVs (for painting), tiling, and texture budgets. The pinned 1.8 release is a reference, not permission to upgrade or switch tools.
- Use an authorized local desktop app. The browser edition has limited export/painting capabilities. If absent, identify the appropriate official release and seek approval for installation rather than running a package installer or a downloaded script.
- Verify reuse rights separately for input textures, downloaded graphs/brushes and meshes; the project's MIT license is not a universal license for community assets.

## Steps

1. **Choose the output contract.** Record engine/renderer, material type, tiling scale, map resolution, UV convention, normal-map axis, expected texture channels/color spaces, opacity mode and performance budget. Start with a representative 512 or 1024 pixel material if there is no established budget; increase only when the intended camera view shows a benefit. For terrain arrays or atlases match dimensions, format and packing expected by the existing loader. Prefer static exported maps for ordinary surfaces; choose a dynamic shader only when animation or truly nonrepeating procedural detail requires one and the destination has a compatible shader workflow.

2. **Build a small reusable graph.** In the desktop UI use File → New or the new material project and the existing Static PBR Material node. Add pattern/noise sources and transformations; derive related albedo, height, roughness and masks from shared features rather than independent noisy maps. Add a Normal Map node from grayscale height and connect its output to the material normal input. Metallic represents material type, not how bright a pixel is; avoid assigning metalness to dirt, paint or wood. Keep emissive masks independent of albedo. Store seed, scaling, tile period, authoring resolution and exposed parameters. Save the editable graph (the documented graph format is `.ptex`) using File → Save As. Preview under neutral and directional lighting on a sphere and a plane; for tiling, inspect a 3×3 repeat, not only a single texture.

3. **For painting, preserve the mesh contract.** Use File → New Paint Project, select the authorized UV-mapped asset and set texture resolution. Check overlapping UVs/mirrored islands and material slots before painting. Work on a copy; test brush strokes across seams and view under more than one light. Painting alters texture channels; it does not automatically repair topology or UV unwraps.

4. **Export to a staging folder, not directly over production files.** Use File → Export and the profile matching the destination, or Quick Export with explicit Export nodes for independent image files. Godot/Unity profiles can provide material resources; Blender/Unreal static PBR profiles provide textures that need material setup in their shader editors. Profile names and output filenames depend on the release and chosen material node. Inspect the actual files. For an installed compatible desktop binary on a POSIX shell, the 1.8 source accepts this command for a saved Godot static graph:

   ```bash
   mkdir -p material-export
   material_maker --export-material --target "Godot/Godot 4 Standard" -o "$(pwd)/material-export" "$(pwd)/stone.ptex"
   ```

   Expected: the chosen profile generates non-empty texture images and a material resource into the new folder. Set size in the saved graph first; verify output dimensions, as CLI options can vary by release. Substitute the actual installed executable and actual saved graph. If the CLI/profile is unavailable or fails, use desktop File → Export; do not pretend a generic headless Godot command is Material Maker export. Do not import custom executable export filters or auto-export behavior without reviewing their changes and destinations.

5. **Check exported maps and import one sample before scaling.** Use the actual profile mapping, not a guessed file naming scheme. For commonly used ORM images, ambient occlusion is red, roughness green, metallic blue; Unity or other profiles may pack different maps or smoothness (one minus roughness). Treat color/albedo and emissive according to the renderer's color contract (normally sRGB), scalar channels and normals as linear/non-color data. Material Maker's Normal Map node uses the application's internal format when connected to the Material node; use the correct export target or Convert Normal Map node for direct image export. Avoid a second manual green-channel flip when the profile already performed it.

   ```bash
   python - <<'PY'
   from pathlib import Path
   import struct
   files = list(Path("material-export").rglob("*.png"))
   assert files, "No PNGs exported"
   for p in sorted(files):
       with p.open("rb") as f:
           h = f.read(33)
       assert h[:8] == b"\x89PNG\r\n\x1a\n" and h[12:16] == b"IHDR", p
       w, height, depth, color = struct.unpack(">IIBB", h[16:26])
       assert w > 0 and height > 0, p
       print(p, w, height, depth, color)
   PY
   ```

   This checks headers and dimensions, not complete image validity or material fidelity. Use the renderer's importer and actual texture views to verify pixels and resources. Move only the approved files into the project; preserve relative texture references and original graph. Record source versions, maps, resolution, color space, channel packing and any normal transformation in a per-material handoff manifest.

## Pitfalls

- A seamless-looking single tile can visibly repeat or develop seams after mipmapping; test the exported textures with repeats and target sampler settings.
- A bump can appear as a dent when the tangent-space Y convention is wrong. Test a known directional feature under moving light before changing import settings.
- High-resolution noise and too many unique material maps can consume mobile GPU memory without improving silhouette or visible detail. Budget the whole set including mipmaps; an uncompressed 1024² RGBA8 image is 4 MiB before mipmaps.
- Metallic and smoothness/roughness channel confusion is visually subtle in a single HDRI; inspect a moving specular highlight, not only a thumbnail.
- Exported static maps are not editable source graphs; retain graph, seed and authored images. Do not assume a shader export is compatible with a different engine/version.
- The application license and a creator's uploaded material license are independent. Do not redistribute unknown materials or overwrite existing project assets.

## Verification

- Close and reopen the saved graph; reproduce identical parameters and intended pattern. Re-export into a clean staging folder using the same pinned version/profile and compare dimensions and map content (allow exporter metadata differences only when explained).
- Verify all expected maps are present and decoded, each intended channel is mapped to the engine's material slots, and the actual selected mesh renders with correct normal direction, alpha, metalness and surface roughness.
- Capture sphere/plane sample and 3×3 tiling at the destination camera distance. For a painted mesh, compare seam crossings, material slots and UVs to the source. Check the target's import warnings and texture-memory budget before declaring the material complete.
- If Material Maker or the target renderer is unavailable, report the graph/export guidance as source-verified only, not an executed bake or validated in-engine material.

## Cross-References

- [Pinned 1.8 release](https://github.com/RodZill4/material-maker/releases/tag/1.8) and [MIT license](https://github.com/RodZill4/material-maker/blob/7d6daae3c74c09720afe4138ce09699ab3591ce1/LICENSE.md).
- [Official editor first steps](https://rodzill4.github.io/material-maker/doc/user_interface_first_steps.html), [exporting](https://rodzill4.github.io/material-maker/doc/export.html) and [normal node](https://rodzill4.github.io/material-maker/doc/node_filter_normal_map.html).
- [Pinned CLI parser](https://github.com/RodZill4/material-maker/blob/7d6daae3c74c09720afe4138ce09699ab3591ce1/start.gd) and [static PBR reference](https://rodzill4.github.io/material-maker/doc/node_material.html).
- Use `terrain3d` for Godot terrain material assignment, `meshoptimizer` for mesh/geometric processing and `the-forge` only for custom renderer integration.
