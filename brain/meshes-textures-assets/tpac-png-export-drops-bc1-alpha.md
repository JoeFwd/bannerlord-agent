---
name: tpac-png-export-drops-bc1-alpha
description: TpacTool v1.3 PNG exports can discard BC1 cutout alpha; verify decoded pixels or preserve the original DDS before importing tree billboards.
type: lesson
topic: meshes-textures-assets
tags: [tpac, texture, bc1, dxt1, alpha, billboard, png, export]
sources: [TpacTool.IO.PngExporter in local TpacTool_v1.3 installation, Native pack_1.tpac tree_far_fall, Native pack_2.tpac tree_far_spring, Native pack_8.tpac tree_far_winter]
updated: 2026-11-28
---

# Verify cutout alpha after a TpacTool PNG export

The tested TpacTool v1.3 `TextureExporter.ExportToFolder<PngExporter>` exports the Native BC1/DXT1 seasonal far-tree textures with **every pixel's alpha set to 255**. A PNG reporting `Format32bppArgb`, or an imported texture reporting `has_alpha`, does not establish that transparency survived. Such a source can produce opaque rectangular backing when reimported for a cutout material.

**Evidence:** the original 1024x1024 Native `tree_far_fall` and `tree_far_spring` top mips each contain 772,455 transparent pixels; `tree_far_winter` contains 865,852. PNGs exported through the tested library contain zero nonopaque pixels. These counts were derived directly from `TexturePixels.Data.PrimaryRawImage`: in a BC1 block with `color0 <= color1`, palette index 3 is transparent; in four-colour mode it is opaque. Recovering that mask and checking every saved PNG alpha byte reproduces the Native masks exactly.

Prefer a DDS export when importing the original compressed texture. If an existing asset must retain its PNG source path, restore the BC1 alpha mask using a decoder that supports one-bit alpha, then validate the saved image. Do not estimate a colour key from the black background; that can remove dark pixels from the trees. Keep the texture and material names unchanged.

The seasonal far-tree materials already have `alpha_test` and `use_albedo_alpha`. Changing those flags cannot recover alpha lost from source pixels. Reimport the repaired sources through the Modding Tools and verify the generated texture/cache and runtime result; source repair alone does not refresh loaded or compiled assets. Never hand-patch `RuntimeDataCache`.

Related: [[banner-icon-psd-autoimport]], [[fbx-edits-need-tpac-reimport]]
