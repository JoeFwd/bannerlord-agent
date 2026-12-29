---
name: bannerlord-gabs-start
description: >
  Launch the current Bannerlord mod under the JetBrains debugger AND make it a
  fully GABS-managed instance so all GABP tools work. Use this skill whenever the
  user wants to start Bannerlord for debugging, says things like "launch the debug
  config", "start bannerlord with debugger", "launch standalone", "debug bannerlord",
  "start bannerlord for v1.4", or "start the jetbrains debug config".
  Also use it when the user wants to both have the debugger attached AND be able to
  control the game via GABS tools. This skill handles the full setup — bridge.json,
  runtime state, JetBrains session, and GABS connection — in one go.
  Pass a game version as an argument when the project has several installs.
---

# Bannerlord Debug Launch

Launches Bannerlord via the mod's JetBrains debug run configuration and connects
GABS to the running instance. By the end the debugger is attached and all GABP
tools are live.

---

## Prerequisites

If any of these is missing, stop and tell the user instead of working around it:

- Rider with the [Debugger MCP Server](https://plugins.jetbrains.com/plugin/29233-debugger-mcp-server)
  plugin. `http://127.0.0.1:29202/debugger-mcp/streamable-http` must answer.
- The [rider-clr-exception-override](https://github.com/JoeFwd/rider-clr-exception-override)
  plugin and a `.rider-debugger-settings` file next to the mod's `.sln`. Without it, Rider's own
  exception breakpoint set applies, and it either pauses constantly on benign load exceptions
  or misses real crashes.
- [GABS](https://github.com/pardeike/GABS) (`$env:GABS_EXE` or `gabs` on PATH) and a
  GABP-enabled build of the game.

### Running in a Linux sandbox

The agent may run in a Linux sandbox while the game and Rider stay on the user's Windows PC
(check with `$IsLinux` in pwsh, or `uname`). Then:

- GABS, its `~/.gabs` files and the other MCP servers run **in the sandbox**, started by the
  SessionStart hook. The game itself gets its port and token from the launch profile's env vars.
- GABS only attaches to a game it launched (a runtime claim), so `games_connect` alone fails on a
  Rider-launched game ("no runtime claim", then "stale bridge credential"). Once the game is at
  the main menu, run `scripts/gabs_attach.py <gameId>` from the project folder instead of Step 2
  and Step 4. It writes `~/.gabs` from the launch profiles, claims the slot with a placeholder
  process carrying the profile token, and connects. Rerun it after every relaunch.
- The sandbox relays its loopback ports 4825-4827 (GABP slots) and 29202 (Rider) to the PC, so
  `127.0.0.1` URLs work unchanged. Because the relay always listens, a port check from the
  sandbox can't tell whether a game holds the slot: use `games_status`, or ask the user.
- Steam and AssertAutoIgnore can't be started from the sandbox. Ask the user to start Steam
  (and AssertAutoIgnore if they use it) before Step 3.
- Windows folders are mounted: `Documents\Mount and Blade II Bannerlord` at
  `/bannerlord-documents`, `C:\ProgramData\Mount and Blade II Bannerlord` at
  `/bannerlord-programdata`.
- Run the PowerShell blocks below with `pwsh`; `Join-Path $HOME ".gabs\bannerlord"` needs
  forward slashes there (`Join-Path $HOME ".gabs/bannerlord"`).

---

## Project resolution

`project_path` is the folder Rider opened, per game version when ARGUMENTS names one. Take
it from the `bannerlord-agent-settings` skill (shipped by the
mod's own agent package); without settings, use the project folder holding `apm.yml`. Write
it with forward slashes.

The debug run configuration (Step 3) is the user's choice, not the package's:
1. Candidates are the launch profiles in `**/Properties/launchSettings.json` that set
   `GABP_SERVER_PORT` and load `Bannerlord.GABS`. Match them to the names
   `list_run_configurations` returns; only those names launch.
2. If the user named a configuration in this request, use it.
3. Else, if the `bannerlord-agent-settings` skill names a default configuration and it is
   still a candidate, use it.
4. Else, if exactly one candidate exists, use it.
5. Else ask the user which one to use, listing each candidate with what sets it apart (for
   example extra modules such as `NavalDLC`). Add the answer to the mod's
   `bannerlord-agent-settings` skill as its default, so later sessions don't ask again. A subagent can't ask: it uses the configuration its brief
   names, or stops and reports the candidates.

Read the `GABP_*` values for Step 2 from the chosen profile. All other steps are
version-independent.

Also read the profile's `GABS_GAME_ID` and `GABS_BRIDGE_PATH`. Every `gameId: "bannerlord"`
and `.gabs\bannerlord` below stands for those values; a second-slot profile uses its own.

### Parallel games (one GABP slot per game)

GABS routes each call by game id to one GABP port, and only one process can listen on a port.
Two games launched with the same port, id and bridge silently share one slot. The first to
bind it gets every GABS call, and the second never opens its bridge. Symptom: GABS reports
state such as an open inquiry that a Rider evaluation in your own process contradicts, and
`Get-NetTCPConnection -OwningProcess <your PID>` shows no listening socket.

- **Before launching**, check the slot is free:
  `Get-NetTCPConnection -LocalPort <GABP_SERVER_PORT> -State Listen`. If another process owns
  it, use another slot, or stop and report. Never drive or close someone else's game.
- **A slot** is a launch profile with its own `GABP_SERVER_PORT`, `GABP_TOKEN`,
  `GABS_GAME_ID` and `GABS_BRIDGE_PATH` (`~/.gabs/<id>/bridge.json`), plus a matching entry in
  `~/.gabs/config.json` under `games.<id>` with `gabpPort` set. The GABS server reads
  `config.json` only at startup, so `games_list` must show the id before you use the slot.
  If it doesn't, the GABS server needs a restart, which drops every connected game: ask
  whoever runs it first.
- **Two agents on one game** works technically, but they fight over speed, menus and dialogs.
  Only an observer and a driver should share a slot.

---

## Step 1 — Check if already running

Call `mcp__bannerlord-game-controller__games_status` with `gameId: "bannerlord"`.

- If **already running and GABP connected** — skip Steps 2–4, go straight to Step 5 (game state check).
- If **running but GABP disconnected** — skip Steps 2–3, go to Step 4 (games_connect) and check if the JetBrains session is still live; if not, attach the debugger first (see crash detection note).
- If **not running** — continue with Steps 2–4.

---

## Step 2 — Prepare the GABS files and ensure AssertAutoIgnore is running

These files live where GABS runs and reads them: on Windows, or in the sandbox (see
"Running in a Linux sandbox"). Use PowerShell for the setup steps. In the sandbox, skip the
Steam and AssertAutoIgnore blocks and ask the user instead.

First, ensure Steam is running — Bannerlord requires Steam and will fail without it:

```powershell
if (-not (Get-Process -Name "steam" -ErrorAction SilentlyContinue)) {
    Start-Process "steam://open/main"
    Write-Host "STEAM_STARTED"
} else {
    Write-Host "STEAM_RUNNING"
}
```

If the output is `STEAM_STARTED`, wait 10 seconds for Steam to initialise before continuing.

Rewrite bridge.json (always — GABS may have overwritten it with a random port/token
from a previous managed session). The port and token must match the
`GABP_SERVER_PORT` and `GABP_TOKEN` environment variables of the debug profile in
the mod's `launchSettings.json`; read them from there, never invent a token:

```powershell
$port  = <GABP_SERVER_PORT from the launch profile>
$token = '<GABP_TOKEN from the launch profile>'
$dir = Join-Path $HOME ".gabs\bannerlord"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$bridgePath = Join-Path $dir "bridge.json"
$content = @{ port = $port; token = $token; gameId = "bannerlord" } | ConvertTo-Json -Compress
Set-Content -Path $bridgePath -Value $content -NoNewline
Write-Host "GABS files ready"
```

Then ensure AssertAutoIgnore is running (it auto-dismisses Bannerlord popups including
Safe Mode). Its path comes from the `ASSERT_AUTO_IGNORE_EXE` environment variable; if
it is unset, skip this and expect to dismiss popups yourself:

```powershell
$exe = $env:ASSERT_AUTO_IGNORE_EXE
if (-not $exe) {
    Write-Host "ASSERT_AUTO_IGNORE_EXE not set - skipping"
} elseif (-not (Get-Process -Name "AssertAutoIgnore" -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $exe -WindowStyle Hidden
    Write-Host "AssertAutoIgnore started"
} else {
    Write-Host "AssertAutoIgnore already running"
}
```

---

## Step 3 — Start the JetBrains debug session

Call `mcp__jetbrains-debugger__start_debug_session`:
- `configuration_name`: the debug run configuration resolved in Project resolution
- `project_path`: the path resolved in Project resolution

Note the session ID from the response — report it to the user.

The debug launch profile is expected to include `Bannerlord.GABS` in the module list
and set `GABP_SERVER_PORT`, `GABP_TOKEN`, `GABS_GAME_ID`, and `GABS_BRIDGE_PATH` as env
vars — so the game starts the GABP bridge on that port with the token written in Step 2.
If the profile lacks them, stop and tell the user; GABS cannot connect without them.

---

## Step 4 — Wait for GABP bridge

Poll `games_connect` with `gameId: "bannerlord"`, `timeout: 15` every ~15 seconds until
it succeeds. AssertAutoIgnore (started in Step 2) handles any Safe Mode popups in the
background — no special handling needed here.

**Readiness rule:** `games_connect` is the authoritative GABP-readiness check. A Rider
session with zero threads/frames and `games_status == stopped` do **not** prove that the
Bannerlord window has not reached the main menu; they can simply mean GABP has not
registered yet. If the user reports that the game is at the menu, retry `games_connect`
immediately before diagnosing a launch failure. `games_connect` confirms only the bridge;
Step 5 confirms the UI state.

- **Connected** → follow immediately with `games_status` to confirm, then go to Step 5.
- **Timeout / connection refused** → game is still loading. Wait 15 s and retry.
- **`games_status` returns `stopped`** → GABP is unavailable, not necessarily that the
  game exited. Verify that the Bannerlord process or debugger session has actually ended
  before treating it as a crash. If it has ended, call
  `mcp__jetbrains-debugger__get_debug_session_status` immediately (50 frames, include
  variables). Act fast — the JetBrains session closes when the process exits.

### Long or scripted playtests: one persistent GABP session

`games_call_tool` is fine for a few interactive calls. A scripted playtest that makes hundreds of
calls must not connect and disconnect per call: Lib.GAB kills the game when a client has gone
while the game is still replying ([[debugger-pause-kills-gabp-game]]). Run the relay in
`scripts/` instead, in the background, once per game:

```powershell
python <skill>/scripts/gabp_relay.py --game-id <id> --http-port 4899
python <skill>/scripts/gabp_call.py --connect
python <skill>/scripts/gabp_call.py <tool> '<json arguments>'
```

Make no call while a mission, battle or save is loading or shaders compile. Stop the relay at
teardown. See brain `gabs-debugging/gabp-persistent-relay-for-playtests.md`.

---

## Step 5 — Wait for the main menu

With the relay running, `scripts/wait_main_menu.py [--pid <game pid>] [--menu-marker <line>]`
does Steps 4 and 5 in one call (exit 0 = at the menu). It waits for the main-menu screen's
`<type>::HandleActivate` line in the game's `rgl_log_<pid>.txt` before any GABP call (vanilla's
`GauntletInitialScreen` by default; take a mod's own screen from its settings skill), then connects the relay once and polls
`core/get_game_state` until `InitialState`. Through the relay, tool names take a slash
(`core/get_game_state`); a wrong name returns a bare `null`. In the Linux sandbox, where port
checks always succeed, use its log gate (or the same grep) before `scripts/gabs_attach.py`.

Without the relay, once GABP is connected, poll `bannerlord.core.get_game_state` via
`mcp__bannerlord-game-controller__games_call_tool` until
`state == "InitialState"` or `state == "main_menu"` (both mean the main menu is ready).
Use a 15 s timeout per poll. Only take a screenshot if `get_game_state` times out
more than twice consecutively — that signals a stuck state worth diagnosing visually.
Never use `wait_for_state`.

---

## Step 6 — Load a save (if requested)

If the user specified a save name, call `bannerlord.core.load_save` with that name.
If no save was specified, stop here — leave the user at the main menu.

Load only from the main menu (from a campaign it hangs). Then make no GABS call until
`scripts/wait_screen.py --pid <game pid> --project-path <project_path>` returns: exit 0 when
the campaign map activates, exit 1 at once with the reason when Rider pauses on an exception
(it prints `$exception` and the stack while the game is still held), the debug session ends,
or the game's errors log grows. `--screen` waits for another screen, such as
`TaleWorlds.MountAndBlade.View.Screens.MissionScreen`. Only after it succeeds, confirm with
`bannerlord.core.get_game_state` (`campaign_map`).

A save made with other modules (check the `Modules` list in its header) loads with stub objects
for whatever they defined: empty name, no skills. Load fails in `Clan.AfterLoad` with a
`NullReferenceException` in `BasicCharacterObject.GetSkillValue`. Load the save's own module set
or pick another save.

---

## Step 7 — Check blockers and report

Call `bannerlord.core.check_blockers`. Common blockers after loading:
- `paused` — normal, game is paused on load
- `inquiry_active` — popup needs dismissing via `bannerlord.ui.answer_inquiry`
- `menu_siege_strategies` — active siege; use `bannerlord.menu.get_current` to see options

**Crash detection**: If GABP disconnects unexpectedly (connection closed error) at any
point after connecting, immediately call `mcp__jetbrains-debugger__get_debug_session_status`
(50 frames, include variables). Act fast — the JetBrains session closes when the process
exits and the trace is gone. If the call returns "Session not found", the session is
already closed; fall back to Bannerlord crash logs at
`%AppData%\Mount and Blade II Bannerlord\logs\`, and to the crash reports under
`C:\ProgramData\Mount and Blade II Bannerlord` (`/bannerlord-programdata` in the sandbox).

Report to the user:
- JetBrains debug session ID
- Whether the game was already running or freshly launched
- GABS connection status
- Save loaded (if any) and game state confirmed
- Any active blockers
