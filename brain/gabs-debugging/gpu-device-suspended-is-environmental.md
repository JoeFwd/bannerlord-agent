---
name: gpu-device-suspended-is-environmental
description: A "rglGPU_device_d3d11::create_render_texture - The GPU device instance has been suspended" dialog is a system-wide GPU reset, not a mod or scene bug; it hit while a second Bannerlord instance was compiling shaders on the same GPU
type: lesson
topic: gabs-debugging
tags: [d3d11, gpu, device-removed, tdr, parallel-games, native-dialog, playtest]
sources: [rgl_log_41964.txt, rgl_log_38464.txt, 2026-11-28 playtest]
updated: 2026-11-28
---

# "GPU device instance has been suspended" is environmental

The native dialog `ERROR: rglGPU_device_d3d11::create_render_texture / The GPU device instance has
been suspended` means D3D11 lost its device (a driver reset, TDR). The game can't recover: pressing
OK kills it. Don't file it against the scene you happened to be in. Re-test that scene with nothing
else using the GPU first.

Evidence (2026-11-28, live 1.5.7, AMD RX 6700, 10 GB VRAM):
- The town-centre mission had loaded and rendered for about 70 s before the error, so it wasn't a
  scene-load failure.
- At that same second, a second Bannerlord (a parallel slot-2 playtest, no debugger) was booting
  and compiling shaders on the same GPU. Discord's `--type=gpu-process` restarted 0.6 s later,
  which means the device reset hit every process, not just the game.
- RAM commit was 65 of 71.7 GB (the game alone used 10 GB private). An earlier parallel run had
  already raised shader-compile "out of memory" dialogs.
- No CLR exception was thrown, so Rider never paused. The only signs were the dialog and the
  process `MainWindowTitle` changing to `ERROR`.

How to apply: before a long playtest, check that only one Bannerlord is running
(`Get-Process Bannerlord`). If parallel GABS slots are in use, expect this failure under memory
pressure.

Related: [[dead-game-looks-like-unhit-breakpoint]], [[rider-eval-pause-looks-like-hang]]
