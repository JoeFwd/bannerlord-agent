"""End-to-end tests for .apm/mcp/mcp-http-stdio-bridge.py against a fake Streamable HTTP server.

Run: python -m unittest discover -s tests
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import unittest
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BRIDGE = Path(__file__).resolve().parent.parent / ".apm" / "mcp" / "mcp-http-stdio-bridge.py"


class FakeMcpServer(ThreadingHTTPServer):
    """Hands out session ids on initialize and forgets them all on restart(), like a restarted Rider."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), FakeMcpHandler)
        self.sessions: set[str] = set()
        self.requests: list[tuple[str, str | None]] = []
        self.failing_initializes = 0

    def restart(self) -> None:
        self.sessions.clear()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}/mcp"


class FakeMcpHandler(BaseHTTPRequestHandler):
    server: FakeMcpServer

    def do_POST(self) -> None:
        message = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        session_id = self.headers.get("Mcp-Session-Id")
        method = message.get("method")
        self.server.requests.append((method, session_id))

        if method == "initialize" and self.server.failing_initializes > 0:
            self.server.failing_initializes -= 1
            self.reply(503, {"error": "still starting"})
            return

        if method == "initialize":
            new_session = uuid.uuid4().hex
            self.server.sessions.add(new_session)
            result = {"protocolVersion": "2025-03-26", "capabilities": {}, "serverInfo": {"name": "fake"}}
            self.reply(200, {"jsonrpc": "2.0", "id": message["id"], "result": result}, new_session)
            return

        if session_id not in self.server.sessions:
            self.reply(404, {"error": "Session not found or expired"})
            return

        if "id" not in message:
            self.reply(202, None)
            return

        self.reply(200, {"jsonrpc": "2.0", "id": message["id"], "result": {"echo": method}})

    def reply(self, status: int, body: object, session_id: str | None = None) -> None:
        payload = json.dumps(body).encode() if body is not None else b""
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        if session_id:
            self.send_header("Mcp-Session-Id", session_id)
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args: object) -> None:
        pass


class BridgeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = FakeMcpServer()
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.bridge = subprocess.Popen(
            [sys.executable, str(BRIDGE), "--url", self.server.url, "--timeout", "10"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def tearDown(self) -> None:
        self.bridge.stdin.close()
        self.bridge.wait(timeout=10)
        self.bridge.stdout.close()
        self.bridge.stderr.close()
        self.server.shutdown()
        self.server.server_close()

    def send(self, message: dict) -> None:
        self.bridge.stdin.write(json.dumps(message) + "\n")
        self.bridge.stdin.flush()

    def call(self, request_id: int, method: str) -> dict:
        self.send({"jsonrpc": "2.0", "id": request_id, "method": method})
        return json.loads(self.bridge.stdout.readline())

    def handshake(self) -> None:
        response = self.call(1, "initialize")
        self.assertEqual(response["result"]["serverInfo"]["name"], "fake")
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def test_relays_normal_calls_on_one_session(self) -> None:
        self.handshake()

        response = self.call(2, "tools/list")

        self.assertEqual(response, {"jsonrpc": "2.0", "id": 2, "result": {"echo": "tools/list"}})
        self.assertEqual(len({session for _, session in self.server.requests[1:]}), 1)

    def test_reinitializes_once_after_server_restart(self) -> None:
        self.handshake()
        self.call(2, "tools/list")
        self.server.requests.clear()
        self.server.restart()

        response = self.call(3, "tools/call")
        follow_up = self.call(4, "tools/list")

        # The client sees only its own answers, never the replayed initialize response.
        self.assertEqual(response, {"jsonrpc": "2.0", "id": 3, "result": {"echo": "tools/call"}})
        self.assertEqual(follow_up["id"], 4)
        methods = [method for method, _ in self.server.requests]
        self.assertEqual(
            methods,
            ["tools/call", "initialize", "notifications/initialized", "tools/call", "tools/list"],
        )
        self.assertIsNone(self.server.requests[1][1])
        new_session = self.server.requests[2][1]
        self.assertIn(new_session, self.server.sessions)
        self.assertTrue(all(session == new_session for _, session in self.server.requests[2:]))

    def test_retries_recovery_on_next_call_when_reinitialize_fails(self) -> None:
        self.handshake()
        self.call(2, "tools/list")
        self.server.restart()
        self.server.failing_initializes = 1

        failed = self.call(3, "tools/call")
        recovered = self.call(4, "tools/call")

        self.assertIn("503", failed["error"]["message"])
        self.assertEqual(recovered, {"jsonrpc": "2.0", "id": 4, "result": {"echo": "tools/call"}})


if __name__ == "__main__":
    unittest.main()
