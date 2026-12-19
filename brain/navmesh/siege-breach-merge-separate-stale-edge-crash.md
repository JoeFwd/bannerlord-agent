---
name: siege-breach-merge-separate-stale-edge-crash
description: A breached WallSegment's MergeFacesWithId/SeparateFacesWithId can leave an ENABLED navmesh face with a stale (faceB=null) or self-looping edge when rubble faces share edges with the properGround group; the path finder then AVs (1.5.7 TaleWorlds.Native +0x503e90/+0x5009ee) when a path's GOAL lies on that face.
type: lesson
topic: navmesh
tags: [navmesh, siege, wallsegment, breach, native-crash, access-violation, pathfinding]
sources: [DADG crash dumps 34232/42084/32528/12192 2026-12-08/09 (cdb + capstone disassembly of TaleWorlds.Native.dll 1.5.7), offline replay simwall.py/scanall.py over 84 vanilla + 23 DADG siege scenes]
updated: 2026-12-08
---

# Breach Merge/Separate can leave a broken navmesh face that crashes the path finder

**Rule.** `WallSegment.OnChooseUsedWallSegment(isBroken: true)` runs, per side:
`SeparateFacesWithId(properGround, underDebris)` (when both ids > 0), then
`SetAbilityOfFacesWithId(overDebris, true)` and `MergeFacesWithId(overDebris, properGround, 0|1)`
(when properGround > 0). These native calls edit edge face slots at runtime. If the scene's rubble
faces share edges directly with the properGround group (unlike vanilla), they can leave a face that is
ENABLED but lists an edge whose faceA is a neighbour and faceB is null, or an edge whose two slots
both point at the face (a self-loop). The navmesh file itself is clean; the damage exists only at runtime.

**Crash.** The 1.5.7 path query 0x501110 takes a direct shortcut when start face == goal face. When they
differ it runs the A* 0x503ac0(start, goal). At 0x5043f6 that function calls ITSELF with
face = goal = goal face and a zero flag. In that mode it walks the goal face's edges with no "edge has
2 faces" check, takes `faceB` of the stale edge (null) and reads `faceB->flags(+0x138)`: AV at
`TaleWorlds.Native.dll+0x503e90` (or the sibling `+0x5009ee` in 0x5006b0; 16 template copies) on a worker
thread, stack `agent path recalc (0x6b1370) -> scene path finder (0x6c3270) -> 0x4dd650 -> 0x501110 ->
0x503ac0 -> 0x503ac0` (verified in dump 12192: frame 01 returns to +0x5043fb, right after the self-call). So the trigger is a path whose GOAL lies on the broken face while the agent starts
elsewhere. An agent standing on the broken face with a goal on the same face never reaches it.
Scripted single-agent goals did not trigger it in game; the mass re-path after a gate falls (hundreds
of Charge goals around the breach) did, about 6 min into the assault.

**Runtime face set.** A siege mission loads only the navmesh faces whose g5 mask contains the scene's
declared `siege` bit (read `<level name="siege" mask=".."/>` per scene: 4 in some scenes, 2 in others), in
file order, then appends prefab faces (ids 1000000+). Runtime face indices therefore differ from file
indices; an offline replay must drop the non-siege faces first (their edges become border edges).
Hard-coding one bit for every scene gave false "clean" results.

**Native behaviour (reverse engineered, 1.5.7).**
- `SeparateFacesWithId(g0,g1)` = 0x400df0: takes the FIRST face of each group. For each face across a
  shared edge of the first g0 face that also touches the first g1 face, it disables that face and
  removes it from those edges (faceA=faceB, faceB=0, count--), but never edits that face's own edge list.
- `MergeFacesWithId(g0,g1,new)` = 0x4010b0: runs the Separate core, then re-enables any DISABLED face with
  one border edge whose faceA is the first g0 face and one whose faceA is the first g1 face, binding only
  those two edges. Every other edge the Separate step cut stays stale on a now-enabled face. If no such
  face exists it takes a geometric fallback (face split, "NAV_MESH: edge add"), which vanilla uses.
- `SetAbilityOfFacesWithId` (0x4027d0) only flips face/vertex flags; it never breaks topology.

**Vanilla shape.** Over-debris groups are ~3 faces and touch only the overDebrisGeneric group; ground
joins rubble only through Merge's geometric path. 0 of 485 vanilla breach walls use properGround = -1,
and replaying the ops on 84 vanilla scenes leaves 0 enabled stale faces.

**Fixes.**
- Where the scene navmesh already joins ground and rubble statically, set both
  `_properGroundOutsideNavmeshID` and `_properGroundInsideNavmeshID` to -1 on that WallSegment: the
  `> 0` guards skip Separate and Merge, `SetAbility` still opens the rubble and closes the wall. Check
  first that ground -> rubble -> ground is walkable on the file topology with under-debris/onSolidWall
  groups disabled; otherwise the breach becomes unwalkable.
- Otherwise reshape the rubble groups to the vanilla layout so Merge takes its geometric path.
- Audit: replay each breached WallSegment's op sequence over the navmesh offline and flag enabled faces
  with an edge that does not reference them, plus self-loops (the replay does not model the geometric
  fallback).

**Side facts.** The "inside" test is `GetCurrentNavigationFaceId() % 10 == 1`; without Merge's relabel an
outside over-debris group such as 371/271 also reads as inside. Corpses and ragdolls do not touch navmesh
edges; only live agents' path recalculation hits this.

Related: [[siege-dynamic-navmesh-id-convention]], [[navmesh-surgery-rules-for-existing-meshes]], [[dadg-breach-navmesh-crash-2026-12]]
