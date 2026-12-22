---
name: ai-attack-direction-and-thrust-tip-are-native
description: The AI's swing-vs-thrust choice and AttackCollisionData.ThrustTipHit are both decided in native code; managed code can only read them or scale the damage afterwards, and the tip zone is only the last ~10% of a spear
type: lesson
topic: missions-battles
tags: [combat, ai, thrust, swing, attack-direction, non-tip, polearm]
sources: [1.5.7 Agent.cs, AgentStatCalculateModel.cs SetAiRelatedProperties, Mission.cs, MissionCombatMechanicsHelper.cs ComputeBlowMagnitudeMelee, DADG siege logs 2026-12-13..19]
updated: 2026-12-19
---

# AI attack direction and the thrust tip are native

**AI melee attack direction is picked in native code, with no managed hook.**
- Managed `Agent` only reads it: `GetAttackDirection()` and `AttackDirection` wrap `MBAPI.IMBAgent`. Nothing sets it. `EnforceShieldUsage` is for shields only.
- `SetAiRelatedProperties` fills the `Ai*` driven properties (attack-on-decide, parry, chamber, block realisation, `AiWeaponFavorMultiplier*`). They all come from melee AI level and `Defensiveness`. None of them is named or computed as a thrust-vs-swing preference.
- Evidence: in 74k logged one-handed sword hits, the AI cut 62–69% of the time against soft armour and 76% against plate, where a cut did about 3 damage and a thrust about 12. The AI does not adapt to the target's armour.
- Levers: weapon data (a usage with no swing cannot be swung), troop loadouts, or scaling the damage after the hit. Nothing changes the AI's choice itself.

**`ThrustTipHit` is set by the engine's collision.**
- Managed code only reads it. It adds `BlowFlags.NonTipThrust` in `Mission`, and `ComputeBlowMagnitudeMelee` multiplies by `NonTipThrustHitDamageMultiplier`, which is 0.15. A `StrikeMagnitudeCalculationModel` decorator can soften that afterwards, but cannot move the tip zone.
- Measured on a 3.3 m long spear: tip hits had `CollisionDistanceOnWeapon` of 3.0–3.3 m, and non-tip hits were spread over 0–2.9 m. Only about the last 0.3 m counts as the tip.
- Results by distance from the attacker:

| Victim distance | Non-tip share |
|---|---|
| under 2.5 m | 91–100% |
| 2.5–3 m | 52% |
| over 3.5 m | under 10% |

- So non-tip hits measure how close the fighters are, not the weapon. Packed siege lanes put half of all long-spear and boar-spear hits on the shaft.

Related: [[vanilla-blow-damage-formula]] [[agent-apply-damage-model-decorator]]
