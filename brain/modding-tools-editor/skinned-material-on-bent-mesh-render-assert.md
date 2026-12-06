---
name: skinned-material-on-bent-mesh-render-assert
description: On 1.5.7 the wEditor dies at TaleWorlds.Native.dll+0x11dc5d with no CLR exception when a mesh_bender child has a *_skinned material on one LOD; the offset is a deliberate kill after a bone-frame renderer assert. How to capture the mesh name with cdb.
type: lesson
topic: modding-tools-editor
tags: [editor, crash, access-violation, mesh_bender, skinning, material, lod, cdb, watchdog, rtti]
sources: [Bannerlord 1.5.7 wEditor TaleWorlds.Native.dll (timestamp 0x6af2ff65) disassembly, cdb full dump 2026-12-06, DADG incident dadg-wattlefence-lod5-skinned-material-editor-crash]
updated: 2026-12-06
---

# Skinned material on a bent mesh kills the editor

**Fact.** In the 1.5.7 editor (`bin\Win64_Shipping_wEditor`), an access violation at `TaleWorlds.Native.dll+0x11dc5d` is not a real bug site. It is a deliberate `mov dword ptr [0], eax` that runs right after this assert fails (`rglRenderer.cpp`, line 0x2425):

`cur_rec->global_bone_frame_offset_ >= 0 || cur_rec->identity_skinning_`

So a render record is drawn **skinned** but has **no bone frames**, and isn't flagged for identity skinning. The proven trigger: a child of a `mesh_bender` entity whose meta-mesh override gives one LOD a skinned material (`wattlefence.lod5` with `plank_e_skinned`, while the other LODs use `plank_e`). Swapping it to the unskinned material fixed it. Nothing reaches the CLR, so Rider's .NET debugger sees nothing. The rgl log stops right after the first shadow-pass shader compiles.

**What is fine.** A skinned body mesh placed with no skeleton at all (the `adam_0` editor mannequin of `body_male_a`/`head_male_a`, used 57 times in vanilla) draws with identity skinning and does not trip this.

**It depends on the camera (inferred).** A far LOD is only drawn beyond its switch distance, so whether a scene crashes can depend on where the editor camera starts.

**Find the offender statically.** In a crashing scene, look for `material="*_skinned"` on `<mesh>` overrides, especially inside entities that carry `<script name="mesh_bender">`. Compare against scenes that load.

**Capture the mesh name when static checks fail (worked 2026-12-06).**
1. Bannerlord's `Watchdog\Watchdog.exe -p <pid>` attaches as a debugger about 11 s after the editor starts. While it is attached, cdb fails with `NTSTATUS 0xC0000048`. A Rider launch also holds the debugger slot (and then the watchdog writes no dump). Stop the watchdog, or attach before it.
2. Attach with `cdb -p <pid> -cf script`. Script: `sxd av`, `sxn clr`, `sxn eh`, `sxn bpe`, then `bu TaleWorlds_Native+0x11dc5b "$$>< C:\\path\\onhit.txt"`. **Double the backslashes**: cdb strips single ones inside quoted breakpoint commands.
3. Make the on-hit script run `.dump /ma` **first** (about 9 GB for a village scene). Don't run `.foreach` walks over `dq`/`dqs` output live: "Integrated managed debugging does not support enumeration of symbols" lands in the token stream and aborts the script.
4. Offline (`cdb -z`): the record is `rdi`, with bone-frame offset at `[rdi+0x10]` and the identity flag at byte `[rdi+0x65]`. `poi(rdi)` is an `rglMesh_vertex_buffer_gpu_holder`. `poi(holder+0x20)` is an `rglMesh`, whose name is stored inline at `+0x28`. Read RTTI class names with `da TaleWorlds_Native + dwo(poi(poi(obj)-8)+0xc) + 0x10`.

Offsets and struct layouts are for this one native build; re-derive them from the assert string after a game update.

Related: [[material-texture-pick-native-av]], [[xscene-editor-vs-runtime-data-split]], [[xscene-orphan-group-guid-crash]], [[dadg-wattlefence-lod5-skinned-material-editor-crash]]
