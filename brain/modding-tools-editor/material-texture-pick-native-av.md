---
name: material-texture-pick-native-av
description: Picking a texture for a material slot crashed the editor 3x at TaleWorlds.Native.dll+0x907ca8 (unchecked empty name-lookup result); fixed by a native rename of the texture to an all-lowercase name plus an editor restart.
type: lesson
topic: modding-tools-editor
tags: [editor, material, texture, crash, access-violation, case-sensitive]
sources: [DADG War Sails carrack-window crash diagnosis 2026-09-29 (Map repo commit 776ac28, Tools/WarSailsShips/material-dependency-audit/), Windows Application Event 1000 reports, rgl_log_errors_13768/60232]
updated: 2026-11-24
---

# Material slot texture pick: native AV at Native.dll+0x907ca8

Selecting a texture for a material slot crashed the 1.4.8 editor. This happened in both the Material Inspector and the full Material Editor, and in both editor exes. The crash was an access violation at `TaleWorlds.Native.dll+0x907ca8`.

Disassembly shows the cause. The slot-assignment function calls a typed-name resource lookup. It then dereferences the first entry of the result with **no empty check**. That happens before the slot GUID is written and before the `_n`/`_s` auto-complete runs. The lookup compares the name bytes case-sensitively.

The two crashing textures were the only mixed-case names among 22 copies (`..._BaseColor` and `..._NormalOpenGL`). Their material parameters matched a working material exactly, so the parameters were not the cause.

**Repair that worked:**
1. In the Resource Browser, rename the texture to a temporary name, then to the final all-lowercase name. A case-only rename is silently ignored.
2. Restart the editor. The rename drops the texture's cache; see [[editor-rename-drops-texture-cache]].
3. Assign the texture again, then save.

This test does not separate the casing from the registry refresh that the rename and restart also cause. The rule is still cheap to follow: **keep imported asset names all lowercase**.

Diagnosis tips:
- When the editor vanishes, check Windows Application Event 1000 as well as `rgl_log_errors_*.txt`. One of the three crashes left no exception in the RGL log.
- To capture the lookup key, break before `+0x907c9f`. Then read the 16 bytes at RDX, and the string at `[R8+8]` / `[R8+0x10]`.

Related: [[editor-rename-drops-texture-cache]], [[editor-copy-asset-across-modules]]
