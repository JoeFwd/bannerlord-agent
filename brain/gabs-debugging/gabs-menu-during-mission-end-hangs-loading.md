---
name: gabs-menu-during-mission-end-hangs-loading
description: Selecting a game-menu option through GABS while a mission is still ending opens the next mission on top of the half-closed one and leaves the loading screen up forever; and rgl log silence during a mission is not by itself a hang.
type: lesson
topic: gabs-debugging
tags: [gabs, mission, loading-screen, rgl-log, playtest, harness-artifact]
sources: [DADG release playtests 2026-12-25 (rgl_log_75304, rgl_log_13224, rgl_log_75104)]
updated: 2026-12-25
---

**Wait for the mission to finish closing before driving the next menu.** After `mission/leave`
the log prints `I called EndMission`, then `EndMissionInternal`, `PopScreen` and
`Scene_view::clear_all(<scene>)` within about a second. If a GABS `menu/select_option` fires
before those lines (the game menu already answers `menu/get_current` with the settlement menu),
the next mission (`Opening new mission TownCenter ...`) is pushed over the half-closed one: the
loading screen stays up indefinitely, no scene loads, the process keeps responding. A player
cannot do this, because the mission screen covers the menu until it is popped. Gate every menu
choice after a mission on `core/get_game_state` reporting no active mission.

**The rgl log is not a liveness signal inside a mission.** During a mission the log can stop
being written for minutes (last line often a `compile_shader: ...pbr_*` from runtime shader
compiling) while the game runs normally at full FPS; it resumes at the next mission transition.
Judge a hang by a screenshot (loading screen vs scene), FPS, or a GABS call answering, never by
log silence alone. In the incident, one "20 minute hang" was a fully loaded town at 53 FPS.

Runtime shader compiles ("Missing shader from sack") run after the scene spawns, using several
cores for 10-60 s; they do not block the load.

Related: [[gabs-menu-lists-hidden-options]], [[gabs-load-save-in-campaign-hangs-gamestatemanager]], [[gabs-test-harness-traps]]
