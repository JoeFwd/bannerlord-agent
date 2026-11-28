---
name: fbx-import-unique-internal-names
description: Importing an FBX whose mesh/skeleton names already exist in another package yields an EMPTY package; reimporting an existing entry keeps obsolete skeletons/animations. Give additive imports unique internal names.
type: lesson
topic: meshes-textures-assets
tags: [fbx, import, tpac, skeleton, morph, identity]
sources: [DADG War Sails rudder/body separation 2026-11-14 and English sail v1->v4 imports 2026-10 (Map repo commit 776ac28, Tools/WarSailsShips/visual-fixes-20261114/RUDDER_IMPORT.md, README.md)]
updated: 2026-11-24
---

# Additive FBX imports need unique internal names

- **Reused names give empty packages.** Separated ship-body FBXs reused the original body mesh names. Importing them as new assets in a new folder produced empty packages, and the original bodies did not change. Renaming the meshes to unique names (`..._body_no_rudder_v1`) fixed it. A mesh's identity is its internal name, not the FBX file name.
- **Reimport accumulates.** Reimporting an existing entry from a corrected FBX kept the obsolete skeletons and scene animations from earlier experiments. The package then held duplicate identities, so a corrected source does not prove the old ones are gone. Instead:
  - give the new source unique internal names (for example `..._v4`)
  - import it as new
  - point the prefab at it
  - remove the old entry only through the editor
- **Morph-animated sails.** Turn **Skeletal Animations** off when you need only geometry and morphs. A source with 200 deforming frames (0-199) compiled to **184 stored morph keys** covering the same interval. The importer drops redundant keys, so check the time span, not the key count.
- **Static Z-up FBX settings:**
  - Convert to unit: metres.
  - Import meshes: ON.
  - Convert to Z-up: OFF.
  - Skeleton, animation and physics import: OFF unless needed.
- There is no supported headless mesh importer. Imports go through the Resource Browser; see [[fbx-edits-need-tpac-reimport]].

Related: [[reimport-keeps-second-material]], [[editor-copy-asset-across-modules]], [[fbx-import-root-package-path-error]]
