---
name: siege-attacker-spawn-inside-deployment-boundary
description: A siege scene's sp_attacker_infantry point must lie inside the attacker deployment hull, or the engine throws a NullReferenceException while spawning attackers
type: lesson
topic: scenes-xscene
tags: [siege, deployment, boundary, crash, sp_battle_set]
sources: [DADG run 47 Skipton, v1.4 DefaultTeamDeploymentPlan decompiled]
updated: 2026-12-12
---

**The rule.** In a siege scene, the entity tagged `attacker_infantry` (child 11 of the `sp_battle_set` prefab, `sp_attacker_infantry`) must lie inside the convex hull of the attacker `deployment_castle_boundary` points. Keep a margin of a few metres. Keep the other initial attacker spawn children (8-11: archer, cavalry, horse archer, infantry) inside as well.

**What happens otherwise.**
1. `DefaultTeamDeploymentPlan` takes its deployment frame from `FindWeakEntityWithTag("attacker_infantry")`.
2. When a spawned agent's formation position falls outside the hull, `ProjectPositionToDeploymentBoundaries` calls `GetPathDeploymentBoundaryIntersection` from that frame.
3. `IsPositionInsideDeploymentBoundaries(frame)` finds no containing boundary, so the polygon is null.
4. `MBMath.IntersectRayWithPolygon(..., null, ...)` throws a NullReferenceException on the main thread, in `Mission.SpawnTroop` → `Agent.Build` during `SiegeDeploymentMissionController.OnSetupTeamsOfSide`.

No mod frame is on the stack. Under a debugger, Rider shows the throw as a pause with reason "step" at `MBMath.cs`, and the game looks frozen. Without a debugger, the game dies without a dump.

**Evidence.** DADG moved Skipton's attacker boundary points to keep the deployment edge 40 m from the ladders. That left `sp_attacker_infantry` (474.9, 390.4) 3 m outside the hull. The crash's ray origin was exactly that point. Moving the four initial attacker spawn points about 30 m inside fixed it. (DADG later restored the zone to its old ground with a 20 m ladder clearance; the spawns are still 5 m inside it.)

**How to apply.** After any edit to `attacker_boundry` points or `sp_battle_set` transforms, compute each attacker child's world position (prefab transform plus the `_index_` child's local offset, rotated by the prefab's yaw) and test it against the hull. Reinforcement children 0-3 are outside the hull in some vanilla-derived scenes without crashing; only the initial ones are proven to matter.

When you move boundary points, re-check the `attacker_archer_position` markers too: [[siege-archer-position-inside-deployment-boundary]].

Related: [[siege-scene-hard-requirements]] [[vanilla-siege-scene-norms]] [[xscene-prefab-instances-store-overrides-only]]
