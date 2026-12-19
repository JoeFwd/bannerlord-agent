---
name: load-save-during-mission-crashes
description: Loading a save while a mission is open (even in deployment) nulls Mission.Current while the native side still ticks the mission, so DetachmentManager.TickDetachments throws a NullReferenceException and the game hangs; leave the mission first, then load
type: lesson
topic: gabs-debugging
tags: [gabs, load_save, mission, deployment, detachmentmanager, nullreferenceexception, playtest, reroll]
sources: [DADG cavalry playtest run 7 (2026-12-19), Rider pause on the NRE, Bannerlord 1.4.8]
updated: 2026-12-19
---

# Loading a save during a mission crashes the game

Calling GABS `core_load_save` while a mission is open crashes the game, and it does so even in deployment, with the battle not yet started. The load tears down `Mission.Current` (it becomes null). The native side keeps calling `Mission.TickAgentsAndTeams`, and `Team.Tick` → `DetachmentManager.TickDetachments` dereferences `Mission.Current`, so it throws a `NullReferenceException`. The exception crosses back into native code. Under Rider the game pauses on it. Without a debugger it hangs or dies, and `core_wait_for_state campaign_map` times out.

Evidence (2026-12-19): a playtester rerolling a random battle scene called `core_load_save` 0.1 s into deployment. Rider paused in `TickDetachments` with `Mission.Current == null`, the team's `_detachments` list empty, and the mod log silent from that moment.

To reroll a battle scene, leave the mission properly first: `mission_leave`, or retreat from the Order of Battle. Wait for the campaign map or main menu, and only then load the save.

Related: [[dead-game-looks-like-unhit-breakpoint]], [[clr-exception-breakpoints-needed-to-catch-silent-death]]
