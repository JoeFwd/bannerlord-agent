---
name: character-creation-roster-needs-horse
description: Character creation's age-menu flow dereferences the selected equipment roster's Horse and HorseHarness, so every battle set a culture's character creation can pick needs both
type: lesson
topic: xml-data
tags: [character-creation, roster, equipment, horse, xml]
sources: [dadg runtime-evidence/character-creation-mount-rosters (2026-07-21)]
updated: 2026-11-29
---

# Character creation rosters need a horse and harness

The character-creation age-menu flow dereferences `Horse` and `HorseHarness` of the selected equipment roster. Every battle set that character creation can pick must therefore have both slots filled, or the flow crashes. There must also be a single `player_char_creation_default` roster for Empire.

A mod that strips vanilla `EquipmentRoster` nodes must also re-add the rosters War Sails (NavalDLC) uses for its `seafarer` and `shipmaster` backgrounds, per culture: parents, childhood age, education age and player, from `NavalDLC/ModuleData/naval_equipment_sets.xml`. A missing player roster throws a `NullReferenceException` in `GetAdultMenuNarrativeMenuCharacterArgs` on Next (and in `GetYouthMenuNarrativeMenuCharacterArgs` on Back); a missing parent roster only shows naked parents. A roster naming a stripped item fails the same way when its harness slot ends up empty.

Related: [[reused-culture-needs-complete-data]], [[banner-editor-shield-texture-nre]], [[character-creation-roster-requirements]]
