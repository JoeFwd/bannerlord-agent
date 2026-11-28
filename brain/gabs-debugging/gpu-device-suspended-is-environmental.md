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

Second reproduction (same day, same machine): game A was idle at the main menu, about 4 GB
working set. Game B was launched from a private worktree game copy. 90 s into B's boot, while it
loaded module prefab XMLs, both died in the same millisecond:
- B logged `Application crashed because it could not get new memory from the operating system`
  (a ~2.6 MB request), then `0xC0000005`. System RAM still had 6 GB free and 13 GB of commit free,
  so the failed allocation was GPU memory, not RAM.
- A logged `rglGPU_device_d3d11::create_depth_texture - The GPU device instance has been suspended`.

So two Bannerlord instances on a 10 GB card is not a viable setup, even with one sitting idle at
the menu. Booting a second one can take the first down with it.

How to apply: run one Bannerlord at a time on a 10 GB card. Before launching a playtest game, check
that `Get-Process Bannerlord` shows nothing. If one is already running, stop it or use it; never
launch a second. Parallel GABS slots need a second GPU or a second machine.

Related: [[dead-game-looks-like-unhit-breakpoint]], [[rider-eval-pause-looks-like-hang]]
