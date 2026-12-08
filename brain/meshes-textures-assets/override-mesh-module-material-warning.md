---
name: override-mesh-module-material-warning
description: A module mesh that replaces a vanilla mesh by name warns "Unable to find material for mesh X.N" for every submesh bound to one of the module's own materials; package order does not help. Fix by renaming the meshes and redefining the vanilla prefab under its own name.
type: lesson
topic: meshes-textures-assets
tags: [editor, materials, tpac, override, prefab, skeleton, rgl-warning]
sources: [DADG battering ram, 2026-12-06/07]
updated: 2026-12-07
---

# Replacing a vanilla mesh with module materials

The editor pops "Unable to find material for mesh `<mesh>.<N>`" for every submesh of a module mesh
that **replaces a vanilla mesh of the same name** and binds a material of the module itself. That
holds even when the material is only the submesh's second material. Submeshes bound only to vanilla
materials stay quiet, and so do non-replacing meshes bound to the same module materials. A replaced
skeleton (same name as vanilla) separately trips the assert
`rglAsset_package.cpp:532 can_module_override()`. The game still renders the module look.

Not a load-order problem inside the module: renaming the mesh package so it sorts after its
material packages left the warning unchanged.

Fix that keeps the look and survives re-import:

1. Rename the FBX objects (and the armature) with a module prefix, so no mesh or skeleton replaces
   vanilla. Keep the material names.
2. Redefine the vanilla prefabs that place those meshes in the module's `Prefabs/*.xml`, **under the
   vanilla prefab names**, copied from vanilla and pointing at the renamed meshes. Code and scene
   spawners that ask for the vanilla prefab name pick up the module's version (verified in a live
   siege). Keep vanilla skeleton models, collision shapes and animations where the bones match.
3. Re-import. Vanilla scenes that place the old mesh names directly go back to the vanilla look.

Renamed meshes are new meshes, so the re-import drops any per-submesh second material that an
editor override had set. A part whose shown material came from that override changes look. Name
the FBX material after the material the part showed, so a plain re-import reproduces it.

Related: [[mesh-material-from-later-module-warning]], [[reimport-keeps-second-material]],
[[dadg-battering-ram-override-popups]]
