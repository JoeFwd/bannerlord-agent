---
name: ai-barrier-use-stock-prefab
description: Editor barrier prefabs (_barrier_ai_*, _barrier_*) do NOT stop agents walking off a ledge in game, whatever the body flag; agents leave the navmesh edge and walk through them. Use real collision geometry (a parapet mesh) instead
type: lesson
topic: scenes-xscene
tags: [barrier, ai_limiter, bo_barrier, prefab, siege, crenel, xscene]
sources: [DADG Coventry siege playtests runs 24-28 2026-12-08 and 35-37 2026-12-12, Framlingham hand-placed barriers]
updated: 2026-12-12
---

# AI barriers do not stop agents in game

**Correction (2026-12-12, Coventry runs 35-37).** 24 stock panels along the crenels, first `_barrier_ai_04x04m` (`ai_limiter`) then `_barrier_04x04m` (`barrier`), did not stop defenders: 145, 95 and 164 wall-top falls per battle. The panels exist at runtime (`FindEntitiesWithTag` count 24, BodyFlag `Barrier`), but their global box is zero-sized. The defenders were walking (1.2 m in the second before the drop, no knock-back blows), stood 0.25-0.6 m past the panel line and off the navmesh, and stepped off. `ai_limiter` is in `BodyFlags.CommonCollisionExcludeFlagsForAgent`, so agents never collide with it. The earlier 62 -> 7 drop below did not reproduce. Agents can leave the navmesh edge onto physical floor, so only real collision geometry (a parapet mesh, like the merlon walls where nobody falls) holds them.

## Original note (superseded)

Put AI barriers in an xscene as prefab instances:

```xml
<game_entity name="crenel_guard_N" prefab="_barrier_ai_04x04m">
  <tags><tag name="crenel_guard"/></tags>
  <transform position="x, y, z" rotation_euler="0.000, 0.000, yaw" scale="width, 1.000, 4.000"/>
</game_entity>
```

- The prefab is 4 x 4 m; scale x to the gap's width and keep z at 4 m.
- **What failed.** Hand-written `<game_entity>`s with an inline `bo_barrier` body, first with the agent-only body flag, then with `ai_limiter`, let defenders walk through the crenels as before.
- **What worked.** 24 prefab instances along Coventry's merlons cut the defenders falling outside from 62 to 7, then 0 by t158.
- Leave the ladder openings free, or attackers stand against the line (3-5 men stood still against Coventry's left breach line).

Related: [[ws-ship-ai-barriers]], [[siege-scene-hard-requirements]], [[fall-fixes-check-scene-geometry-first]] (how to place any fall fix)
