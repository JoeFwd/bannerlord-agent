---
name: ws-ship-rudder-and-burning-prefab
description: ShipControllerMachine animates its immediate child named "controller" in preference to a tagged rudder (so a tiller ship needs its own blade driver); ShipBurningSystem needs explicit parent tags, contiguous node indices and separate BurningSoundNodes.
type: reference
topic: war-sails-naval
tags: [war-sails, ship, rudder, fire, prefab]
sources: [DADG ship visual repairs 2026-11-14 (Map repo commit 776ac28, Tools/WarSailsShips/visual-fixes-20261114/REPORT.md), NavalDLC 1.4.8 as read then]
updated: 2026-11-24
---

# Ship rudder visuals and burning-system prefab

**Rudder.** `ShipControllerMachine` animates its immediate child named `controller` (a tiller or whipstaff) in preference to a separately tagged rudder. So on a ship that has a `controller` child, the rudder blade never turns.

DADG fixed this with a small visual-only mission logic. It rotates blades tagged `dadg_rudder_visual` about their resting local UP axis, setting an absolute angle each time so the angle never drifts. A ship with no `controller` child can use the native `rudder_rotation_entity` path instead.

To animate a rudder that is baked into the hull mesh:
- Split the rudder into its own mesh. Give the remaining body a **new unique mesh name**; see [[fbx-import-unique-internal-names]].
- Put the rudder's pivot on the real hinge, which is the raked sternpost edge.
- Apply the inverse transform about that hinge so the neutral pose matches the original exactly.

**Fire.** `ShipBurningSystem` collects its nodes by tag (`FetchEntities`), so every parent must have its tag written explicitly. Node indices must be contiguous and unique. Each entity needs unique instance GUIDs; see [[nested-prefab-definitions-need-prefab-links]].

The native fire particle plays no sound, so add dedicated `BurningSoundNode`s. Empty native fire groups are ignored safely. Place the nodes by casting rays downward onto the body's horizontal surfaces. Do not copy the physics, destructible or damage components from the donor prefab.

Related: [[ws-ship-editor-authoring-steps]], [[ws-ship-upgrade-slot-mechanism]]
