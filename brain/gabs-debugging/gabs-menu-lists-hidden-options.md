---
name: gabs-menu-lists-hidden-options
description: GABS menu/get_current lists every option of a game menu as enabled, including ones the player never sees; selecting a hidden one by index runs a path no player can reach and produces false crashes
type: lesson
topic: gabs-debugging
tags: [gabs, game-menu, playtest, false-positive]
sources: [DADG release playtests 2026-12-25]
updated: 2026-12-26
---

# GABS lists hidden menu options as enabled

`menu/get_current` returns all options of the current game menu with `enabled: true`. That includes options
whose condition delegate hides them (`args.IsEnabled`/visibility false). `menu/select_option` then runs the
hidden option's consequence anyway. The player's screen shows only the visible ones.

Evidence (DADG, 1.5.7):
- A mod hid the hideout "Sneak in" options. `get_current` still listed `attack` "Sneak in now" as enabled.
  Selecting it opened the vanilla ambush mission on a scene without its cutscene entities and crashed
  natively in `MissionHideoutAmbushCinematicView.AfterStart`.
- A hidden "Collect revenue" option, forced the same way, threw ArgumentOutOfRange in
  `GameMenuManager.GetVirtualMenuOptionIsEnabled`.
- On an empty hideout the screen showed only "Leave" while `get_current` listed five enabled options.
- `town_arena` "Join the tournament" (`join_tournament`) in a town with no tournament: vanilla's
  `CanMainHeroJoinTournament` returns false (`Town.HasTournament && IsDay`), so the player never sees it.
  Forced through GABS it opened `menu_town_tournament_join` and threw an unhandled managed exception
  (0xE0434352), three times out of three.

- Inquiry pickers behave the same way: `ui/get_inquiry` reported the dungeon prisoner picker's only entry as
  `isEnabled:false` ("... is your enemy."), yet `ui/answer_inquiry` with that index was accepted, charged the
  bribe and started the prison break mission. Check `isEnabled` before answering an inquiry.

How to apply: before selecting an option in a playtest, confirm it is on screen (`ui/take_screenshot`).
`ui/get_screen` may show only a collapsed `GameMenuVM`. Treat a crash reached through an off-screen option as a
harness artifact until it reproduces through visible options.

The same applies to mission cheats: `mission.kill_all_enemies` in a hideout skipped the reserved boss troops
and crashed `HideoutMissionController.SpawnBossAndBodyguards`. A normal assault did not.
`mission.toggleDisableDying` disables dying for everyone, enemies included.

Related: [[hideout-mission-runs-in-stealth-mode]]
