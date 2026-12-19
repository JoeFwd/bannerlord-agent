---
name: siege-lane-formation-split-locks-once-inside
description: Vanilla TacticBreachWalls splits the attackers between lanes only while no attacker is inside the walls (IsConvenientForTransfer needs InsideCastleUnitCountIncludingUnpositioned == 0); with a wall already breached at the start, one breach takes the whole infantry and the other breach is never staffed - a mod must move men itself
type: lesson
topic: missions-battles
tags: [siege, breach, lane, formation-split, tactic, TacticBreachWalls]
sources: [decompiled 1.5.7 TacticBreachWalls.ManageFormationCounts / Formation.IsConvenientForTransfer, DADG siege playtests runs 27-29 2026-12-08]
updated: 2026-12-08
---

# The lane split locks once anyone is inside

`TacticBreachWalls.ManageFormationCounts` evens the lane formations with `SplitFormationClassIntoGivenNumber`. Every transfer needs `IsConvenientForTransfer`, which for a siege attacker is `InsideCastleUnitCountIncludingUnpositioned == 0`.

- As soon as one attacker is inside, vanilla never rebalances again.
- **Two breaches at the start.** With both walls at 0 (Eilan Donan), men are inside within seconds: 509 infantry went to the left breach and 40 archers held the right one for the whole battle.
- **Ladder lanes too.** At Stokesay a lane's formation kept 3 men while 576 crowded the other lane's ladders.

A mod that wants both lanes used must move men itself: pick the men outside the walls (face group id % 10 != 1) nearest the starved lane and set `agent.Formation`. Do it only after deployment (see [[siege-breach-lane-position-invalid-during-deployment]]).

Related: [[siege-assault-walls-vanilla-behaviour]], [[formation-transferunits-selective-pop-uses-stale-orderposition]]
