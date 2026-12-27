---
name: terasology
description: Develop and test Java block-voxel games within the Terasology engine and its module ecosystem. Use for new gameplay modules, blocks, seeded chunk generation, entity systems, or isolated multiplayer development; do not substitute it for an existing engine without an explicit engine decision.
license: MIT
compatibility: Open Agent Skills format. Reference Terasology engine v5.4.0 uses Java 17 JDK and Gradle wrapper 9.7.1. Desktop client Linux, macOS, Windows with matching native libraries and graphics support; optional headless private server. Bundled fixture generator requires Python 3.10+.
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User chooses Terasology for a standalone voxel game or prototype","Create or modify Terasology blocks, modules, world generator, gameplay template or ECS behavior","Diagnose Terasology generated chunks, save compatibility or private multiplayer"]'
  inputs: '[{"name":"project","description":"Selected engine/module revisions, existing workspace or reviewed release and desired gameplay","required":true},{"name":"acceptance_case","description":"Block, seeded world, gameplay or private multiplayer behavior to verify","required":true}]'
  outputs: '[{"name":"module_or_game","description":"Version-compatible module or isolated game prototype with reproducible acceptance evidence"}]'
  tags: '["game-development","voxel","java","terasology","modding","world-generation"]'
  related-skills: '["godot-voxel","terrain3d","performance-optimization","systematic-debugging","verification-before-completion"]'
  source: "Original Broville workflow referencing MovingBlocks/Terasology v5.4.0 (Apache-2.0 code, CC BY 4.0 artwork unless excepted)"
  source-url: "https://github.com/MovingBlocks/Terasology"
---
# Terasology

## Description

Terasology provides voxel terrain and chunk management, a Java entity/component system, assets, input/UI, and multiplayer. It supports building distinct games from composition of modules rather than altering the engine for every feature. Prefer a gameplay template plus focused modules for an original game. It is not a renderer library to drop into Godot or an automatic replacement for another voxel engine.

## Prerequisites

- Confirm the user selected Terasology; identify available 64-bit target platform, graphics/native requirements and whether the work belongs in a module or core engine.
- Pin the engine, module lineup (including dependencies), exact artifact hashes and source identities together. The stable reference release `v5.4.0`, dated October 31, 2026, declares JDK 17 and a Gradle 9.7.1 wrapper. Check the selected tag's README, engine module manifest and wrapper properties; use that release's Java version rather than the newest available JDK.
- Use an isolated, disposable workspace, Gradle cache, and game homes for development. Never run unreviewed modules, automatic downloads or build scripts without authorization; a Java module is executable code, not merely a texture pack.
- Use the official release archive or source acquired through the project's approval process. No credentials, existing worlds, public server exposure, launcher auto-upgrade or changes to production.

## Steps

1. Establish toolchain and identity from the existing pinned engine checkout. In shell examples use `gradlew.bat` or `groovyw.bat` on Windows where appropriate.

   ```bash
   git rev-parse HEAD
   git describe --tags --always
   java -version
   javac -version
   cat gradle/wrapper/gradle-wrapper.properties
   cat engine/src/main/resources/org/terasology/engine/module.txt
   ```

   Expected: the release and module version match the chosen target; for v5.4.0 use Java/Javac 17 and wrapper 9.7.1. For a packaged release, compare its SHA-256 with the official release digest and inspect archive paths and architecture before extracting into a new scratch directory. The v5.4.0 Omega artifact's GitHub release SHA-256 is `1893074c9e021d78d8a85204ba92cabd9108fe54e30c6d07dfed997f178e3cc2`. This is the engine distribution, not a JDK. Do not store archives in the game repository.

2. Prepare a minimal module workspace. Terasology's source workspace contains independently tracked source modules under `modules/<ModuleId>`. Use the existing approved module lineup. In a new engine workspace the documented `./groovyw module init iota` obtains the small foundation; `./groovyw module recurse <Module>` obtains a module plus its source dependencies. These commands may fetch mutable module revisions, so inspect scripts and review sources, record resolved commits and exact versions, and use only an authorized isolated workspace. Do not blindly install all of Omega's content. For a new module, from approved source:

   ```bash
   ./groovyw module create BrovilleBlockDemo
   ./gradlew --offline --no-daemon projects
   ./gradlew --offline --no-daemon :modules:BrovilleBlockDemo:validateJsonAssets :modules:BrovilleBlockDemo:unitTest
   ```

   Expected: the new directory contains `module.txt`, `build.gradle`, assets, and Java sources; Gradle includes the module and selected tasks pass. Offline tasks require a previously populated approved cache; report missing cache/dependency instead of silently switching online. Use the module-specific Gradle tasks rather than building every module. Add module tests, and verify executed counts rather than treating NO-SOURCE or UP-TO-DATE as an executed test.

3. Add original block content. Use `module.txt` to declare the module ID, version, direct dependency IDs/version ranges and role (`isAsset`, `isAugmentation`, `isWorld`, or `isGameplay` as appropriate). A basic block is defined by JSON in `assets/blocks/<Name>.block` and a matching PNG in `assets/blockTiles/<Name>.png`; `assets/blockTiles/auto/` supports automatic basic blocks. Use explicit namespaced IDs (e.g. `BrovilleBlockDemo:FieldTile`) and preserve them across save-compatible updates.

   For an isolated original content example, from this skill's folder run (use a fresh named directory):

   ```bash
   python scripts/make_smoke_module.py BrovilleBlockDemo
   ```

   Expected: a **new** sample module with `module.txt`, `assets/blocks/FieldTile.block`, and a generated original 16×16 PNG; the script reports the module/asset digest. The script does not download or start anything and refuses existing destination paths. For a source build, create the corresponding module scaffold in the test engine first (step 2), then copy the generated manifest and assets into that new empty scaffold following review; keep its `build.gradle`. Do not mistake the generated content-only folder for a source-buildable module or an engine executable.

4. Implement seeded voxel generation only when game-specific terrain is needed. Reuse the chosen module's generator and APIs where possible. In v5.4.0, inspect `org.terasology.engine.world.generator.RegisterWorldGenerator`, `org.terasology.engine.world.generation.BaseFacetedWorldGenerator`, `FacetProvider`, `GeneratingRegion`, `WorldBuilder`, and `WorldRasterizer`. Register the generator with stable ID and display metadata. Implement `createWorld()` returning an appropriately configured WorldBuilder: providers generate facets, rasterizers consume the facets to populate chunks, and entity providers handle generated entities. Declare facet requirements/production and borders for neighboring terrain; do not derive chunk-local terrain noise from global mutable RNG order. BaseFacetedWorldGenerator derives a long seed value from the supplied String's Java hash code; use world coordinates and that seed consistently, including negative coordinates. Test adjacent chunks, including borders and different traversal orders, with identical seed and module versions. Compare canonical block URIs at fixed positions across separate fresh worlds; not ephemeral registry numbers. A separate seed should alter intended terrain, not necessarily every sample.

5. Compose a playable game. Keep gameplay, rendering, world gen and asset modules as distinct dependencies. Use `isGameplay` and `defaultWorldGenerator` in the gameplay template's manifest; review a compatible CoreRendering dependency for a standalone client game. Use ECS components for persistent state and systems/events for logic; use supported module API and engine-side authority for networked changes rather than mutating global engine internals. From the reviewed, prepared source workspace, create a new empty `client-smoke` directory, then launch with `./gradlew --offline --no-daemon game --args='--homedir=client-smoke --no-crash-report'` where supported. The v5.4.0 PathManager resolves an existing home directory and errors if it is absent. Select Single Player, create a fresh world, choose gameplay and Advanced Game Setup for the reviewed module selection and generator, enter fixed seed and create. Expected: the intended template loads and chosen modules are present with no unexpected dependency substitution. In the developer console, `listBlocks` and `help give` confirm availability; test placing, removing and reloading the original block in the isolated test world with normal collision and block selection. Record results, not just screenshots of generated blocks.

6. Verify a packaged release's CLI without opening the game. From a reviewed and checksum-verified distribution directory:

   ```bash
   java -version
   java -jar libs/Terasology.jar --help
   ```

   Expected: Java 17 and the Terasology usage output listing `--homedir`, `--headless`, `--server-port`, and `--override-default-config`. Inspect that the returned options match your release; a help result is **not** proof the world or network works.

7. Run private multiplayer only if requested and already confined to a loopback-only container or network namespace (no externally reachable listener and no public hosting). Prepare a reviewed local JSON override containing `defaultModSelection.modules`, `defaultModSelection.defaultGameplayModuleName`, and `worldGeneration.defaultGenerator`, `worldGeneration.defaultSeed`, `worldGeneration.worldTitle`. Use actual module/generator IDs observed in the client. An already saved world/config overrides initial defaults; choose a new server home for a fresh test rather than deleting existing saves. From the pinned distribution, in that isolated network environment:

   ```bash
   mkdir server-smoke
   java -Xmx2g -jar libs/Terasology.jar --headless --homedir=server-smoke --server-port=25778 --override-default-config=server-smoke-config.json --no-crash-report
   ```

   Expected: log indicates selected modules, requested generator and private port ready without error. Check the actual logs and ready state; the PC facade does not propagate every command failure to a nonzero process exit status. Inspect listener isolation before connecting local clients. Use separate client homes and matching versions; connect two test clients within the isolated network, place/remove a block with one, observe authoritative replication to the other, disconnect/rejoin and verify persistence. Shut down the owned test process gracefully (documented `shutdownServer` with authorized test admin rights or Ctrl-C). No forwarding ports, third-party module auto-install, disabling the module security sandbox, sharing authorization keys, modifying a live server ACL, or disclosing save/player data.

## Pitfalls

- The wrapper and module artifacts can vary independently; do not mix latest module versions with an older engine build. Read the tag's `module.txt` and each module's dependency bounds. Root Git status does not include independently versioned nested module repos.
- Java 17 is the documented baseline; newer JDKs can break sandbox/security APIs. Do not adopt permissive-security to get a failing module running. Use supported API or fix incompatibility.
- Fresh seed tests need fresh save homes, but migration tests must run copies of existing worlds and preserve block URIs. Index-based block IDs and unordered chunk generation can hide nondeterministic results.
- A faceted generator's string seed hash is not globally unique; avoid promising distinct worlds for every string. Declare appropriate facet borders and test neighboring regions; reuse stable source world units.
- A headless server starts network services; passing a port alone does not confine it to loopback. Do not start it in an unrestricted namespace. Never use global cheat/admin bypass modules as a substitute for testing permissions.
- Code and artwork have different upstream licenses; third-party modules may differ. Preserve notices and audit each module/asset separately. The original Broville skill and generated fixture are MIT; they do not relicense Terasology code or art.

## Verification

- Record pinned source commit or distribution hash, versions of engine, JVM and every activated module; check module validation and actual run logs. For source testing use `./gradlew --offline --no-daemon :modules:<Name>:unitTest :modules:<Name>:integrationTest` with authored tests and a populated cache. Integration tests use project-supported JUnit engine-test extensions with MteTest/TteTest tags; inspect actual test counts and reports.
- Assert the original block appears under its intended URI, renders with its own tile, places/removes correctly and survives reload. Test separate fresh worlds against same seed and settings with fixed-coordinate block maps; alternate traversal order, adjacent chunks and negative coordinates.
- For the requested game, measure chunk generation/frame latency and memory under defined local content load; inspect rendering and physics separately. For multiplayer only claim pass after local two-client place/remove/rejoin parity and graceful shutdown.
- The bundled fixture is content generation and preflight only; the CLI help gate proves argument parsing only. Distinguish both from a compiled engine build, world render, and live multiplayer acceptance.

### Reference smoke evidence

The pinned Omega v5.4.0 distribution with an isolated Temurin 17.0.21.1+2 runtime passed the actual `--help` CLI gate. In a fresh network namespace with no external interfaces, the released engine loaded its native Bullet library, activated the generated `BrovilleBlockDemo:1.0.0` alongside `CoreSampleGameplay` and `CoreWorlds`, logged the requested seed, and reported starting its private server. The bounded run was stopped at 45 seconds; the environment could not bring up loopback and emitted Netty network warnings, and the distribution logged a ModuleRendering component error. No clean world-play, block-placement, deterministic terrain, client replication or full source-build pass is claimed. The fixture's offline CLI independently passed JSON/PNG integrity, byte-identical repeated generation and existing-destination rejection. Retest all required game behavior on a compatible fully isolated host.

## Cross-References

- [Official release v5.4.0](https://github.com/MovingBlocks/Terasology/releases/tag/v5.4.0), [pinned engine README and upstream license](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/README.md), [Gradle wrapper](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/gradle/wrapper/gradle-wrapper.properties)
- [Contributor Quick Start](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Contributor-Quick-Start.md), [module development](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Developing-Modules.md), [manifest](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Module.txt.md), [block definitions](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Block-Definitions.md), [module dependencies](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Module-Dependencies.md)
- [World generator API](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/engine/src/main/java/org/terasology/engine/world/generator/WorldGenerator.java), [faceted generator implementation](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/engine/src/main/java/org/terasology/engine/world/generation/BaseFacetedWorldGenerator.java), [WorldBuilder](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/engine/src/main/java/org/terasology/engine/world/generation/WorldBuilder.java), [module API boundary](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Modding-API.md)
- [Pinned PC CLI docs](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/facades/PC/README.md), [server configuration](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Playing.md), [module tests](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/docs/Testing-Modules.md), [module build tasks](https://github.com/MovingBlocks/Terasology/blob/v5.4.0/build-logic/src/main/kotlin/terasology-module.gradle.kts), [JDK security boundary issue](https://github.com/MovingBlocks/Terasology/issues/5357).
- [Original offline block fixture generator](scripts/make_smoke_module.py); use `godot-voxel` or `terrain3d` only when targeting those engine backends instead, and `performance-optimization`, `systematic-debugging`, `verification-before-completion` for related workflows.
