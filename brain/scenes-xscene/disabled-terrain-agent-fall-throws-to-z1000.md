---
name: disabled-terrain-agent-fall-throws-to-z1000
description: In a scene with <terrain enabled="false"/>, an agent that briefly loses floor collision (door frame, seam) is set to z=1000 by the engine and ends far above the scene; an enabled terrain with node_size >= 20 avoids both this and the editor's node-size assert
type: lesson
topic: scenes-xscene
tags: [terrain, interior, agent, physics, fall, node-size]
sources: [DADG dadg_dungeon_b playtest 2026-12-11, dungeon-tp diagnostic log]
updated: 2026-12-11
---

**Fact.** In a scene whose terrain is disabled, the engine's fall recovery has nothing to land the agent on.
When an agent briefly loses its floor, it gets thrown out of the scene. Examples are a door frame
that knocks the player into the fall state, or a gap between two floor pieces.
- **What it looks like:** in one frame, the native code sets the agent's z to exactly `1000.00`. Over the
  next frames z jumps around (20.8, 947, 156, …), then climbs to about 2521 and stays there.
- **No managed code is involved:** a prefix on `Agent.TeleportToPosition` never fires.
- **With terrain enabled, it doesn't happen:** the same walk in the same scene works, even when the terrain
  node is nowhere near the agent.

**Fix.** Keep `<terrain enabled="true" …>` with a `node_size` of at least 20.
- **Why 20:** no vanilla scene uses less. A node size of 1 trips the editor assert `terrain_node_size > 1.0f`.
- **`terrain.bin` is unaffected:** it stores the node count and the height samples, not the node size, so
  raising `node_size` needs no binary change. A one-node terrain sits at the scene origin and is never seen
  from an interior placed elsewhere.
- **The fall is still the trigger:** fix the door frame or floor seam in the editor as well. Terrain only makes
  the recovery harmless.

**Evidence.** In DADG's `dadg_dungeon_b`, the player was thrown out at the top of the stairs, in the upper
room's doorway. That started after the scene's 1 m terrain was disabled to silence the assert. Restoring the
terrain stopped the jump.

Related: [[prison-break-stealth-scene-requirements]]
