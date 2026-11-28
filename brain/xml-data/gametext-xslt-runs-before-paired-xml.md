---
name: gametext-xslt-runs-before-paired-xml
description: Bannerlord applies each registered resource's XSL to accumulated XML before merging the resource's own XML definitions.
type: lesson
topic: xml-data
tags: [gametext, xml, xslt, loading, merge]
sources: [Bannerlord 1.5.7 MBObjectManager.GetMergedXmlForManaged and CreateMergedXmlFile, Bannerlord XmlSchemas/GameText.xsd]
updated: 2026-11-28
---

A registered GameText resource may have both an XML file and a matching XSL file. Bannerlord applies its XSL to the accumulated document first, then merges its XML. It does not merge every XML file and apply every transform afterwards.

In 1.5.7, `MBObjectManager.GetMergedXmlForManaged` builds aligned XML/XSL lists in registration order. `CreateMergedXmlFile` applies `xsltList[i]` before loading and merging `toBeMerged[i]`. XSL-only registrations are supported through an empty XML path. `GameText.xsd` identifies strings by their `id` attribute.

This order lets one paired resource remove native entries and supply replacement definitions with the same IDs. A validator that merges the replacement XML before applying the paired removal XSL will incorrectly report those replacements as absent. Consolidating several transforms into one pair requires comparing the loaded result, including standalone definitions and tags, rather than just comparing template counts.

Related: [[english-localization-uses-inline-source]], [[bannerlord-xml-load-abort-semantics]]
