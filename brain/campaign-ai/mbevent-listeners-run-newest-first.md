---
name: mbevent-listeners-run-newest-first
description: CampaignEvents MbEvent<T> prepends each AddNonSerializedListener, so the newest listener runs first; a MissionLogic listening during a mission always runs before every campaign behaviour on the same event
type: lesson
topic: campaign-ai
tags: [campaign-events, mbevent, listener-order, mission-logic]
sources: [1.5.7 TaleWorlds.CampaignSystem.MbEvent<T>.AddNonSerializedListener/InvokeList, live prison break debug 2026-12-10]
updated: 2026-12-11
---

# MbEvent listeners run newest first

`MbEvent<T>.AddNonSerializedListener` puts the new handler at the head of a linked list, and `Invoke`
walks the list from the head. So the listener registered last runs first.

Consequence: campaign behaviours register in `RegisterEvents` at campaign start. A `MissionLogic` that
registers in `OnBehaviorInitialize` therefore runs before all of them, and cannot "fix up" what a
campaign behaviour adds on the same event.

Example: vanilla `PrisonBreakCampaignBehavior` adds its 8 stealth guards in
`LocationCharactersAreReadyToSpawnEvent`. A mission listener on that event that tried to swap the guards
ran first and found nothing to swap. Vanilla then added the guards anyway.

What works instead: a later hook in the same flow. Here that was the per-agent
`LocationCharacterAgentSpawnedMissionEvent` on `Game.Current.EventManager`, which fires as each agent
spawns and before `MissionAgentHandler.SpawnLocationCharacters` first simulates the agents.

Related: [[dadg-pre-stealth-prison-break]]
