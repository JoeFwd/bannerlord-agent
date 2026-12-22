---
name: siege-archer-position-inside-deployment-boundary
description: An attacker_archer_position outside the attacker deployment hull CAN make the AI archer formation flip its facing every tick in deployment (seen at DADG Lancaster), but vanilla puts most posts outside the hull, so position alone is no defect
type: lesson
topic: scenes-xscene
tags: [siege, deployment, boundary, archers, formation, facing, teleport]
sources: [DADG Lancaster siege 2026-12-21 (Rider live eval, two zone shapes), v1.5.7 BehaviorSparseSkirmish / FacingOrder / Agent.CanTeleport / DefaultMissionDeploymentPlan decompiled]
updated: 2026-12-21
---

**The finding.** An `attacker_archer_position` (Native prefab, tag `archer_position_attacker`) outside the attacker deployment hull *can* make the AI archer formation shuffle in deployment. That happened at DADG Lancaster. It is not a scene-design rule, though. In 73 vanilla siege scenes, 193 of 233 attacker archer posts lie outside the hull, a median of 32 m outside. Posts are battle positions, placed forward of where troops deploy, near the walls. A check for "post outside the hull" or "less than 15 m inside" fires on 72 of the 73 vanilla scenes, so it was dropped from the siege audit (2026-12-21). Moving a post inward also pulls the archers back from the walls for the whole battle.

**The mechanism seen.** In deployment, the AI archer formation shuffles: all its men jump up to about 45 m every tick. These are the steps:
1. `BehaviorSparseSkirmish` orders `MovementOrderMove(archerPosition)`. The stock prefab has no `TacticalPosition` script, so the facing is `FacingOrder.LookAtEnemy`. Scatter + Wider spreads 84 archers over about 96 m.
2. An order point outside the hull is projected onto it along the path from the deployment frame (the `attacker_infantry` spawn): `ProjectPositionToDeploymentBoundaries`. Slots outside the hull are not available (`IsFormationUnitPositionAvailable`), so the native placement puts those men elsewhere, toward the rear.
3. `LookAtEnemy` aims from `f.CurrentPosition` (the men's average) to `WeightedAverageEnemyPosition`. It re-snaps once the angle exceeds `10° × clamp(n/enemies, 1/3, 3) × clamp(dist/n, 1/3, 3)`, which was only 3.3° here.
4. While `Mission.IsTeleportingAgents` is set during deployment, a new facing re-lays every slot and teleports every man (`Agent.CanTeleport` is true for Move orders). The displaced men move the average, so each facing points to the other one: a two-state loop.

**Evidence (Lancaster, live).**
- *Marker 9 m outside the hull.* Facing alternated each tick between (-0.56, 0.83) and (-0.79, 0.62), and the average between (351, 261) and (332, 242). In the second facing, 77 of 84 slots were outside the hull.
- *Marker 20-30 m inside.* Facing settled within 3 ticks and 0 of 270 agents moved.
- *Marker 16.1 m inside a larger hull.* Facing settled in 2 ticks. 10 slots still clipped at one end, but the line held still.

Clipping a few slots at one end is harmless. The loop needs a large, facing-dependent share of slots outside the hull. That depends on the hull shape, the projection from the spawn and the enemy direction, not on the post's depth alone; why most vanilla scenes don't loop is unexplained. An offline model that clamps the outside slots onto the boundary does not reproduce the loop, because the native code re-places those men. Test live.

**How to apply.**
- *Diagnosing.* If a formation flickers or shuffles in deployment, diff agent positions between two ticks. Then compare `Formation.Direction` across ticks, and test the unit slots with `Mission.DeploymentPlan.IsPositionInsideDeploymentBoundaries`.
- *Fixing.* Fix only the scene where it is seen: move that post inside, or reshape the hull, then test live.
- *Testing a fix live.* `DeploymentPlan.GetDeploymentBoundaries(team)[i].points` is a mutable `MBList<Vec2>`. Replace its contents, then move the post entity and re-invoke `BehaviorSparseSkirmish.SetArcherPosition` by reflection.
- *What not to do.* Don't move posts across scenes on a depth rule.

Related: [[siege-attacker-spawn-inside-deployment-boundary]] [[vanilla-siege-scene-norms]] [[siege-scene-hard-requirements]]
