---
name: gabs-test-harness-traps
description: Playtest harness traps - launch profiles with stale module ids boot plain Native silently; BetterExceptionWindow must load right after Harmony or ButterLib shows a blocking modal; GABS core/new_game picks the vanilla Sandbox option; a hung game leaves room for only one more
type: reference
topic: gabs-debugging
tags: [gabs, launch, module-order, betterexceptionwindow, butterlib, new_game, memory]
sources: [runtime-evidence/2026-12-06 repro and verification launches (Bannerlord 1.5.7)]
updated: 2026-12-06
---

# Test-harness traps

- **Stale module ids.** Launch profiles and scripts that list module ids (`_MODULES_*...*_MODULES_`) go stale when module
  folders are renamed or given suffixed ids. The game does not complain: missing ids are skipped and it boots without
  the mod. Read each `SubModule.xml` id and pass an explicit `_MODULES_` string. Check that the mod's own main-menu entry
  is there before testing.
- **BetterExceptionWindow order.** Put `BetterExceptionWindow` right after `Bannerlord.Harmony`, before ButterLib.
  Otherwise ButterLib shows a load-order modal at startup that blocks an unattended launch.
- **GABS `core/new_game`** selects the first main-menu option whose id or name contains "Sandbox". A total-conversion mod
  with its own new-game entry (and a broken vanilla sandbox flow) must be started by clicking its own entry instead.
- **Memory.** With a hung game still alive (kept for sampling), only one more game fits in memory. Kill or dump the hung
  one before launching two. Two games together can also trigger a GPU reset ([[gpu-device-suspended-is-environmental]]).
- **GABS `core/load_save`** works from the main menu but hangs from inside a campaign
  ([[gabs-load-save-in-campaign-hangs-gamestatemanager]]).

Related: [[gabs-ui-driving-traps]], [[hung-game-sampling-with-cdb]]
