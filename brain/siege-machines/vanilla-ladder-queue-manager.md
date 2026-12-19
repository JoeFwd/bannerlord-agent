---
name: vanilla-ladder-queue-manager
description: Every vanilla SiegeLadder already queues its attackers (LadderQueueManager - arcs at the foot, 2 runners at a time, only unscripted men within 30 m whose path crosses the ladder face); a mod's own scripted waiting rows duplicate it and keep the crowd walking; steer men to a ladder with face bars and leave the queueing to it
type: reference
topic: siege-machines
tags: [siege, ladder, queue, LadderQueueManager, scripted-position, formation-ai]
sources: [decompiled 1.5.7 LadderQueueManager / SiegeLadder, DADG siege playtests runs 24-29 2026-12-08]
updated: 2026-12-08
---

# Vanilla ladder queue (LadderQueueManager)

Each `SiegeLadder` entity carries a `LadderQueueManager` script (`GetScriptComponents<LadderQueueManager>()[0]`) that already lines up its attackers. Read it before writing a ladder queue of your own.

- **Shape.** Arcs round the foot start 2 m out; rows 0.8 m apart, men 0.8 m apart. A queued man stands still in his place and only moves up into the place in front once it empties.
- **Runners.** At most 2 men at a time leave the queue for the ladder (`maxRunnerCount`).
- **Who it takes.** Only agents within 30 m whose path crosses the ladder's face and whose `GetScriptedFlags() == None`. A man with a scripted position is never queued.
- **Who it lets go.** On `OnFormationFrameChanged` it drops any man who should no longer use the ladder.
- **Several formations.** `UsableMachine._userFormations` lets more than one formation use the same ladder; vanilla does not merge them.

Consequences:
- **Do not script the waiting crowd.** DADG's own waiting rows (scripted positions, re-issued every 3 s) kept the whole crowd walking back and forth 20-40 m from the feet, and none of them were ever queued. Switching to the native queue put them still, in arcs 5-7 m from the feet (about 100% `IsInLadderQueue`).
- **Pick the ladder, not the place.** To split a formation between two ladders, bar each man from the other ladders' faces (`LadderFaceBars`-style) so his path crosses only his own ladder's face; the queue does the rest.
- **Reshare when a ladder rises.** A man held to the first ladder of a pair keeps it unless told otherwise: the first raised ladder took 301 men to its partner's 2, and the partner saw no climb. Releasing the men not yet `IsInLadderQueue` whenever a ladder of the pair rises evened the split within one 15 s step.
- **Throughput.** With the native queue the ladders climb slower than with a fed queue of scripted climbers: Stokesay's four ladders summed 4.2 climbs per 5 s report (8.3 with DADG's scripted feed), 6.2 once each pair was reshared. Fluid, still crowds cost some speed.

Related: [[siege-ladder-geometry-and-throughput]], [[agent-scripted-position-steering]], [[siege-assault-walls-vanilla-behaviour]]
