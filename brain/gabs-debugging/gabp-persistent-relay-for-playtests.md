---
name: gabp-persistent-relay-for-playtests
description: Scripted playtests must hold ONE GABP session open through a local relay (bannerlord-gabs-start/scripts/gabp_relay.py); a client that connects and disconnects per call crashed a live game three times; '|' in arguments needs JSON over HTTP
type: lesson
topic: gabs-debugging
tags: [gabs, gabp, relay, playtest, crash, lib-gab]
sources: [DADG siege playtests run 8 (3 crashes with a one-shot client), runs 8-retry to 14 (0 crashes with the relay) 2026-12-07/08]
updated: 2026-12-08
---

# Use one persistent GABP session for scripted playtests

A one-shot GABP client (connect, `session/hello`, one call, disconnect) crashed a live siege three times in one run.
- **What kills the game:** when the client has gone while the game is still replying, `Lib.GAB` throws `Connection is not active` on a thread-pool thread with nothing to catch it, and the process dies. See [[debugger-pause-kills-gabp-game]].
- **The relay worked:** `bannerlord-gabs-start/scripts/gabp_relay.py` holds one session and serves `/connect` and `/call` on local HTTP. Seven runs since, with hundreds of calls each (evals, cheats, UI), had no crash.

How to use it:
- **Start the relay once per game, in the background**, after the game's GABP port listens. Call `/connect` once.
- **Stop it at teardown,** and kill a leftover relay from an earlier run before starting a new one on the same HTTP port.
- **Make no call while a mission, battle or save is loading or shaders compile.** Wait for the new screen in the rgl log first.
- **Watch for `|` in arguments.** A pyenv `.bat` shim drops the `|` in command-line arguments (cheats such as `campaign.add_troops x | N`). POST the JSON to `/call` with curl instead.
- **Watch for the token.** `core/register_instance` echoes the slot token in its reply. Do not copy that output into evidence files.

Related: [[gabs-test-harness-traps]], [[evaluate-in-debugger-without-freezing-the-game]]
