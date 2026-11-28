---
name: hideout-mission-runs-in-stealth-mode
description: HideoutMissionController puts the whole hideout mission in MissionMode.Stealth (decompiled as (MissionMode)4), yet agents still spawn with battle equipment
type: lesson
topic: missions-battles
tags: [hideout, mission-mode, stealth, equipment]
sources: [1.5.7 HideoutMissionController.InitializeMission, 1.4.8 same]
updated: 2026-11-26
---

# Hideout missions run in MissionMode.Stealth

`HideoutMissionController.InitializeMission` calls `Mission.SetMissionMode((MissionMode)4, true)`, and `4` is
`MissionMode.Stealth`. The mode only changes to `CutScene` (9) for the boss cinematic, then goes back to the
old mode, so the whole fight runs in Stealth. `HideoutAmbushMissionController` also starts in Stealth and switches
to `Battle` (2) later.

Agents still use **battle** equipment: `OnCreated` sets `DoesMissionRequireCivilianEquipment = false`.

Trap: a search for `MissionMode.Stealth` misses this because the decompiler writes the numeric cast. Search for
`SetMissionMode((MissionMode)4` as well.

Any mod that chooses equipment from `Mission.Mode == Stealth` treats every hideout agent as a stealth spawn.
`Mission.IsFriendlyMission` also defaults to `true`. Only `MissionGauntletBattleScore` sets it to false, so it is a
weak signal for "battle".

Related: [[dadg-hideout-troops-naked-stealth-pool]]
