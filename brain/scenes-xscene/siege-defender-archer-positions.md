---
name: siege-defender-archer-positions
description: Siege defenders make one ranged formation per archer_position entity and march it there; a scene with one position on the courtyard floor puts all its archers in the courtyard.
type: lesson
topic: scenes-xscene
tags: [siege, archers, defenders, TacticDefendCastle, ArcherPosition, scene]
sources: [TaleWorlds.MountAndBlade TeamAISiegeDefender ctor, TacticDefendCastle.ManageFormationCounts/DistributeRangedFormations, BehaviorShootFromCastleWalls, ArcherPosition]
updated: 2026-12-12
---

Siege defenders' ranged troops stand wherever the scene's `archer_position` entities are.
- **Where the positions come from:** `TeamAISiegeDefender` collects every entity tagged `archer_position` whose parent is visible. Native's `defender_archer_position` prefab (props_siege.xml) carries that tag.
- **Formation count:** `TacticDefendCastle` makes `min(ArcherPositions.Count, 8 - meleeFormations)` ranged formations (ProperDefense and SallyOut).
- **Where they go:** each formation gets one position and moves straight to it, via `BehaviorShootFromCastleWalls` and `MovementOrderMove`. If the entity has a `TacticalPosition`, its width and direction are used.
- **Which lane a position belongs to:** the nearest defender lane origin (Left, Middle or Right). A `TacticalPosition` side overrides this.

So the number and placement of these entities decide the whole archer defence:
- **One position** means one archer formation.
- **A position on the courtyard floor** means the archers stand in the courtyard and never man the walls.

Vanilla castles have about 4-6 positions, all on wall walks and gatehouse tops.

**Fix:** give each lane at least one position on its flat wall-walk navmesh, at the wall-walk height, a few metres off the ladder heads. Lift any courtyard ones up rather than adding beside them, because each extra position is an extra formation.

**Evidence:** a 2026-12-12 audit of 20 mod siege scenes found 13 with only 1-2 positions, mostly 5-8 m below the wall walk. In one of them (Eilan Donan) the user saw the archers standing in the castle ground.

Related: [[ai-barrier-use-stock-prefab]]
