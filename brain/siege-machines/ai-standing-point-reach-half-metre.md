---
name: ai-standing-point-reach-half-metre
description: A walking AI agent can only use a standing point from within 0.5 m (1 m running) and 1 m of its height, so a point against a collider or past a navmesh edge is never seated and its mover holds it forever
type: lesson
topic: siege-machines
tags: [standingpoint, interaction-distance, canreachanduseobject, hasaimovingto, siege, artillery]
sources: [vanilla 1.5.7 Agent.cs GetInteractionDistanceToUsable / CanReachObjectFromPosition, UsableMachineAIBase.OnTick, DADG siege run 101 RR5-RR21]
updated: 2026-12-15
---

# AI standing-point reach is half a metre

Vanilla seats a man walking to a standing point only in `UsableMachineAIBase.OnTick`, and only when `Agent.CanReachAndUseObject(point, distSq)` holds. `distSq` is measured from the point's user-frame origin (ground) to the agent. `GetInteractionDistanceToUsable` gives an AI agent **0.5 m** in walk mode on land, 1 m otherwise (players get 2 m or `CustomPlayerInteractionDistance`). `CanReachObjectFromPosition` also requires `|InteractionEntity.z - agent.z| <= 2 x` that distance, i.e. 1 m of height.

So a point the agent cannot physically get within 0.5 m of is never used:
- a point against a collider (an ammo point 1.2 m in front of a cannonball pile left its carrier 0.6 m short);
- a point just past a navmesh edge.

The mover keeps `HasAIMovingTo`, so nobody else is sent: one such point takes a machine out of the battle for good.

**Fix shape:** in the machine's tick, when a point's `MovingAgent` has stood within about 1.5 m in xy and 1 m in height for about 2 s, call `mover.UseGameObject(point)` and clear the point's `DisableScriptedFrameFlags`, guarded by `!point.IsDisabled && !point.HasUser && !mover.IsPaused && !mover.IsUsingGameObject && mover.CanUseObject(point)`. This restored stuck siege guns in DADG.

**What it does not fix:** a mover standing on another level under his point. A user frame that resolves to the right platform face can still lead a walker up a stair whose navmesh ramp no longer matches the stair mesh (a tower prefab scaled unevenly). That one is a scene fix. Releasing the man does not help: the crew draft takes the nearest man, which is him again.

Related: [[weapon-requirement-standingpoint-hasaimovingto-latch]], [[artillery-detachment-weight-gated-on-ammo-point]], [[detachment-churn-on-long-paths]].
