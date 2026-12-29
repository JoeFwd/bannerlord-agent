---
name: ws-ship-deck-crew-capped-by-spawn-frames
description: War Sails main-deck crew is min(deck spawn frames, hull main_deck_crew_capacity); raising the hull value above the prefab's sp_troop_inner/outer_deck count does nothing
type: lesson
topic: war-sails-naval
tags: [war-sails, ship-hull, crew, spawn-points, prefab]
sources: [NavalDLC.dll v1.5.7 decompiled - MissionShip.DeckFrameCount, MissionShip line ~5006, NavalShipAgents.MissingAgentCountOnMainDeck]
updated: 2026-12-23
---

# Deck crew is capped by the deck spawn frames

`MissionShip` sets `CrewSizeOnMainDeck = Min(DeckFrameCount, ShipOrigin.MainDeckCrewCapacity)`.

- `DeckFrameCount` is the number of `sp_troop_inner_deck` plus `sp_troop_outer_deck` entities in the ship prefab.
- `NavalShipAgents` refills the deck only up to that size, from the rest of `total_crew_capacity` (the lower deck).
- A hull with `main_deck_crew_capacity` above the frame count fights with the frame count. Below it, frames go unused.
- Count the frames before tuning a custom hull, and add spawn points on walkable deck faces to grow the deck crew.
- Read `MissionShip.DeckFrameCount` live rather than grepping the prefab XML. A grep of `sp_troop_inner/outer_deck` tags in two DADG ship prefabs came out one short of the live count each time (27 vs 28, 59 vs 60).

Related: [[ws-ship-weapon-must-be-shipballista]], [[ws-naval-quirks]]
