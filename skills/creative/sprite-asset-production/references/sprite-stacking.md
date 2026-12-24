# Optional 2.5D sprite stacking and articulated animation

This reference is an independent, portable workflow informed by [Daniel White's ply2d](https://github.com/danielwh2/ply2d), MIT-licensed, version 0.1.1, [source revision d375859](https://github.com/danielwh2/ply2d/tree/d375859b6950fd9b33c91dbf69a991bbf1e4a784). Its [dedicated sprite-stacking skill](https://github.com/danielwh2/ply2d/tree/d375859b6950fd9b33c91dbf69a991bbf1e4a784/skills/sprite-stacking) describes more detailed techniques for visual-hull carving, hierarchical rigs, rendering, and adapter-specific use. No upstream source or artwork is bundled here. Before installing or executing any external package, review the pinned source and license, use a project-authorized isolated environment, and record provenance.

## Choose the right workflow

- For a static icon or a single flat view, ordinary sprite assets are often simpler.
- For an object that rotates in a 2.5D view, stacked horizontal slices provide a consistent volume and let you render many angles from one design.
- For walking, firing, tumbling, opening, or other articulated motion, a stack of the neutral pose is insufficient. Build separate moving parts or use a rigged 3D source, with deliberate pivots and pose keyframes. Bake the articulated pose independently at every required frame and direction.
- For a target that already accepts ordinary pixel sheets, use the stack as an **offline** authoring source; export the exact sheets the existing loader consumes. Do not replace an existing renderer or require a second canvas merely to display a sprite. For a target that genuinely needs live rotation or dynamic lighting, compare the appropriate engine adapter and cache tradeoffs first.

## Source and silhouette gate

A supported 3D model (GLB, OBJ, VOX) or a correctly authored layered image can supply geometry. For a visual-hull reconstruction, use matching-scale orthographic reference views from above, side, front and back, with clearly established coordinate conventions. The overhead outline determines the footprint; side/front/back constrain height and width. Compare shared projected dimensions and view orientation before carving. Consistent palettes and crisp source pixels help avoid smeared borders. Hidden cavities, asymmetry, and features that are occluded from every input view cannot be inferred faithfully; inspect and repair or use a genuine model where fidelity matters.

Build slices with the bottom layer first. Record native art resolution, slice count, pivot/ground anchor, palette, source license and consistent materials. Decide resolution at the closest intended view, not the size of a zoomed screenshot.

## Convert, inspect, and bake

With the pinned ply2d CLI already installed in an authorized environment (Node 20+), conversion examples are:

```bash
ply2d convert model.glb -o out/model --resolution 36 --colors 32 --fill --sheet 8
ply2d convert slices.png -o out/stack --slices 6 --sheet 8
ply2d inspect out/stack/slices.stack.json
```

The flags are specific to version 0.1.1; consult the actual CLI help on other versions. Raw strip width must divide by the declared number of same-size slices; the converter emits a `ply2d-stack/1` JSON manifest, slices PNG, optional maps and a turntable sheet. `--sheet 8` exports eight angles of the *current pose*, not eight animation frames or the finished multi-state character. Confirm the manifest dimensions, full transparent background, angle order, anchor and pixels against the real loader. The stack manifest has its own 3D coordinate/pivot convention; convert intentionally to the application's 2D anchor and row/column order.

## Rigging and animation

1. Identify moving components and their logical parent-child relationship. Choose hinge axes and attachment points in source coordinates (for example shoulder, knee, foot or wheel contact). Keep fixed and moving parts distinct, and avoid mirrored asymmetrical details.
2. Establish neutral, contact, passing and loop-ending poses for a walk or run; separate one-shot attack/reaction frames from looping motion. Use keyframes, actual motion reference or a rig, not independent inconsistent images. Resolve transforms across the entire hierarchy before drawing; render into a common depth buffer so overlapping limbs do not sort incorrectly. Ply2d exposes hierarchy composition, 2- and 3-bone inverse kinematics, gait scheduling and gait/kinematics audit helpers. Verify the exact installed API and use these only where they match the anatomy and motion contract.
3. For each required animation state, sample deterministic times including transitions as specified by the target. For each time, render every required direction using the same camera elevation, lighting, palette, native scale and common ground anchor. Export transparent frames and pack using the target loader's exact layout, not the ply2d turntable's default arrangement. Preserve frame durations/loop boundaries. For a non-rotating flat UI asset, frame baking needs no artificial directional views.
4. Review motion at actual gameplay or UI size, at an integer zoom for pixel-art inspection, and on light and dark backgrounds. Inspect all directions, walk loop seams, foot/ground contact, joint placement, silhouette, clipping and depth occlusion. Check frames are not duplicated accidentally and the actor does not jitter when facing changes. Compare representative actions in the real renderer. A turntable is not proof that articulated animation is correct.
5. Use caching or pre-rendered frame sheets for many repeated sprites; benchmark on the actual target. If live rendering is justified, profile texture/memory cost, update only when visual state changes, and test angle quantization/lighting tradeoffs. Keep the source model/rig and baked runtime exports separately versioned.

## Verification evidence

A disposable synthetic fixture (not game artwork) was used with the released 0.1.1 CLI: 6 transparent top-down slices, 16×16 per slice, converted to a manifest and an eight-angle PNG with eight nonempty 36×36 cells. Manifest inspection confirmed dimensions/slice count and pivot. A direct call to the released two-bone solver returned a finite solution whose ankle matched a reachable synthetic foot target. This verifies converter and rig entrypoints on the fixture, not artistic fidelity, a full animated character, or an arbitrary engine integration. Run the application-specific visual and motion acceptance checks before scaling up to a full asset set.
