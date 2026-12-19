---
name: siege-ladder-geometry-and-throughput
description: Siege ladder geometry facts (entity origin is the base 7-11 m out and can sit 7+ m along the wall from the wall middle; MiddleFrame is on the wall walk; DefenseWaitFrame can be unreachable for attackers), ladder throughput (~1 climb per 3-4 s), the foot crush when every man is sent at once, and how to measure "over the wall"
type: lesson
topic: siege-machines
tags: [siege, ladder, wallsegment, navmesh, throughput, ai]
sources: [DADG siege playtests runs 10-14 (Brough, Framlingham) 2026-12-08, offline navmesh region BFS]
updated: 2026-12-08
---

# Siege ladder geometry and throughput

**Geometry**
- **The ladder entity.** A `SiegeLadder`'s `GameEntity.GlobalPosition` is its base, outside the wall: 7-11 m out from the wall's middle line at Brough. It can also stand far along the wall from its segment's `MiddleFrame`: Brough's R302 is 7.6 m along it. Two ladders often share one `TargetCastlePosition` wall segment.
- **The wall's frames.**
  - `WallSegment.MiddleFrame.Origin` is on the wall walk. It is the ladder landing vanilla marches to, and it is reachable through the ladders.
  - `MiddleFrame.Rotation.f` points one way or the other. Settle the inward sign with the defenders' `DefenseWaitFrame`, which is inside.
- **DefenseWaitFrame can be unreachable for attackers.** It is the defenders' waiting spot. At Brough both ladder walls' wait frames lie in the inner ward, a separate navmesh region behind the inner gate. No ladder reaches it while that gate is shut.
  - An attacker formation ordered there jammed at its ladder feet: 0.32 climbs per report, up to 220 men stuck.
  - Check a target's navmesh region (BFS with the gate ids blocked) before using it as an attacker goal.
- **Measuring "over the wall".** Measure across the wall (the wall normal) and only near the segment (within about 15 m of its middle along the wall), or by height (within 2 m of the wall walk).
  - Do not measure along the line from the ladder to the wall middle. For a ladder far along the wall that line runs almost parallel to it, and it counted 75 men on the slope outside as over.
  - An infinite line through the wall middle also fails: men 25-55 m along it outside scored as far past it.

**Throughput**
- **Climb rate.** One ladder passes about one climber every 3-4 s at best. With 300+ men per pair of ladders a queue is unavoidable; what matters is where it stands.
- **Sending every man at once crushes the foot.** At Framlingham, 774 attackers all scripted to the wall walk put 85-105 men within 4 m of each foot. Only 0-5 at a time were on each ladder: right-lane climbs fell to 0.37-0.60 per 5 s report, against about 1.1 with 200 attackers.
- **A feed queue fixed most of it.** Each raised ladder got 6 climbers (those already climbing first, then the nearest). Everyone else waited in rows 8+ m beyond the ladder base.
  - Men within 4 m of the feet fell to 13-33.
  - The assault won in 500 s with 88 dead, against 778 s and 240 dead unfinished before.
- **Later: the native queue instead of rows.** Scripted waiting rows duplicate vanilla's own `LadderQueueManager` and keep the crowd walking; see [[vanilla-ladder-queue-manager]] for the trade-off (stiller crowd, fewer climbs).
- **Hand out waiting places by nearness.** Give each waiting man the free place nearest him. Places handed out front row first sent men at the foot to the back rows, and the packed crowd blocked them there.
- **Aim climbers at their own ladder's top.** Use the wall walk directly above each ladder, not the shared wall middle. Otherwise one ladder of a pair takes all the climbers.
- **Diagnostic radius.** A man is "at the ladder" within 8 m of its entity. Put waiting rows beyond that, measured from the ladder base, not from the wall.

Related: [[siege-assault-walls-vanilla-behaviour]], [[agent-scripted-position-steering]], [[siege-dynamic-navmesh-id-convention]]
