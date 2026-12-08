---
name: agent-scripted-position-steering
description: Steer individual agents of an AI formation with Agent.SetScriptedPosition while they stay attached (vanilla ClimbingMachineDetachment does the same); release with DisableScriptedMovement; skip machine users; why a formation-level charge or move cannot keep men on their own route
type: howto
topic: missions-battles
tags: [agent, formation, scripted-movement, siege, ladder, ai]
sources: [decompiled 1.4.8 Agent.SetScriptedPosition / ClimbingMachineDetachment, DADG siege playtests runs 10-14 2026-12-08]
updated: 2026-12-08
---

# Per-agent steering with scripted positions

Formation orders cannot pick each man's route.
- **A charge** (`MovementOrderCharge` or `ChargeToTarget`) lets every agent path to his own enemy by the cheapest route. At Brough the left ladder formation walked 30 m over to the right ladders, and 570 men queued at two ladders while two stood empty.
- **A Move with an unreachable order position** sends agents to whatever reachable point the engine finds nearest. That can be the wall top, or the ground outside the wall.

`Agent.SetScriptedPosition(ref WorldPosition, addHumanLikeDelay: false)` overrides the formation order for one agent while he stays a formation unit. Flag `None` lets him still fight on the way; `NoAttack = 2` stops that.
- `Agent.DisableScriptedMovement()` hands him back to the formation order.
- Vanilla `ClimbingMachineDetachment.TickClimbingMachines` uses exactly this pattern.

Rules that worked:
- **Change it only on change.** Call SetScriptedPosition when an agent's target changes, not every tick. Keep a dictionary from agent to target.
- **Skip machine users.** Leave agents with `IsDetachedFromFormation`, `IsUsingGameObject` or `AIMoveToGameObjectIsEnabled()` alone: they are raising a ladder or crewing a machine.
- **Release on every way out.**
  - when the agent dies (`!IsActive()`);
  - when he leaves the formation (`agent.Formation != formation`);
  - when the behaviour stops, and in `OnBehaviorCanceled()`.
  
  A scripted position left set keeps a man walking to it after his formation has moved on.
- **Make release permanent once the goal is reached** (for example "over the wall"). Re-pinning a man the charge walks back out creates a back-and-forth at the goal.
- **Make targets reachable.** Use a `WorldPosition` at the right height: wall-walk height for a wall-top target, and the ground height (`Scene.GetGroundHeightAtPosition`) for places outside. Check a path with `Scene.GetPathDistanceBetweenPositions` from a real agent (see [[path-distance-start-from-agent-not-median]]).

Related: [[siege-ladder-geometry-and-throughput]], [[siege-assault-walls-vanilla-behaviour]]
