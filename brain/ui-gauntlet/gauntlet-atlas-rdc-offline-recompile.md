---
name: gauntlet-atlas-rdc-offline-recompile
description: A Gauntlet atlas texture can be recompiled without the editor - its .rdc is a 0xA5-byte header plus one DXT5 mip, and the only header field tied to the source is xxh64(png) at 0x60, mirrored once in the _tex.tpac
type: howto
topic: ui-gauntlet
tags: [gauntlet, sprite, atlas, tpac, rdc, dxt5, bc3]
sources: [DADG ui_inventory_1 icon swap 2026-12-22]
updated: 2026-12-22
---

# Recompile a Gauntlet atlas .rdc offline

A module's GauntletUI atlas (`AssetSources/GauntletUI/<cat>_N.png` → `Assets/GauntletUI/<cat>_N_tex.tpac`)
keeps its pixels in `RuntimeDataCache/<guid>.rdc`, and it can be rebuilt without the Modding Kit:

- The rdc whose asset GUID at 0x14 equals the tpac's asset GUID (tpac offset 0x34) is the atlas.
- Layout: `RDC0` header, payload offset u64 at 0x44 (0xA5), actual/stored size u64 at 0x4C/0x54, then the
  payload: **one mip, DXT5 (BC3), top row first**, W*H bytes (4096x1024 → 4 MiB). The tpac metadata says `DXT5`.
- rdc 0x60 = **xxh64 of the source PNG file bytes**. The same 8 bytes appear exactly once in the tpac
  (after the `$BASE/...png` source path). rdc 0x68 = xxh64 of the tpac's first metadata segment, which does not change.
- Recipe: paint the PNG, BC3-encode only the 4x4 blocks whose pixels changed (keep every other block
  byte-identical), splice them into the payload, then write the new PNG xxh64 into both files.
  Sizes stay the same. `texture2ddecoder.decode_bc3` (BGRA output) verifies the result.
- Tool: BannerlordSceneStudio `blnav.gauntlet_atlas` (`python -m blnav.gauntlet_atlas MODULE ATLAS SPRITE_DATA ICONS_DIR`),
  with `blnav.bc3` and `blnav.xxh64`.

Evidence: DADG `ui_inventory_1` (4096x1024), native encoder 40.3 dB PSNR over the whole atlas. A numpy
PCA + least-squares BC3 encoder reached about 33 dB on high-contrast replacement icons, and they looked clean when decoded.

Related: [[banner-icon-psd-autoimport]], [[gauntlet-sprite-atlas-repack-workflow]]
