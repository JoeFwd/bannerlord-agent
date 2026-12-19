---
name: stealth-prison-break-guard-vision-and-cover
description: Prison break spawns 8 guards onto stealth_agent patrol points; guards see through an ~85 degree cone scaled by lighting, and the only scene-side hiding tools are props, StealthBox volumes and StealthIndoorLightingArea volumes.
type: reference
topic: missions-battles
tags: [stealth, prison-break, dungeon, patrol-point, stealthbox, scene-design]
sources: [decompiled v1.5.7 SandBox AlarmedBehaviorGroup, PrisonBreakCampaignBehavior, StealthBox, StealthIndoorLightingArea; SandBox vlandia/empire/sturgia_dungeon_stealth scenes (2026-12-08)]
updated: 2026-12-08
---

# Stealth prison break: guard vision and cover

**Guard count.** `PrisonBreakCampaignBehavior` adds 8 guards to the `prison` location. They spawn on
`PatrolPoint`s whose `SpawnGroupTag`/tag is `stealth_agent` (inside `DynamicPatrolAreaParent` entities
on the `prison_break` level). Points tagged `prison_break_reinforcement_point` only receive phase-2
replacements for guards killed earlier. So a scene with more than 8 `stealth_agent` points leaves some
empty, but a small dungeon with 8+ points packed into one corridor cannot be sneaked through.

**Vision** (`AlarmedBehaviorGroup.GetVisualFactor` / `GetVisualStrength`):
- The target must be in front (`dot(toTarget, look) > 0`). Strength falls off across an elliptical cone of
  about 85.5 degrees horizontal and 51.3 degrees vertical, squared, so peripheral sightings are weak.
- A target inside a `StealthBox` is invisible beyond 1 m when crouched (or always if
  `_coversStandingAgents`). The box is the entity's scaled unit box (z from 0 up), and its mesh is
  removed at init.
- Lighting: without a `StealthIndoorLightingArea` volume, ambient is 0.7 by day and 0.2 by night, and
  sun/moon is 1.0 by day and 0.15 by night. The volume overrides both for points inside it. The engine's
  `GetVisualStrengthOfAgentVisual` multiplies the result, and sightings need a final strength above 0.3.
- Noise (`GetSoundFactor`) is separate: crouch-walk is silent on dry ground, walk is 0.25x and run is 1x.

**How vanilla builds cover.** The vanilla `*_dungeon_stealth` scenes use no `StealthBox` or lighting
volumes. They hide the player with ordinary props on guard sight lines: `crate_a`/`crate_b` (about 0.7 m
tall, stacked in pairs), `bd_barrel_a` (about 1.15 m), flour sacks, barrel heaps and rubble heaps
(`european_castle_wall_a_damaged_heap_b`). Two stacked crates hide a crouching player.

**Placement rules that held up:**
- Gate the props to the `prison_break` level so civilian visits keep their AI paths.
- Keep each footprint on the navmesh and about 0.9 m or more from any patrol or spawn point.
- Set the base about 0.14 m below navmesh height, because navmesh floats above interior floors. Measure
  the offset against hand-placed `sp_guard`/`sp_npc_wait` z.

The navmesh is not cut around added props, so alarmed guards may brush against them while chasing.

Related: [[dadg-prison-break-dungeon-cover]]
