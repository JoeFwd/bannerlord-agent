---
name: deployment-point-on-civilian-level-crashes-visit
description: A siege DeploymentPoint entity tagged with the civilian scene level loads in peaceful town/castle visits; with no siege weapon under it, DeploymentPoint.SetBreachSideDeploymentPoint throws a NullReferenceException at mission start and the visit crashes.
type: lesson
topic: scenes-xscene
tags: [scene, upgrade-level, civilian, deployment-point, siege, nullreferenceexception]
sources: [DADG Carisbrooke_castle crash 2026-12-12 (Rider first-chance NRE, v1.3), decompiled DeploymentPoint.AfterMissionStart]
updated: 2026-12-12
---

Siege deployment placeholders (`siege_deployment_placeholder_part_a/_b`, script `DeploymentPoint`) must carry
the `siege` level plus `level_1..3`, never `civilian`. A visit mission activates `base + civilian + level_N`
(e.g. scene mask 19 = base, civilian, level_2), so a point tagged `civilian` is loaded there.

Evidence: `DeploymentPoint.AfterMissionStart` collects the siege weapons under the point. When it finds none, it
calls `SetBreachSideDeploymentPoint`, which reads `(_weapons.FirstOrDefault(w => w is SiegeTower) as
IPrimarySiegeWeapon).WeaponSide`. With an empty list that is null, so the game throws from
`Mission.AfterStart` while it is still loading. In a siege the points sit on the siege level, and their weapons
spawn with them.

Check: list every entity with `<script name="DeploymentPoint">` and its direct `<levels>`. Any of them with
`civilian`, or without `siege`, is a defect. Prefab definitions with only `base` are fine.

Related: [[campaign-map-siege-slot-picking]], [[siege-spawner-scene-requirements]], [[dadg-deployment-point-civilian-crash-2026-12]]
