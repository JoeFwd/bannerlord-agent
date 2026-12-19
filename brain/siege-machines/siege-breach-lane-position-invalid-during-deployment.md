---
name: siege-breach-lane-position-invalid-during-deployment
description: A breach SiegeLane's GetCurrentAttackerPosition() returns DefenderOrigin, a WorldPosition not yet set up when the team AI first ticks at deployment end; GetNavMeshVec3() on it kills the game with an AccessViolation in WorldPositionValidateZ - wait for Mission.IsDeploymentFinished and use AsVec2
type: lesson
topic: siege-machines
tags: [siege, siegelane, breach, worldposition, accessviolation, deployment, team-ai]
sources: [decompiled 1.5.7 SiegeLane.GetCurrentAttackerPosition / DetermineOrigins / WorldPosition, DADG siege playtest run 29 2026-12-08]
updated: 2026-12-08
---

# A breach lane's position is not valid during deployment

`SiegeLane.GetCurrentAttackerPosition()` returns `DefenderOrigin` for a breach lane (`IsBreach`). `DetermineOrigins()` fills it from the breached `WallSegment.MiddleFrame`. When the siege starts with a wall already at 0, the team AI ticks once from `SiegeDeploymentHandler.AutoDeployTeamUsingTeamAI` (Ready click, mission t 0) before that position is usable.

- `WorldPosition.GetNavMeshVec3()` calls `GetNavMeshZ()` -> `ValidateZ()` -> the native `WorldPositionValidateZ`, which reads the bad scene/navmesh pointer: `System.AccessViolationException`, the game dies (a managed AV - Rider breaks on it; resuming exits the process).
- Seen at Eilan Donan with both walls at 0: a tactic's `TickOccasionally` topping up formations across lanes read the breach lane's position.

Fix:
- Skip lane work until `Mission.Current.IsDeploymentFinished`.
- For distances use `WorldPosition.AsVec2`, which is a plain field read (`_position.AsVec2`); only call `GetNavMeshVec3()` / `GetGroundVec3()` on positions you know are valid.

Related: [[siege-assault-walls-vanilla-behaviour]], [[siege-lane-formation-split-locks-once-inside]]
