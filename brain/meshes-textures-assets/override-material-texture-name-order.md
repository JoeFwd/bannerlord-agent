---
name: override-material-texture-name-order
description: The editor applies a module's vanilla-name overrides in alphabetical order of asset name and resolves a material's textures as it applies it, so an override material whose own override texture sorts after it pops "Unable to find Diffuse Texture of material X"; rename the texture (dadg_ prefix) so it is no override, or sorts first.
type: lesson
topic: meshes-textures-assets
tags: [editor, materials, textures, override, load-order, rgl-warning]
sources: [DADG new_tree_a2, rgl_log_12652 lines 1136-1142, 2026-12-07]
updated: 2026-12-07
---

# Override material before its own texture

When a module ships a material and a texture that both share names with vanilla items (but have
their own GUIDs), the editor log shows `Overriding item <name>` for each, in byte-sorted name
order across materials and textures together. Each material's texture GUIDs are looked up when the
material is applied. If the material's own texture sorts after it, the editor pops
`RGL CONTENT WARNING: Unable to find Diffuse Texture of material <material>` (editor only; game
logs show no content warnings).

Example: material `new_tree_a2` sorted before its diffuse `new_tree_a2_d` and warned;
`flora_grass_a_opt` binds `flora_grass_a_big_opt`, which sorts first, and stays quiet. Package
file names do not matter (`new_tree_a2_d_tex.tpac` sorts before `new_tree_a2_mtl.tpac`).

Fix: rename the texture in the Resource Browser to a module-prefixed name (`dadg_new_tree_a2_d`).
The rename keeps the GUID, so the material keeps its binding with no edit and the look is
unchanged. Restart the editor afterwards (see [[editor-rename-drops-texture-cache]]); the `.rdc`
came back byte-identical and the renamed texture's source path pointed at the renamed PNG.
Verified: the popup was gone on the next editor start.

Related: [[override-mesh-module-material-warning]], [[mesh-material-from-later-module-warning]]
