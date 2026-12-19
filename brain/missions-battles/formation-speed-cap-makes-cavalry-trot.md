---
name: formation-speed-cap-makes-cavalry-trot
description: HumanAIComponent.GetDesiredSpeedInFormation caps every rider ahead of its slot, even under a charge order, until the formation is within about 2x top speed in metres of the enemy, so AI cavalry charges at 8-10 m/s against a 14 m/s top speed; the only switch is global
type: lesson
topic: missions-battles
tags: [cavalry, charge, speed, formation, humanaicomponent, harmony, ai]
sources: [vanilla 1.4.8 HumanAIComponent.cs lines 551-654, DADG cavalry playtests runs 3-7 (2026-12-19)]
updated: 2026-12-19
---

# The formation speed cap makes AI cavalry charge at a trot

AI cavalry hits at a trot because of a speed cap that keeps the formation together. `HumanAIComponent.GetDesiredSpeedInFormation(isCharging)` returns a multiplier from 0.2 to 1 for any rider ahead of its slot. `GetFormationFrame` → `AdjustSpeedLimit` applies it to the mount, both under Move orders and under a Charge order.
- **Under a Charge order**, the cap lifts only when the formation is within `2 × topSpeed` metres of its closest enemy formation (`num2 > 4 × num²`). That is about 28 m for a 14 m/s horse, too late to reach a gallop.
- **The only off switch is global.** `HumanAIComponent.FormationSpeedAdjustmentEnabled` (also the console command `ai.formation_speed_adjustment_enabled`) turns the cap off for every formation on the field. No GameModel or event exposes it.

Evidence (64 AI riders against 136 infantry, top speed 14.3 m/s):

| Setup | Approach speed | Riders at top speed | Lance hit median |
|---|---|---|---|
| Cap on | ~7.5 m/s (limit 8-10.6) | 0 of 63 | 5.9 m/s |
| Cap off globally | 13.4 m/s | 51-53 of 63 | 7.4 m/s |

With the cap off, the riders still reached top speed together, so the formation kept its shape.

A targeted fix is a Harmony postfix on `GetDesiredSpeedInFormation`: return 1 when `isCharging` and the formation's `QuerySystem.IsCavalryFormationReadOnly` is true. It runs in the parallel agent update, so read only cached formation state, and read the protected `Agent` field through `___Agent`.

Related: [[cavalry-tactical-charge-never-reforms]], [[navmeshless-order-position-is-moved]]
