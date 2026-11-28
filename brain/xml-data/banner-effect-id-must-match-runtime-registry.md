---
name: banner-effect-id-must-match-runtime-registry
description: A stale banner effect XML id resolves to null and crashes the deployment captain tooltip; 1.5.7 uses IncreasedMeleeDamageAgainstMountedTroops.
type: lesson
topic: xml-data
tags: [banner, xml, deployment, nre, version-migration]
sources: [BannerlordSearch.Source 1.5.7 BannerComponent.cs, BannerlordSearch.Source 1.5.7 DefaultBannerEffects.cs, Rider live exception inspection 2026-11-27]
updated: 2026-11-27
---

Banner XML `effect` must match a registered `BannerEffect.StringId`. `BannerComponent.Deserialize` stores the result of `MBObjectManager.Instance.GetObject<BannerEffect>` without validating it. An unresolved id leaves `BannerEffect` null; `OrderOfBattleVM.GetAgentTooltip` dereferences `itemComponent.BannerEffect.Name` during deployment captain selection.

In 1.5.7, `DefaultBannerEffects` registers `IncreasedMeleeDamageAgainstMountedTroops`, and native SandBoxCore banners use that id. The older `IncreasedDamageAgainstMountedTroops` lookup returned null in a live failing session, while the new id resolved. Correct data references rather than suppressing the tooltip exception. Audit all loaded banner components for null effects, since the same defect can affect several items.

Optimized debugger locals can be unavailable or misleading at the throw site. In this case the mapped line pointed at the preceding tooltip-add statement; the parent `OrderOfBattleHeroItemVM.RefreshValues` frame retained `this.Agent`, allowing reliable inspection of its `FormationBanner` and effect.

Changing only the `effect` XML reference of an existing ordinary banner item is save-compatible by the 1.5.7 loading code. ItemObject has no saveable ItemComponent property, and BannerComponent's BannerEffect/BannerLevel are not saveable properties. Campaign.OnInitialize calls InitializeDefaultCampaignObjects for SavedCampaign too; that method loads Items XML. MBObjectManager.LoadXml deserializes each definition onto its presumed object by id, and ItemObject.Deserialize reconstructs the BannerComponent. Preserve the item id and reload the campaign (prefer a game restart); no new campaign or migration is required for this field-only correction. This is source-backed analysis, not a completed live save/load round trip.

Related: [[bannerlord-xml-load-abort-semantics]]
