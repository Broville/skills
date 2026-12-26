---
name: voxelibre
description: Extend the existing VoxeLibre (formerly MineClone2) survival sandbox with compatible Lua gameplay mods, nodes, recipes, progression, and original content on Luanti. Use when VoxeLibre is the chosen game foundation; not a new engine or a generic Godot voxel tool.
license: MIT
compatibility: Open Agent Skills format. Separately authorized VoxeLibre 0.92.4 and compatible Luanti server/client; that game release declares minimum Luanti 5.10, smoke tested on 5.18.1. Bash examples need a POSIX shell. No upstream game or engine included.
metadata:
  author: Broville
  version: "1.0.0"
  display-name: "VoxeLibre Survival Game"
  platforms: '["linux","macos","windows"]'
  triggers: '["User explicitly chooses VoxeLibre as a survival game foundation","Create original VoxeLibre-compatible items, crafting, blocks, gameplay mods, biomes or progression","Validate addon compatibility against an existing VoxeLibre release or safely evaluate a game upgrade"]'
  inputs: '[{"name":"game","description":"Pinned authorized VoxeLibre and Luanti versions, game ID, approved installation path","required":true},{"name":"addon","description":"Original gameplay feature scope, affected game APIs and dependencies","required":true},{"name":"test_workspace","description":"Disposable test world and loopback-only runtime, optional test client","required":true}]'
  outputs: '[{"name":"addon_source","description":"Original VoxeLibre-compatible mod with explicit dependencies and namespaced content"},{"name":"acceptance","description":"Actual game initialization and addon verification plus save/client/upgrade limitations"}]'
  tags: '["voxelibre","mineclone2","luanti","modding","survival","crafting","voxel-game"]'
  related-skills: '["luanti","godot-voxel","material-maker","systematic-debugging"]'
  source: "Original Broville workflow and worldmod informed by VoxeLibre 0.92.4, official ContentDB release 39534 commit a5078bab2efbc8a670b8b10c290ade73aa87be6a, game source GPL-3.0-or-later with separately licensed media. No upstream game code or assets bundled."
  source-url: "https://content.luanti.org/packages/Wuzzy/mineclone2/"
---

# VoxeLibre Survival Game Development

## Description

VoxeLibre is a playable, community-developed survival/creative sandbox built on the Luanti engine, with an existing inventory, recipes, tools, biomes, creatures and automation systems. It is not a separate engine, a dependency of Luanti, or a project to use by default for unrelated voxel games. Choose it when the user wants to extend the ready-made survival foundation; for a fresh standalone voxel game without VoxeLibre gameplay, use `luanti`. Respect the chosen project and do not rebrand or wholesale copy the upstream game without a deliberate request and license review.

## Prerequisites

- Approved Luanti and game files, addon source scope, intended game mode and test-world path. Reference game is official ContentDB **0.92.4 (Undaunted)**, release ID `39534`, commit `a5078bab2efbc8a670b8b10c290ade73aa87be6a`. The official archive SHA-256 is `6215d4da27900874959ff586fb266091be3d4161b9d4f5d27ce0d0cdc49f1af2`. Minimum Luanti 5.10 from metadata is not an assurance of every API behavior; actual fixture passed with current reference server 5.18.1.
- Separately provisioned game, not fetched by installing this skill. Confirm archive integrity, release identity, dependency graph and license before execution. Official project source is maintained at Mesehub; GitHub is a mirror and its newest tag can lag releases.
- No existing player world, production service, public port, credentials or trust-list changes for smoke testing.

## Steps

1. **Confirm the selected release and game identity.** On a copy or read-only game root:

   ```bash
   luantiserver --version
   luantiserver --gameid list
   cat mineclone2/game.conf
   ```

   The pinned archive's game folder is `mineclone2` even though its display title is VoxeLibre. It declares `version=0.92.4`. Confirm the exact local game ID rather than guessing it from displayed branding. Use the official release metadata and the selected release's packaged `API.md`, `GROUPS.md`, `LEGAL.md` and per-mod documentation. The actual runtime supplies Luanti's `core`/legacy `minetest`; `mcl_*` and `vl_*` are game-layer modules and are not portable to arbitrary other games.

2. **Extend with isolated additive mods first.** Use a unique mod and content namespace, declared `depends` and only needed optional dependencies. Read the selected release's specific feature code and API before using undocumented fields. Register original nodes/items with appropriate game groups, digging behavior, hardness and sounds; do not simply reuse a generic Luanti node that ignores VoxeLibre tool behavior. Inspect `mcl_autogroup`, documented `_mcl_hardness` and `_mcl_blast_resistance`, and supported `mcl_sounds` helpers. For deeper gameplay, explore the relevant API for mobs, stairs, doors, tools, recipes, HUD, farming, weather or structures; compatibility with a similarly named external mod is not guaranteed. Check creative availability and survival acquisition chains separately, plus drops, inventory stack limits, recipe conflicts and protection/permissions. Use disabled-by-default or per-world add-ons until tested; do not replace a base game item or modify third-party modules merely to bypass dependencies.

3. **Prove compatibility with the complete pinned game, not a stub.** From this skill's directory, after verifying the approved game folder named `mineclone2`, use a uniquely created disposable root and copy only the verified game/fixture. Choose another unused local port if 31992 is occupied. Example for POSIX:

   ```bash
   set -euo pipefail
   GAME=./mineclone2   # replace with the actual verified game folder
   TEST=$(mktemp -d)
   mkdir -p "$TEST/user/games" "$TEST/world/worldmods"
   cp -R "$GAME" "$TEST/user/games/mineclone2"
   cp -R templates/broville_vl_smoke "$TEST/world/worldmods/"
   cp templates/loopback.conf "$TEST/loopback.conf"
   cat > "$TEST/world/world.mt" <<'WORLD'
   gameid = mineclone2
   backend = sqlite3
   player_backend = sqlite3
   auth_backend = sqlite3
   mod_storage_backend = sqlite3
   load_mod_broville_vl_smoke = true
   WORLD
   (
     export LUANTI_USER_PATH="$TEST/user"
     luantiserver --gameid list
     luantiserver --world "$TEST/world" --gameid mineclone2 \
       --config "$TEST/loopback.conf" --logfile "$TEST/engine.log" 2>&1 | tee "$TEST/first.log"
     grep -F 'PASS VOXELIBRE full game initialization registration and game-dependent craft' "$TEST/first.log"
   )
   ```

   Bound the process to 90 seconds and stop on unexpected startup errors. Expected: world/game initialization identifies VoxeLibre 0.92.4, Luanti 5.18.1, loopback listener and clean self-shutdown. The provided worldmod checks actual `mcl_core:stone`, registers an original item/node with VoxeLibre-specific fields, groups and stone sounds, and crafts using the game item plus original test swatch. It is deliberately not a production feature; do not copy into a real survival world's worldmods. If game loading dies before the PASS, treat that as unresolved compatibility; do not grant blanket trusted mod or filesystem access. The reference logs include a nonfatal late mineshaft-decoration registration warning; preserve warnings and distinguish this from a confirmed gameplay or mapgen success.

4. **Build and play-test the requested feature.** After isolated boot success, exercise actual gameplay and interactions in an appropriate disposable world. For block/recipe mods, test player tool suitability, time/drop behavior, crafting and inventory capacity, placement/removal, game mode and multiplayer authority if requested. For mobs or mapgen, use a fixed seed, biome/dimension, representative new chunks and already-generated areas; check spawning bounds, pathing, drops and performance on target scale. For progression and world data, record affected itemstrings, inventory/meta storage schema, and recovery/restart invariants; never delete or transform player data automatically. Inspect visuals with a real client (not just server registration) and compare target device, lighting and UI behavior. Use standalone independently licensed art; review per-asset terms before adapting upstream media.

5. **Preserve existing worlds across releases.** Match game's stated compatibility with the engine, mod list and mapgen metadata. Before any proposed upgrade, acquire explicit backup/restore scope, record save backend and mod versions, and verify old-to-new migration in a separate disposable copy with representative explored/untouched chunks, inventories, structures and progression. A cold boot on a new world is not evidence that existing player worlds can be upgraded safely. Keep the original world and release available for rollback; unrelated installation/deployment/configuration changes are out of scope.

## Pitfalls

- Confusing game display title with archived game ID can start a different game or target the wrong world.
- Engine registration alone misses VoxeLibre-specific digging groups, drops, hardness, sounds, crafting and progression. Use the selected release's mod docs and actual full game.
- Same-name upstream mod APIs may diverge. A dependency from another game is not automatically compatible with VoxeLibre.
- Some game mods advertise optional performance improvements from enabling trusted Lua APIs. Do not grant trust merely to remove informational output; accept supported secure defaults.
- Prevent recipe collisions, aliases to missing nodes, stale mod IDs and destructive upgrades. Back up worlds and test copies before changing compatibility identifiers.
- VoxeLibre is an evolving beta; even a valid latest release or complete startup does not prove client playability or world upgrade safety.
- GPL-3.0-or-later covers game source; separate media and component licenses include CC BY-SA and exceptions documented in `LEGAL.md` and per-mod credits. Use only properly licensed distribution assets. Original Broville fixture and skill are MIT; the game is not vendored or relicensed by them. Do not assume a permissive license for upstream mods or trademarked external material.

## Verification

- Reference 0.92.4 archive SHA-256 verified from official ContentDB release metadata and ZIP CRC/path checks; actual 220-mod game initialized in an isolated read-only game tree with only a disposable worldmod and 127.0.0.1:31992. `PASS VOXELIBRE full game initialization registration and game-dependent craft` and clean shutdown were observed on Luanti 5.18.1. Mapgen itself, client rendering/gameplay, two-player co-op and existing-world migration were not validated by that boot test.
- For a real addon, verify registration, recipes/gameplay, compatible digging/groups and player-visible behavior against actual selected game, including relevant save/reload cases. Keep explicit version and log receipts.
- A successful scope-safe headless test does not establish public hosting security, client FPS, complete survival progression or preservation of existing worlds.

## Cross-References

- [Official VoxeLibre ContentDB](https://content.luanti.org/packages/Wuzzy/mineclone2/), [official release metadata API](https://content.luanti.org/api/packages/Wuzzy/mineclone2/releases/), [official pinned 0.92.4 archive](https://cdn.content.luanti.org/uploads/3e11bd7181.zip), [authoritative Mesehub source](https://git.minetest.land/VoxeLibre/VoxeLibre). For exact game APIs/legal terms, use `API.md`, `GROUPS.md` and `LEGAL.md` inside the SHA-verified release; [GitHub project mirror](https://github.com/VoxeLibre/VoxeLibre) is supplemental.
- [Worldmod manifest](templates/broville_vl_smoke/mod.conf), [original game-layer test](templates/broville_vl_smoke/init.lua), [local-only configuration](templates/loopback.conf).
- Use `luanti` for the engine's common Lua APIs, world persistence, local-server validation and a standalone new game. `material-maker` can author original texture materials; use game-appropriate texture sizes and license terms. `godot-voxel` is a distinct game-engine workflow, not required by VoxeLibre.
