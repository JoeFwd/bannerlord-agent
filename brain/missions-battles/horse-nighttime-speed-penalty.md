---
name: horse-nighttime-speed-penalty
description: Outdoor mission horses receive a 10 percent nighttime speed penalty through GetEnvironmentSpeedFactor; inspect scene time rather than assuming a map defect.
type: lesson
topic: missions-battles
tags: [horses, movement, speed, night, weather]
sources: ["Bannerlord 1.5.7 AgentStatCalculateModel.GetEnvironmentSpeedFactor", "Bannerlord 1.5.7 SandboxAgentStatCalculateModel.UpdateHorseStats", "Bannerlord 1.5.7 Scene.IsDayTime", "Rider live runtime inspection 2026-11-28"]
updated: 2026-11-28
---

# Horse nighttime speed penalty

Outdoor mission horses receive a 0.9 environment speed multiplier at night. Rain independently adds another 0.9 multiplier. Fog does not enter the base environment speed calculation. A horse that feels slower on one battlefield may therefore be experiencing the mission time and weather rather than defective scene terrain.

In 1.5.7, `AgentStatCalculateModel.GetEnvironmentSpeedFactor` applies the nighttime multiplier when `!agent.IsHuman && !scene.IsDayTime`, inside the outdoor-atmosphere check. `Scene.IsDayTime` uses scene `TimeOfDay`: hours 02:00 through just before 22:00 count as day. `SandboxAgentStatCalculateModel.UpdateHorseStats` multiplies calculated `MountSpeed` by the environment factor. Its campaign weather terrain penalty is separate: the flagged terrain state reduces the speed calculation by 25 percent and dash acceleration by 25 percent.

Live inspection on 2026-11-28 with the War Sails `NavalAgentStatCalculateModel` returned scene hour 22.80091, `IsDayTime=false`, no rain, default terrain weather, and an environment factor of 0.9. Mount speed was 9.001476; dividing out the environment factor gave 10.00164. Horse health was full, walk mode was false, and `GetMaximumSpeedLimit()` was -1, ruling out those alternate explanations in that sample. The Naval environment override had no Harmony patch owners.

For diagnosis, inspect the rider's mount, its `AgentDrivenProperties.MountSpeed`, the active model's `GetEnvironmentSpeedFactor(mount)`, scene time, rain, campaign terrain weather, walk mode and native maximum speed limit. Harness weight can also lower dash acceleration without explaining a map-specific top-speed change.

Related: [[debugger-pause-kills-gabp-game]]
