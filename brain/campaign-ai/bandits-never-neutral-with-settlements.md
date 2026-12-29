---
name: bandits-never-neutral-with-settlements
description: Vanilla puts every bandit faction at constant war with every non-bandit faction, so FactionManager.IsNeutralWithFaction(bandit, kingdom) is always false; a "pick a neutral settlement" filter finds nothing for bandit parties.
type: lesson
topic: campaign-ai
tags: [bandits, diplomacy, ai, patrol, customspawns]
sources: [CustomSpawns commits eb150cc and 139e7dc (2026-12-25), DefaultDiplomacyModel 1.5.7]
updated: 2026-12-25
---

# Bandits are never neutral with a settlement

`DefaultDiplomacyModel.GetShallowDiplomaticStance` returns `War` whenever `faction1.IsBanditFaction !=
faction2.IsBanditFaction`. `IsAtConstantWar` returns true when the shallow stance is War, and
`FactionManager.IsNeutralWithFaction` returns false for any constant-war pair. So a bandit clan
(`is_bandit="true"`) is never neutral with any kingdom- or clan-owned town, castle or village. Only
settlements owned by other bandit factions (hideouts) can pass.

**Trap:** AI code that chooses "the closest non-hostile settlement" as a patrol or travel target returns
nothing for bandit parties. If the caller treats "no target" as "keep the current order", every band keeps
its spawn order forever and piles up at its spawn settlement.

**Evidence:** in CustomSpawns' `PatrolAroundClosestLestInterruptedAndSwitch`, up to 14 bandit bands sat at
their shared spawn castle for days. Letting bandit parties patrol around any settlement freed them. A second
herd effect stayed until targets were picked at random among the few nearest: every band spawned at one
settlement takes the same closest target, and "closest other than the current one" bounces between the
same two settlements.

Related: [[constant-war-peace-loop]], [[vanilla-hostility-consumer-sites]]
