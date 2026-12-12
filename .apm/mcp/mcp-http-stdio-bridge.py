#!/usr/bin/env python3
"""Bridge stdio MCP clients to a Streamable HTTP MCP server.

Codex currently rejects URL-based MCP server configs unless they use https://.
This bridge lets Codex see a stdio MCP server while keeping the real local MCP
service on plain HTTP for debugging.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from typing import Any


HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "trailers",
    "transfer-encoding",
    "upgrade",
}


def parse_sse(body: str) -> list[Any]:
    messages: list[Any] = []
    event_lines: list[str] = []

    for raw_line in body.splitlines():
        line = raw_line.rstrip("\r")
        if not line:
            if event_lines:
                payload = "\n".join(event_lines)
                if payload:
                    messages.append(json.loads(payload))
                event_lines = []
            continue

        if line.startswith("data:"):
            event_lines.append(line[5:].lstrip())

    if event_lines:
        payload = "\n".join(event_lines)
        if payload:
            messages.append(json.loads(payload))

    return messages


def http_roundtrip(
    url: str, message: Any, session_id: str | None, timeout: float
) -> tuple[list[Any], str | None]:
    payload = json.dumps(message, separators=(",", ":")).encode("utf-8")
    headers = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
        "Content-Length": str(len(payload)),
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id

    request = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            new_session_id = response.headers.get("Mcp-Session-Id") or session_id
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            body = response.read()
    except urllib.error.HTTPError as error:
        new_session_id = error.headers.get("Mcp-Session-Id") or session_id
        status = error.code
        content_type = error.headers.get("Content-Type", "")
        body = error.read()

    if status in (200, 201):
        text = body.decode("utf-8") if body else ""
        if not text:
            return [], new_session_id
        if "text/event-stream" in content_type:
            return parse_sse(text), new_session_id
        return [json.loads(text)], new_session_id

    if status in (202, 204):
        return [], new_session_id

    detail = body.decode("utf-8", errors="replace") if body else ""
    raise HttpStatusError(status, detail)


class HttpStatusError(RuntimeError):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(f"HTTP MCP bridge received {status}: {detail}")
        self.status = status
        self.detail = detail


def is_notification(message: Any) -> bool:
    return isinstance(message, dict) and "id" not in message


def method_of(message: Any) -> Any:
    return message.get("method") if isinstance(message, dict) else None


class Bridge:
    """Relays messages over one MCP session, and opens a new session when the server forgets it.

    A restarted server (for example Rider after a crash) answers the old Mcp-Session-Id with
    404 "Session not found or expired". The bridge then replays the client's cached initialize
    handshake, swallows the replayed initialize response, and retries the message once.
    """

    def __init__(self, url: str, timeout: float, stateless: bool) -> None:
        self.url = url
        self.timeout = timeout
        self.stateless = stateless
        self.session_id: str | None = None
        self.initialize_message: Any = None
        self.initialized_notification: Any = None
        self.session_lost = False

    def send(self, message: Any) -> list[Any]:
        method = method_of(message)
        if method == "initialize":
            self.initialize_message = message
            self.session_id = None
            self.session_lost = False
        elif method == "notifications/initialized":
            self.initialized_notification = message
        elif self.session_lost:
            # An earlier recovery failed part-way (server still starting): try it again.
            self.reinitialize()

        try:
            return self.roundtrip(message)
        except HttpStatusError as error:
            if not self.is_expired_session(error):
                raise

        print("mcp-http-stdio-bridge: session expired, re-initializing", file=sys.stderr, flush=True)
        self.session_id = None
        if method != "initialize":
            self.session_lost = True
            self.reinitialize()
        return self.roundtrip(message)

    def roundtrip(self, message: Any) -> list[Any]:
        responses, next_session_id = http_roundtrip(self.url, message, self.session_id, self.timeout)
        self.session_id = None if self.stateless else next_session_id
        return responses

    def is_expired_session(self, error: HttpStatusError) -> bool:
        return (
            error.status == 404
            and self.session_id is not None
            and self.initialize_message is not None
            and "session" in error.detail.lower()
        )

    def reinitialize(self) -> None:
        self.session_id = None
        self.roundtrip(self.initialize_message)
        notification = self.initialized_notification or {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
        }
        self.roundtrip(notification)
        self.session_lost = False


def write_message(message: Any) -> None:
    sys.stdout.write(json.dumps(message, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def write_error(request_id: Any, message: str) -> None:
    write_message(
        {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32603, "message": message},
        }
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True, help="Streamable HTTP MCP endpoint URL")
    parser.add_argument(
        "--stateless",
        action="store_true",
        help="Do not retain or send MCP session identifiers between requests",
    )
    # Requests are relayed one at a time, so a request the server never answers (for example a
    # wait for a breakpoint in a game that has died) would block every later call forever.
    parser.add_argument(
        "--timeout",
        type=float,
        default=900.0,
        help="Seconds to wait for each HTTP response before failing the request (default 900)",
    )
    args = parser.parse_args()

    bridge = Bridge(args.url, args.timeout, args.stateless)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        request_id: Any = None
        try:
            message = json.loads(line)
            if isinstance(message, dict):
                request_id = message.get("id")

            responses = bridge.send(message)
            if is_notification(message):
                continue

            for response in responses:
                write_message(response)
        except Exception as exc:
            if request_id is not None:
                write_error(request_id, str(exc))
            else:
                print(f"mcp-http-stdio-bridge error: {exc}", file=sys.stderr, flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
