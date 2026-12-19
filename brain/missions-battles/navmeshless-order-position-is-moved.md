---
name: navmeshless-order-position-is-moved
description: MovementOrder.GetPosition swaps an order position that has no navmesh face, or lies outside the mission boundary, for Mission.GetAlternatePositionForNavmeshlessOrOutOfBoundsPosition near the formation, so a formation sent far away silently stops short; check IsPositionInsideBoundaries AND WorldPosition.GetNavMesh() != 0
type: lesson
topic: missions-battles
tags: [movementorder, navmesh, worldposition, boundary, formation, ai]
sources: [vanilla 1.4.8 MovementOrder.cs lines 463-472 and 589-591, DADG cavalry playtests runs 8-9 (2026-12-19)]
updated: 2026-12-19
---

# A navmeshless order position is moved, and the formation stops short

`MovementOrder.GetPosition` replaces an order position that is off the navmesh (`GetNavMeshMT() == UIntPtr.Zero`) or outside the mission boundary. The replacement comes from `Mission.GetAlternatePositionForNavmeshlessOrOutOfBoundsPosition`, searched along the direction from the formation. It also sets the active behaviour's `NavmeshlessTargetPositionPenalty`.

That alternate can be far closer than the position you asked for. The formation then halts there without an error. Checking `Mission.IsPositionInsideBoundaries` alone is not enough: open ground near a scene's edge is often inside the boundary but has no navmesh.

To check a computed position, copy a `WorldPosition` that is on the navmesh (for example a formation's `CachedMedianPosition`). Call `SetVec2(point)` on the copy, then require `GetNavMesh() != UIntPtr.Zero` as well as `IsPositionInsideBoundaries(point)`.

Evidence (2026-12-19): an AI cavalry ride-out ordered to a point 150 m from its target, inside the boundary, stopped dead about 90 m out. Every mount's speed limit went to -1, as on arrival. With the navmesh check added, all ride-outs reached 95-101 m.

Related: [[formation-speed-cap-makes-cavalry-trot]], [[cavalry-tactical-charge-never-reforms]]
