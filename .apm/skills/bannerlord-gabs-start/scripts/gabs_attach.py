"""Attach the sandbox GABS server to a Bannerlord game that Rider launched on the Windows host.

  python3 <skill>/scripts/gabs_attach.py [<game id>]     (default: bannerlord; run from the project folder)

GABS 1.1.3 only attaches to a game it launched itself (a "runtime claim"), and it checks that the
claimed process carries the GABP token it handed out. The real game runs on Windows with the fixed
token of its launchSettings.json profile, so this script:

  1. Writes ~/.gabs from the GABS-enabled launch profiles: config.json (one slot per GABS_GAME_ID),
     bridge.json, and a placeholder "game" (claim-hold.sh) that re-execs as `bannerlord-hold` with
     the profile token in its env. Restarts the GABS server when config.json changed.
  2. Frees the slot's port (the socat relay to the host always listens, and games_start refuses a
     busy port), calls games_start, which launches the placeholder, then restores the relay.
  3. Rewrites the claim's endpoint token (and its env digest, sha256(salt + NUL + value)) and
     bridge.json to the profile token, then calls games_connect.

The project folder (with the mod's Properties/launchSettings.json) is $CLAUDE_PROJECT_DIR, else the
current directory. Run it once the game is at the main menu (Step 5's log gate). Rerun it after every
game relaunch.
"""
import glob, hashlib, json, os, shutil, subprocess, sys, time, urllib.request

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
GABS = os.path.expanduser("~/.gabs")
MCP = "http://localhost:8080/mcp"
GABS_LOG = os.path.expanduser("~/.bannerlord-agent/logs/gabs.log")
HOLD = """#!/usr/bin/env bash
# GABS "game" in the Linux sandbox (see bannerlord-gabs-start/scripts/gabs_attach.py). Re-exec keeps the
# pid and start time GABS recorded, and puts the launch profile's GABP_TOKEN in this process's env.
exec env GABP_TOKEN="$1" "$(dirname "$0")/bannerlord-hold" infinity
"""


def slots():
    found = {}
    for path in glob.glob(os.path.join(ROOT, "**", "Properties", "launchSettings.json"), recursive=True):
        if "submodules" in path or ".worktrees" in path:
            continue
        for profile in json.load(open(path, encoding="utf-8-sig"))["profiles"].values():
            env = profile.get("environmentVariables", {})
            if "GABS_GAME_ID" in env:
                found[env["GABS_GAME_ID"]] = (int(env["GABP_SERVER_PORT"]), env["GABP_TOKEN"])
    return found


def write(path, text, mode=0o600):
    old = open(path).read() if os.path.exists(path) else None
    if old != text:
        with open(path, "w") as f:
            f.write(text)
    os.chmod(path, mode)
    return old != text


def setup(found):
    os.makedirs(GABS, exist_ok=True)
    if not os.path.exists(os.path.join(GABS, "bannerlord-hold")):
        shutil.copy("/bin/sleep", os.path.join(GABS, "bannerlord-hold"))
    hold = os.path.join(GABS, "claim-hold.sh")
    write(hold, HOLD, 0o755)
    games = {gid: {"id": gid, "name": gid + " Server", "launchMode": "DirectPath", "target": hold, "args": [token],
                   "stopProcessName": "bannerlord-hold", "gabpPort": port} for gid, (port, token) in found.items()}
    changed = write(os.path.join(GABS, "config.json"), json.dumps({"version": "1.0", "games": games}, indent=2))
    for gid, (port, token) in found.items():
        os.makedirs(os.path.join(GABS, gid), exist_ok=True)
        if not os.path.exists(os.path.join(GABS, gid, "bridge.json")):
            write(os.path.join(GABS, gid, "bridge.json"), json.dumps({"port": port, "token": token, "gameId": gid}))
    if changed:
        subprocess.run(["pkill", "-f", "gabs server --http localhost:8080"])
        time.sleep(1)
        subprocess.run(["bash", "-c", 'setsid -f gabs server --http localhost:8080 < /dev/null > "$1" 2> "$1.err"',
                        "_", GABS_LOG])
        time.sleep(2)
        print("GABS server restarted with", ", ".join(sorted(games)))


def call(tool, args, session={}):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}

    def post(body):
        h = dict(headers)
        if session.get("id"):
            h["Mcp-Session-Id"] = session["id"]
        r = urllib.request.urlopen(urllib.request.Request(MCP, json.dumps(body).encode(), h), timeout=60)
        session["id"] = r.headers.get("Mcp-Session-Id") or session.get("id")
        text = r.read().decode()
        msgs = [json.loads(l[5:]) for l in text.splitlines() if l.startswith("data:")]
        return msgs or ([json.loads(text)] if text.strip() else [])

    if "id" not in session:
        post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "gabs_attach", "version": "1"}}})
        post({"jsonrpc": "2.0", "method": "notifications/initialized"})
    result = post({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args}})[-1]["result"]
    return result.get("isError", False), result["content"][0]["text"]


def relay(port, on):
    if not on:
        for pid in subprocess.run(["pgrep", "-f", "^socat TCP[46]-LISTEN:%d," % port], capture_output=True, text=True).stdout.split():
            subprocess.run(["sudo", "kill", pid])
        time.sleep(0.5)
        return
    for listen in ("TCP4-LISTEN:%d,bind=127.0.0.1" % port, "TCP6-LISTEN:%d,bind=[::1],ipv6only=1" % port):
        subprocess.run(["sudo", "bash", "-c", 'setsid -f socat "$1,reuseaddr,fork" "TCP:host.docker.internal:$2" '
                        '< /dev/null > /dev/null 2>&1', "_", listen, str(port)])
    time.sleep(0.5)


def claim_token(gid, token):
    path = os.path.join(GABS, gid, "runtime.json")
    claim = json.load(open(path))
    digests = claim["contextDigests"]
    digests["managedEnvSha256"]["GABP_TOKEN"] = hashlib.sha256((digests["salt"] + "\0" + token).encode()).hexdigest()
    claim["endpoint"]["token"] = token
    write(path, json.dumps(claim))
    bridge_path = os.path.join(GABS, gid, "bridge.json")
    bridge = json.load(open(bridge_path))
    bridge["token"] = token
    write(bridge_path, json.dumps(bridge, separators=(",", ":")))


def main():
    gid = sys.argv[1] if len(sys.argv) > 1 else "bannerlord"
    found = slots()
    if gid not in found:
        sys.exit("no launch profile sets GABS_GAME_ID=%s (found: %s)" % (gid, ", ".join(sorted(found))))
    port, token = found[gid]
    setup(found)

    # A claim from an earlier attach points at the previous game launch: drop it and claim again.
    if os.path.exists(os.path.join(GABS, gid, "runtime.json")):
        call("games_stop", {"gameId": gid})
    relay(port, False)
    try:
        error, text = call("games_start", {"gameId": gid, "timeout": 2})
        if error:
            sys.exit("games_start failed: " + text)
        claim_token(gid, token)
    finally:
        relay(port, True)

    error, text = call("games_connect", {"gameId": gid, "timeout": 20})
    print(text)
    sys.exit(1 if error else 0)


if __name__ == "__main__":
    main()
