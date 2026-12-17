#!/usr/bin/env python3
"""session_monitor: the Session Monitor's MCP extension.

Plain JSON-RPC 2.0 over stdio. It serves the board app, the free app-only
poll, the model's digest, per-session drill-down and settings. All collection
is done by collect.py; this file is a thin, logging transport.

  monitor_board     model   renders ui://session-monitor/board
  monitor_poll      app     poll() JSON, cached 20 s
  monitor_digest    model   digest(), consumes the pending delta
  monitor_session   model   recall show or *-live for one id
  monitor_settings  app     read/write settings.json
"""
import json
import os
import re
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import collect  # noqa: E402

URI = "ui://session-monitor/board"
BOARD_PATH = os.path.join(HERE, "board.html")
LOG_PATH = os.path.join(collect.STATE_DIR, "server.log")
MAX_SESSION_CHARS = 4000
POLL_CACHE_SECONDS = 20
START_TS = time.time()
ACTIVE_BOARD_PATH = os.path.join(collect.STATE_DIR, "active_board.json")

TOOLS = [
    {
        "name": "monitor_board",
        "description": "Show the Session Monitor board in this chat.",
        "inputSchema": {"type": "object", "properties": {}},
        "_meta": {"ui": {"resourceUri": URI}},
    },
    {
        "name": "monitor_poll",
        "description": "App-only: current session rows and change flags.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "inst": {"type": "string",
                         "description": "board instance id (app only)"},
                "boot": {"type": "boolean",
                         "description": "first poll after mount (app only)"},
            },
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
    {
        "name": "monitor_digest",
        "description": "Consume the pending delta and return the digest text.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "monitor_session",
        "description": "Show recent blocks for one session by id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string",
                       "description": "Goose id, cc:/cx: id, UUID or pid"},
                "n": {"type": "integer", "minimum": 1, "maximum": 40,
                      "description": "blocks to show (default 12)"},
            },
            "required": ["id"],
        },
    },
    {
        "name": "monitor_settings",
        "description": "App-only: read or write monitor settings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "routine_minutes": {"type": "integer", "minimum": 1, "maximum": 60},
                "finished_window": {"type": "integer", "minimum": 1, "maximum": 60},
                "paused": {"type": "boolean"},
                "scope": {"type": "string"},
            },
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
]


def log(*parts):
    try:
        os.makedirs(collect.STATE_DIR, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            line = " ".join(str(p) for p in parts)
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + line + "\n")
    except OSError:
        pass


_POLL = {"ts": 0.0, "data": None}


def poll_cached():
    now = time.time()
    if _POLL["data"] is None or now - _POLL["ts"] > POLL_CACHE_SECONDS:
        _POLL["data"] = collect.poll()
        _POLL["ts"] = now
    return _POLL["data"]


def invalidate_poll():
    _POLL["ts"] = 0.0
    _POLL["data"] = None


def load_active_board():
    try:
        with open(ACTIVE_BOARD_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_active_board(inst):
    try:
        os.makedirs(collect.STATE_DIR, exist_ok=True)
        tmp = ACTIVE_BOARD_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"inst": inst, "ts": int(time.time())}, f)
        os.replace(tmp, ACTIVE_BOARD_PATH)
    except OSError:
        pass


def text_result(text, structured=None, meta=None, is_error=False):
    out = {"content": [{"type": "text", "text": text}]}
    if structured is not None:
        out["structuredContent"] = structured
    if meta:
        out["_meta"] = meta
    if is_error:
        out["isError"] = True
    return out


def board_summary(data):
    sessions = data.get("sessions") or []
    counts = {}
    for row in sessions:
        counts[row.get("status")] = counts.get(row.get("status"), 0) + 1
    if not sessions:
        return "board: no active sessions."
    bits = []
    for key in ("running", "needs", "stalled", "finished"):
        if counts.get(key):
            bits.append(f"{counts[key]} {key}")
    return "board: " + ", ".join(bits) + "."


def clip_text(text, limit=MAX_SESSION_CHARS):
    text = str(text or "")
    if len(text) <= limit:
        return text
    return text[: limit - 30].rstrip() + "\n... truncated."


def _show_text(data):
    session = data.get("session") or {}
    head = f"{session.get('id')}  {session.get('name') or '(untitled)'}"
    if session.get("updated"):
        head += f"  {session['updated']}"
    lines = [head]
    for block in data.get("blocks") or []:
        lines.append(f"{block.get('at')} [{block.get('label')}] {block.get('text')}")
    return "\n".join(lines)


def _live_text(data):
    session = data.get("session") or {}
    head = f"{session.get('session_id')}  {session.get('name') or '(untitled)'}"
    if session.get("pid"):
        head += f"  pid={session['pid']}"
    if session.get("status"):
        head += f"  {session['status']}"
    lines = [head]
    for block in data.get("blocks") or []:
        lines.append(f"{block.get('at')} [{block.get('label')}] {block.get('text')}")
    return "\n".join(lines)


def session_text(target, n=12):
    target = str(target or "").strip()
    if not target:
        return "monitor_session needs an id."
    if target.startswith("cc:"):
        return _live_text(recall_claude(target[3:], n))
    if target.startswith("cx:"):
        return _live_text(recall_codex(target[3:], n))
    if re.fullmatch(r"\d{8}_\d+", target):
        provider = ""
        try:
            db = collect.recall.open_src()
            try:
                row = db.execute(
                    "SELECT provider_name FROM sessions WHERE id=?", (target,)).fetchone()
                provider = (row["provider_name"] if row else "") or ""
            finally:
                db.close()
        except Exception:
            provider = ""
        if provider == "claude-acp":
            try:
                return _live_text(recall_claude(target, n))
            except SystemExit:
                pass
        if provider == "codex-acp":
            try:
                return _live_text(recall_codex(target, n))
            except SystemExit:
                pass
        return _show_text(collect.recall.show_data(
            target, lines=n, width=300))
    try:
        return _live_text(recall_claude(target, n))
    except SystemExit:
        pass
    try:
        return _live_text(recall_codex(target, n))
    except SystemExit:
        pass
    return f"no session found for: {target}"


def recall_claude(target, n):
    return collect.recall.claude_live_data(target, lines=n, width=300)


def recall_codex(target, n):
    return collect.recall.codex_live_data(target, lines=n, width=300)


def settings_result(args):
    current = collect.load_settings()
    writable = {"routine_minutes", "finished_window", "paused", "scope"}
    updates = {k: args[k] for k in writable if k in args}
    if updates:
        if "routine_minutes" in updates:
            value = updates["routine_minutes"]
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 60:
                return text_result("routine_minutes must be an integer 1..60", is_error=True)
        if "finished_window" in updates:
            value = updates["finished_window"]
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 60:
                return text_result("finished_window must be an integer 1..60", is_error=True)
        if "paused" in updates and not isinstance(updates["paused"], bool):
            return text_result("paused must be a boolean", is_error=True)
        if "scope" in updates:
            value = updates["scope"]
            if not isinstance(value, str) or len(value) > 200:
                return text_result("scope must be a short string", is_error=True)
        current.update(updates)
        collect.save_settings(current)
        invalidate_poll()
        log("SETTINGS", json.dumps(updates, ensure_ascii=False))
    return text_result(json.dumps(current, ensure_ascii=False), structured=current)


def call_tool(name, args):
    args = args if isinstance(args, dict) else {}
    if name == "monitor_board":
        data = poll_cached()
        return text_result(board_summary(data),
                           meta={"ui": {"resourceUri": URI}})
    if name == "monitor_poll":
        data = dict(poll_cached())
        data["server_started_ts"] = START_TS
        inst = args.get("inst")
        boot = bool(args.get("boot"))
        superseded = False
        if isinstance(inst, str) and inst:
            active = load_active_board()
            if active.get("inst") == inst:
                if time.time() - float(active.get("ts") or 0) > 60:
                    save_active_board(inst)
            elif boot or not active.get("inst"):
                save_active_board(inst)
                log("BOARD active", inst[:12], "boot" if boot else "first")
            else:
                superseded = True
                log("BOARD superseded", inst[:12], "active",
                    str(active.get("inst") or "")[:12])
        data["superseded"] = superseded
        data["active_inst"] = load_active_board().get("inst", "")
        return text_result(board_summary(data), structured=data)
    if name == "monitor_digest":
        text = collect.digest()
        invalidate_poll()
        return text_result(text or "No change.")
    if name == "monitor_session":
        n = args.get("n", 12)
        try:
            n = max(1, min(40, int(n)))
        except (TypeError, ValueError):
            n = 12
        return text_result(clip_text(session_text(args.get("id"), n)))
    if name == "monitor_settings":
        return settings_result(args)
    return text_result(f"unknown tool: {name}", is_error=True)


def handle(method, params):
    if method == "initialize":
        return {
            "protocolVersion": params.get("protocolVersion") or "2025-06-18",
            "capabilities": {"tools": {"listChanged": False}, "resources": {}},
            "serverInfo": {"name": "session_monitor", "version": "1.0.0"},
        }
    if method == "server/discover":
        raise KeyError("server/discover is not supported")
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name")
        log("CALL", name, json.dumps(params.get("arguments") or {}, ensure_ascii=False)[:300])
        return call_tool(name, params.get("arguments") or {})
    if method == "resources/list":
        return {"resources": [{"uri": URI, "name": "Session Monitor board",
                               "mimeType": "text/html;profile=mcp-app"}]}
    if method == "resources/read":
        uri = params.get("uri")
        if uri != URI:
            raise KeyError(f"unknown resource: {uri}")
        with open(BOARD_PATH, "r", encoding="utf-8") as f:
            html = f.read()
        return {"contents": [{"uri": URI, "mimeType": "text/html;profile=mcp-app",
                              "text": html}]}
    raise KeyError(method)


def main():
    log("START pid", os.getpid())
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if not isinstance(msg, dict):
            continue
        method = msg.get("method")
        msg_id = msg.get("id")
        if msg_id is None:
            continue
        try:
            result = handle(method, msg.get("params") or {})
            out = {"jsonrpc": "2.0", "id": msg_id, "result": result}
        except KeyError as e:
            out = {"jsonrpc": "2.0", "id": msg_id,
                   "error": {"code": -32601, "message": str(e)}}
        except SystemExit as e:
            out = {"jsonrpc": "2.0", "id": msg_id,
                   "error": {"code": -32000, "message": str(e)}}
        except Exception as e:
            log("ERROR", method, repr(e))
            log(traceback.format_exc())
            out = {"jsonrpc": "2.0", "id": msg_id,
                   "error": {"code": -32603, "message": f"{type(e).__name__}: {e}"}}
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    log("EXIT")


if __name__ == "__main__":
    main()
