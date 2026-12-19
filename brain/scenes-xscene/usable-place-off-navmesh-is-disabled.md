---
name: usable-place-off-navmesh-is-disabled
description: MissionAgentHandler deactivates every tagged UsablePlace or Chair standing point that is not over a navmesh face, so spawn tags and sit points placed on furniture silently fail
type: lesson
topic: scenes-xscene
tags: [usable-place, animation-point, spawn-point, navmesh, mission-agent-handler, sit]
sources: [SandBox MissionAgentHandler.DisableUnavailableWaypoints / RemoveDeactivatedUsablePlacesFromList (1.5.7), UsableMachine.IDetachment.AddAgent (1.5.7), DADG prison break playtests 2026-12-13]
updated: 2026-12-13
---

At load, `MissionAgentHandler.GetAllProps` calls `DisableUnavailableWaypoints`. That runs on every `UsableMachine` that carries a
tag, so it lands in `_usablePoints`. For a `UsablePlace` or `Chair`, each standing point whose origin has no navmesh face
under it (`Scene.GetNavMeshFaceIndex(origin, true)`) is set `IsDeactivated`. `RemoveDeactivatedUsablePlacesFromList`
then drops the machine from every tag list. Nothing is logged in a release build.

What you see:
- **Spawn falls back.** A `LocationCharacter` whose `SpecialTargetTag` names that point spawns on the next tag in
  `SpawnWanderingAgent`'s chain (`npc_common_limited`, then `npc_common`, then any point). It quietly takes a spot
  meant for someone else.
- **The point is refused.** `UsableMachine.IsStandingPointAvailableForAgent` is false, so
  `AgentNavigator.SetTarget(machine)` does nothing and the agent never uses it.

So a sit point on a bench or chair needs navmesh under the seat. Vanilla chairs work because the navmesh runs under
them. If the scene's navmesh was cut around the furniture, append a face under the seat (see
[[nmg8-nmg9-scene-navmesh-format]] and [[navmesh-surgery-rules-for-existing-meshes]]), or put the point on the navmesh. A point that is not tagged is not checked,
but nothing can spawn on it either.

Evidence: a DADG prisoner seat at a bench 0.7 m past the navmesh edge logged "available False, taken as target False".
The prisoner spawned on the first `npc_common_limited` guard post. Appending one quad face under the bench fixed the
lookup.

A second trap on the same path: `AgentNavigator.SetTarget(usableMachine)` calls `IDetachment.AddAgent`, which reads
`agent.Team.Side` and throws `NullReferenceException` for an agent with no team (a team-less prisoner or bystander). For
such an agent standing on the point, call `agent.UseGameObject(standingPoint)` directly; `StopUsingGameObject` and the
point's `OnUse`/`OnUseStopped` do not read the team.

Where to put a sit point: on the floor in front of the seat, not on it. Vanilla bench front points
(`vlandia_bench_a`/`_b` `chair_sit_position_front_*`) sit 0.53 m in front of the bench centre, with `act_sit_down_from_front`,
`act_sit_1` and `act_stand_up_to_front`. The sit animation moves the pelvis back onto the seat. A point on the seat
itself puts the agent's root on the furniture's collision. DADG logged z 0.877 on a bench whose floor is 0.40, whatever
height the point or navmesh had, and the agent sat in the air.

Related: [[ai-barrier-use-stock-prefab]]
