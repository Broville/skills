---
name: fastnoise2
description: Integrate and validate FastNoise2's SIMD C++ noise graphs for deterministic procedural terrain, textures, density fields and seamless chunk generation. Use when choosing a native noise engine, designing coherent sampled grids or benchmarking noise throughput; keep existing engine-native noise where it meets the need.
license: MIT
compatibility: "C++17, CMake and an approved FastNoise2 installation/build with its pinned FastSIMD dependency and compatible CPU backend. Reference v1.1.1 API. Non-C++ engines require an existing compatible binding or separately approved integration."
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["Procedural world noise and seamless chunk generation","FastNoise2 C++ graph integration","Noise throughput or cross-platform determinism validation"]'
  inputs: '[{"name":"runtime","description":"Project engine, compiler, target CPUs and approved dependency setup","required":true},{"name":"noise_contract","description":"Seed, dimensions, sample spacing, graph, output range and determinism requirements","required":true}]'
  outputs: '[{"name":"noise_integration","description":"Pinned graph and sample coordinate design"},{"name":"noise_evidence","description":"Reproducibility, seam checks and measured performance"}]'
  tags: '["gamedev","procedural-generation","noise","cpp","simd","terrain"]'
  related-skills: '["terrain3d","godot-voxel","performance-optimization","meshoptimizer"]'
  source: "Original Broville workflow and original smoke fixture; based on official FastNoise2 v1.1.1 API headers and CMake. Upstream software is MIT."
  source-url: "https://github.com/Auburn/FastNoise2"
  display-name: "FastNoise2"
---
# FastNoise2

## Description

FastNoise2 evaluates composable procedural noise graphs using SIMD implementations and batch sampling. It produces scalar data, not meshes or world assets by itself. Use it when a native C++ integration and faster or richer noise generation are justified by project requirements.

Godot's built-in FastNoiseLite is an independent API/library; it may be sufficient for ordinary 2D/3D noise without introducing a native dependency. Do not assume a project using FastNoiseLite already contains FastNoise2.

## Prerequisites

- Inspect the project's existing runtime, build system, compiler, target CPU features and reproducibility requirements.
- Pin a compatible release and dependency graph. This workflow uses [v1.1.1](https://github.com/Auburn/FastNoise2/releases/tag/v1.1.1) and its C++17 API.
- Prefer an already approved installed package or pinned local vendored source. Upstream CMake can fetch FastSIMD via its dependency manager; do not run configuration on unresolved dependencies without explicit authority. Verify local dependencies and retain their license notices.

## Steps

1. **Choose the representation.** Define the noise domain in world units, seed, spacing, dimensions, output range mapping, repeatability contract and intended terrain/texture/density use. For gameplay-critical procedural worlds, record the graph and version with the save. Compare a simple existing engine-native noise implementation before adopting a more complex dependency.
2. **Integrate the pinned package.** Use the approved build's CMake configuration and target `FastNoise2::FastNoise` for an installed v1.1.1 package. For approved vendored source, inspect its CMake before linking its `FastNoise2`/underlying `FastNoise` target. Set unneeded tools, tests and utility builds off when appropriate (the v1.1.1 options are `FASTNOISE2_TOOLS`, `FASTNOISE2_TESTS`, `FASTNOISE2_UTILITY`). Evaluate `FASTNOISE2_STRICT_FP` for authoritative reproducibility; verify it on the target compilers and SIMD backends rather than promising bitwise portability.
3. **Construct one reusable graph.** Start with `FastNoise::New<FastNoise::Perlin>()` (or Simplex). Add supported graph nodes only as required, such as `FractalFBm` with an assigned source and explicit octave configuration. Preserve graph settings and coordinate mapping. Finish graph configuration before sharing graph instances with sampling workers; don't mutate it during generation.
4. **Batch sample in global coordinates.** For regular grids use `GenUniformGrid2D` or `GenUniformGrid3D`; v1.1.1 accepts floating-point offsets and per-axis step sizes. For arbitrary positions, use position-array sampling. In 2D organize the output with x as the inner dimension, index `y * width + x`; 3D uses `(z * height + y) * width + x`. Allocate exactly the required output count, including edge samples for mesh cells. Use the same global coordinate formula at every chunk and LOD. A 32-cell chunk at 0.125 noise units per cell uses 33 samples if neighboring mesh patches share border vertices.
5. **Map noise to gameplay/visual data.** Convert noise to heights, density, materials or masks using a documented global mapping. Avoid per-chunk min/max normalization; this creates discontinuity even if underlying noise is continuous. Use separate stable seeds/channels where different outputs need variation. Use tileable sampling specifically for a periodic texture, not as a substitute for world-coordinate chunk continuity.
6. **Benchmark reality.** Measure the actual sampling task with representative grid sizes and noise graph on the same target build and hardware. Compare warm and cold runs and include the overhead of mesh, texture or terrain updates separately. Confirm the target CPU backend works and graph lifetime is safe before increasing parallelism. Preserve older saved world output where migrations require it.

## Pitfalls

- FastNoiseLite, standalone FastNoise2, legacy FastNoise and Voxel Tools' historical embedded FastNoise2 are not interchangeable APIs or deterministic implementations.
- Old FastNoise2 examples may use integer-offset/frequency grid signatures. Use the exact pinned header rather than copying legacy examples.
- A per-chunk origin or mismatching stride produces seams at normal and negative world coordinates. Very large world coordinates also lose float precision; test supported bounds.
- Independent local normalization and random seeds per chunk invalidate a coherent world field.
- SIMD/FP modes, compiler flags and architecture may change floating-point values. Use tolerances for visual tests; prove a stronger contract if network gameplay or saved generation needs exact equality.
- Do not use per-point scalar sampling in a hot loop when a supported batch call is appropriate.
- Configuration may initiate dependency downloads; neither dependency acquisition nor execution is implicit in a documentation skill.

## Verification

An original minimal C++ fixture for v1.1.1, placed in a disposable project as `noise-smoke.cpp`:

```cpp
#include <FastNoise/FastNoise.h>
#include <cmath>
#include <iostream>
#include <vector>

int main() {
    constexpr int side = 33, cells = side - 1;
    constexpr float step = 0.125f;
    constexpr int seed = 42;
    constexpr float epsilon = 1e-5f;
    auto noise = FastNoise::New<FastNoise::Perlin>();
    std::vector<float> a(side * side), b(a.size()), again(a.size()), changed(a.size());
    noise->GenUniformGrid2D(a.data(), -cells * step, 0.0f, side, side, step, step, seed);
    noise->GenUniformGrid2D(b.data(), 0.0f, 0.0f, side, side, step, step, seed);
    noise->GenUniformGrid2D(again.data(), -cells * step, 0.0f, side, side, step, step, seed);
    noise->GenUniformGrid2D(changed.data(), -cells * step, 0.0f, side, side, step, step, seed + 1);
    bool varies = false, changes_with_seed = false;
    for (std::size_t i = 0; i < a.size(); ++i) {
        if (!std::isfinite(a[i]) || !std::isfinite(b[i]) ||
            !std::isfinite(again[i]) || !std::isfinite(changed[i]) ||
            std::abs(a[i] - again[i]) > epsilon) return 1;
        varies |= std::abs(a[i] - a[0]) > epsilon;
        changes_with_seed |= std::abs(a[i] - changed[i]) > epsilon;
    }
    for (int row = 0; row < side; ++row)
        if (std::abs(a[row * side + cells] - b[row * side]) > epsilon) return 2;
    if (!varies || !changes_with_seed) return 3;
    std::cout << "PASS: finite, repeatable, seed-dependent noise and shared border\n";
    return 0;
}
```

Use this minimal `CMakeLists.txt` with an existing installed v1.1.1 package:

```cmake
cmake_minimum_required(VERSION 3.20)
project(noise_smoke LANGUAGES CXX)
find_package(FastNoise2 1.1.1 EXACT CONFIG REQUIRED)
add_executable(noise-smoke noise-smoke.cpp)
target_compile_features(noise-smoke PRIVATE cxx_std_17)
target_link_libraries(noise-smoke PRIVATE FastNoise2::FastNoise)
enable_testing()
add_test(NAME seam COMMAND noise-smoke)
```

```sh
cmake -S . -B build/noise-smoke -DCMAKE_BUILD_TYPE=Release
cmake --build build/noise-smoke --config Release
ctest --test-dir build/noise-smoke -C Release --output-on-failure
```

An approved package prefix may be passed via `CMAKE_PREFIX_PATH`. The expected result is one passing test with exit 0. Then add project-specific checks: positive/negative axes and 3D shared edges, LOD-aligned shared samples, production seed/version fixtures, cross-target comparison, and representative throughput/memory measurements. Record exact graph, versions, CPU/backend/compiler, command output and tolerance. Do not claim the fixture ran if CMake or dependencies were unavailable.

## Cross-References

- [Repository and MIT license](https://github.com/Auburn/FastNoise2), [v1.1.1 README](https://github.com/Auburn/FastNoise2/blob/v1.1.1/README.md)
- [Pinned generator API](https://github.com/Auburn/FastNoise2/blob/v1.1.1/include/FastNoise/Generators/Generator.h), [build configuration](https://github.com/Auburn/FastNoise2/blob/v1.1.1/CMakeLists.txt), [target configuration](https://github.com/Auburn/FastNoise2/blob/v1.1.1/src/CMakeLists.txt)
- [Godot FastNoiseLite](https://docs.godotengine.org/en/stable/classes/class_fastnoiselite.html)
- Related skills: `terrain3d`, `godot-voxel`, `performance-optimization`, `meshoptimizer`.
