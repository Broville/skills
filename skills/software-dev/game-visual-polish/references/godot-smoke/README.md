# Optional Godot resource smoke

Original fixture creates 16 shared box instances, an 8×8 procedural roughness raster, an emissive mesh, a camera and lighting plus environment fog/grade controls. Numeric planar reflection point math (and reflected-twice identity) is checked. It does not implement a planar render pass, true volumetrics, or quantify bloom: use the recipes and real game verification for those.

Copy this fixture directory into an empty disposable location before invoking Godot, so editor/runtime caches do not change the skill or game project. Use installed Godot 4.x, no auto-install or network.

```sh
godot --version
godot --headless --path . -- --smoke
```

Expected: exit 0 and PASS line identifying native resource/geometry/material/reflection-math/fallback/grade checks. The dummy renderer cannot establish raster appearance, GPU instancing savings, postprocess effectiveness, or physical mobile performance. If installed renderer/device supports graphical output, launch `godot --path .` and inspect the native preview; the scene is a resource sanity fixture, not a complete polished game or all six effects at production quality. No copied inputs or soundtrack.
