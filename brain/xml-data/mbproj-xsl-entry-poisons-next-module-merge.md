---
name: mbproj-xsl-entry-poisons-next-module-merge
description: A project.mbproj file entry that names an .xsl is applied as a transform AND merged as XML, leaving xsl:template nodes that crash the next module's merge with KeyNotFoundException in MBObjectManager.MergeElements
type: lesson
topic: xml-data
tags: [mbproj, xslt, item_usage_sets, merge, mod-compat, crash-on-load]
sources: [Bannerlord 1.5.7 MBObjectManager.GetMergedXmlForNative / CreateMergedXmlFile / MergeElements, ModuleHelper.GetXmlPathForNative / GetXsltPathForNative, offline replay with the shipped TaleWorlds.ObjectSystem.dll and in-game A/B on 2026-12-25]
updated: 2026-12-25
---

A `<file>` entry in `ModuleData/project.mbproj` must name an `.xml`. To run an XSL-only transform on a native-side type (item usage sets, action sets, movement sets...), name an empty `.xml` holding just the root element (`<item_usage_sets/>`) and put the `.xsl` next to it with the same base name.

Why: `GetMergedXmlForNative` takes the entry name as the XML path as written (`GetXmlPathForNative`) and derives the XSL path by replacing the last four characters with `.xsl` (`GetXsltPathForNative`). When the entry itself ends in `.xsl`, both paths are the same file. `CreateMergedXmlFile` then applies it as a transform and also merges it as data, so the stylesheet's `xsl:template` children and its `xmlns:xsl` / `version` attributes land in the merged root.

The module that does this still loads, as long as nothing merges after it. The next module with an entry of the same id crashes: `MergeElements` groups the existing root children by name and looks each group up in the XSD element dictionary, and `xsl:template` is not in it, so it throws `KeyNotFoundException` (unhandled, CLR exception code `0xE0434352` in the rgl log). This only happens for ids that have an XSD in `XmlSchemas/` (`soln_item_usage_sets.xsd` exists); without one the merge just appends.

When it fires: not at launch. The startup merge covers action types, skins and action sets; movement sets, monster usage sets, item usage sets and holsters go through `CreateProcessedModuleDataXMLForNative` when a game starts (save load or new game). A main-menu smoke test will not catch it.

Checking without the game: load `TaleWorlds.ObjectSystem.dll` in Windows PowerShell 5.1, call `XmlResource.ReadXsdFileAndExtractInformation(xsd)`, build the two lists the way `GetMergedXmlForNative` does from each module's mbproj in load order, and call `MBObjectManager.CreateMergedXmlFile(list, xsltList, true)`. It reproduces the exception in seconds and lets you diff the merged document before and after a fix.

Related: [[gametext-xslt-runs-before-paired-xml]], [[same-id-xml-objects-merge-by-xsd]], [[bannerlord-xml-load-abort-semantics]]
