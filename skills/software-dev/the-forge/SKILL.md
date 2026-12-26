---
name: the-forge
description: Evaluate or integrate The Forge's cross-platform native graphics framework in a custom renderer, port, or low-level rendering component. Use for its renderer abstraction, GPU resource lifecycle, FSL shaders and platform bring-up; not a replacement for an established high-level engine or a complete game engine.
license: MIT
compatibility: Open Agent Skills format. Native source-level integration requires a supported C/C++ platform toolchain, GPU, graphics SDK/driver and approved assets. Reference The Forge v1.63; platform support and sample prerequisites vary.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows","android","ios"]'
  triggers: '["Evaluate The Forge for a custom game renderer or port","Debug a The Forge resource lifecycle, rendering sample, shader translation or platform backend","Implement a bounded graphics integration using The Forge on a supported target"]'
  inputs: '[{"name":"rendering_task","description":"Existing renderer or native project, supported target, workload and success budget","required":true}]'
  outputs: '[{"name":"verified_rendering_slice","description":"Pinned platform-specific integration or decision record with measured visual and runtime checks"}]'
  tags: '["game-development","renderer","graphics","native","gpu","fsl"]'
  related-skills: '["meshoptimizer","ozz-animation","material-maker","performance-optimization","jolt-physics","recast-navigation"]'
  source: "Original Broville workflow informed by ConfettiFX/The-Forge v1.63 (7443530ef7e888771f307de74b7872becfd64450; public framework Apache-2.0, console/private middleware separate). No upstream source or assets bundled."
  source-url: "https://github.com/ConfettiFX/The-Forge/tree/7443530ef7e888771f307de74b7872becfd64450"
  display-name: "The Forge"
---
# The Forge

## Description

Use The Forge for native graphics building blocks when the user needs a renderer or platform abstraction and is prepared to manage the surrounding application. It provides OS/graphics interfaces, resource loading, shader translation, and examples; the v1.63 overview does not provide a complete scene system, physics, networking, or sound. A game already built in Godot, Unity, Unreal, or a browser should retain its renderer unless the user has explicitly requested and justified an architectural migration.

## Prerequisites

- Identify the current engine, actual targets/backends, C/C++ build toolchain, GPU capabilities, asset formats, profiling tools and licensed prerequisites. This skill is not authorization to install SDKs, acquire paid middleware, modify global OS settings or add dependencies.
- Verify the selected release and supported platform. The pinned v1.63 release (March 2025) is a stable documentation reference, not a mandate to upgrade. Windows uses DirectX 12 in this release; Steam Deck and Android/Quest use Vulkan; Apple platforms use Metal. Check desktop Linux separately: upstream identifies Steam Deck as its Linux runtime target. Console builds and proprietary middleware are not provided by the public GitHub grant; do not claim access without applicable licensing.
- Public core is Apache-2.0; verify third-party and media-asset terms independently and preserve required notices if vendoring.

## Steps

1. **Decide whether it fits.** Define the bounded rendering goal, why the current renderer cannot meet it, graphics feature requirements, platform matrix, build/porting cost, and rollback. If the issue is mesh load size, textures, pathfinding or generic game logic, use the narrower skill first. If a sample suffices, keep it isolated from production code.

2. **Pin and inspect before building.** Reuse an authorized existing checkout when available. Record the exact source and check the platform project and sample name rather than assuming CMake or a current independent Linux build.

   ```bash
   git -C The-Forge rev-parse HEAD
   git -C The-Forge tag --points-at HEAD
   git -C The-Forge ls-files Examples_3/Unit_Tests
   ```

   For the reference checkout, the expected commit is `7443530ef7e888771f307de74b7872becfd64450` and tag `v1.63`; a different approved release must be checked against its own project structure and docs. Read its LICENSE, platform requirements, build files and asset/shader setup before execution. PRE_BUILD.bat and PRE_BUILD.command are setup helpers which can download art and, on Windows, install a Visual Studio extension. Do not execute them automatically; inspect external actions/assets and obtain any required approvals. Never disable filesystem protections or pull private middleware just to satisfy a sample.

3. **Prove one platform using the smallest stock graphics example.** v1.63 ships `Examples_3/Unit_Tests/PC_VS2019/Unit_Tests.sln` with `01_Transformations` selected as a project. On an already provisioned Windows SDK/Visual Studio Developer Command Prompt, after approved asset and shader prerequisites are fulfilled:

   ```bat
   msbuild Examples_3\Unit_Tests\PC_VS2019\Unit_Tests.sln /t:Examples\01_Transformations:Build /p:Configuration=Debug /p:Platform=x64
   ```

   Expected: target and dependencies compile without errors. Open the same solution in the IDE and run its Transformations startup project; expect the solar-system sample with a valid frame. For Apple use the matching Xcode project, for Steam Deck/Android/Quest use the pinned target-specific project and requirements. Verify the actual executable/device rather than treating a successful cross-compile as runtime proof. Record backend, device, driver and validation layer state.

4. **Adapt the smallest working lifecycle.** In the reference sample, the application implements `IApp` methods `Init`, `Load`, `Update`, `Draw`, `Unload`, `Exit`. Follow the currently pinned example: persistent graphics resources initialize once; reloadable swapchain/pipeline/render-target state recreates when appropriate; frame update supplies data; draw records commands, synchronizes and presents; unload waits for in-flight GPU work before disposing reloadable resources; exit releases remaining resources in dependency order. Use the pinned shader compiler/FSL generation path and matching shader resource layouts. Avoid importing low-level API snippets from unrelated releases: signatures, resource tables and shader tooling change.

5. **Add only one feature at a time.** Use the existing renderer's asset, input, window and game-loop boundaries when possible. Choose mesh packing and material pipelines independently; apply per-object transforms, depth and culling intentionally. On resize or other swapchain recreation, retain persistent resources and re-create dependent attachments and descriptors. Respect buffer lifetime, transitions and barriers, descriptor updates and per-frame synchronization. Use resource loader completion before GPU reads, keep async loading bounded, and never wait for the entire GPU each frame just as a fix for a race.

6. **Profile on the actual backend before expanding the scope.** Capture fixed scenes and camera path baseline/candidate, record CPU/GPU frame time separately, draw calls, GPU memory and hitching. Inspect GPU validation messages, resource allocation, shader compilation and device capabilities. Use the same quality settings and timing method. Any optimization or port must meet visual/resource/stability criteria on all claimed target platforms, not just on the desktop GPU used for development.

## Pitfalls

- Treating The Forge as a turn-key game engine silently leaves gameplay and scene responsibilities unimplemented. Keep the approved existing engine and integration boundaries.
- Documentation or videos may mention features in non-public commercial middleware. Do not assume source availability or licensing from branding, demos, or old public tags.
- A successful build of one configuration is not a successful run on all platforms. Backend feature support, shader variants, color spaces and GPU memory constraints differ.
- Updating descriptors, buffers or freeing resources while earlier frames still reference them creates intermittent rendering or device-loss failures. Correct synchronization and lifetimes rather than forcing global stalls.
- Rendering with a mismatched FSL resource table can produce legal-looking but incorrect images. Compare binding layouts, generated shader output and known frame captures.
- Sample assets are separate from the renderer's code license; do not ship unverified demo assets or exchange user credentials for access.

## Verification

- Confirm pinned commit and public license; record exact target project, SDK and run commands, then compile the isolated sample with exit status zero.
- Capture real rendered frames, check depth and transforms, resize/re-create target where applicable, unload/reload assets, and exit cleanly without GPU validation errors, hangs or progressive memory leaks. Review repeated resize and restart, not only first launch.
- For a port or feature, use identical baseline/candidate content, compare visible output and observed platform metrics; distinguish tested devices from untested targets. Keep original render path until criteria pass.
- If hardware/SDK/assets are unavailable or unauthorised, stop at source-level compatibility evidence and name the missing runtime check. No simulated "GPU PASS" from reading the sample.

## Cross-References

- [v1.63 pinned README and platform requirements](https://github.com/ConfettiFX/The-Forge/blob/7443530ef7e888771f307de74b7872becfd64450/README.md), [release](https://github.com/ConfettiFX/The-Forge/releases/tag/v1.63) and [Apache-2.0 license](https://github.com/ConfettiFX/The-Forge/blob/7443530ef7e888771f307de74b7872becfd64450/LICENSE).
- [Transformations project](https://github.com/ConfettiFX/The-Forge/blob/7443530ef7e888771f307de74b7872becfd64450/Examples_3/Unit_Tests/PC_VS2019/Unit_Tests.sln), [sample source](https://github.com/ConfettiFX/The-Forge/blob/7443530ef7e888771f307de74b7872becfd64450/Examples_3/Unit_Tests/src/01_Transformations/01_Transformations.cpp) and [FSL programming guide](https://github.com/ConfettiFX/The-Forge/wiki/FSL-Programming-Guide) (verify release compatibility).
- Use `meshoptimizer`, `material-maker` and `ozz-animation` for narrower content pipelines; `jolt-physics` and `recast-navigation` are distinct simulation/navigation responsibilities.
