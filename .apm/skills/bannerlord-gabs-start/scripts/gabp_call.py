"""Client for gabp_relay.py.

  python gabp_call.py --connect
  python gabp_call.py <tool> ['<json arguments>'] [timeout]

Arguments containing '|' can be mangled by shell shims (pyenv .bat); POST JSON with curl instead.
"""
import json, os, sys, urllib.request

PORT = int(os.environ.get("GABP_RELAY_PORT", "4899"))
path = "/connect" if sys.argv[1] == "--connect" else "/call"
body = {} if path == "/connect" else {"tool": sys.argv[1], "arguments": json.loads(sys.argv[2]) if len(sys.argv) > 2 else {},
                                      "timeout": float(sys.argv[3]) if len(sys.argv) > 3 else 60}
req = urllib.request.Request("http://127.0.0.1:%d%s" % (PORT, path), data=json.dumps(body).encode(), method="POST")
r = json.loads(urllib.request.urlopen(req, timeout=body.get("timeout", 60) + 10 if body else 30).read())
print(json.dumps(r, indent=1)[:15000])
