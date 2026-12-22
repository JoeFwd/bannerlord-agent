---
name: blow-magnitude-capped-at-500
description: MissionCombatMechanicsHelper clamps a melee blow's weapon-scaled magnitude to 500 before armour, so boosting magnitude (CalculatePassiveAttackDamage, strike magnitude models) does nothing for hits already near it; boost the post-armour damage in AgentApplyDamageModel.ApplyDamageAmplifications instead
type: lesson
topic: missions-battles
tags: [damage, combat, passive-usage, brace, couch, game-model]
sources: [MissionCombatMechanicsHelper.ComputeBlowMagnitude, AgentApplyDamageModel.CalculateDamage, DADG cavalry playtests runs 15-19]
updated: 2026-12-19
---

`MissionCombatMechanicsHelper.ComputeBlowMagnitude` ends with
`specialMagnitude = MBMath.ClampFloat(specialMagnitude, 0f, 500f)`. The special magnitude is the base
magnitude times the weapon's thrust or swing damage factor. Armour is applied to it afterwards
(`ComputeBlowDamage` → `StrikeMagnitudeModel.ComputeRawDamage`). Every hook that scales magnitude
runs before the clamp, so it is clipped:
- `AgentApplyDamageModel.CalculatePassiveAttackDamage`;
- the strike magnitude model's passive or melee magnitude methods.

A braced pike hit on a galloping horse already reaches the cap in vanilla. Doubling or tripling it in
`CalculatePassiveAttackDamage` raised `Blow.BaseMagnitude` to 540-563, but damage plus absorbed
stayed at exactly 300 (500 x the horse's absorbed-damage ratio). The final damage hardly moved: no
horse died either way.

To make such hits stronger, scale the damage after armour. Do it in
`AgentApplyDamageModel.ApplyDamageAmplifications`, which `CalculateDamage` runs on
`attackCollisionData.InflictedDamage` in `Mission.GetAttackCollisionResults`. Recognise a braced or
couched hit there with `attackInformation.IsAttackerAgentDoingPassiveAttack`, and recognise a foot
attacker with `!DoesAttackerHaveMountAgent`. Doubling a braced hit on a horse there took the best hit
from 161 to 248 damage. Eight horses died in one battle, against none before.

Evidence: add `blow.BaseMagnitude` and `blow.AbsorbedByArmor` to an OnAgentHit log line. If damage +
absorbed sits on a round ceiling while the magnitude keeps growing, the clamp is biting.

Related: [[tactical-charge-infantry-bracing-is-dead]], [[ai-couches-only-with-widegrip]]
