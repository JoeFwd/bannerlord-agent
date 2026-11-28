---
name: failed-party-path-retried-every-frame
description: Vanilla MobileParty.DoAIMove re-runs a FAILED path search every frame (PathLastFace is only set on success, so _aiPathNotFound resets each tick); an unreachable move target costs one full navmesh A* per frame (~11 ms on a big map)
type: lesson
topic: campaign-ai
tags: [pathfinding, performance, mobileparty, navmesh, campaign-map]
sources: [1.5.7 MobileParty.cs DoAIMove/IsComputePathCacheDirty/ComputePath, DADG perf probe 2026-11-25]
updated: 2026-11-26
---

# A failed party path is recomputed every frame

`MobileParty.DoAIMove` (1.5.7) never caches a failure:
- On success it stores `PathLastFace`, `_pathLastPosition`, `_lastComputedPathNavigationType`.
- On failure it only sets `_aiPathNotFound = true`.
- Next tick, `!_pathMode && targetFace != PathLastFace && _aiPathNotFound` resets `_aiPathNotFound = false`,
  so `IsComputePathCacheDirty` returns true and `ComputePath` → `GetPathBetweenAIFaces` runs again.

A failed A* explores everything reachable from the start before giving up, so the cost is the worst case,
once per frame, for as long as the party keeps the unreachable target (the party itself stands still).

Evidence (DADG no-War-Sails map, 31k extra generated water faces): player ordered to an unreachable island
→ exactly 1.0 `GetPathBetweenAIFaces` call per frame at 10.6 ms/frame (max 18 ms), fps 170 → 55-60 while the
player stood still. Clicking a reachable point immediately restored 0 calls/frame.

Vanilla rarely hits it because with War Sails almost everything is reachable by sea; a mod that removes
connectivity (islands without naval travel, walled-off regions) exposes it.

Fix seam: cache the failure in `DoAIMove` until the target changes. Recording the target as `PathLastFace` alone
is NOT enough: the `else if (face == PathLastFace && CurrentNavigationFace != face) _pathMode = true` branch
would then switch the party into path mode on a path that was never computed. Keep a separate
"failed target face + nav type" and skip `ComputePath` while it matches.

Related: [[campaign-perf-measurement-method]]
