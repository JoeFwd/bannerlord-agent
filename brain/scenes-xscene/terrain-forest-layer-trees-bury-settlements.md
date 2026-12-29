---
name: terrain-forest-layer-trees-bury-settlements
description: On the campaign map, painting a terrain layer that carries tree meshes spawns trees wherever its weight passes weight_offset, including on top of settlements; clear the paint around settlements, not just the flora.bin records
type: lesson
topic: scenes-xscene
tags: [campaign-map, terrain, flora, forest, settlements, weight_offset]
sources: [DADG Scotland landscape playtest 2026-12-22 (Inverness, Cawdor)]
updated: 2026-12-22
---

# Forest-layer trees bury settlements

A campaign-map terrain layer whose `<meshes>` include trees (DADG/vanilla-style `forest`:
grass, brushwood and `worldmap_tree_high_01` at `weight_offset` 0.5) grows trees on every
pixel painted above the threshold. Those trees ignore settlements. In a generated paint,
Inverness and Cawdor came out buried in large deciduous trees, although the `flora.bin`
placements had a settlement keep-out.

How to apply:
- Apply the same keep-out to the layer paint as to `flora.bin`: a radius of about 8 m
  around towns and castles and 4 m around villages, on a map 1120 m wide.
- Doing this in the class map (wood becomes pasture there) also keeps the vista colour
  map in step.
- These layer trees are also what makes woods read as dense dark clumps from far out.
  `flora.bin` trees on their own look like scattered dots.

Related: [[terrain-flora-weight-offset-threshold]], [[flora-bin-flr2-format]]
