---
name: ws-ship-editor-authoring-steps
description: Editor-only steps that turn a custom ship prefab into a War Sails ship - SaveNavMeshFromLocal (a raw navmesh.bin is not the runtime asset), Volume_generator floaters, EditorShipPhysics, Cloth Editor save (ShipClothFixer is not a bake). None can be done offline.
type: howto
topic: war-sails-naval
tags: [war-sails, ship, prefab, navmesh, buoyancy, floaters, cloth, editor]
sources: [installed NavalDLC.dll (MissionShip, EditorShipPhysics, ShipClothFixer, SailVisual) as read 2026-09-29, https://moddocs.bannerlord.com/war-sails/ship_creation/, DADG ship conversion (Map repo commit 776ac28, Tools/WarSailsShips/native-authoring-fixture/README.md)]
updated: 2026-11-24
---

# War Sails ship: the editor-only steps

The official ship guide lists these separate requirements:
- a root carrying `MissionShip`, `NavalPhysics` and the other root scripts (nine in total)
- a **convex movable root body**, which drives buoyancy
- floaters
- a control point
- climbers
- attachment machines
- a deck navmesh
- mission ship XML and hull XML

All child bodies must be movable. A `kinematic_batch_entity` sits at identity, with `batched_physics_entity`, `simulated` and `ray_cast` children. A legacy scene collider that includes the upper works is not a buoyancy hull.

Four steps exist only as editor buttons and have no file-level equivalent:

1. **Ship navmesh.**
   - Place the ship root at identity in a scene that holds the local navmesh.
   - Select **all** local faces and set `MissionShip.NavMeshPrefabName` on the root.
   - Click **SaveNavMeshFromLocal**. It calls `Scene.SaveNavMeshPrefabWithFrame(name, root.GetGlobalFrame())`.

   A scene `navmesh.bin` is only authoring input. If you set the name string without saving the prefab, the AI has no deck. For boarding face IDs, see [[ws-ship-navmesh-boarding-face-rules]].
2. **Floaters.**
   - On the root `Volume_generator`, tick **Mock Generation**.
   - Adjust **Current Volume Count** and **Floater Volume Width** until the preview covers the submerged hull.
   - Click **Generate Volumes**, which fills `floater_volume_holder`.

   `EditorShipPhysics` finds that holder **by name**. It needs the generated children before it can preview flotation and mass. Do not copy floater coordinates from a native ship.
3. **Sail cloth.** In the **Cloth Editor**, click **Save mesh settings** on each sail cloth mesh. This writes `.tcc` and `.tcm` files, which must ship with the mod. `ShipClothFixer` only collects cloth components, and `SailVisual` has no bake button. For values, see [[war-sails-sail-cloth-requirements]], [[ws-sail-cloth-params-frozen]] and [[ws-sail-vertex-paint-pins]].
4. **Water clipping.** `ship_water_clip` needs an SDF resource made by the native importer. Its source must be a closed mesh of the **dry interior**: the hull clipped above the deck, not the timber skin. A watertight source mesh does not prove the clipping fits.

Calibrate mass, waterline and crew capacity to the actual hull; native values do not transfer.

In `SubModule.xml`, register mission ships before hulls. A hull with no `AvailableSlots` crashes on the first new-game tick; see [[ws-ship-upgrade-slot-mechanism]].

Related: [[ws-ship-rudder-and-burning-prefab]], [[ws-ship-deck-stairs-need-collision]], [[ws-climber-yaw-convention]], [[nested-prefab-definitions-need-prefab-links]]
