---
name: tactical-charge-infantry-bracing-is-dead
description: BehaviorTacticalCharge's infantry Bracing state never takes effect (1.2.12 to 1.5.7); CheckAndChangeState writes _chargeState = Bracing but returns the old Charging result, and CalculateCurrentOrder writes Charging back the same tick, so AI infantry never halts to brace against a cavalry charge
type: lesson
topic: missions-battles
tags: [bracing, pike, spear, infantry, cavalry, behaviortacticalcharge, vanilla-bug, ai]
sources: [vanilla BehaviorTacticalCharge.cs 1.2.12 / 1.3.15 / 1.4.8 / 1.5.7 (CheckAndChangeState lines ~61-139, CalculateCurrentOrder ~141-246), DADG cavalry playtests 2026-12-19]
updated: 2026-12-19
---

# BehaviorTacticalCharge never lets infantry brace

`BehaviorTacticalCharge` has an infantry `Bracing` state that is meant to halt the line when cavalry rides at it. The state is dead code in every version checked (1.2.12, 1.3.15, 1.4.8, 1.5.7). The bug:
1. `CheckAndChangeState` opens with `ChargeState result = _chargeState;`.
2. In the `Charging` case, for an infantry formation facing an approaching cavalry formation (time to contact under about 6 s, heading dot product above 0.5), it assigns the **field**: `_chargeState = ChargeState.Bracing;`. It never sets `result`, so it returns `Charging`.
3. `CalculateCurrentOrder` runs `if (chargeState != _chargeState) { _chargeState = chargeState; ... }`. `Charging != Bracing`, so it writes `Charging` straight back.

The Bracing order (a Move to 5 m ahead, holding the line) is never issued. The `Bracing` case's own exit (`_chargeState = ChargeState.Charging`) is unreachable.

Evidence: DADG playtests of 64 AI riders against 120+ pikemen and spearmen logged 0 passive-attack (braced) hits by foot soldiers in 12 battles, against about 300 ordinary polearm hits per battle.

Low-tactics sides never run `BehaviorTacticalCharge` anyway: below Tactics 20 the team uses `TacticCharge` only (BehaviorCharge).

Native agents brace (passive usage) only while their line stands still. An agent can brace (`Agent.CanPerformBrace`) only if it:
- is on foot;
- carries no shield;
- has a weapon whose usage set has `RequiresNoMount | PassiveUsage`.

A working fix holds the infantry formation without any behaviour change:
1. When enemy cavalry is about 6 s out and heading straight at it, call `SetControlledByAI(false)`, then `MovementOrderStop` and `FacingOrderLookAtDirection` toward the riders.
2. When they ride off, give control back with `SetControlledByAI(true)`, but only if the Stop is still in place, so a player order wins.

Results, all against the same 136 pike and spear infantry:

| Setup | Braced hits | Horses rearing |
|---|---|---|
| No hold (12 battles) | 0 | 0 |
| Held once by hand | 51 | 28 |
| Held by the mission logic (one Hold per charge, 8-11 s each) | 111 | 48 |

With the mission-logic hold, AI riders lost 4 men, against 0-3 before.

Related: [[cavalry-tactical-charge-never-reforms]], [[formation-speed-cap-makes-cavalry-trot]]
