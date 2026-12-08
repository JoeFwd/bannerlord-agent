---
name: same-id-xml-objects-merge-by-xsd
description: From v1.3, two XML files defining the same object id are merged element by element using the XSD (unique keys, AlwaysPreferMerge), not appended; v1.2 appended and the last definition won.
type: lesson
topic: xml-data
tags: [xml, merge, xsd, override, party-templates, war-sails]
sources: [Bannerlord 1.3.15 MBObjectManager.MergeTwoXmls / MergeElements / MergeElementAttributes, XmlResource.ReadXsdFileAndExtractInformation, XmlSchemas/partyTemplates.xsd, Bannerlord 1.2.12 MBObjectManager.MergeTwoXmls]
updated: 2026-12-08
---

From v1.3, when two registered XML files define an object with the same id, Bannerlord merges them into one
element before deserializing. A later file can add or change part of an object without restating the rest.

How `MBObjectManager.MergeElements` works (1.3.15):
- **Matching:** children are matched by the XSD's `xs:unique` / `xs:key` fields (e.g. `MBPartyTemplate` by `@id`).
  A match merges recursively; no match appends.
- **Attributes:** the later file's attributes overwrite the earlier one's, one by one.
- **AlwaysPreferMerge:** an element annotated `<appSpecificNote>AlwaysPreferMerge</appSpecificNote>` in the XSD
  (e.g. `stacks` and `ship_hulls` in `partyTemplates.xsd`) always merges into the existing one of that name.
- **Children with no unique key** (e.g. `PartyTemplateStack`) are appended. Restating them duplicates them.
- **Full replace:** `_replaceWhileMerging="true"` on the later element replaces the earlier element's attributes
  and children.
- **No XSD for the resource:** files are appended as before.

v1.2.12 `MergeTwoXmls` only appended (`Root.Add(...)`). The object was then deserialized once per copy, and most
`Deserialize` methods reset their lists, so the last full definition won. A partial override written for 1.3
(e.g. `<stacks />` plus `<ship_hulls>`) would wipe the troops on 1.2.

Uses:
- **Optional-DLC add-ons without XSLT:** define the object in an always-loaded file, and add the DLC-only children
  (War Sails `ship_hulls`) under the same id in a file that only loads with the DLC.
- **Required children:** each file is still validated alone, so keep them, empty (`<stacks />`) if needed.

Never point an always-loaded file at an id that only a DLC defines. The reference resolves to an unregistered
presumed object that never deserializes, so its lists stay null (e.g. `ShipHulls` NREs in
`Clan.HasNavalNavigationCapability`).

Related: [[gametext-xslt-runs-before-paired-xml]], [[bannerlord-xml-load-abort-semantics]]
