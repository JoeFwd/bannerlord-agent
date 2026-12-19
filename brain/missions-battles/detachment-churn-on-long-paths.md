---
name: detachment-churn-on-long-paths
description: While a formation has joined a UsableMachine, DetachmentManager swaps the man walking to a slot for anyone whose straight-line cost is below his path cost, so a long or multi-level walk never arrives; it also assigns nobody until every joined man is scored; not joining stops the swap but loses vanilla's seating step
type: lesson
topic: missions-battles
tags: [detachment, detachmentmanager, usablemachine, castlegate, standingpoint, siege, ai]
sources: [DADG siege run 101 RR13-RR15 (Lancaster, Dartmouth), vanilla 1.5.7 DetachmentManager.cs, DetachmentData.cs, UsableMachine.cs]
updated: 2026-12-15
---

# Detachment churn on long paths

`DetachmentManager.TickDetachments` (vanilla 1.5.7, about lines 98-237) re-weighs each detachment's slots on every tick. When a slot already has a moving agent, it compares his **exact** cost (`GetExactCostOfAgentAtSlot`, a path distance) with each candidate's **template** cost (`GetTemplateCostsOfAgent`, a straight-line distance). If a candidate's cost is lower, `AddAgentAtSlotIndex` replaces the mover: `RemoveAgent`, then `AttachUnit` back to his formation.

Down stairs or along a wall, the path is always longer than some other man's straight line, so the walker is swapped about every 0.5 s and nobody ever arrives. The dropped man ends up not detached, not moving and not using anything; the replacement is named in the same tick.

Two more traps sit on the same path:
- **No assignment at all until everyone is scored.** A detachment is processed only when `DetachmentData.IsPrecalculated()` holds, i.e. `agentScores.Count >= AgentCount` (the detachable units of every joined formation plus movers). A formation with men that are never scored never gets anyone assigned.
- **The registration must exist.** `TickAgent` reads `_detachmentDataDictionary[agent.Detachment]` for any detached mover, so the machine has to be registered with the team.

**Avoiding the churn has a cost.** If the formation does not join the machine (`StartUsingMachine`), you must register it yourself with `team.DetachmentManager.ContainsDetachment` / `MakeDetachment` (a registered detachment is destroyed only when the machine itself goes, `UsableMachine.cs:661`). Then hand one man to the slot with the public `UsableMachine.AddAgentAtSlotIndex(agent, slot)`. That stops the swapping, but two things are lost:
- **Seating.** Vanilla seats an arrived man only in `UsableMachineAIBase.OnTick` (`CanReachAndUseObject`, then `UseGameObject`), which runs for joined formations. A man stood 0.2 m from a gate lever for 90 s without pulling it.
- **Vanilla's own good picks** for nearby men. In DADG's tests this was worse than joining (Clun's hand opening was lost).

The arrangement that worked best in DADG keeps the formation joined, hands a man to a vacant slot, and releases a walker after 30 s. Long multi-level walks (wall walk down to a gate lever) still mostly fail; a man sent from a crowded wall walk drifted 30 s and never went down.

Related: [[formation-detachments-includes-strategicareas]], [[weapon-requirement-standingpoint-hasaimovingto-latch]], [[agent-scripted-position-steering]].
