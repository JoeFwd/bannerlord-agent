---
name: gabs-load-save-in-campaign-hangs-gamestatemanager
description: GABS core/load_save from a running campaign hangs forever because it starts the new game on the OLD campaign's GameStateManager, which nothing ticks; vanilla first pops the screen, cleans states and switches to the global manager
type: lesson
topic: gabs-debugging
tags: [gabs, load_save, hang, gamestatemanager, loading-screen, sandboxgamemanager]
sources: [runtime-evidence/2026-12-06 load_save hang - 3 non-invasive cdb samples, per-thread CPU, full dump + SOS (Bannerlord 1.5.7), vanilla SavedGameVM.StartGame]
updated: 2026-12-06
---

# GABS load_save inside a campaign hangs on a dead GameStateManager

GABS core `load_save` calls `MBGameManager.StartNewGame` while `GameStateManager.Current` is still the running
campaign's state manager. `GameLoadingState` is pushed onto that manager, which nothing ticks any more, so the new
`SandBoxGameManager` never advances past loading step 0. The loading screen stays up forever.

Vanilla `SavedGameVM.StartGame` does three things first, and GABS skips them:
`ScreenManager.PopScreen(); GameStateManager.Current.CleanStates(0); GameStateManager.Current = Module.CurrentModule.GlobalGameStateManager;`

Evidence (2026-12-06, 1.5.7, game hung about 3 h):
- One thread used about 58 s of CPU per 60 s, spinning in the native frame loop. The render thread kept presenting.
  Nothing waited on a lock, so it was not a deadlock.
- No mod code appeared on any stack.
- The SOS heap held two `GameStateManager`s, one `GameLoadingState` and two `SandBoxGameManager`s: the old one at
  `_stepNo` 6 and the new one at `_stepNo` 0.

Workaround: quit to the main menu, then load. GABS `load_save` issued from the main menu worked the same day
(campaign map reached in 39 s). The in-game Load Game menu also works.

How to sample a hang like this safely: [[hung-game-sampling-with-cdb]].

Related: [[gabs-load-save-forbidden]], [[rider-eval-pause-looks-like-hang]]
