---
name: path-distance-start-from-agent-not-median
description: Scene.GetPathDistanceBetweenPositions fails from a formation median that lies off the navmesh; start from a real agent's GetWorldPosition and probe several target points, because a single point can sit on a no-path patch
type: lesson
topic: missions-battles
tags: [navmesh, pathfinding, formation, siege, worldposition]
sources: [DADG siege playtests runs 9-11 (Eilan Donan inner gate) 2026-12-08]
updated: 2026-12-08
---

# Path queries: start from an agent, probe several points

`Scene.GetPathDistanceBetweenPositions(ref WorldPosition from, ref WorldPosition to, radius, out distance)` returns false when either end does not resolve to a reachable navmesh face.
- **Medians can lie off the navmesh.** `Formation.CachedMedianPosition` is a statistic, not a place. At Eilan Donan both formation medians lay off the navmesh, so every path from them failed, and a "can this formation reach X" rule answered no for 260 s.
- **Start from a soldier.** Use the formation's unit nearest the target (`ApplyActionOnEachUnit`), then `agent.GetWorldPosition()`.
- **Probe more than one point.** A single target point can fall on a patch with no path to it. Eilan's point 4 m outside the inner gate did, while the points 2 m and 10 m out were reachable. Probe several points (2/6/10 m along the gate axis) and take the minimum.
- **Ration the calls.** Path queries are costly, so refresh them every 2 s or so, not every tick.
- **Reachability is a better test than shape.** "Breach lane, can reach the gate's outer side, cannot reach its inner side" was right at Framlingham and Eilan, where geometric court tests failed: one counted ladder feet as a court, and another rejected rubble.

Related: [[agent-scripted-position-steering]], [[siege-assault-walls-vanilla-behaviour]]
