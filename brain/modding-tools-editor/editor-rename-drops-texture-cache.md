---
name: editor-rename-drops-texture-cache
description: A native Resource Browser rename deletes the texture's RuntimeDataCache .rdc; Reimport and Save do not rebuild it, an editor restart does (byte-identical). "File read failed! verify your installation" = that missing .rdc.
type: lesson
topic: modding-tools-editor
tags: [editor, rename, rdc, runtimedatacache, texture, tpac]
sources: [DADG War Sails carrack-window texture rename 2026-09-29 (Map repo commit 776ac28, Tools/WarSailsShips/material-dependency-audit/carrack-window-editor-crash-2026-09-29.md), rgl_log_78804 / 47056]
updated: 2026-11-24
---

# Native rename drops the texture cache until restart

Renaming a texture in the 1.4.8 Resource Browser keeps its GUID, import settings and source PNG. The editor renames the PNG too, and writes the path with a double slash (`AssetSources//name.png`). The rename also deletes the `.rdc` that holds the compiled pixels. After that:

- Context-menu **Reimport** and Texture Inspector **Save** both report success but do not recreate the `.rdc`. The thumbnail goes blank. The log shows `Unable to find data <name>::Texture pixel data`.
- Opening the texture logs the exact missing `RuntimeDataCache/<GUID>.rdc` path. It then shows `File read failed! Please try to verify your installation!`. Dismissing that dialog exited the editor. The error means a module cache file is missing; the game install is not corrupt.
- **The next editor startup** runs `validate_rdc`. It recompiles the texture and writes the `.rdc` back, byte-identical to the file before the rename. So restart the editor before using the texture.

The `.tpac` is a small metadata file (569 bytes, no pixel data). The GUID at byte offset 8 is the package identity (`AssetPackage.Guid` in TpacTool). In practice the `.rdc` was named after that GUID, but TpacTool does not prove that the GUID points to the `.rdc`.

A `.tpac.ptemp` that is byte-identical to its `.tpac` does not indicate unsaved work.

Never write `.rdc` files by hand. A related failure is [[animation-clip-rename-breaks-resources]].

Related: [[material-texture-pick-native-av]], [[banner-icon-psd-autoimport]]
