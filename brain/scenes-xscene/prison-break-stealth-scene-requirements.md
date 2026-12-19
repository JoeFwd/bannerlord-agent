---
name: prison-break-stealth-scene-requirements
description: Since 1.3 the prison break is a stealth mission; its prison scene needs sp_prison_break, sp_prison_break_prisoner and DynamicPatrolAreaParent/PatrolPoint areas tagged stealth_agent and prison_break_reinforcement_point on the prison_break level
type: lesson
topic: scenes-xscene
tags: [prison-break, stealth, patrol-point, dungeon, spawn-tags]
sources: [1.5.7 PrisonBreakCampaignBehavior, PrisonBreakMissionController, SandBoxMissions.OpenPrisonBreakMission, StealthPatrolPointMissionLogic, MissionAgentHandler, SandBox/SceneObj/vlandia_dungeon_stealth]
updated: 2026-12-10
---

# A prison-break scene needs stealth patrol areas

`SandBoxMissions.OpenPrisonBreakMission` loads the settlement's `prison` location scene with level `prison_break` and runs a
stealth mission (since 1.3; 1.2.12 had no patrol points or fail counter). A pre-1.3 dungeon scene (only `sp_guard`/`sp_npc_*` spawns) is not enough. The scene needs:

| Entity | Used by |
|---|---|
| `sp_prison_break` (prefab) | Player spawn (`MissionLocationLogic(location, "sp_prison_break")`). |
| `sp_prison_break_prisoner` (prefab) | Prisoner spawn tag. |
| ≥ 8 patrol areas with `SpawnGroupTag=stealth_agent` | `PrisonBreakCampaignBehavior.LocationCharactersAreReadyToSpawn` clears the prison and adds the prisoner plus **8** guards with spawn tag `stealth_agent`. |
| ≥ 8 patrol areas with `SpawnGroupTag=prison_break_reinforcement_point` | `PrisonBreakMissionController.SpawnPhase2Guards` adds one guard per phase-1 kill. |

A patrol area has a fixed shape. `MissionAgentHandler` and `StealthPatrolPointMissionLogic` walk it by child index:

```
game_entity  script DynamicPatrolAreaParent, tag dynamic_patrol_area_tag, <levels><level name="prison_break"/>
  game_entity patrol_point_N   script UsablePlace   <- agent spawns on this frame
    game_entity patrol_point   script PatrolPoint(Index, SpawnGroupTag, IsInfiniteWaitPoint, WaitDuration)
```

The first point (Index 0) carries the `SpawnGroupTag` and a matching entity tag. Later points have an empty tag and are
waypoints. A single point with `IsInfiniteWaitPoint=true` makes a static guard. Vanilla `vlandia_dungeon_stealth` has 10
guard areas (4 static, 6 patrolling) and 10 single-point reinforcement areas.

**Failure mode when the areas are missing:** a guard with no free `stealth_agent` point falls back to `npc_common_limited`,
then `npc_common`, then any usable point. `StealthPatrolPointMissionLogic.OnLocationCharacterAgentSpawned` then reads
`spawnedOn.GetChild(0).Tags` and `SetDynamicPatrolArea(spawnedOn.Parent)` on that fallback entity. Provide at least as many
points as agents.

Other hard dependencies of the same mission:
- the item `battania_mace_1_t2` (guard weapon)
- a crafted, civilian, one-handed item (`PreparePrisonAgent` uses `MinBy` over them, which throws if there are none)
- tier 2–3 troops in the owner culture's basic tree

Related: [[xscene-declares-level-bit-mapping]], [[scene-entity-levels-require-all]], [[dadg-prison-break-dungeon-scenes]]
