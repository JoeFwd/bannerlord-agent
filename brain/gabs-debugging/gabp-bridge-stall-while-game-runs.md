---
name: gabp-bridge-stall-while-game-runs
description: The GABP bridge can stop answering for good (every GABS call times out, TCP still connected) while the game keeps ticking normally; read the mission clock and the engine frame counter at a debugger anchor before calling it a freeze or taking a hang dump.
type: lesson
topic: gabs-debugging
tags: [gabs, gabp, freeze, hang, playtest, timeouts]
sources: [DADG BB-1 reinforcement-freeze playtest 2026-12-11 (Bannerlord 1.5.7, slot 2)]
updated: 2026-12-11
---

# A dead GABP bridge is not a frozen game

In a long 1000-agent battle, every GABS call started timing out right after a debugger anchor stop. The
relay's TCP link stayed connected and the process used 250-660 % CPU. An evaluation at the anchor showed the
game was fine: mission time went from 547 to 1018 s and `Utilities.EngineFrameNo` from 105585 to 120453 over
the "freeze". Only the bridge had stopped answering, and it never recovered in that process. A full hang dump
(11 GB) taken before that check was of a running game and was useless.

**Rule.** Before declaring a freeze, prove the game itself stopped: two reads of `Mission.Current.CurrentTime`
and `TaleWorlds.Engine.Utilities.EngineFrameNo` a few seconds apart, from a debugger anchor or an
out-of-process sampler. Stalled GABS calls alone mean nothing. Only then take a hang dump
([[hung-game-sampling-with-cdb]]).

Related: [[rider-eval-pause-looks-like-hang]], [[gabp-persistent-relay-for-playtests]], [[debugger-pause-kills-gabp-game]]
