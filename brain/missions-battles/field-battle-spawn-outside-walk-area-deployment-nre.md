---
name: field-battle-spawn-outside-walk-area-deployment-nre
description: Battle-set spawn entities outside the walk_area give a degenerate deployment zone, and the first agent spawn NREs in MBMath.IntersectRayWithPolygon via DefaultTeamDeploymentPlan.GetPathDeploymentBoundaryIntersection
type: lesson
topic: missions-battles
tags: [deployment, field-battle, walk-area, sp_battle_set, spawn, nre, scene]
sources: [Bannerlord 1.5.7 DefaultTeamDeploymentPlan.GetPathDeploymentBoundaryIntersection, DefaultMissionDeploymentPlan.ReadSpawnEntitiesFromScene, live Rider inspection 2026-11-29]
updated: 2026-11-29
---

In 1.5.7, if a field-battle scene's formation spawn entities lie outside the mission walk area (`Mission.Boundaries`, usually `walk_area`), the first agent spawn throws a `NullReferenceException` in `MBMath.IntersectRayWithPolygon`. The fix is data: move the spawn entities inside the walk area and onto the navmesh.

Mechanism:
- Spawn frames come from `spawn_path_00..31` scene paths if they exist. Otherwise `DefaultMissionDeploymentPlan.ReadSpawnEntitiesFromScene` looks up entities tagged `attacker_<class>` / `defender_<class>` (`attacker_infantry`, `attacker_ranged`, `attacker_cavalry`, `attacker_horsearcher`, and the same for defenders). Those tags come from the children of the `sp_battle_set` prefab (`sp_attacker_infantry` etc.), not from explicit `<tag>` entries in the xscene.
- `ComputeDeploymentZoneFromFormations` builds each team's zone from those frames, then clips it against the mission boundaries. Frames outside the walk area clip down to a degenerate polygon (seen: 3 nearly collinear points).
- On the first spawn, `Agent.Build` → `set_Formation` → `TrySetFormationFrame` → `DefaultMissionDeploymentPlan.ProjectPositionToDeploymentBoundaries` → `GetPathDeploymentBoundaryIntersection`. When no boundary contains the start point the result tuple is `(id:"", points:null)`. If the first navigation path point is also outside every boundary, the tuple stays null and `IntersectRayWithPolygon(..., null, ...)` dereferences it.

Diagnosis while paused on the exception:
- `Mission.Current.Boundaries` lists the walk-area polygon.
- `Mission.Current.Scene.FindEntityWithTag("attacker_infantry").GlobalPosition` (and the other classes, both sides) gives the marker positions.
- `Mission.Current.IsPositionInsideBoundaries(pos.AsVec2)` false for any marker confirms the cause.

To fix in the xscene, change the local `position` of the `sp_battle_set` children (the parent transform plus the child's rotation gives the world position). Put them inside the walk-area polygon on navmesh ground, with z near the terrain height. A scene shared by many settlements crashes for all of them.

Offline audit: the walk area is not stored as a named element in the xscene. It comes from the top-level `<game_entity prefab="border_soft">` transforms. Their order in the file is not polygon order: some scenes' file order self-intersects, so take the hull or an angle-sorted ring. Children that aren't overridden keep the prefab defaults from `Native/Prefabs/editor_spawnpoints.xml`, where indices 0-3 are attacker reinforcements, 4-7 defender reinforcements, 8-11 attacker main and 12-15 defender main. To get a world position, rotate the child's local position by the set's yaw and add the set's position.

Related: [[scene-minimum-entities-battle-scene]]
