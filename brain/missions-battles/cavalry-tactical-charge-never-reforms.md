---
name: cavalry-tactical-charge-never-reforms
description: From 1.3.15 BehaviorTacticalCharge returns ChargeToTarget for cavalry before its charge-past/reform state machine, which is dead code for cavalry - but native ChargeToTarget already rides the formation through and back (~25-30 s period), so this is not why cavalry bogs down
type: lesson
topic: missions-battles
tags: [cavalry, formation-ai, behavior, charge, tactics]
sources: [BehaviorTacticalCharge.cs 1.4.8 lines 149-153, 1.3.15 line 149, 1.2.12 and 1.3.1 (no early return), DADG field-battle playtest 2026-12-19 on dadg_field_02]
updated: 2026-12-19
---

# Cavalry tactical charge skips its reform cycle, but still rides through (1.3.15+)

## What the code does

`BehaviorTacticalCharge.CalculateCurrentOrder` starts with an early return for cavalry and horse archers. It sets `MovementOrder.MovementOrderChargeToTarget(closest enemy formation)` and returns.

The Charging → ChargingPast → Reforming state machine only runs after that return, so for cavalry it is dead code. That machine has a 5 s charge-past timer, a 2 s reform timer and a 20–50 m stop distance. 1.2.12 and 1.3.1 had no early return.

## Why that does not leave cavalry stuck

Native `ChargeToTarget` already does the pass-through. In a 1.4.8 field battle (71 riders against 265 infantry, `TacticFrontalCavalryCharge`, the behaviour active), the distance from the formation's average position to the target's median kept swinging from 0.5 m to 50 m and back on a 25–30 s period. The formation's speed ratio dropped lowest (about 0.1) at the far turn, not in contact. So re-adding a formation-level charge-past cycle changes nothing.

Rider-level evidence of bogging down looks different. In that battle there were 1,028 horse-bump "charge" hits averaging 1.9 damage, and lances were used only as one-handed thrusts. That points at individual riders and lance couching, not at the formation order.

## Related facts

- **Getting a behaviour weighted in place of vanilla's.** `FormationAI.SetBehaviorWeight<T>` and `GetBehavior<T>` take the first behaviour in the list that `is T`. `TeamAIGeneral.OnUnitAddedToFormationForTheFirstTime` adds its set only when the formation has no `BehaviorCharge`. So a subclass added in `AfterStart`, before any agent spawns, ends up first in the list and is the one that gets weighted. Verified live: 20 formations, 0 skipped.
- **Low-Tactics sides never use it.** A side whose best Tactics skill is under 20 (bandits, villagers, weak lords) only gets `TacticCharge`. That weights `BehaviorCharge` at 10000, so `BehaviorTacticalCharge` is never active for them.

Related: [[horse-nighttime-speed-penalty]], [[agent-apply-damage-model-decorator]]
