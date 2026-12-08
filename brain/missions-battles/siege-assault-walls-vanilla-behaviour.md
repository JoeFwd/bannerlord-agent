---
name: siege-assault-walls-vanilla-behaviour
description: How vanilla BehaviorAssaultWalls drives a siege lane formation (ClimbWall to the wall middle, TakeControl only once the lane is undefended, MoveToGate opens the OUTER gate), why rear ranks idle at the ladder feet, why nobody attacks an inner gate from the court, and how FormationAI picks between behaviours
type: reference
topic: missions-battles
tags: [siege, formation-ai, behavior, ladder, gate, tactic]
sources: [decompiled 1.4.8 BehaviorAssaultWalls / SiegeLane / FormationAI, DADG siege playtests runs 8-14 2026-12-07/08]
updated: 2026-12-08
---

# Vanilla siege assault behaviour (BehaviorAssaultWalls)

A lane formation's `BehaviorAssaultWalls` runs a small state machine.
- **ClimbWall:** `MovementOrderMove(wallSegment.MiddleFrame.Origin)`. The wall segment is `primarySiegeWeapon.TargetCastlePosition as WallSegment`. The formation is in Line, facing `-MiddleFrame.Rotation.f` (into the castle).
  - The front sits on the wall walk and the rear ranks trail back out over the wall. Their slots land on the ground at the ladder feet, so those men are "in position" and never climb.
  - The men who do climb stop in their slots at the ladder tops.
  - Measured at Brough with 780 attackers: 8-17 idle at each foot, about one climb per 5 s.
- **TakeControl:** `MovementOrderChargeToTarget(CachedClosestEnemyFormation)`. It starts only when the lane `IsUnderAttack && !IsDefended`, or when the median is within the formation's depth of MiddleFrame.
- **MoveToGate:** moves to `OuterGate.MiddleFrame` and opens the **outer** gate from inside.
- **AttackEntity:** only the gate lane attacks a gate: the outer gate while it is shut, else the inner gate.

Consequences:
- **Breach formations ignore the inner gate.** A breach formation never attacks an inner gate. If the breach leads only to an outer ward (a court with a shut inner gate), it stands there. A mod must add a behaviour for this.
- **The undefended threshold.** `SiegeLane.IsDefended()` is `LaneDefenderCount >= 15`. A melee on the wall walk crosses that line back and forth, so any rule keyed on it needs a hold time (about 10 s) or it flaps.
- **How FormationAI chooses.**
  - Each behaviour's score is `GetAIWeight() * WeightFactor`.
  - The active behaviour gets a x1.2-2 preserve bonus, and keeps the lead for 10 s after it activates (`PreserveExpireTime`).
  - `BehaviorCharge` can reach about 2 when enemies are massed nearby, so a custom behaviour that must win needs a weight well above 2.
  - `TacticBreachWalls` sets the factors per lane; re-assert yours after the tactic does.
- **Side reassignment.** Vanilla moves formations between lane sides (`Formation.AI.Side`) as the siege changes. After the outer gate opens, one formation flipped between Right and Middle every 9 s. Anything keyed on the side flips with it.
- **Behaviour cancellation.** `FormationAI.ActiveBehavior`'s setter calls `OnBehaviorCanceled()` on the old behaviour. Undo per-agent state there, such as scripted positions.

Related: [[siege-ladder-geometry-and-throughput]], [[agent-scripted-position-steering]], [[path-distance-start-from-agent-not-median]]
