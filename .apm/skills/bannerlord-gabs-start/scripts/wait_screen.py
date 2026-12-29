"""Wait for a Bannerlord screen to activate, failing fast if the game breaks on the way.

  python wait_screen.py --pid <game pid> [--screen <type>] [--project-path <Rider project>] [--timeout 600]

Use it after anything that loads (a save, a mission, a return to the map), and make no GABS call
until it returns. ScreenBase logs `<screen type full name>::HandleActivate` to rgl_log_<pid>.txt;
success is a NEW such line for --screen (default: the campaign map, SandBox.View.Map.MapScreen).

It stops early, exit 1, with the reason, when:
  - the Rider debug session pauses on an exception (prints $exception and its stack, captured
    before the process can die) or on any other pause;
  - the Rider debug session ends (the game exited);
  - the game's rgl_log_errors_<pid>.txt gets new lines (native faults are written there).
Without --project-path (or with Rider unreachable) only the log checks run.
"""
import argparse, json, os, sys, time, urllib.request

RIDER = os.environ.get("JETBRAINS_MCP_URL", "http://127.0.0.1:29202/debugger-mcp/streamable-http")
LOGS = ("/bannerlord-programdata/logs" if os.path.isdir("/bannerlord-programdata/logs")
        else os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "Mount and Blade II Bannerlord", "logs"))


class Rider:
    def __init__(self, project_path):
        self.project_path = project_path
        self.session = None
        self._post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "wait_screen", "version": "1"}}})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _post(self, body):
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        r = urllib.request.urlopen(urllib.request.Request(RIDER, json.dumps(body).encode(), headers), timeout=60)
        self.session = r.headers.get("Mcp-Session-Id") or self.session
        text = r.read().decode()
        msgs = [json.loads(l[5:]) for l in text.splitlines() if l.startswith("data:")]
        return msgs or ([json.loads(text)] if text.strip() else [])

    def call(self, tool, **args):
        args["project_path"] = self.project_path
        result = self._post({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args}})[-1]["result"]
        return json.loads(result["content"][0]["text"])


def count(path, text):
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().count(text)


def lines(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def rider_failure(rider, session_id):
    sessions = rider.call("list_debug_sessions")["sessions"]
    session = next((s for s in sessions if s["id"] == session_id), None)
    if session is None:
        return "Rider debug session %s ended: the game exited" % session_id
    if session["state"] != "paused":
        return None
    status = rider.call("get_debug_session_status", session_id=session_id, max_stack_frames=1, include_source_context=False)
    exception = next((v["value"] for v in status.get("variables", []) if v["name"] == "$exception"), None)
    if exception is None:
        return "Rider paused (%s) at %s" % (status.get("pausedReason"), status.get("currentLocation"))
    try:
        trace = rider.call("evaluate_expression", session_id=session_id,
                           expression="$exception.GetType().FullName + \": \" + $exception.Message + \"\\n\" + $exception.StackTrace")
        exception = trace["result"]["value"].strip('"').replace("\\r\\n", "\n").replace("\\n", "\n")
    except Exception:
        pass
    return "Rider paused on an exception (the game is held, not dead):\n" + exception


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pid", type=int, required=True, help="Bannerlord process id (names rgl_log_<pid>.txt)")
    p.add_argument("--screen", default="SandBox.View.Map.MapScreen", help="screen type full name")
    p.add_argument("--project-path", help="Rider project_path, to watch its debug session")
    p.add_argument("--session-id", help="Rider debug session id (default: the only or current session)")
    p.add_argument("--log-dir", default=LOGS)
    p.add_argument("--timeout", type=int, default=600)
    a = p.parse_args()

    log = os.path.join(a.log_dir, "rgl_log_%d.txt" % a.pid)
    errors = os.path.join(a.log_dir, "rgl_log_errors_%d.txt" % a.pid)
    marker = a.screen + "::HandleActivate"
    seen = count(log, marker)
    known_errors = len(lines(errors))

    rider, session_id = None, a.session_id
    if a.project_path:
        try:
            rider = Rider(a.project_path)
            if not session_id:
                listed = rider.call("list_debug_sessions")
                session_id = listed.get("currentSessionId") or (listed["sessions"][0]["id"] if len(listed["sessions"]) == 1 else None)
            if not session_id:
                print("warning: no single Rider debug session found; skipping Rider checks")
                rider = None
        except Exception as e:
            print("warning: Rider unreachable (%s); skipping Rider checks" % e)
            rider = None

    start = time.time()
    while time.time() - start < a.timeout:
        if count(log, marker) > seen:
            print("%s active after %ds" % (a.screen, time.time() - start))
            return
        new_errors = lines(errors)[known_errors:]
        if new_errors:
            sys.exit("game errors log grew:\n" + "\n".join(new_errors[-20:]))
        if rider:
            failure = rider_failure(rider, session_id)
            if failure:
                sys.exit(failure)
        time.sleep(3)
    sys.exit("TIMEOUT: %s did not activate within %ds" % (a.screen, a.timeout))


if __name__ == "__main__":
    main()
