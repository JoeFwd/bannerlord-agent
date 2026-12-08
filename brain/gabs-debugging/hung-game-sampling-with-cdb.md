---
name: hung-game-sampling-with-cdb
description: Sample a hung Bannerlord without killing it - cdb -pv non-invasive stacks (~12 s pause each), a full dump (~56 s, several GB) on a drive with space, SOS heap queries; dotnet-trace/dotnet-dump do not apply (.NET Framework 4.7.2); PerfView needs an elevated shell
type: howto
topic: gabs-debugging
tags: [cdb, hang, dump, sos, perfview, sampling]
sources: [runtime-evidence/2026-12-06 load_save hang investigation (Bannerlord 1.5.7)]
updated: 2026-12-06
---

# Sampling a hung Bannerlord

Attach non-invasively: `cdb -pv -p <pid>`. The game survives when cdb quits. An invasive attach kills the game on
quit ([[cdb-native-av-capture-method]]).

- A stack sample (`~*k`) freezes the game for about 12 s. Take 2-3 samples a minute apart and compare them.
- Measure per-thread CPU over about 60 s (PowerShell `Get-Process` thread `TotalProcessorTime`) to find the thread that
  spins. One thread near 100% while the others wait means a busy loop, not a deadlock.
- Full dump: `cdb -pv -p <pid> -c ".dump /ma <path>; qd"`. It pauses the game for about 56 s and the file is the size of
  private memory (6 GB here). Write it to a drive with enough free space.
- Read the dump with `.loadby sos clr`, then `!dumpheap -stat -type <name>` and `!do <addr>`. Object counts and
  fields (state managers, loading step numbers) usually explain a stuck state better than stacks do.
- Bannerlord runs on .NET Framework 4.7.2, with no `coreclr.dll`. `dotnet-trace` and `dotnet-dump` do not work.
  PerfView works, but kernel ETW needs an elevated shell. Task Manager's "Create dump file" is a fallback.
- Keep the hung game alive only if you need it. A second game may not fit in memory beside it
  ([[gabs-test-harness-traps]]).

Example: [[gabs-load-save-in-campaign-hangs-gamestatemanager]]
