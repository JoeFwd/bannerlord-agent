---
name: rider-eval-endgame-threadabort-kills-game
description: Calling a game-state transition such as MBGameManager.EndGame from a Rider/JetBrains evaluation at a breakpoint times out ("requires all threads to run"); the evaluator aborts the thread and the ThreadAbortException kills Bannerlord.
type: lesson
topic: gabs-debugging
tags: [rider, debugger, evaluation, endgame, threadabort, playtest]
sources: [DADG BB-1 playtest 2026-12-11, rgl_log_errors_38124.txt]
updated: 2026-12-11
---

# Don't run EndGame (or other state transitions) from a debugger evaluation

At a suspending anchor, an evaluation of the game's EndGame (to leave a battle for the main menu) did not
finish: Rider reported that the evaluation requires all threads to run and aborted it. The abort surfaced
in the game as an unhandled `ThreadAbortException` in `MBGameManager.<EndGame>`, and the process exited
about 20 s later, with no dump and no Windows error event.

**Rule.** Evaluations are for reads and small, synchronous writes (settings, rosters, wall hit points,
`Mission.Current.EndMission()` works). Leave missions and campaigns through the game's UI or GABS tools, and
quit through the main menu. Anything that waits on other threads, loads or tears down game states must not be
called from a breakpoint.

Related: [[evaluate-in-debugger-without-freezing-the-game]], [[gabs-load-save-in-campaign-hangs-gamestatemanager]], [[resuming-from-first-chance-exception-kills-process]]
