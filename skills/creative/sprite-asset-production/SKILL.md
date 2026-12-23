---
name: sprite-asset-production
description: Plan, create, adapt, pack, integrate, and verify reusable 2D sprite assets or animation sheets for games, interfaces, educational software, web experiences, and other visual applications. Use when making or importing sprites, directional pixel art, frame animations, sprite stacks, or texture atlases, or when resolving inconsistent sprite size, alignment, transparency, or playback.
license: MIT
compatibility: Open Agent Skills format. Requires access to the target asset loader or its specification; optional Python 3.10+ and Pillow for the included grid-sheet validator. Rendering or illustration tools depend on the chosen workflow.
metadata:
  author: "Broville contributors"
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User requests sprite creation, animation, conversion, reuse, or integration","A sprite sheet or atlas must match an existing rendering contract","Directional frames, alpha, anchors, looping, pixel readability, or sprite performance need verification"]'
  inputs: '[{"name":"asset_brief","description":"Asset purpose, design reference, intended display scale and states","required":true},{"name":"target_contract","description":"Existing sprite loader specification or agreed frame/atlas format","required":true}]'
  outputs: '[{"name":"sprite_package","description":"Source art, runtime images, frame metadata, provenance and validation evidence"},{"name":"integration_result","description":"Actual playback and visual acceptance evidence, or an explicit untested status"}]'
  tags: '["sprites","sprite-sheets","pixel-art","animation","2d","assets","texture-atlas","rendering"]'
  related-skills: '["animate","animation-performance","review-animations"]'
  source: "Original general workflow informed by PokéTide public asset-format documentation"
  source-url: "https://github.com/Mnilax/poketide/blob/main/docs/MAKE-YOUR-OWN-GAME.md"
---
# Sprite Asset Production

## Description

Use this skill to make reusable sprites that fit a specific renderer, regardless of whether it is a game, a UI animation, an educational application, an embedded display, or another visual experience. Preserve existing asset loading and animation behavior unless evidence shows a change is necessary. Never assume one game or engine defines the universal sprite format.

## Prerequisites

- Read target project instructions and inspect its actual loader, existing assets, animation states, and runtime constraints before changing files.
- Establish permitted asset sources, ownership, licenses and attribution. Do not assume artwork or character rights travel with a code license. Do not obtain paid or restricted assets without authorization.
- For the optional grid validator, install Pillow in a project-approved Python environment. All image-generation, rendering and image-processing tools are optional; discover installed capabilities rather than assuming a particular provider.

## Steps

1. **Define the contract.** Record the required image format, dimensions, visible scale, color/alpha requirements, row/column order, coordinate system, pivot or anchor, animations, frame count and timing, looping, playback direction, mirroring, and texture/memory budget. Check the real loader; inspect one existing known-good image and its metadata. A packed atlas may require per-frame rectangle, original size, trim offset, rotation and pivot; a fixed grid may need margins, spacing and a consistent cell size. For single icons or non-directional UI sprites, do not invent unnecessary directions or states.
2. **Establish visual identity before bulk generation.** Compare one or two approved reference views and a representative sprite at actual target display size. Use a single character/object design, palette, lighting, camera and anchor. For asymmetric details, render each needed direction separately. Document source and license. If adapting existing authorized art, preserve it and work on copies.
3. **Choose an asset method appropriate to the medium.** Use authored raster/vector artwork for flat UI sprites or simple icons, a consistent rigged model or layered 2D rig for articulated multi-view animation, or sprite stacking for volumetric previews and directional frame production when appropriate. For models, layered slices, articulated rigs, and animation baking, see [the optional sprite-stacking workflow](references/sprite-stacking.md). Render the final frames to the target contract rather than replacing its renderer. When generated art is requested, create consistent source art and derive coherent animation frames rather than relying on unrelated generations. Reserve synthetic shapes for test fixtures, not substitute artwork. Export at target dimensions with appropriate edge treatment: intentional crisp pixels for pixel art, antialiasing for smooth silhouettes. Avoid unnecessary resolution reduction, hidden alpha fringes, or runtime work that can be baked offline.
4. **Produce frames and metadata.** Export a neutral pose first, then assemble frame sequences with stable silhouettes, anchor positions and lighting. Assign exact frame durations, loop boundaries, transition rules and one-shot completion. Check playback at the intended cadence. Use fixed-grid cells or an atlas that matches the loader; include transparent padding/extrusion only when the loader supports it. Ensure sprites stay within cells and trim metadata accounts for original coordinates. Keep layered/rigged sources separate from runtime exports. Use stable names, preserve source information and license notices, and record image checksum(s).
5. **Validate before integrating.** Inspect every exported file, not just its extension. Validate dimensions, cell or frame bounds, unique IDs, per-frame timing, anchors, transparency, missing/empty frames and expected state/direction coverage. For uniformly spaced, transparent, unpadded grids, the optional included validator accepts a JSON manifest; follow [the manifest guide](references/grid-manifest.md).

   ```bash
   python scripts/validate_grid.py path/to/sprite-manifest.json
   python scripts/test_validate_grid.py
   ```

   The first command prints an OK summary or exits nonzero with a precise failure; the second checks a small disposable generated fixture. Run them from the skill directory. For a packed atlas, use its actual loader's validation and independently check rectangles, trim/pivots and any rotations; the grid validator is not an atlas validator.
6. **Integrate a representative slice.** Register a single sprite or small set in the actual project first. Respect existing loader, animation state and asset paths. Verify decode, transparency, edge quality, scaling, layering, movement, orientation, frame timing, loops, transitions and real input/state behavior on target devices. Check for dropped frames or excessive memory use; use measured evidence to decide what to optimize. Compare the original baseline and new implementation. Do not rewrite the renderer without justified scope.
7. **Package for repeatability.** After the visual and runtime quality gate, expand to additional assets. Deliver editable source where available, exported runtime files, complete metadata, provenance/license, and a validation report. State which checks were automated, visually reviewed, and actually run on target hardware. If integration is unavailable, label the package untested in its target renderer.

## Pitfalls

- Treating a directional sheet layout as universal; inspect the loader first.
- Frame-to-frame appearance drift, recentered feet, inconsistent weapon/hand positions, incorrect direction ordering, accidental mirroring of asymmetrical details, or a visible jump at the loop seam.
- Optimizing file weight by degrading final silhouette quality or baking an incorrect scale; test actual playback size and measured device performance.
- Confusing interpolation, nearest-neighbor scaling, or image generation with a coherent animation. Choose deliberately for the approved style.
- Incorrect premultiplied alpha, bleeding at atlas borders, invalid trim offsets, off-by-one frame counts, or wrong timing units.
- Shipping copyrighted or restricted assets with unrelated code-license claims, or conflating a successful file validator with visual and runtime acceptance.
- Creating hundreds of assets before a single representative sprite works in the real application.

## Verification

- Compare contract with one known-good loader input; record the format, timing units and coordinate convention.
- Verify all sheet dimensions, frame IDs/rectangles, anchors, required directions/states, alpha, and durations. For the supported grid format, run the included fixture test and validator with the real manifest.
- Review at original and target size plus real playback of every required state; confirm no unexpected clipping, ghosting, misplaced anchors, jitter or loop discontinuity.
- Load a representative sprite in the actual renderer. Exercise the intended application interaction and collect frame timing/memory results where relevant. If runtime access is unavailable report that explicitly rather than claiming integration.
- Check the delivered paths, manifests, checksums, license and source attribution; make sure editable sources can be reused. No private user details, credentials or machine-specific paths.

## Cross-References

- [Grid manifest and validator](references/grid-manifest.md).
- [Optional 2.5D sprite stacking, rigging, and sprite-sheet baking](references/sprite-stacking.md).
- [PokéTide directional sprite example](references/poketide-example.md), one documented application-specific contract; verify the current upstream version before use.
- Related skills: `animate`, `animation-performance`, `review-animations`.
