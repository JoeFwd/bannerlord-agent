---
name: ai-couches-only-with-widegrip
description: AI riders (almost) never couch a lance whose polearm:couch weapon description lacks the WideGrip flag; vanilla TwoHandedPolearm_Couchable has MeleeWeapon + WideGrip, and copying both made AI couching routine
type: lesson
topic: crafting-items
tags: [lance, couch, couched-lance, widegrip, weapon_descriptions, cavalry, ai]
sources: [DADG cavalry playtests runs 7-8 (2026-12-19, Bannerlord 1.4.8), Native weapon_descriptions.xml TwoHandedPolearm_Couchable]
updated: 2026-12-19
---

# AI couches a lance only when its couch usage has WideGrip

A mod's couch weapon description must carry the `WideGrip` weapon flag, as vanilla's `TwoHandedPolearm_Couchable` does (`MeleeWeapon` + `WideGrip`, `item_usage_features="polearm:couch"`). Without it, lances still get the couch usage and a player can couch them, but AI riders almost never do. The AI couch decision is native, so no C# shows this; the evidence is behavioural.

Evidence (2026-12-19, same fixture: 64 AI riders against 136 infantry on an open field):

| Run | Couch description flags | Couched hits | Couched damage (mean) | Couched kills |
|---|---|---|---|---|
| Run 7 | MeleeWeapon only | 0 | - | - |
| Run 8 | MeleeWeapon + WideGrip | 31 | 253.7 | 30 |

Plain lance thrusts on the same riders averaged 37–60 damage.

In the readable C#, `WideGrip` only touches thrust knockback (`CanWeaponKnockback`), weapon steadiness and inaccuracy, and infantry long-spear rearing of horses. None of those explains the change, so the flag is read by native AI too.

`MeleeWeapon` + `WideGrip` without `NotUsableWithOneHand` charges the crafted inertia penalty ([[crafted-weapon-stats-driven-by-weaponflags]]). Vanilla's couch usage has that same combination, and couched damage comes from horse speed, not the usage's own thrust speed.

Related: [[crafted-weapon-stats-driven-by-weaponflags]], [[horse-nighttime-speed-penalty]]
