"""Wait until a freshly launched Bannerlord reaches the main menu, then connect gabp_relay.py.

  python wait_main_menu.py [--pid <game pid>] [--menu-marker <line>] [--relay-port 4899] [--timeout 900]

Two stages, so no GABP call is made while the game is still loading:
  1. Log gate: ScreenBase logs `<screen type full name>::HandleActivate` to the game's
     rgl_log_<pid>.txt when a screen activates. --menu-marker is that line for the main-menu
     screen: vanilla's by default, a mod that replaces the screen passes its own (the mod's
     bannerlord-agent-settings skill names it). The GABP bridge is up by then. Without --pid, the newest rgl log written after this script
     started (or in the last 2 minutes) is used.
  2. GABP confirm: POST /connect to the relay, then poll `core/get_game_state` until
     state is InitialState.

A port check cannot replace stage 1: in a Linux sandbox the loopback relay accepts every
connection, and a session/hello sent too early times out. Exit code 0 = at the main menu.
"""
import argparse, glob, json, os, sys, time, urllib.request

VANILLA_MENU = "TaleWorlds.MountAndBlade.GauntletUI.GauntletInitialScreen::HandleActivate"
DEFAULT_LOGS = ("/bannerlord-programdata/logs" if os.path.isdir("/bannerlord-programdata/logs")
                else os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "Mount and Blade II Bannerlord", "logs"))


def find_log(log_dir, pid, since):
    if pid:
        path = os.path.join(log_dir, "rgl_log_%d.txt" % pid)
        return path if os.path.exists(path) else None
    logs = [p for p in glob.glob(os.path.join(log_dir, "rgl_log_*.txt")) if "errors" not in p]
    logs = [p for p in logs if os.path.getmtime(p) >= since]
    return max(logs, key=os.path.getmtime) if logs else None


def relay(port, path, body, timeout):
    req = urllib.request.Request("http://127.0.0.1:%d%s" % (port, path), data=json.dumps(body).encode(), method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=timeout + 10).read())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pid", type=int, help="Bannerlord process id (names rgl_log_<pid>.txt)")
    p.add_argument("--menu-marker", default=VANILLA_MENU, help="log text of the main-menu screen activating")
    p.add_argument("--log-dir", default=DEFAULT_LOGS)
    p.add_argument("--relay-port", type=int, default=int(os.environ.get("GABP_RELAY_PORT", "4899")))
    p.add_argument("--timeout", type=int, default=900, help="seconds for both stages together")
    a = p.parse_args()
    deadline = time.time() + a.timeout
    since = time.time() - 120

    log = None
    while time.time() < deadline:
        log = log or find_log(a.log_dir, a.pid, since)
        if log:
            with open(log, encoding="utf-8", errors="replace") as f:
                if a.menu_marker in f.read():
                    break
        time.sleep(3)
    else:
        sys.exit("TIMEOUT stage 1: no %r in %s" % (a.menu_marker, log or "any new rgl log"))
    print("log gate passed:", os.path.basename(log))

    # Connect only once: a second socket replaces the relay's first, and a dropped GABP client can kill the game.
    while time.time() < deadline:
        r = relay(a.relay_port, "/call", {"tool": "core/get_game_state", "arguments": {}, "timeout": 15}, 15) or {}
        if isinstance(r, dict) and r.get("error") == "not connected":
            hello = relay(a.relay_port, "/connect", {}, 15)
            if hello.get("hello") != "ok":
                sys.exit("relay /connect failed: %s" % hello)
            continue
        state = r.get("state") if isinstance(r, dict) else None
        if state == "InitialState":
            print("main menu confirmed: core/get_game_state =", state)
            return
        time.sleep(5)
    sys.exit("TIMEOUT stage 2: core/get_game_state never returned InitialState")


if __name__ == "__main__":
    main()
