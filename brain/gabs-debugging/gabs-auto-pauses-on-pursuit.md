---
name: gabs-auto-pauses-on-pursuit
description: The Bannerlord.GABS bridge mod stops the campaign clock when a hostile party starts chasing the player - a bare-map stop with no menu, popup or conversation is the bridge, not vanilla and not the mod under test.
type: lesson
topic: gabs-debugging
tags: [gabs, campaign-clock, playtest, time-control]
sources: [runtime-evidence/affinities (runs 7, 8 and 16, 2026-11-29), Bannerlord.GABS.v1.3.13.dll and Lib.GAB.dll decompiled]
updated: 2026-11-29
---

# GABS auto-pauses the campaign when a hostile party chases the player

The Bannerlord.GABS bridge mod sets the campaign to Stop by itself when a hostile party starts
pursuing the main party. It raises the event `campaign/party_pursuing_player`, described in the
DLL as "A hostile party started chasing the player (game auto-paused)" (method
`CheckForPursuers`, field `_activePursuers`). A player without GABS never sees this stop.

Symptom in a playtest: the map reads "PAUSED" with no menu, no conversation, no popup and no
map notification, while a bandit party a few map units away is closing in. It looks like the
feature under test failed to keep or restore the time speed.

Evidence:

- Vanilla 1.5.7 has no such call. Every write to `Campaign.TimeControlMode` and every
  `SetTimeSpeed(0)` in the source belongs to a menu, an encounter, a popup, a camera animation,
  a key press or a load. `EncounterManager` only reads the mode.
- Live A/B, same spot, same hostile parties 8 to 18 units away, main party holding at speed 2:
  with `campaign.set_main_party_attackable 1` the clock stopped each time a looter party closed
  in (once 3 game hours before the encounter conversation opened); with `0` it never stopped in
  three 20 s runs.

- Decompiled `PlayerNavigationEventBehavior.CheckForPursuers`: for every new party whose
  behaviour is EngageParty with the main party as target, it calls
  `Emit("campaign/party_pursuing_player", payload)` and then sets
  `Campaign.Current.TimeControlMode = Stop`.
- Seen as an event (run 16, 2026-11-29): `campaign/party_pursuing_player` seq 1 for
  `looters_3066` (distance 6.22, canOutrun false) at 20:10:34, the clock going from
  UnstoppableFastForward to Stop between two polls at 20:10:32 and 20:10:44, then
  `campaign/party_stopped_pursuing` (reason PatrolAroundPoint) at 20:11:23.

Seeing the event: GABS does not show it. The bridge (Lib.GAB `EventManager`) sends an event only
to connections that subscribed, GABS never subscribes to the campaign channels, and the welcome's
capability list is taken at connect time, before a campaign registers them (it lists only
`system/status` and `system/log`). `history.get_recent_events` holds vanilla log entries only.
To observe bridge events, open a second connection to the game's GABP port once the map is up:
LSP-style framing (`Content-Length` header, JSON body), `session/hello` with the token from the
slot's `bridge.json`, then `events/subscribe` with the channel names. The server accepts several
sessions, so this does not disturb GABS.

How to apply:

- For any check of time speed on the bare map, set `campaign.set_main_party_attackable 0`
  first, or stand where no hostile party can see the player.
- Do not report such a stop as a defect of the mod under test.
- `core.get_time_speed` may report a fast-forward mode while the map shows "PAUSED". The label
  shows only for Stop and FastForwardStop, so trust the screen and the campaign hour, not the
  reported mode.

Related: [[gabs-ui-driving-traps]], [[debugger-pause-kills-gabp-game]]
