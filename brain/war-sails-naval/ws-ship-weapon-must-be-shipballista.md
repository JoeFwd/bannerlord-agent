---
name: ws-ship-weapon-must-be-shipballista
description: A ship's siege weapon has to be a ShipBallista - another RangedSiegeWeapon (e.g. a mod cannon) does no hull damage, aims as if the ship stood still, and crashes MissionShip when the player takes direct control
type: lesson
topic: war-sails-naval
tags: [war-sails, ship-weapon, ballista, cannons, hull-damage]
sources: [NavalDLC.dll v1.5.7 decompiled - MissionShip.OnHit, MissionShip.OnSetRangedWeaponControlMode, ShipBallista.ShootProjectileAux/GetGlobalVelocity, NavalShipsLogic.AddShipSiegeEngineMissile]
updated: 2026-12-23
---

# A ship weapon must be a ShipBallista

MissionShip accepts any `RangedSiegeWeapon` as its `ShipSiegeWeapon`, but only a `ShipBallista` (or a subclass) works there.

What breaks with another class, such as a mod's cannon built on `RangedSiegeWeapon`:

- **No hull damage.** `MissionShip.OnHit` deals hull damage only when `ShipsLogic.IsMissileFromShipSiegeEngine(missileIndex)` is true. A missile counts only after `NavalShipsLogic.AddShipSiegeEngineMissile(missile)` registers it, and only `ShipBallista.ShootProjectileAux` calls that. Another weapon still kills agents but never damages ships. This also holds for shore guns firing at ships.
- **Crash on direct control.** `MissionShip.OnSetRangedWeaponControlMode` runs `(ShipSiegeWeapon.Ai as ShipBallistaAI).SetIsUnderDirectControl(value)` with no null check. Any other AI class causes an NRE when the player switches to ranged-weapon control. `ShipBallistaAI` is sealed and its constructor takes a `Ballista`.
- **Aim from a moving ship.** `ShipBallista` overrides `GetGlobalVelocity` (ship velocity at the muzzle), `GetTargetReleaseAngle` and `GetEstimatedTargetMovementVector`. Ballistics that assume a stationary gun miss from a moving deck.
- **Friendly fire.** `ShipBallista.CheckFriendlyFireForObjects` refuses shots through allied ships' bounding boxes. Nothing checks the gun's own ship, so a wide `HorizontalDirectionRestriction` can shoot into its own rigging.

To make a new ship gun, subclass `ShipBallista` (in an assembly loaded only with NavalDLC), or keep `ShipBallista` and add effects around it. `HorizontalDirectionRestriction` is the *full* arc (vanilla default π/2, so ±45°). The fire sound is the protected `RangedSiegeWeapon.FireSoundIndex`, played on entering `WeaponState.Shooting`.

Related: [[ws-one-siege-weapon-per-ship]], [[ws-ship-ballista-prefab-requirements]], [[ws-ship-deck-crew-capped-by-spawn-frames]]
