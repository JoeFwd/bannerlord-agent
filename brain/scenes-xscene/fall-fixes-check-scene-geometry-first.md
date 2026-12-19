---
name: fall-fixes-check-scene-geometry-first
description: Before placing a barrier, blocker or navmesh change for falling agents, classify the spot from the scene's own geometry. A navmesh border edge can be a wall, an interior edge is a walkway (often a doorway), a visual floor can hide a collision hole, and a navmesh edge does not hold a pushed body
type: lesson
topic: scenes-xscene
tags: [falls, barrier, navmesh, doorway, collision, siege, placement, ladder]
sources: [DADG Framlingham siege runs 102-107, 2026-12-17]
updated: 2026-12-17
---

# Fall fixes: check the scene geometry first

Log coordinates and navmesh edges are not enough to place a fall fix. Classify the spot from the scene's own geometry first, then place the fix, then look at it before testing.

1. **Find where the agent left the floor.** That is the last walking trace sample before the z drop, not the landing point. A fall logger that samples once a second can record its "from" point mid-air.
2. **Classify every navmesh edge the fix would follow or cross.**
   - **Interior edge (used by two faces):** a walkway between faces. A blocker on or across it closes a route. A doorway through a wall is usually one short face, and both of its ends are interior edges. A blocker on either end shuts the door.
   - **Border edge (used by one face):** a wall, a step or a drop. Cast down through the collision just outside it, using the upward-facing triangles of the `bo_` shapes. Floor within about 1 m means a wall or a step; no floor means a drop. Only a drop needs a fall fix.
   - A straight run of border edges with one interior edge in the middle is a wall with a door, not a ledge with a gap.
3. **Compare the collision with the visual mesh.** A drawn floor can sit over a hole in the collision. The editor view then shows a shallow notch, while an agent falls straight through it.
4. **Look at the fix before testing.** Frame each new entity by name in the editor (scene tree search, then double-click), or render a top-down plot of the new entities over the navmesh and the collision. No blocker may span a doorway, a stair or a ladder exit.
5. **A navmesh edge does not hold bodies.** Taking the navmesh off a collision hole moves the paths, not the bodies. Crowd pushing carries agents 0.1 m or more past a navmesh edge. A hole in walkable collision needs a collision fix. AI barriers and navmesh edits only steer the AI.
6. **Measure flow past the blocker, not up to it.** A crossings count that stops at the face in front of a blocker hides a closed door.

## Evidence

- **A barrier across a doorway:** a 1.2 m "gap" between two barrier panels, read from navmesh border edges and one fall point, was the inner end of a door face through a tower wall. The panel that closed the "gap" shut the doorway from the ladder top into the tower for five test runs. The playtester counted 25–31 men a battle "crossing into the roof route", but that count stopped at the door face, so it never showed the blocked door.
- **A hidden hole:** at the door's outer corner, the visible surface sits 1.5 m below the walk, but the collision floor is 5.4 m below. That slot dropped 20–37 attackers a battle.
- **A navmesh edit alone made it worse:** moving the navmesh off the slot, with no panel there, raised the drops from 20 to 37 a battle, because crowds pushed men past the new edge.

Related: [[ai-barrier-use-stock-prefab]], [[siege-ladder-geometry-and-throughput]]
