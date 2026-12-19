---
name: wreckage-parallel-tick-thumbnail-cache-race
description: With more than 16 map battle wreckages, vanilla 1.5.7 builds wreckage flag banners on several worker threads at once and corrupts the unlocked thumbnail-cache Dictionary; NRE in BannerPersistentTextureCache.OnCreateTexture, usually on save load
type: lesson
topic: engine-runtime
tags: [threading, thumbnail-cache, banner, battle-wreckage, save-load, nullreferenceexception, harmony]
sources: [Rider pause on a DADG save load 2026-12-15, decompiled 1.5.7 BattleWreckagesVisualManager / BattleWreckageVisual / BannerPersistentTextureCache / ThumbnailCacheManager]
updated: 2026-12-15
---

# Wreckage flags race on the thumbnail cache

Vanilla 1.5.7 `BattleWreckagesVisualManager.OnTick` ticks every wreckage visual inside
`TWParallel.For(0, count, ..., 16)`. A wreckage builds its visuals on its first tick, and every land
wreckage's `AddFlagVisual()` requests the **same** banner (`Banner.CreateOneColoredEmptyBanner(99)`,
render id `Mesh_BannerTableauLarge:15.99.99...`). `ThumbnailCacheManager.CreateTexture` →
`BannerPersistentTextureCache.OnCreateTexture` reads and writes the cache's `_renderCallbacks`, a plain
`Dictionary<string, RenderCallbackCollection>`, with no lock anywhere on the path.

- 16 wreckages or fewer: one chunk, one thread, no race.
- More than 16: several workers add the same key at once, the dictionary is corrupted, and a worker
  reads back a default `RenderCallbackCollection` (a struct) whose `SetActions` is null. The result is
  `NullReferenceException` at `_renderCallbacks[renderId].SetActions.Add(setAction)` on a native
  pool thread, called from `NativeParallelDriver.ParalelForLoopBodyCaller`.
- Save load is the trigger, because every wreckage builds its visuals in the same frame. A long
  campaign with many recent battles makes more than 16 wreckages likely.

Evidence: Rider paused on the NRE in a worker thread with `Campaign.Current.Wreckages.Count == 21`,
`renderCallback1.SetActions == null`, and the stack above. No two threads were caught inside the
method at once; the race is inferred from the code and the count.

**Fix:** let one thread at a time run `ThumbnailCacheManager.CreateTexture`. Harmony.DependencyInjection's
`PatchType` has no Finalizer, so a lock taken in a prefix and released in a postfix would stay held for good
if vanilla threw. Instead, the prefix takes the lock and calls the patched method again inside `lock`. On
that inner call `Monitor.IsEntered` is true, so the prefix returns `true` and vanilla runs, and `lock`
releases even on an exception.

Related: [[dadg-wreckage-banner-race-crash-2026-12]]
