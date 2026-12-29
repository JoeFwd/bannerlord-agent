---
name: gabs-tournament-watch-round-double-start
description: Calling TournamentVM.ExecuteWatchRound or ExecuteJoinTournament through GABS while a match runs starts a second match on top of it; a mod tournament controller then crashes natively, which no player can reach
type: lesson
topic: gabs-debugging
tags: [gabs, tournament, viewmodel, playtest, false-positive, crash]
sources: [DADG joust playtests 2026-12-25/26]
updated: 2026-12-26
---

# GABS can start a tournament match twice

`TournamentBehavior.StartMatch()` has no guard against a match already running. Vanilla never needs one:
`TournamentVM.ExecuteWatchRound` / `ExecuteJoinTournament` call `Tournament.StartMatch()` and then
`DisableUI()` in the same call, so the bracket screen is gone before a second click can land.

A GABS `ui/call_viewmodel_method` (or a repeated widget click sent faster than the UI refresh) skips that.
The VM method runs again while the first match is live, and the game behaviour's `StartMatch` spawns a
second set of teams and agents into the same mission.

Evidence (a mod joust controller, 1.5.7):
- rgl log shows `Mission-AddTeam-Attacker` pairs with no `Match is over` between them, then a native
  0xC0000005 a few seconds later, on the next mount removal (`riders=4` where every normal bout has 2).
- Two crashes, both with a doubled start. 45 bouts started one click at a time: none.
- A probe showed that in single-start play the only rider removed without a human affector is the routed
  loser, after `Match is over`, so the controller's agent list never held a stale rider. A fix aimed at
  stale riders was guarding a case that never happens and was dropped.

How to apply: in tournament playtests, call the watch/join VM method once per bout and wait for
`Match is over` plus the bracket screen before the next call. Before blaming tournament code for a crash,
count `AddTeam` lines per `Match is over` in the rgl log; a doubled start is a harness artifact.

Related: [[gabs-menu-lists-hidden-options]]
