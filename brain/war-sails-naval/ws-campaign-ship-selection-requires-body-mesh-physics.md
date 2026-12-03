---
name: ws-campaign-ship-selection-requires-body-mesh-physics
description: Naval campaign selection sizes its click capsule from the X/Y physics bounds of body_mesh; a render-only hull gives a zero-radius target. Fix with a disabled hull-shape body on body_mesh, never by moving the visual offset onto meta_mesh_component position (sinks crews into the deck).
type: lesson
topic: war-sails-naval
tags: [war-sails, campaign-map, selection, body_mesh, physics, prefab]
sources: [NavalDLC.View 1.3.7 NavalMobilePartyVisual.InitializePartyCollider decompile, Bannerlord 1.5.7 live debugger comparison, NavalDLC cog_ship_nested mesh_holder.xml]
updated: 2026-12-03
---

# Campaign ship selection requires physics on body_mesh

The entity tagged `body_mesh` must contain the hull physics definition as well as its visual metamesh. A detailed collider on a sibling does not satisfy this contract. `NavalMobilePartyVisual.InitializePartyCollider` calls `GetLocalPhysicsBoundingBox(bodyMeshEntity, false)` and derives the selection capsule radius from its width. A valid tagged entity with zero physics bounds bypasses the missing-entity fallback and produces a zero-radius capsule.

Evidence: a custom cog was visible, at sea, neither rafting nor transitioning, and registered in `MapScreen.VisualsOfEntities`, yet its tagged hull had `HasBody=False` and bounds `(0,0,0)` to `(0,0,0)`. The player's native heavy ship had `HasBody=True` and nonzero bounds. Replacing only the custom party's selection capsule made the map-selection code return a naval party visual; the user confirmed hovering and selecting worked and subsequently reached the caravan conversation.

Fix the prefab rather than retaining that diagnostic capsule. The capsule uses only the X/Y extent of the bounds, so the body on `body_mesh` only needs the right footprint. Its height does not matter.

**Do not move a hull's visual offset onto `meta_mesh_component position=`.** When the collision shape already has the waterline offset built in, it is tempting to put the collision on `body_mesh` at identity and move the hull's entity translation onto the mesh component. Tried 2026-11-28. In naval battles the hull then rendered at the wrong height (about the size of the offset), and crews walking the unchanged ship navmesh looked sunk into the deck. Campaign selection still worked, so the breakage only showed up in battle.

Working layout (user-confirmed in-game 2026-12-03):
- The hull entity keeps its `<transform>` offset and plain metamesh.
- The real collision stays on a separate sibling entity at identity, with `move_to_batched_kinematic`.
- The `body_mesh` entity also gets a copy of the hull shape with body flags `disabled` + `moveable` and no batching. That gives the map capsule its footprint while staying out of battle physics.

Do not simply move `body_mesh` onto a collider-only sibling: naval water-effects code retrieves a `MetaMesh` component directly from that tagged entity. Other consumers raycast it for ramming and mast interactions.

Related: [[ws-ship-editor-authoring-steps]], [[setphysicsstate-is-visibility-coupled]]
