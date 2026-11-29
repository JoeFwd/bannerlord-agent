---
name: navalraid-village-sp-player-needs-raid-levels
description: A *_navalraid village copy must tag sp_player with land_raid/naval_raid levels, or peaceful visits spawn the player at scene origin (0,0,0), usually in the sea.
type: lesson
topic: war-sails-naval
tags: [war-sails, navalraid, xscene, levels, spawn]
sources: [rgl_log "Spawn position: (0, 0, 0)" on a peaceful village visit (2026-11-29); vanilla NavalDLC/SandBox *_navalraid scenes]
updated: 2026-11-29
---

# Naval-raid village scenes must retag sp_player

When you copy a base village scene to a `*_navalraid` variant and add the `land_raid` (mask 2) and `naval_raid` (mask 4) levels, an untagged `sp_player` disappears from peaceful visits. The `sp_player` prefab's own levels (`level_1/2/3/civilian`) are not declared in the scene, so the level filter drops the entity. `SandBoxHelpers.MissionHelper.SpawnPlayer` then finds no `spawnpoint_player`, logs `Spawn position: (0, 0, 0)` and `Agent initial frame is out of walkable area: x:0.00 y:0.00`, and places the player at the scene corner. On a coastal scene that corner is open water.

Every vanilla `*_navalraid` village (13 of them in NavalDLC and SandBox) overrides the instance:

```xml
<game_entity prefab="sp_player">
    <transform .../>
    <levels><level name="land_raid"/><level name="naval_raid"/></levels>
</game_entity>
```

Rule: after adding raid levels to a village copy, diff entity `<levels>` overrides against a vanilla `*_navalraid` scene. Vanilla retags only `sp_player` (plus some campfires). A base-only scene (single `base` level) does no filtering, which is why the original scene spawned correctly.

Related: [[xscene-declares-level-bit-mapping]], [[navmesh-level-mask-must-match-mission-mask]]
