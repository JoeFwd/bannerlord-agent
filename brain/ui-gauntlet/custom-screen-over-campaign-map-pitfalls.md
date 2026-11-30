---
name: custom-screen-over-campaign-map-pitfalls
description: Four traps of a mod's own Gauntlet screen pushed over the campaign map - reversed list order, a hotkey dead while paused, a campaign that keeps running under the screen, and the hotkey firing over menus.
type: lesson
topic: ui-gauntlet
tags: [gauntlet, screen, campaign-map, hotkey, pause, listpanel]
sources: [TaleWorlds.GauntletUI StackLayout.cs, TaleWorlds.CampaignSystem Campaign.cs, SandBox.View MapScreen.cs (1.5.7)]
updated: 2026-11-29
---

# Custom screen over the campaign map: pitfalls

A mod screen pushed with `ScreenManager.PushScreen(new MyScreen())` over `MapScreen` (no `GameState` of its own) hits four traps. All four were seen live on 1.5.7 and fixed as described.

1. **`StackLayout.LayoutMethod="VerticalBottomToTop"` reverses a bound list.** `StackLayout` treats `HorizontalRightToLeft` and `VerticalBottomToTop` as the reversed orders, so the first item of the `MBBindingList` is drawn last. A `ListPanel` that should read in data order needs `VerticalTopToBottom`.

2. **`CampaignEvents.TickEvent` does not fire while the campaign is paused.** A hotkey polled there works only while time runs. Poll it from `MBSubModuleBase.OnApplicationTick` instead, guarded by `Campaign.Current is not null`.

3. **The campaign keeps ticking under a pushed screen.** `MapState` drives the campaign tick, and it stays the active game state, so time runs on behind the screen (vanilla panels avoid this by being game states). The screen must stop the clock itself and put it back:

   ```csharp
   _modeBefore = campaign.TimeControlMode;
   _wasLocked = campaign.TimeControlModeLock;
   campaign.SetTimeControlModeLock(false);
   campaign.TimeControlMode = CampaignTimeControlMode.Stop;
   campaign.SetTimeControlModeLock(true);
   // on finalize: unlock, restore _modeBefore, re-apply _wasLocked
   ```

   The lock is there so that nothing behind the screen (a wait menu, for one) starts the clock again; the setter ignores writes while `TimeControlModeLock` is set.

4. **`ScreenManager.TopScreen is MapScreen` is also true over settlement menus, the escape menu, the encyclopedia and map conversations.** They are layers or views of `MapScreen`, not screens. A map-only hotkey must also check `MapScreen.IsInMenu`, `MapScreen.IsEscapeMenuOpened`, `MapScreen.EncyclopediaScreenManager?.IsEncyclopediaOpen` and `Campaign.Current.ConversationManager.IsConversationInProgress`. The clan, party and inventory screens are real screens, so `TopScreen` already excludes them.

To offer the screen from settlement menus, add the game-menu option to `town`, `castle`, `village` and to the wait menus `town_wait_menus` and `village_wait_menus`; the wait menus list only their own options.

A key press injected with `PostMessage` may not register as the `Exit` hotkey of `GenericPanelGameKeyCategory`; reading `InputKey.Escape` on the layer as well covers both.

Related: [[gauntlet-sprite-atlas-repack-workflow]]
