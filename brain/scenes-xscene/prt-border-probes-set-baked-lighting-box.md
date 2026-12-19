---
name: prt-border-probes-set-baked-lighting-box
description: The bright, flat-looking patch over part of a scene in the editor is the baked global-illumination (PRT) light-probe box. Two prt_border_probe entities are its opposite corners; prt_data.bin stores the probe grid. Moving the corners does nothing until the lighting is baked again
type: lesson
topic: scenes-xscene
tags: [lighting, gi, prt, prt_data, probes, editor, xscene, map-limit]
sources: [DADG Framlingham 2026-12-18 - prt_data.bin grid bounds vs prt_border_probe positions vs editor screenshots]
updated: 2026-12-18
---

# prt_border_probe entities set the baked-lighting box

A scene with baked lighting (`gi_data_exists` = true) has two `prt_border_probe` entities. They are the opposite corners (min x/y/z and max x/y/z) of the light-probe box. The editor bakes probes on a grid inside that box into `prt_data.bin`. Inside the box, the ground is lit by the probes and looks brighter and flatter. Outside it, the scene falls back to `prt_fallback_probe_index`, so the edge of the box shows as a sharp change in brightness. From above, this is easy to mistake for the battle area, the grass area or a deployment overlay.

Evidence (Framlingham):
- `prt_data.bin` header: `PRT4`, then one block per level pair (`civilian level_1` .. `level_3 siege`). Each block holds u32 size, u32 nx, ny, nz, f32 spacing xyz, f32 min xyz and f32 max xyz. Framlingham's grid was 134 x 206 x 18 probes at 1.5 x 1.5 x 2.5 m, from (246.663, 277.779, -0.264) to (447.663, 586.779, 44.736).
- The two `prt_border_probe` entities were at (246.663, 588.041, 45.147) and (447.919, 277.779, -0.264), which is the same box.
- The editor's bright patch matched that box: a trebuchet at x 474.8 sat outside it. It did not match `flora_bounding_rect` (x up to 512) or the `border_soft` posts. The patch stayed the same after the rect and the posts were changed and the editor reloaded the file.

`prt_data.bin` layout (PRT4, decoded 2026-12-18; decode and re-encode is lossless):
- File: u32 header_len, `PRT4`, u32 block count, then per block {u32 name_len, name (e.g. `level_1 siege `), u32 offset}. Block i starts at header_len + 4 + offset.
- Block: u32 size, u32 nx ny nz, f32 spacing[3], f32 min[3], f32 max[3] (= min + n * spacing), u32 32, u32 probe count.
- Probe index: n = k + nz * (i + nx * j), where k is height, i is x and j is y. Bitmasks are LSB first.
- Then: u32 len + mask A (ACTIVE probes), u32 len + mask B (VISIBILITY probes; the engine caps these at 4095), u32 float count + xyz of every active probe, in index order. Mask B is not "disabled": a probe switched off in the editor is simply not active (not in A).
- Section 1: u32 byte size, then {u32 len, PNG} x 9 per k. The first 6 are 16-bit nx x ny images, stored with x as rows (transposed). The last 3 are (nx*6) x (ny*4) images: a 6 x 4 block per probe, rows = y.
- Section 2: f32 1.0, u32 byte size, then 18 x nz PNGs. Chunk t holds probes t*nx*ny .. (t+1)*nx*ny - 1 in index order, with 18 channels (3 groups of RGB-like triples).
- The grid comes from the corners: min = the lower corner; n = floor((max - min) / spacing).

How to apply:
- To grow the bright area, move a `prt_border_probe` corner, then either bake the lighting again in the editor, or grow `prt_data.bin` without a bake:
  - keep min on the old grid, so the min corner moves by whole spacings;
  - copy the old probes, both masks and the moved positions unchanged;
  - fill the new probes from the old edge at the same height above the terrain.
- The editor shows and edits probes from its own file, not from `prt_data.bin`: `C:\ProgramData\Mount and Blade II Bannerlord\PrtEditData\<scene>\prt_edit_data.bin`, with `prt_edit_data_backup_N.bin` written before edits. These files are outside the module and outside git.
  - Layout (PRT5): `PRT5`, u32 file size - 12, u32 0, the same grid header as PRT4, u32 32, u32 32, u32 level count. Then per level: u32 name_len, name, u32 count, and count records in index order. Each record is u8 active, u8 visibility, f32 pos[3], f32 1.0, then 102 f32 of lighting if active.
  - Hand edits (switching probes off or on, moving them out of walls) live there and in the finished bake. A full re-bake rebuilds the edit data and loses them; active probes left inside walls then show as black patches.
  - To restore old hand edits without a bake, compare the old edit data (a backup) with the current one. Take each differing probe's record: flags, position, and position changes over 5 cm. In `prt_data.bin`, take its A bit, B bit, position and lighting values from the old bake in git.
  - Framlingham (2026-12-18): the September edits (backup_13, 17 Sep; bake `ebc1e06`) were 300 to 448 probes per level, mostly probes moved out of walls. They were restored in both files. An earlier attempt set mask B instead; that was wrong and was undone.
- Framlingham was grown this way (134 x 206 to 216 x 261 probes; the file went from 38 to 43 MB), in both files. The editor result was confirmed on 2026-12-18 after four fixes. Each one showed as dark blocks or stripes in the new area:
  - Ground probe = the lowest probe whose centre is above the terrain: `k = ceil((ground - min_z) / spacing_z - 0.5)`. Sample the terrain bilinearly at the cell centre (`min + (i + 0.5) * spacing`). Rounding to the nearest k switched on probes below the ground, which the engine ignores.
  - Copy from clean edge columns only: ones with an active ground probe and no active probe just below it. Under objects the bake lifts the below-ground probe to about 0.75 m. Copying those columns outward drew dark stripes along the copy direction.
  - Average the lighting values over active probes only. Inactive probes store zeros, so a plain median gave active probes black values.
  - The bake can leave whole areas of one level with no active probe at all. On Framlingham the civilian levels had about 720 empty columns with no object there, while the siege levels had normal ground probes in the same columns. It hid in the unlit area until the box grew past it. Fix: copy the matching siege level's probes into those columns.
- The engine does not cap active probes at 65,536 per level. DADG scenes ship with over 220,000 (London, PRT3).
- The scripts were `prt_grow.py`, `ped_grow.py`, `restore_sept_edits.py` and `civ_fill.py`, in the 2026-12-18 session scratchpad.
- File size grows with the probe count (nx x ny x nz). Framlingham's box was about 6 MB per level block. Other DADG castles ship 30 to 175 MB files.
- Keep the max corner above the tallest geometry and the min corner below the lowest ground or water.

Related: [[flora-bounding-rect-follows-border-posts]]
