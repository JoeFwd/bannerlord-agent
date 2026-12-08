"""Persistent GABP relay: holds ONE GABP session to a Bannerlord game and serves it on local HTTP.

Lib.GAB kills the game ("Connection is not active", unhandled in async void OnMessageReceived) when
a client disconnects while the game is still replying, so a playtest must never connect and
disconnect per call. Start this once, in the background, then send every call through it:

  POST http://127.0.0.1:<http-port>/connect   (once, after the game's GABP port is up)
  POST http://127.0.0.1:<http-port>/call      body {"tool": "...", "arguments": {...}, "timeout": 60}

Unsolicited game events go to --events-log. The token is read from bridge.json and never printed.
See brain gabs-debugging/gabp-persistent-relay-for-playtests.md.
"""
import argparse, json, socket, threading, uuid, os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

lock = threading.Lock()
pending = {}
state = {"sock": None}
LOG = None  # set from --events-log


def send(obj):
    body = json.dumps(obj).encode("utf-8")
    with lock:
        state["sock"].sendall(b"Content-Length: %d\r\n\r\n" % len(body) + body)


def reader(sock):
    # Robust framing: Content-Length may count chars, not bytes, so ignore it and raw_decode the JSON.
    import codecs
    dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
    jd = json.JSONDecoder()
    buf = ""
    while True:
        try:
            i = buf.find("\r\n\r\n")
            if i >= 0:
                body = buf[i + 4:].lstrip()
                try:
                    msg, end = jd.raw_decode(body)
                except ValueError:
                    msg = None
                if msg is not None:
                    buf = body[end:]
                    rid = msg.get("id") if isinstance(msg, dict) else None
                    if rid in pending:
                        pending[rid][1] = msg
                        pending[rid][0].set()
                    else:
                        with open(LOG, "a", encoding="utf-8") as f:
                            f.write(time.strftime("%H:%M:%S ") + json.dumps(msg)[:2000] + "\n")
                    continue
            chunk = sock.recv(65536)
            if not chunk:
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write("SOCKET CLOSED BY GAME\n")
                break
            buf += dec.decode(chunk)
        except Exception as e:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write("READER ERROR %r\n" % e)
            time.sleep(0.2)
    state["dead"] = sock  # keep a reference so the socket is never GC-closed


def request(method, params, timeout):
    rid = str(uuid.uuid4())
    ev = threading.Event()
    pending[rid] = [ev, None]
    send({"v": "gabp/1", "id": rid, "type": "request", "method": method, "params": params})
    ok = ev.wait(timeout)
    msg = pending.pop(rid)[1]
    if not ok:
        return {"error": "timeout"}
    return msg


def connect():
    b = json.load(open(ARGS.bridge, encoding="utf-8-sig"))
    s = socket.create_connection(("127.0.0.1", int(b["port"])), timeout=10)
    s.settimeout(None)
    state["sock"] = s
    threading.Thread(target=reader, args=(s,), daemon=True).start()
    r = request("session/hello", {"token": b["token"], "bridgeVersion": "1.0.0", "platform": "windows",
                                  "launchId": str(uuid.uuid4())}, 15)
    return {"hello": "ok" if not r.get("error") else r.get("error")}


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        try:
            if self.path == "/connect":
                out = connect()
            else:
                if state["sock"] is None:
                    out = {"error": "not connected"}
                else:
                    r = request("tools/call", {"name": body["tool"], "arguments": body.get("arguments", {})},
                                body.get("timeout", 60))
                    out = r.get("result", r.get("error", r))
        except Exception as e:
            out = {"error": repr(e)}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--game-id", default="bannerlord", help="GABS game id (slot), e.g. bannerlord3")
    p.add_argument("--bridge", help="bridge.json path; default ~/.gabs/<game-id>/bridge.json")
    p.add_argument("--http-port", type=int, default=4899)
    p.add_argument("--events-log", default=os.path.join(os.getcwd(), "gabp_relay_events.log"))
    ARGS = p.parse_args()
    ARGS.bridge = ARGS.bridge or os.path.expanduser(os.path.join("~", ".gabs", ARGS.game_id, "bridge.json"))
    LOG = ARGS.events_log
    ThreadingHTTPServer(("127.0.0.1", ARGS.http_port), H).serve_forever()
