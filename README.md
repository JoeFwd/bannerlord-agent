# bannerlord-agent

A generic [APM](https://github.com/microsoft/apm) package for AI-assisted
Mount & Blade II: Bannerlord modding with Claude Code or Codex. It is mod-neutral.
A mod adds its own context in a separate package that depends on this one.

## Quick start

APM (Agent Package Manager) installs agent packages the way npm installs libraries. It copies
each package's skills, agents and hooks into your project's `.claude/`, `.codex/` and
`.agents/` folders, and writes `.mcp.json` from the `mcp:` list in `apm.yml`.

```powershell
irm https://aka.ms/apm-windows | iex   # install APM once (macOS/Linux: see the APM README)
apm install                             # in the repo with apm.yml: fetch packages, deploy them
apm update --yes                        # after bumping a dependency tag in apm.yml
```

See [Install](#install) for the `apm.yml` lines that add this package.

## What it installs on your machine

Prerequisites: .NET SDK, git and [uv](https://docs.astral.sh/uv/) (all Python runs through uv on Python 3.12).

| When | What | Where |
|---|---|---|
| `apm install` | This package and its dependencies | `apm_modules/`, `.claude/`, `.codex/`, `.mcp.json` |
| Session start (hook) | .NET tools `BannerlordSearch.Mcp.Server` 0.2.0 and `JetBrainsDebuggerPauseMonitor` 1.0.0 | `~/.dotnet/tools` |
| | Game source packages, one per `bannerlord-search-<version>` server | `~/.nuget/packages` |
| | Background servers: search (5000+), pause monitor (7777), GABS (8080) | logs in `~/.bannerlord-agent/logs` |
| First use of the crafting or navmesh skills | A clone of the tool at the commit in `tools.lock.json`, unless `BANNERLORD_*` or the `tools/` submodule provides it | `~/.bannerlord-agent/tools` |
| Python skills and MCP servers | Pinned PyPI packages (Pillow, the Studio's dependencies, `mcp_local_music_analysis`) | uv's cache |

`bannerlord-music-classify` also needs `ffmpeg` on PATH.

## Contents

| Path | What it is |
|---|---|
| `.apm/skills/` | Debugging and tooling skills: `bannerlord-debug`, `bannerlord-gabs-start` / `-session-reset` / `-battle-manager`, `bannerlord-modding-tools`, `bannerlord-crafting-offsets`, `bannerlord-navmesh-studio`, `bannerlord-navmesh-preview`, `bannerlord-lord-hall-battle`, sprite tools, music classification |
| `.apm/agents/` | `bannerlord-debug-playtester`: a live GABS/Rider verification agent |
| `.apm/hooks/` | SessionStart hooks (one starts the local MCP backends and GABS, one prints `context/bannerlord-agent.md` as always-on context) and a PreToolUse guard that blocks GABS calls while Rider is paused |
| `.apm/mcp/mcp-http-stdio-bridge.py` | A stdio-to-HTTP MCP bridge for the local servers |
| `brain/` | The knowledge base: one lesson per note, Obsidian wikilinks. Start at `brain/INDEX.md` |

## Prerequisites for live debugging

The GABS / Rider skills (`bannerlord-gabs-*`, `bannerlord-debug`, the playtester agent) need:

| Requirement | Why |
|---|---|
| JetBrains Rider 2026.1+ | runs the mod's debug configuration |
| [Debugger MCP Server](https://plugins.jetbrains.com/plugin/29233-debugger-mcp-server) Rider plugin | exposes the debugger at `http://127.0.0.1:29202/debugger-mcp/streamable-http` (the `jetbrains-debugger` MCP server and the PreToolUse pause guard use it) |
| Rider's built-in MCP server (**Settings -> Tools -> MCP Server**, enabled on its default port 64342) | IDE tools (files, search, run configurations) for the `rider` MCP server at `http://127.0.0.1:64342/stream` |
| [rider-clr-exception-override](https://github.com/JoeFwd/rider-clr-exception-override) Rider plugin | enforces the project's CLR exception breakpoint set, so the debugger stops on real crash exceptions instead of benign first-chance ones |
| [GABS](https://github.com/pardeike/GABS) + a GABP-enabled game | game control for the `bannerlord-game-controller` MCP server (`GABS_EXE`) |
| [ButterLib](https://github.com/BUTR/Bannerlord.ButterLib) with `ExceptionHandlerSubSystem Enabled`, `CrashUploader Enabled` and `CrashUploaderSubSystem Enabled` set to `false` in `Documents\Mount and Blade II Bannerlord\Configs\ModSettings\ButterLib\Options.json` | keeps ButterLib's crash window and crash upload out of the way when Rider pauses on an exception |

Install both Rider plugins via **Settings -> Plugins** (the exception override from its release
`.zip` via **Install Plugin from Disk**). Then add a `.rider-debugger-settings` file next to the
mod's `.sln`, for example:

```properties
DotNetDebuggerSettings.processExceptionsOutsideMyCode=true

CLRExceptionBreakpoints=System.NullReferenceException,                         System.AccessViolationException,                         System.StackOverflowException,                         System.TypeInitializationException,                         System.IndexOutOfRangeException,                         System.ArgumentOutOfRangeException,                         System.ArgumentNullException
```

Listed types break on every suspend condition; all other CLR exception breakpoints are disabled
while the project is open, and restored when it closes.

## Install

In your mod's agent package (or directly in the mod repo's `apm.yml`):

```yaml
dependencies:
  apm:
    - JoeFwd/bannerlord-agent#v0.2.7
```

That is all. `apm install` writes these MCP servers into `.mcp.json`:

| Server | What it connects to |
|---|---|
| `bannerlord-search-1_2_12`, `-1_3_15`, `-1_4_8`, `-1_5_7` | Game source search per version, on ports 5000-5003 (started by the session-start hook) |
| `bannerlord-game-controller` | GABS, port 8080 |
| `jetbrains-debugger` | The Rider Debugger MCP plugin, port 29202 |
| `rider` | Rider's built-in MCP server, port 64342 |
| `music-analysis` | `mcp_local_music_analysis`, run by `uvx` |

APM only deploys MCP servers from packages your `apm.yml` lists directly. If you depend on this
package through another package (a mod layer such as dadg-agent), that layer must copy the
`mcp:` block from this `apm.yml` into its own. To add a game version, add a
`bannerlord-search-<version>` entry on a free port in your own `apm.yml`; the hook reads the
port from its `--url`.

## Environment variables

| Variable | Purpose |
|---|---|
| `GABS_EXE` | The `gabs.exe` path. If unset, `gabs` must be on PATH |
| `ASSERT_AUTO_IGNORE_EXE` | Optional. The AssertAutoIgnore popup dismisser |
| `BANNERLORD_CRAFTING_TOOL` | The BannerlordCraftingTool CLI checkout, for `bannerlord-crafting-offsets`. If unset, `scripts/resolve-tool.ps1` finds or clones it |
| `BANNERLORD_NAVMESH_STUDIO` | The Bannerlord Scene Studio checkout, for the navmesh skills. If unset, `scripts/resolve-tool.ps1` finds or clones it |

## Tool sources

The tool source is checked out as git submodules under `tools/`:

| Path | Repository |
|---|---|
| `tools/BannerlordCraftingTool.CLI` | https://github.com/JoeFwd/BannerlordCraftingTool.CLI |
| `tools/BannerlordSceneStudio` | https://github.com/JoeFwd/BannerlordSceneStudio |

Run `git submodule update --init --recursive` in an editing checkout to fetch them. Build the
CLI with `dotnet build tools/BannerlordCraftingTool.CLI/BannerlordCraftingTool.Cli -c Release`.

APM snapshots drop submodule contents, so `tools.lock.json` pins each tool's commit for consumers.
`scripts/resolve-tool.ps1 <name>` prints the checkout to use, in this order:
1. the tool's env var
2. the `tools/` submodule
3. `~/.bannerlord-agent/tools/<name>`, cloned at the pinned commit if missing

To release a tool bump, move the submodule pointer, update `tools.lock.json` to the same commit,
and check that they agree before tagging:

```powershell
./scripts/resolve-tool.ps1 -Check
```

## Always-on context

The package ships no APM instructions. Codex never installs per-file instructions, and
`apm compile` (which would fold them into `AGENTS.md`) skips any dependency folder that
contains `.git`. Instead, a SessionStart hook prints `.apm/hooks/context/bannerlord-agent.md`;
both Claude Code and Codex add a SessionStart hook's stdout to the model's context. A mod layer
does the same with its own context file.

Codex runs a hook only after you trust it. After `apm install` changes `.codex/hooks.json`,
open Codex in the project and approve the hooks with `/hooks`. Until then, Codex skips them
silently.

## Project settings

The mod's package ships the mod-specific values as a skill named `bannerlord-agent-settings`.
The generic skills and the playtester agent load it by that name. It holds:
- the Rider `project_path`
- the log file
- the new-game option
- the evaluation-breakpoint anchor
- the cheat commands
- the module and install locations

The Rider run configuration is not a package setting: `bannerlord-gabs-start` asks the user
once, when several launch profiles qualify, and keeps the answer in the agent's memory.

## Brain

`brain/` is plain markdown. Open it, or a parent folder that also contains your mod's brain,
as an Obsidian vault. Link notes as `[[slug]]`, where the file name equals the slug. To edit
the brain:
1. Change the bannerlord-agent git checkout, not `apm_modules/`.
2. Tag a release.
3. Bump the tag in the consumer.
