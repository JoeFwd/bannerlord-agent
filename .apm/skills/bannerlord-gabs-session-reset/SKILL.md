---
name: bannerlord-gabs-session-reset
description: >
  Bannerlord + GABS session cleanup. Use this skill whenever the game is stuck,
  a GABS session owns the process and will not release it, or the user says things
  like "reset bannerlord", "clean restart", "kill and restart", "session is stuck",
  "can''t connect to game", "clean up gabs", or "start fresh".
  Also use when games_connect fails because another session owns the process.
---

# bannerlord-gabs-session-reset

Kill Bannerlord and reset the GABS session to a clean state.

## Why this is needed

The GABS bridge system tracks ownership via runtime.json. If a session crashes
or is abandoned, the stale ownership record blocks new connections.

The GABS HTTP server lifecycle (port 8080) is managed by the **session-start hook**,
which starts it automatically and idempotently at the beginning of every Claude session.
This skill only cleans the game side — it does not kill or restart the GABS server
unless the server is found to be unreachable.

## When NOT to reset

Reset only when the game side is stale: `games_connect` refused by another owner, the game
process gone, or `games_status` showing a dead or wrong-version game. Do NOT reset because
an MCP tool looks unreachable from your own session (for example `bannerlord-search-*`
returning "connection refused" inside a subagent). Subagents do not always see the main
session's MCP servers. Skip that step, note it, and carry on with the task.

Deleting `bridge.json`/`runtime.json` while a debug session is attached tears down the live
game, and it can unregister every `bannerlord.*` GABS tool for the whole Claude session,
main conversation included, until the session is restarted. Never edit `.mcp.json` or any
other file under `~/.gabs/` to "fix" tooling.

## In a Linux sandbox

The game runs on the Windows host, so the PowerShell steps below can't reach it, and the
`runtime.json` in the sandbox's `~/.gabs` belongs to `gabs_attach.py`'s placeholder process, not
to the game. Instead:

1. Stop the game through Rider: `mcp__jetbrains-debugger__stop_debug_session` with the game's
   session id (`list_debug_sessions`). The game's tools then vanish from `games_tool_names`.
2. Clear the claim with `games_stop` (it stops only the placeholder). Never delete the files.
3. Relaunch (`bannerlord-gabs-start` Step 3), wait for the main menu, then run
   `bannerlord-gabs-start/scripts/gabs_attach.py <gameId>`.

## Steps

### 1. Read current GABS state

Read `~/.gabs/bannerlord/runtime.json` to get:
- `ownerPid` -- the GABS session that owns the game
- `gamePid` -- the actual Bannerlord process

If the file does not exist, skip to step 3.

### 2. Kill the Bannerlord process

Kill Bannerlord only — do NOT touch the GABS HTTP server:
```powershell
Get-Process -Name "Bannerlord*" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process -Name "Bannerlord*" -ErrorAction SilentlyContinue
```

If still alive:
  Get-Process -Name "Bannerlord*" | Stop-Process -Force

### 3. Clean the GABS bridge files

Delete stale files with PowerShell:

```powershell
$dir = Join-Path $HOME ".gabs\bannerlord"
foreach ($name in @("bridge.json", "runtime.json")) {
    $path = Join-Path $dir $name
    if (Test-Path -LiteralPath $path) {
        Remove-Item -LiteralPath $path -Force
    }
}
```

### 4. Verify the GABS server is reachable

Call `mcp__bannerlord-game-controller__games_status`.

- **Responds** → GABS is healthy. Report success and stop here.
- **"Unable to connect"** → the server is not running (e.g. it was never started or crashed).
  Restart it and retry:

```powershell
Get-Process -Name "gabs" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
$gabs = if ($env:GABS_EXE) { $env:GABS_EXE } else { (Get-Command gabs).Source }
Start-Process -FilePath $gabs -ArgumentList "server --http localhost:8080" -WindowStyle Hidden
Start-Sleep -Seconds 3
```

Then call `games_status` again. If it still fails, report the error so the user can
investigate (log file: check Windows Event Viewer or the process stdout).

Report to the user that the session is clean and the GABS server is ready.

## Notes

- **Never kill the GABS HTTP server as part of the normal reset** — only kill Bannerlord.exe.
- The session-start hook ensures gabs.exe is already running at session open; the reset
  skill only falls back to restarting it when `games_status` confirms it is unreachable.
- The `ownerPid` in runtime.json IS the GABS server process — never stop it proactively.
