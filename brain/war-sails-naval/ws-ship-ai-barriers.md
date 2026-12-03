---
name: ws-ship-ai-barriers
description: War Sails ships keep AI crews on deck with a barrier_holder child of _barrier_ai_04x04m_nested walls (bo_barrier, ai_limiter, x-centred, rising from the origin); NavalDLC hides them only on abandonment, and each attachment point carries its own connection_barrier that drops while a bridge is attached
type: reference
topic: war-sails-naval
tags: [war-sails, barrier, ai_limiter, bo_barrier, barrier_holder, boarding, connection_barrier, ship-prefab]
sources: [NavalDLC 1.3.7 MissionShip.PrepareForAbandonment, ShipAttachmentMachine/ShipAttachmentPointMachine decompile, nested_prefabs_packed.xml, vanilla cog_ship_nested/barrier_holder.xml]
updated: 2026-12-03
---

# War Sails ship AI barriers

A ship prefab stops AI agents walking or being shoved off a deck with a child entity named
**`barrier_holder`** (mobility 1) whose children are instances of the NavalDLC nested prefab
**`_barrier_ai_04x04m_nested`** (prefab guid `{9BD386F0-C474-49AE-8186-84C2AB767424}`, mesh
`{0A729F85-0B54-409E-9F52-28D45D2FC277}`).

- Prefab body: shape `bo_barrier`, flags `ai_limiter` + `moveable`, `move_to_batched_kinematic`,
  visible only when editing. `ai_limiter` collides with AI agents only; the player passes.
- Geometry: `bo_barrier` is a thin wall **centred in local X**, thin in Y, and **rising from the
  origin in Z** (scale 4x1x4 = 4 m long, 4 m tall). A wall from (x1,y1) to (x2,y2) is: position =
  midpoint at base z, yaw = atan2(dy, dx), scale = (length, 1, height). Put the base about 0.2 m
  below the deck and the wall ~0.2 m outboard of the navmesh edge.
- Vanilla cog: walls round the aft castle (sides, stern, front edge with a gap at the stair) and
  the bow/stern ends; **no walls amidships**, where boarding happens.
- Native code: only `MissionShip.PrepareForAbandonment` touches them; it hides every child with
  `Barrier`, `Barrier3D` or `AILimiter` so crews can jump ship. `CreateShipEntityForCache` strips
  `barrier_holder` from the campaign visual copy.
- Boarding: every `attachment_point_machine_nested` already holds its own 1.65 m
  `_barrier_ai_04x04m_nested` tagged `connection_barrier` at local y 0.839 (outboard). Its
  `RampBarrier` is shown while no bridge is attached and hidden while one is. Leave a gap in your
  own walls at each attachment point; the native barrier closes it. Leave rope climbers open too
  (no native barrier there).

Related: [[ws-ship-navmesh-boarding-face-rules]], [[ws-ship-deck-stairs-need-collision]], [[ws-climber-yaw-convention]]
