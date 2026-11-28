---
name: english-localization-uses-inline-source
description: English uses inline TextObject source text; adding English entries to a language catalogue does not override C# dialogue literals.
type: lesson
topic: campaign-map
tags: [dialogue, localization, english, xml]
sources: [Bannerlord 1.5.7 LocalizedTextManager.LoadLocalizationXmls and LoadLanguage, Bannerlord 1.5.7 MBTextManager.GetLocalizedText]
updated: 2026-11-28
---

English dialogue literals cannot be replaced merely by adding matching localization IDs to an English `std_*_xml.xml` catalogue. English renders the source text supplied inline to `TextObject`. A source catalogue is useful for translation, but its presence is not evidence of an active English override.

In the 1.5.7 managed source, `LocalizedTextManager.LoadLocalizationXmls` discovers `language_data.xml` manifests. `LoadLanguage(LanguageData)` loads the strings section only when `language.StringId != "English"`. Independently, `MBTextManager.GetLocalizedText` returns the inline source for English and calls `LocalizedTextManager.GetTranslatedText` only for other languages. Adding a manifest alone therefore does not fix an English override.

For XML GameText, replace the inline `text` attribute through the mod's registered XML/XSL mechanism. For native C# literals, use an appropriate public dialogue extension or a separately justified code change. Validate the runtime loading path as well as XML syntax and localization IDs.

Related: [[wanderer-introduction-hardcodes-imperial-capital]]
