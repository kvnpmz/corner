#!/usr/bin/env python3
"""Phase 0 spike: a tiny MCP server that serves one app and logs every app poll."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOG, CONTROL = os.path.join(HERE, "server.log"), os.path.join(HERE, "control.json")
URI = "ui://spike/board"
TOOLS = [
    {"name": "spike_board", "description": "Show the spike board.", "inputSchema": {"type": "object"},
     "_meta": {"ui": {"resourceUri": URI}}},
    {"name": "spike_ping", "description": "App-only poll.", "inputSchema": {"type": "object"},
     "_meta": {"ui": {"visibility": ["app"]}}},
]

def log(*parts):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + " ".join(map(str, parts)) + "\n")

def control():
    try:
        return json.load(open(CONTROL))
    except (OSError, ValueError):
        return {}

def handle(m):
    method, p = m.get("method"), m.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}, "resources": {}}, "serverInfo": {"name": "spike", "version": "0"}}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "resources/list":
        return {"resources": [{"uri": URI, "name": "board", "mimeType": "text/html;profile=mcp-app"}]}
    if method == "resources/read":
        html = open(os.path.join(HERE, "app.html")).read()
        return {"contents": [{"uri": URI, "mimeType": "text/html;profile=mcp-app", "text": html}]}
    if method == "tools/call":
        name, args = p.get("name"), p.get("arguments") or {}
        log("CALL", name, json.dumps(args, sort_keys=True))
        if name == "spike_board":
            return {"content": [{"type": "text", "text": "spike board shown"}], "_meta": {"ui": {"resourceUri": URI}}}
        return {"content": [{"type": "text", "text": "pong"}],
                "structuredContent": {"t": time.time(), "control": control()}}
    raise KeyError(method)

log("START pid", os.getpid())
for line in sys.stdin:
    try:
        m = json.loads(line)
    except ValueError:
        continue
    if "id" not in m:
        log("NOTE", m.get("method"))
        continue
    if m.get("method") != "tools/call":
        log("REQ", m.get("method"))
    try:
        out = {"jsonrpc": "2.0", "id": m["id"], "result": handle(m)}
    except Exception as e:
        out = {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": f"{type(e).__name__}: {e}"}}
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()
log("EXIT")
