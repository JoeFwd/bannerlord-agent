---
name: rdc-texture-mip-layout
description: A RuntimeDataCache .rdc for a DXT texture is a fixed header then the raw block-compressed mip chain, largest first, with no payload checksum; pixels can be decoded and patched in place without the editor
type: reference
topic: meshes-textures-assets
tags: [rdc, runtimedatacache, texture, dxt5, bc3, mipmap, colourmap]
sources: [DADG DDG_colourmap rdc decode and in-place repaint, 2026-12-22]
updated: 2026-12-22
---

# RDC texture: header + raw mip chain

For a block-compressed texture (checked on a 16384² DXT5, 15 mips, `DDG_colourmap`) the
`.rdc` is:

- a header that ends with the `FA FA FA FA` sentinel and one `00` byte: 165 bytes here.
  It holds the asset GUID (at 0x14), sizes and the source-file hash, but **no checksum of
  the pixels**;
- then the mips, **largest first**, each the plain row-major block array. Mips smaller than
  4 px (2×2, 1×1) still take one 16-byte block each. So the file size = header +
  Σ max(m/4,1)² × block bytes, with no trailer.

Trap: if you guess the header length from the file size while ignoring the sub-4-px mips, the
data start comes out 32 bytes too late. The image then decodes almost correctly but is
shifted 8 px. Check the data start by comparing mip 1 against a 2×2 box filter of mip 0:
they match to DXT noise (MAE about 2.4) only at the right offset. The original mips are box
filtered.

How to apply:
- Read pixels: seek to the mip's offset and decode with `texture2ddecoder.decode_bc3`
  (BGRA output). That is enough for previews or to rebuild a lost source image.
- Write pixels without the editor: re-encode only the 4×4 blocks that changed, in every
  mip (a mip block is dirty when any top-level block under it is), and keep the header and
  all other bytes verbatim. A 16k texture patched this way loads in game.
- This edits RuntimeDataCache by hand. Only do it when the project allows that. The editor
  will reimport if it ever sees the source file change.

Related: [[override-material-texture-name-order]], [[reimported-vanilla-texture-loses-for-terrain-flag]]
