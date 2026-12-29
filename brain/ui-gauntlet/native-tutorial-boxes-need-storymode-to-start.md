---
name: native-tutorial-boxes-need-storymode-to-start
description: The native tutorial box system (GauntletTutorialSystem) is only started by StoryMode.GauntletUI; in a campaign where the StoryMode submodules do not run, a mod must call OnInitialize itself or no tutorial box ever shows.
type: lesson
topic: ui-gauntlet
tags: [tutorial, storymode, gauntlet, campaign, 1.5.7]
sources: [DADG siege outfit tutorial playtest 2026-12-24 (v1.5.7), SandBox.GauntletUI.Tutorial.GauntletTutorialSystem, StoryMode.GauntletUI.StoryModeGauntletUISubModule]
updated: 2026-12-24
---

# Native tutorial boxes only run when something starts the tutorial system

`SandBox.GauntletUI.Tutorial.GauntletTutorialSystem` is a global layer that lives in SandBox, but
its only caller of `OnInitialize()` is
`StoryMode.GauntletUI.StoryModeGauntletUISubModule.OnGameInitializationFinished` (when
`game.GameType.RequiresTutorial`), with `OnUnload()` in its `OnGameEnd`. If the StoryMode
submodules are not among `Module.CurrentModule.CollectSubModules()`, `GauntletTutorialSystem.Current`
stays null: nobody raises `CollectAvailableTutorialsEvent`, and a mod's `[Tutorial]` item is never
even constructed. Having StoryMode in the module list is not enough.

**Fix without Harmony.** Call `GauntletTutorialSystem.OnInitialize()` from the mod's own
`OnGameInitializationFinished` and `GauntletTutorialSystem.OnUnload()` from `OnGameEnd`. Both are
safe to repeat (`OnInitialize` does nothing while `Current` is set, `OnUnload` nothing while it is
null), so they coexist with StoryMode doing the same.

**How a mod adds a box** (all native extension points):

- A `[Tutorial("Id")]` class deriving `TutorialItemBase`, found by reflection over the active game
  assemblies and created with a parameterless constructor. It names its context
  (`GetTutorialsRelevantContext`, e.g. `TutorialContexts.InventoryScreen`), its activation and
  completion conditions, `Placement` and `HighlightedVisualElementID`.
- Listen to `CampaignEvents.CollectAvailableTutorialsEvent` and add a `CampaignTutorial("Id", priority)`
  while the tutorial is owed; listen to `OnTutorialCompletedEvent` and persist "seen" yourself.
- Texts are GameTexts `str_campaign_tutorial_title.<Id>` and `str_campaign_tutorial_description.<Id>`.
- The box shows its close button only when the item sets `MouseRequired = true`.

**Evidence.** DADG campaign on v1.5.7 with StoryMode in the module list: a probe logged
`requiresTutorial=True system=none` and no StoryMode submodule in `CollectSubModules()`. After a
manual `OnInitialize()` the item was created and the box showed on the inventory screen. Why the
StoryMode submodules were absent was not established.

**Debugging trap.** `CampaignEvents.TickEvent` does not fire while the campaign is paused, so a
probe on it prints nothing until time runs (see [[custom-screen-over-campaign-map-pitfalls]]).

Related: [[custom-screen-over-campaign-map-pitfalls]]
