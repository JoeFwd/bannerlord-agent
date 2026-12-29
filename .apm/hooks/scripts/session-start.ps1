# SessionStart hook for Bannerlord mod projects, on Windows or in a Linux sandbox.
#
# Starts every local service Claude Code depends on, on the machine the agent runs on:
#   1. .NET SDK / runtime sanity check
#   2. Bannerlord-search MCP servers (one per version in .mcp.json) on each entry's --url port
#   3. JetBrains debugger pause monitor ("jb-debug-bridge") on :7777
#   4. GABS HTTP server (game-controller MCP backend) on :8080
#
# Everything binds localhost, so .mcp.json (which points at localhost) needs no
# changes. In a Linux sandbox the game and Rider stay on the Windows host; the
# sandbox relays its loopback GABP and Rider ports to the host, so the same
# localhost URLs work there too.

$ErrorActionPreference = 'Continue'

# Windows PowerShell 5.1 has no $IsWindows; it only runs on Windows.
$OnWindows = ($PSVersionTable.PSEdition -eq 'Desktop') -or $IsWindows
$ExeSuffix = if ($OnWindows) { '.exe' } else { '' }

$ProjectDir = $null
$dir = (Resolve-Path $PSScriptRoot).Path
while ($dir) {
    if ((Test-Path (Join-Path $dir 'apm.yml')) -and (Test-Path (Join-Path $dir '.mcp.json'))) {
        $ProjectDir = $dir
        break
    }
    $parent = Split-Path -Parent $dir
    if ([string]::IsNullOrEmpty($parent) -or $parent -eq $dir) { break }
    $dir = $parent
}
if (-not $ProjectDir) {
    $ProjectDir = (Resolve-Path ([IO.Path]::Combine($PSScriptRoot, '..', '..', '..'))).Path
}
$TempDir    = [IO.Path]::GetTempPath()
$LogDir     = [IO.Path]::Combine($HOME, '.bannerlord-agent', 'logs')
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$ToolsDir   = [IO.Path]::Combine($HOME, '.dotnet', 'tools')

# Starts a server that outlives this hook. On Linux it runs in its own session
# (setsid), so it survives when Claude Code ends the hook's process group.
function Start-Background {
    param([string]$FilePath, [string[]]$ArgumentList = @(), [string]$Log)
    if ($OnWindows) {
        $startArgs = @{
            FilePath               = $FilePath
            RedirectStandardOutput = $Log
            RedirectStandardError  = "$Log.err"
            WindowStyle            = 'Hidden'
        }
        if ($ArgumentList.Count -gt 0) { $startArgs.ArgumentList = $ArgumentList }
        Start-Process @startArgs | Out-Null
    } else {
        & bash -c 'log=$1; shift; setsid -f "$@" < /dev/null > "$log" 2> "$log.err"' `
            start-background $Log $FilePath @ArgumentList
    }
}

function Test-PortReady {
    param([int]$Port, [int]$TimeoutMs = 1000)
    try {
        $client = [System.Net.Sockets.TcpClient]::new()
        $async  = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        $ok     = $async.AsyncWaitHandle.WaitOne($TimeoutMs)
        if ($ok -and $client.Connected) { $client.EndConnect($async); $client.Close(); return $true }
        $client.Close(); return $false
    } catch { return $false }
}

function Wait-PortReady {
    param([int]$Port, [int]$Seconds = 30)
    for ($i = 0; $i -lt $Seconds; $i++) {
        if (Test-PortReady -Port $Port) { return $true }
        Start-Sleep -Seconds 1
    }
    return $false
}

# ── 1. .NET SDK & runtime ─────────────────────────────────────────────────────
$dotnet = Get-Command dotnet -ErrorAction SilentlyContinue
if (-not $dotnet) {
    Write-Host "ERROR: dotnet not found on PATH. Install the .NET SDK and re-run."
    exit 0
}
Write-Host ".NET SDK present: $(dotnet --version)"

# ── 2. Bannerlord-search MCP servers ──────────────────────────────────────────
$mcpConfigPath = Join-Path $ProjectDir '.mcp.json'
if (-not (Test-Path $mcpConfigPath)) {
    Write-Host "ERROR: .mcp.json not found at $mcpConfigPath — skipping search servers."
} else {
    $mcp = Get-Content $mcpConfigPath -Raw | ConvertFrom-Json
    # Each bannerlord-search-<version> entry's --url names the port its server listens on.
    $portOf = [ordered]@{}
    foreach ($server in $mcp.mcpServers.PSObject.Properties) {
        if ($server.Name -notmatch '^bannerlord-search-(.+)$') { continue }
        $v = $Matches[1] -replace '_', '.'
        $url = @($server.Value.args) -match '^https?://[^/]+:\d+' | Select-Object -First 1
        if ($url -match ':(\d+)') { $portOf[$v] = [int]$Matches[1] }
        else { Write-Host "WARNING: $($server.Name) has no --url with a port — skipping." }
    }
    $versions = @($portOf.Keys)

    if ($versions.Count -eq 0) {
        Write-Host "WARNING: no bannerlord-search-* servers in .mcp.json."
    } else {
        Write-Host "Bannerlord source versions from .mcp.json: $($versions -join ' ')"
        $nugetCache = [IO.Path]::Combine($HOME, '.nuget', 'packages', 'bannerlordsearch.source')
        $serverExe  = Join-Path $ToolsDir "BannerlordSearch.Mcp.Server$ExeSuffix"
        $serverPackageId = 'BannerlordSearch.Mcp.Server'
        $serverVersion = '0.2.0'
        $installedServer = (dotnet tool list --global --format json | ConvertFrom-Json).data |
            Where-Object { $_.packageId -eq $serverPackageId }

        if ($installedServer.version -ne $serverVersion) {
            if (Test-Path $serverExe) {
                Get-Process -Name 'BannerlordSearch.Mcp.Server' -ErrorAction SilentlyContinue |
                    Stop-Process -ErrorAction Stop
            }

            Write-Host "Installing BannerlordSearch.Mcp.Server v$serverVersion..."
            if ($null -eq $installedServer) {
                dotnet tool install --global $serverPackageId --version $serverVersion | Out-Null
            } else {
                dotnet tool update --global $serverPackageId --version $serverVersion | Out-Null
            }
        }

        # Resolve (and restore if missing) the source contentFiles for each version.
        $contentPaths = @{}
        foreach ($v in $versions) {
            $pkgDir  = Join-Path $nugetCache $v
            $content = Join-Path $pkgDir 'contentFiles'
            if (-not (Test-Path $content)) {
                Write-Host "Restoring BannerlordSearch.Source v$v..."
                $tmp = Join-Path $TempDir ("bannerlord-restore-" + [guid]::NewGuid())
                New-Item -ItemType Directory -Force -Path $tmp | Out-Null
                @"
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup><PackageReference Include="BannerlordSearch.Source" Version="$v" /></ItemGroup>
</Project>
"@ | Set-Content -Path (Join-Path $tmp 'tmp.csproj')
                dotnet restore (Join-Path $tmp 'tmp.csproj') 2>&1 | Out-Null
                Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
            }
            if (Test-Path $content) {
                Write-Host "Found source for v${v}: $content"
                $contentPaths[$v] = $content
            } else {
                Write-Host "WARNING: contentFiles for v$v not found — server will be skipped."
            }
        }

        # The server is published against ASP.NET Core 10.0.0 (release). This machine
        # may only have a prerelease v10 runtime (e.g. 10.0.0-rc.2); allow the host to
        # roll forward to it, otherwise startup fails with FrameworkMissing.
        $env:DOTNET_ROLL_FORWARD_TO_PRERELEASE = '1'

        # Only (re)start servers whose port isn't already serving. A previous
        # session's servers persist across Claude Code restarts, so the common case
        # is "all up" — restarting + waiting on them every session blocks (and times
        # out) the session start for no reason.
        $startedPorts = @()
        foreach ($v in $versions) {
            if (-not $contentPaths.ContainsKey($v)) { continue }
            $port = $portOf[$v]
            if (Test-PortReady -Port $port) {
                Write-Host "BannerlordSearch.Mcp.Server v$v already up on port $port — skipping."
                continue
            }
            $log  = Join-Path $LogDir "bannerlord-mcp-server-$v.log"
            $env:BANNERLORD_SOURCE_PATH = $contentPaths[$v]
            Start-Background -FilePath $serverExe `
                -ArgumentList @('--transport', 'streamable-http', '--urls', "http://localhost:$port") `
                -Log $log
            Write-Host "BannerlordSearch.Mcp.Server v$v starting on port $port, log: $log"
            $startedPorts += $port
        }
        Remove-Item Env:\BANNERLORD_SOURCE_PATH -ErrorAction SilentlyContinue

        foreach ($port in $startedPorts) {
            if (Wait-PortReady -Port $port -Seconds 60) {
                Write-Host "MCP server on port $port is ready."
            } else {
                Write-Host "WARNING: MCP server on port $port did not become ready within 60 s."
            }
        }
    }
}

# ── 3. JetBrains Debugger Pause Monitor (jb-debug-bridge, :7777) ───────────────
$bridgePort   = 7777
$bridgeExe    = Join-Path $ToolsDir "jetbrains-debugger-pause-monitor$ExeSuffix"
$bridgeLog    = Join-Path $LogDir 'jb-debug-bridge.log'
# Same endpoint as the jetbrains-debugger server in .mcp.json. Setting it
# explicitly also bypasses the per-request project-dir 'jetbrains-mcp-url' lookup.
$bridgeMcpUrl = if ($env:JETBRAINS_MCP_URL) { $env:JETBRAINS_MCP_URL } else { 'http://127.0.0.1:29202/debugger-mcp/streamable-http' }

if (-not (Test-Path $bridgeExe)) {
    Write-Host "Installing JetBrainsDebuggerPauseMonitor..."
    # 1.0.0 is gone from nuget.org; take the newest 1.0.x patch.
    dotnet tool install --global JetBrainsDebuggerPauseMonitor --version '1.0.*' | Out-Null
}

# Some published builds ship without nlog.config and crash on startup. Provision
# a minimal one next to the assembly if missing (idempotent, version-agnostic).
$bridgeDll = Get-ChildItem -Recurse (Join-Path $ToolsDir '.store') `
    -Filter 'JetBrainsDebuggerPauseMonitor.dll' -ErrorAction SilentlyContinue |
    Select-Object -First 1
if ($bridgeDll) {
    $nlogPath = Join-Path $bridgeDll.DirectoryName 'nlog.config'
    if (-not (Test-Path $nlogPath)) {
        @"
<?xml version="1.0" encoding="utf-8" ?>
<nlog xmlns="http://www.nlog-project.org/schemas/NLog.xsd"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <targets>
    <target name="console" xsi:type="Console"
            layout="`${longdate} `${level:lowercase=true}: `${logger}[`${event-properties:item=EventId_Id:whenEmpty=0}] `${message} `${exception:format=tostring}" />
  </targets>
  <rules>
    <logger name="*" minlevel="Info" writeTo="console" />
  </rules>
</nlog>
"@ | Set-Content -Path $nlogPath -Encoding UTF8
        Write-Host "Provisioned missing nlog.config at $nlogPath."
    }
}

if (Test-PortReady -Port $bridgePort) {
    Write-Host "jb-debug-bridge already running on port $bridgePort — skipping."
} else {
    Write-Host "Starting jb-debug-bridge on port $bridgePort..."
    $env:JETBRAINS_MONITOR_PORT = "$bridgePort"
    $env:JETBRAINS_MCP_URL      = $bridgeMcpUrl
    # The monitor targets .NET 8. A Linux sandbox may carry only .NET 10 (the DHI .NET
    # packages replace each other), so let it run on the newer runtime.
    if (-not $OnWindows) { $env:DOTNET_ROLL_FORWARD = 'Major' }
    Start-Background -FilePath $bridgeExe -Log $bridgeLog
    if (Wait-PortReady -Port $bridgePort -Seconds 30) {
        Write-Host "jb-debug-bridge is ready on port $bridgePort."
    } else {
        Write-Host "WARNING: jb-debug-bridge did not become ready (Rider may not be running yet — it will connect when the IDE starts)."
    }
}

# ── 4. GABS HTTP server (:8080) ───────────────────────────────────────────────
$gabsPort = 8080
$gabsExe  = if ($env:GABS_EXE) { $env:GABS_EXE } else { (Get-Command gabs -ErrorAction SilentlyContinue).Source }
if (Test-PortReady -Port $gabsPort) {
    Write-Host "GABS HTTP server already reachable on port $gabsPort — skipping."
} elseif (-not $gabsExe -or -not (Test-Path $gabsExe)) {
    Write-Host "WARNING: gabs$ExeSuffix not found (set GABS_EXE or put gabs on PATH) — game-controller MCP unavailable."
} else {
    $gabsLog = Join-Path $LogDir 'gabs.log'
    Write-Host "Starting GABS HTTP server on port $gabsPort ($gabsExe), log: $gabsLog"
    Get-Process -Name 'gabs' -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
    Start-Background -FilePath $gabsExe -ArgumentList @('server', '--http', "localhost:$gabsPort") -Log $gabsLog
    if (Wait-PortReady -Port $gabsPort -Seconds 30) {
        Write-Host "GABS HTTP server ready on port $gabsPort."
    } else {
        Write-Host "WARNING: GABS HTTP server did not become ready within 30 s."
    }
}

Write-Host "Session start hook completed."

# Non-fatal warnings are reported inline above; never fail the hook on a stray
# $LASTEXITCODE left behind by a native helper (e.g. pkill finding nothing).
exit 0
