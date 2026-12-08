---
name: reimported-vanilla-texture-loses-for-terrain-flag
description: Re-importing a vanilla texture into a mod overrides the native one with default flags, dropping for_terrain - terrain layers using it render as white or dark squares, the editor warns, and some combinations crash the editor on a season switch
type: lesson
topic: meshes-textures-assets
tags: [tpac, texture, for_terrain, terrain, reimport, override, snow, winter]
sources: [DellarteDellaGuerraScenes Assets/vanilla_texture_reimports, rgl_log "Overriding item", editor warning, 2026-12-05]
updated: 2026-12-05
---

# A re-imported vanilla texture loses `for_terrain`

When a mod re-imports a vanilla texture under the same name, its `.tpac` overrides the native one. The rgl log shows this as `Overriding item <name>`. The re-import carries default texture flags, and vanilla terrain textures depend on the `for_terrain` flag.

**Symptoms:**
- The editor warns `Scene has terrain texture <name> without 'for_terrain' flag at one of its layers`.
- It may assert `texture_array_index < required_sizes_for_texture_arrays.size()` in `rglTerrain_shader_generator.cpp`.
- Terrain using the texture shows a hard-edged checkerboard of white or dark squares.
- With heavy terrain flora, the editor can crash outright when switching season.

The vanilla texture itself is fine. For example, `snow_b_*` is used in about 100 native winter maps.

**Where the flag lives.** The `.tpac` texture metadata has a flag list after the source path and hash: `u32 count`, then for each flag `u32 len` + name + `u8 value`. A working terrain texture has count 1 with `for_terrain` = 1. A re-imported one has count 0. Check with `b"for_terrain" in open(tpac,"rb").read()`.

**How to apply:**
- Before blaming a scene's terrain layers, grep the rgl log for `Overriding item <texture>`.
- List the mod's re-imported textures that lack the flag, intersected with the texture names used inside any `<terrain>` block.
- Fix the flag on the re-imported texture in the Modding Kit, or drop the re-import. Avoid swapping the texture in every scene.

Mod case: DADG's July 2026 "black textures" re-import overrode `snow_a_s`, `snow_b_d/n/h`, `adobe_wall_white_d`, `plain_white`, `plain_black` and `vtstt_ground_grass_rock_a_n`. Together they broke winter in about 40 scenes.

Related: [[terrain-layer-flora-is-per-season]], [[tpac-png-export-drops-bc1-alpha]]
