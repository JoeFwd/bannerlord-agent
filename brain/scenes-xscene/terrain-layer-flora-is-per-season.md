---
name: terrain-layer-flora-is-per-season
description: Terrain-layer flora (trees, grass, rocks) is defined per season inside each layer - an empty <meshes/> in fall/winter/spring means NO flora in that season, it does not inherit summer
type: lesson
topic: scenes-xscene
tags: [terrain, flora, seasons, xscene, trees, layer]
sources: [DellarteDellaGuerraScenes dadg_tournament_a vs dadg_field_03 scene.xscene, 2026-12-05]
updated: 2026-12-05
---

# Terrain-layer flora is per season

In `scene.xscene`, every `<layer>` has `<summer>`, `<fall>`, `<winter>` and `<spring>` children, each with its own `<meshes>` list. Textures a season leaves out fall back to summer, but **meshes do not**. A season whose block says `<meshes/>` spawns no trees, grass, shrubs or rocks.

**Symptom.** A scene looks fine in summer and loses all its terrain-layer trees and ground cover in fall, winter and spring.

**Cause.** The layers were authored in summer only, so the other three seasons are `<meshes/>`.

**Convention in working scenes (`dadg_field_03`).**
- **Spring and fall.** Copy the summer list, with trees re-tinted through `albedo_multiplier`. Fall beech is about `0.745, 0.730, 0.267`, fall plane about `0.859, 0.666, 0.239`. Spring is the summer tint or slightly yellower.
- **Winter.**
  - Keep trees, `*_branches_a`, `brushwood` and `flora_snow_*`.
  - Drop shrubs, dry plants, flowers, crops and reeds.
  - Set `albedo_multiplier` to `1.000, 1.000, 1.000`.
- **Reindex.** Number `index` from 0 in each season's list.

Check this first when a scene is missing trees in some seasons ([[terrain-flora-weight-offset-threshold]] covers flora that spawns where it should not). `flora.bin` brush placements are separate.

## Winter snow texture sets: leave out `snow_a_s`

The editor warns "terrain texture snow_a_s without 'for_terrain' flag at one of its layers" and asserts `texture_array_index < required_sizes_for_texture_arrays.size()` in `rglTerrain_shader_generator.cpp:1508`. With a full `snow_a` winter set (`_d`, `_n`, `_s`, `_h`) plus winter flora, `dadg_joust_v3` crashed the editor on the winter switch. Dropping the `specularmap snow_a_s` line from every winter layer removed both the warning and the crash. Use `_d`, `_n` and `_h` only, like the `snow_a_footprint` set. The same scene without the winter flora loaded fine with the warning, so the flora is part of the trigger.

## Season tint overrides must match the layer's albedo mode

A season block can override `albedo_factor_color` while inheriting summer's `albedo_factor_mode`. Mode 1 uses a tiny scale (about 0.03 to 0.16). Mode 2 uses about 0.3 to 1.0. A coastal village layer had a summer mode-1 tint of `0.053, 0.060, 0.000`, and fall and spring overrode it with mode-2-sized values (`0.459, 0.500, 0.431` and `0.255, 0.586, 0.320`). The grass washed out white in fall and mint-cyan in spring. Removing the two overrides fixed both (confirmed in the editor, 2026-12-05). Mesh-blend flag differences between seasons were a red herring.

## Keep `is_flora_layer` the same in every season

A layer that is flora-only in summer (`is_flora_layer="true"`, often holding `vtstt_*` textures that lack the `for_terrain` flag) but painted in other seasons draws those textures onto the ground as dark hatched squares. Set the flag the same in all four seasons.

Related: [[terrain-flora-weight-offset-threshold]], [[flora-bin-flr2-format]]
