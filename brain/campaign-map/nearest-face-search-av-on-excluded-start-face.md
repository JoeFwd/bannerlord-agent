---
name: nearest-face-search-av-on-excluded-start-face
description: MapScene.GetNearestFaceCenterForPositionWithPath hard-crashes (native AccessViolation) when the start face's own terrain type is in the excluded list; vanilla always passes NavigationType.All's list
type: lesson
topic: campaign-map
tags: [navmesh, native-crash, access-violation, mobileparty, campaign-map]
sources: [DADG no-War-Sails soak 2026-11-28, rgl_log_errors_43620.txt, MobileParty.cs:2491, MobilePartyAi.cs:458, AIMoveToNearestLandBehavior.cs:32]
updated: 2026-11-28
---

`Campaign.Current.MapSceneWrapper.GetNearestFaceCenterForPositionWithPath(startFace, targetIsLand, maxDist, excludedTerrainTypes)`
crashed the game with an unrecoverable `System.AccessViolationException` inside
`ScriptingInterfaceOfIMBMapScene.GetNearestFaceCenterForPositionWithPath`. The start face was
River(11), and the excluded list was `GetInvalidTerrainTypesForNavigationType(NavigationType.Default)`,
which contains 11.

All three vanilla callers (`MobileParty.MovePartyToTheClosestLand`,
`MobilePartyAi.GetBestMoveToNearestLandBehavior` and `AIMoveToNearestLandBehavior`) pass the
list for `NavigationType.All`, which never excludes the water or river face the party is
leaving. Treat "start face terrain ∉ excluded" as a precondition. A managed try/catch can't
recover from the AV.

Rescuing a party from bad terrain: send it back to a position recorded while it was on valid
terrain, rather than running this search with a capability-specific list.

Evidence: the first live firing of a mod's "move off invalid terrain" nudge crashed on Spring 11.
With the search replaced by the last-valid-position nudge, a 30-day soak from the save made just
before the crash ran clean. The crash was inferred from the vanilla argument difference, not
isolated in a minimal repro.

Related: [[failed-party-path-retried-every-frame]]
