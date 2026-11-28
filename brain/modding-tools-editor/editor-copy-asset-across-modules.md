---
name: editor-copy-asset-across-modules
description: How to give a module its own copy of another module's material (Duplicate, Rename, context-menu Cut, Paste), plus Resource Browser import quirks - ~255-char multi-file picker limit, partial changed-file popup, inspector auto-fill of _n/_s.
type: howto
topic: modding-tools-editor
tags: [editor, material, texture, resource-browser, module-order, import]
sources: [DADG War Sails material copies Scenes -> Map 2026-09-29 (Map repo commit 776ac28, Tools/WarSailsShips/README.md and HANDOFF.md)]
updated: 2026-11-24
---

# Copying a material into another module through the editor

Use this to fix [[mesh-material-from-later-module-warning]] when the mesh cannot move. The fix gives the module that loads earlier its own material and textures, each with a **new identity**.

1. In the Resource Browser, right-click the source material and choose **Duplicate**. This creates `<name>1`. Then **Rename** it to a unique name.
2. Right-click the copy and choose **Cut**. Select the target module's `Assets`, right-click the empty grid, and choose **Paste**. The context-menu Cut works; **Ctrl+X does not**. The copy gets a new GUID and keeps the shader, flags and scalar values.
3. Import renamed copies of the source PNGs into the target module. They get new GUIDs and keep the same format, size and mip count. **Use all-lowercase names**; see [[material-texture-pick-native-av]].
4. In the Material Inspector, picking the `_d` diffuse also fills the matching `_n` and `_s` slots. Check every slot before you click **Save**.
   - Keep any slot that points at a Native texture.
   - Copy slot values from the source material, not from the file-name stems.
5. Rename the material in the copied FBX sources. Then **Reimport** each existing geometry entry. Do not use Import New, which creates a duplicate entry. Afterwards check each slot's primary binding; see [[reimport-keeps-second-material]].

Import quirks seen on 1.4.8:
- The Windows file picker accepts several quoted file names. A list longer than about 255 characters was truncated and the import failed. Batches under 200 characters worked.
- PNG imports show no settings dialog.
- When several sources change, the editor offers a changed-file popup. Accepting it reimported only 3 of 6 changed sail FBXs. Check every package afterwards and **Reimport** any it missed.
- Rename a material inside an FBX with a structured edit. A raw string replace breaks the file, because binary record lengths change. See [[fbx-reexport-must-preserve-material-names]].

Related: [[tpac-material-binding-trailer]], [[fbx-import-unique-internal-names]]
