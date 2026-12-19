---
name: flora-bounding-rect-follows-border-posts
description: A scene's flora_bounding_rect (the area where terrain-layer flora is generated) is the bounding box of its border_soft (walk_area_vertex) posts, written by the editor on save. It is not the bright patch seen in the editor; that patch is the baked-lighting box
type: lesson
topic: scenes-xscene
tags: [flora, grass, border, walk_area_vertex, map-limit, editor, xscene]
sources: [DADG Framlingham edits 2026-12-17/18; rect vs post bbox check over the DADG scenes]
updated: 2026-12-18
---

# flora_bounding_rect follows the border posts

`<flora_bounding_rect min="x, y" max="x, y"/>` (line 3 of `scene.xscene`) bounds where terrain-layer flora is generated.

Evidence:
- In every DADG scene with `border_soft` posts (prefab tag `walk_area_vertex`), the rect equals the posts' bounding box to 0.01 m. Scenes without posts have a default rect such as (0,0)-(1,1).

How to apply:
- When moving `border_soft` posts outside the editor, set the rect to their new bounding box too, or move the posts in the editor and save there.
- If an external edit sets the rect to something other than the posts' bbox, the next editor save will probably overwrite it.
- Do not use the rect to explain a bright, flat-looking patch in the editor. On Framlingham the patch stayed the same after the rect was changed and the editor reloaded the file. The patch is the baked-lighting box: see [[prt-border-probes-set-baked-lighting-box]].
- The posts also set the in-mission soft boundary (`MBSceneUtilities.GetSoftBoundaryPoints`). Deployment areas are separate posts (`attacker_boundry` / `defender_boundry`, tags `attacker_area_vertex` / `defender_area_vertex`).

Related: [[fall-fixes-check-scene-geometry-first]]
