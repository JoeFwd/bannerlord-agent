---
name: wanderer-introduction-hardcodes-imperial-capital
description: Bannerlord 1.5.7 wanderer introductions dereference settlement town_ES4 without a null check when setting IMPERIALCAPITAL.
type: lesson
topic: campaign-map
tags: [conversation, wanderer, total-conversion, settlement, nre]
sources: [BannerlordSearch.Source 1.5.7 LordConversationsCampaignBehavior.cs lines 1754-1768, Rider live exception inspection 2026-11-27]
updated: 2026-11-27
---

Bannerlord 1.5.7's `LordConversationsCampaignBehavior.conversation_wanderer_introduction_on_condition` assumes a settlement with StringId `town_ES4` exists. It sets `IMPERIALCAPITAL` with `Settlement.FindFirst(x => x.StringId == "town_ES4").Name`, without a null check. A total conversion that removes that settlement crashes during a wanderer introduction, before the backstory text is selected. Changing backstory strings alone cannot prevent the dereference.

Evidence: the 1.5.7 source package contains the dereference at line 1762. A live Rider stop on 2026-11-27 showed a `NullReferenceException` at this statement; evaluating the identical settlement lookup returned null. A fix needs to adapt this lookup to the conversion's capital or provide a safe replacement for its name; merely pre-setting the text variable leaves the failing statement in place.

A public-API alternative to patching this private method is a higher-priority NPC line for the same input token. `ConversationManager.ProcessPartnerSentence` requests `GetSentenceOptions` with `processAfterOneOption: false`, and that loop returns on its first successful NPC condition. Own both the detailed-story path and its generic fallback so the unsafe condition is never evaluated for a valid wanderer. The native condition also maintains a private first-template history, so a replacement must handle repeated templates itself. `Dictionary<CharacterObject, CharacterObject>` is already a registered save container in 1.5.7's `SaveableCampaignTypeDefiner` (line 599); do not add a duplicate container definition.

Related: [[main-map-override-last-module-wins]]
