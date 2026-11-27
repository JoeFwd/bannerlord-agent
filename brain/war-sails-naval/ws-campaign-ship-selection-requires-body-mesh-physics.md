---
name: ws-campaign-ship-selection-requires-body-mesh-physics
description: Naval campaign selection builds its capsule from physics on body_mesh itself; a render-only tagged hull produces a zero-radius click target.
type: lesson
topic: war-sails-naval
tags: [war-sails, campaign-map, selection, body_mesh, physics, prefab]
sources: [NavalDLC.View 1.3.7 NavalMobilePartyVisual.InitializePartyCollider decompile, Bannerlord 1.5.7 live debugger comparison, NavalDLC cog_ship_nested mesh_holder.xml]
updated: 2026-11-28
---

# Campaign ship selection requires physics on body_mesh

The entity tagged `body_mesh` must contain the hull physics definition as well as its visual metamesh. A detailed collider on a sibling does not satisfy this contract. `NavalMobilePartyVisual.InitializePartyCollider` calls `GetLocalPhysicsBoundingBox(bodyMeshEntity, false)` and derives the selection capsule radius from its width. A valid tagged entity with zero physics bounds bypasses the missing-entity fallback and produces a zero-radius capsule.

Evidence: a custom cog was visible, at sea, neither rafting nor transitioning, and registered in `MapScreen.VisualsOfEntities`, yet its tagged hull had `HasBody=False` and bounds `(0,0,0)` to `(0,0,0)`. The player's native heavy ship had `HasBody=True` and nonzero bounds. Replacing only the custom party's selection capsule made the map-selection code return a naval party visual; the user confirmed hovering and selecting worked and subsequently reached the caravan conversation.

Fix the prefab rather than retaining that diagnostic capsule. Native cog prefabs put the detailed physics on the tagged visual hull. Preserve collision and rendered geometry frames when consolidating separate entities: collision shapes may already contain the waterline offset, while the render entity applies its own translation. Native `meta_mesh_component` supports `position`, `rotation`, and `scale` attributes, allowing a visual offset to remain on the component while the collision entity stays at identity. Remove the old separate collider to avoid duplicate mission physics.

Do not simply move `body_mesh` onto a collider-only sibling: naval water-effects code retrieves a `MetaMesh` component directly from that tagged entity. Other consumers raycast it for ramming and mast interactions.

Related: [[ws-ship-editor-authoring-steps]], [[setphysicsstate-is-visibility-coupled]]
