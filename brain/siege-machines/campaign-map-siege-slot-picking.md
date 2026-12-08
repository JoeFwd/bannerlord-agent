---
name: campaign-map-siege-slot-picking
description: Campaign-map siege slots are picked by a mouse raycast on the slot's first child collider and drawn as a decal at the slot frame, so a slot off the ground or in water cannot be chosen.
type: reference
topic: siege-machines
tags: [siege, campaign-map, scene, settlement-visual, raycast]
sources: [v1.4.8 SandBox.View SettlementVisual.PopulateSiegeEngineFrameListsFromChildren, SettlementVisualManager.InitializeSiegeCircleVisuals / OnMouseClick, MapSiegePOIVM]
updated: 2026-12-07
---

# Campaign-map siege slot picking

How the campaign map consumes a fortification's siege slots (read from the v1.4.8 code):

- `SettlementVisual.PopulateSiegeEngineFrameListsFromChildren` collects every descendant of the
  settlement entity whose tag contains `map_siege_engine` (sorted by tag), `map_defensive_engine`,
  `map_siege_ram`, `map_siege_tower` or `map_breachable_wall`.
- For each one it registers the pointer of **child 0** in `MapScreen.FrameAndVisualOfEngines`.
  A slot with no child is never clickable. Child 0 must stay the collider helper
  (`bo_siege_engine`, physics `bo_sphere_collider`).
- Hover and click go through the map mouse raycast: the hit entity's pointer is looked up in
  that dictionary (`_hoveredSiegeEntityID`, then `OnSiegeEngineFrameClick`). Anything that keeps
  the ray from reaching the small sphere makes the slot impossible to choose.
- The slot circle is a decal created at the slot's global frame, scaled 0.38
  (`InitializeSiegeCircleVisuals`). The POI widget uses the same frame origin.
- Defender slots and breachable walls are filtered by upgrade level mask; attacker slots are not.
- A besieging party's map position is a random point of a `map_camp_area_1` entity's rectangle:
  `origin + r1 * rotation.s + r2 * rotation.f` (the entity's scaled X and Y axes, r in 0..1), at
  least 0.5 from other besiegers; after 20 failed tries it uses the `map_camp_area_2` rectangles,
  and an invalid point falls back to the gate position (v1.5.7 `BesiegerCamp.GetSiegeCampPartyPosition`,
  `MapScene.GetSiegeCampFrames`). The siege camera also aims at the first area-1 origin. Keep these
  rectangles on dry ground away from the walls.
- `siege_preparation` pieces (palisades) show once the siege preparation is complete.
- Slot counts come only from the scene tags (`map_siege_tower` is an exact tag match; the ranged
  and defender tags are substring matches). Every reader of the tower slot array is bounded by
  its length except `SettlementVisual.AddSiegeIconComponents`, which indexes
  `_attackerSiegeTowerSpawnEntities[j - ramSlots]` for an active `SiegeTower` in the attacker's
  3-entry melee array without an upper bound check. So a fort with no tower slots is safe unless a
  siege has an active siege tower deployed (code reading of v1.5.7 and v1.4.8, not run).

So each slot's global frame must sit on dry ground at terrain height (attackers) or on the wall
walkway (defenders). The xscene `align_to_terrain` flag on the slot was not proven to be applied
at runtime; treat the stored Z as authoritative.

Not verified live: which of "over water", "floating" and "buried" actually blocks the pick.

Related: [[siege-spawner-scene-requirements]], [[campaign-siege-engine-registration-numbers]]
