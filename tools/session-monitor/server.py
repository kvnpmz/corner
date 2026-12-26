#!/usr/bin/env python3
"""session_monitor: the Session Monitor's MCP extension.

Plain JSON-RPC 2.0 over stdio. It serves the one-line tick strip, the free
app-only poll, the model's digest, per-session drill-down and the settings the
user changes by typing. All collection is done by collect.py; this file is a
thin, logging transport. In a chat started on the phone the strip cannot post,
so ticker.py posts from here instead.

  monitor_board     model   renders the strip
  monitor_poll      app     poll() JSON, cached 20 s
  monitor_digest    model   digest(), consumes the pending delta
  monitor_session   model   recall show or *-live for one id
  monitor_settings  model   pause, resume and timing in settings.json
  monitor_dismiss   model   take one session off the waiting list
"""
import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import collect  # noqa: E402
import ticker  # noqa: E402

BOARD_PATH = os.path.join(HERE, "board.html")
URI_ROOT = "ui://session-monitor/"
PHONE_MARK = "strip-phone-"
LOG_PATH = os.path.join(collect.STATE_DIR, "server.log")
MAX_SESSION_CHARS = 4000
POLL_CACHE_SECONDS = 20
START_TS = time.time()
ACTIVE_BOARD_PATH = os.path.join(collect.STATE_DIR, "active_board.json")
OWNER_PATH = os.path.join(collect.STATE_DIR, "phone_board.json")
CHAT = os.environ.get("AGENT_SESSION_ID", "")
COLLECT_LOCK = threading.RLock()


def started_on_phone(argv):
    """True when the Goose server that spawned us serves the phone, not this computer."""
    if "serve" not in argv or "--host" not in argv[:-1]:
        return False
    host = argv[argv.index("--host") + 1]
    return not (host.startswith("127.") or host in ("localhost", "::1"))


def parent_argv():
    try:
        with open(f"/proc/{os.getppid()}/cmdline", "rb") as f:
            return f.read().decode("utf-8", "replace").split("\0")
    except OSError:
        return []


ON_PHONE = started_on_phone(parent_argv())
with open(BOARD_PATH, "rb") as f:
    URI = (URI_ROOT + (PHONE_MARK if ON_PHONE else "strip-computer-")
           + hashlib.sha256(f.read()).hexdigest()[:8])

TOOLS = [
    {
        "name": "monitor_board",
        "description": ("Draw the Session Monitor's one-line strip, once, when the chat "
                        "starts. Never on a tick or an update: use monitor_digest."),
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
        "description": ("Pause or resume the monitor's ticks, or change their timing, "
                        "when the user asks in chat. No arguments reads the settings."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "paused": {"type": "boolean",
                           "description": "true stops ticks until the user resumes"},
                "routine_minutes": {
                    "type": "integer", "minimum": 1, "maximum": 60,
                    "description": "minutes between routine ticks"},
                "finished_window": {
                    "type": "integer", "minimum": 1, "maximum": 60,
                    "description": "minutes a finished session stays listed"},
            },
        },
    },
    {
        "name": "monitor_dismiss",
        "description": ("Stop listing one session as waiting on the user. Only when "
                        "the user says so. It returns if that session speaks again."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string",
                       "description": "id shown on the waiting list"},
            },
            "required": ["id"],
        },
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
_TICKER = None
_HOST = {}
_DRAWN = set()
_NOTICES = []


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_json(path, data):
    try:
        os.makedirs(collect.STATE_DIR, exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError:
        pass


def poll_cached():
    now = time.time()
    with COLLECT_LOCK:
        if _POLL["data"] is None or now - _POLL["ts"] > POLL_CACHE_SECONDS:
            _POLL["data"] = collect.poll()
            _POLL["ts"] = now
        return _POLL["data"]


def invalidate_poll():
    _POLL["ts"] = 0.0
    _POLL["data"] = None


def load_active_board():
    return load_json(ACTIVE_BOARD_PATH)


def save_active_board(inst):
    save_json(ACTIVE_BOARD_PATH, {"inst": inst, "ts": int(time.time())})


def chat_is_open(chat):
    """True while the Goose chat exists and is not archived."""
    db = collect.recall.open_src()
    try:
        row = db.execute("SELECT archived_at FROM sessions WHERE id=?", (chat,)).fetchone()
    finally:
        db.close()
    return bool(row) and not row["archived_at"]


def board_drawn(chat):
    """Whether this chat already shows the monitor's strip."""
    if not chat:
        return False
    if chat in _DRAWN:
        return True
    db = collect.recall.open_src()
    try:
        return db.execute(
            "SELECT 1 FROM messages WHERE session_id=? AND content_json LIKE ? "
            "AND content_json LIKE ? LIMIT 1",
            (chat, '%"mcpApp"%', f"%{URI_ROOT}%")).fetchone() is not None
    finally:
        db.close()


def offered_tools():
    """Once the chat shows the strip, stop offering it with a panel to draw.

    A model may call monitor_board again on a tick. Refusing that call made one
    retry it hundreds of times, so it succeeds and draws nothing.
    """
    if not board_drawn(CHAT):
        return TOOLS
    plain = {key: value for key, value in TOOLS[0].items() if key != "_meta"}
    return [plain] + TOOLS[1:]


def start_ticker(chat):
    """Post ticks into this phone chat from here on. False when that is impossible."""
    global _TICKER
    address = ticker.server_address(parent_argv())
    secret = os.environ.get("GOOSE_SERVER__SECRET_KEY")
    if not (chat and address and secret):
        log("TICKER unavailable", f"chat={bool(chat)} server={bool(address)} key={bool(secret)}")
        return False
    if _TICKER and _TICKER.is_alive():
        if _TICKER.chat == chat:
            return True
        _TICKER.stopped.set()

    def live():
        owner = load_json(OWNER_PATH)
        return (owner.get("chat") == chat and owner.get("pid") == os.getpid()
                and chat_is_open(chat))

    def poll():
        if not _HOST.get("clientInfo"):
            return None
        with COLLECT_LOCK:
            invalidate_poll()
            return collect.poll()

    def send(text):
        ticker.post(address, secret, chat, text, _HOST)

    _TICKER = ticker.Ticker(live, poll, send, log, chat=chat)
    _TICKER.start()
    log("TICKER started", chat)
    return True


def claim(chat):
    """Make this chat the one monitor that gets ticks, phone or computer.

    False when a phone chat cannot post them.
    """
    if chat:
        save_json(OWNER_PATH, {"chat": chat, "pid": os.getpid(), "phone": ON_PHONE})
        save_json(ACTIVE_BOARD_PATH, {"inst": "taken over by " + chat, "ts": 0})
        invalidate_poll()
    return start_ticker(chat) if ON_PHONE else True


def resume_ticker():
    """After a server restart, the phone's chat takes its ticks up again."""
    owner = load_json(OWNER_PATH)
    if ON_PHONE and CHAT and owner.get("chat") == CHAT and owner.get("phone", True):
        claim(CHAT)


def gets_ticks(chat):
    """Whether no newer monitor has taken the ticks from this chat."""
    return load_json(OWNER_PATH).get("chat") in (None, chat)


def text_result(text, structured=None, meta=None, is_error=False):
    out = {"content": [{"type": "text", "text": text}]}
    if structured is not None:
        out["structuredContent"] = structured
    if meta:
        out["_meta"] = meta
    if is_error:
        out["isError"] = True
    return out


def how_line(settings, ticking):
    """One plain line on how to use the monitor from this chat."""
    if not ticking:
        return 'This chat gets no ticks. Type "update" to check now, or start /monitor in a new chat.'
    if settings.get("paused"):
        return 'Ticks are paused. Type "resume" to turn ticks back on.'
    return ("When your other chats change, a tick shows up here within about "
            f"{settings.get('routine_minutes', 5)} min. "
            'Type "update" to check now, "every 10 minutes" to change how often, '
            '"pause" to stop ticks, or "resume" to turn ticks back on.')


def waiting_sentence(waiting):
    if not waiting:
        return ""
    named = [f'{w["name"]} ("{collect.clip(w["ask"], 60)}")' for w in waiting[:5]]
    if len(waiting) > 5:
        named.append(f"and {len(waiting) - 5} more")
    return "Waiting on you: " + "; ".join(named)


def start_text(data, ticking):
    reply = ([how_line(data.get("settings") or {}, ticking)]
             + collect.heads_up(data.get("sessions") or [])
             + [waiting_sentence(data.get("waiting"))])
    return "\n".join([board_summary(data), "Reply with exactly this and nothing else:"]
                     + [line for line in reply if line])


def board_summary(data):
    sessions = data.get("sessions") or []
    counts = {}
    for row in sessions:
        counts[row.get("status")] = counts.get(row.get("status"), 0) + 1
    bits = []
    for key in ("running", "needs", "stalled", "finished"):
        if counts.get(key):
            bits.append(f"{counts[key]} {key}")
    names = ", ".join(w["name"] for w in data.get("waiting") or [])
    settings = data.get("settings") or {}
    timing = ("paused" if settings.get("paused")
              else f"every {settings.get('routine_minutes', 5)} min")
    return (f"board: {', '.join(bits) or 'no active sessions'}. updates: {timing}. "
            f"waiting on you: {names or 'nothing'}.")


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


def settings_result(args, chat=CHAT):
    current = collect.load_settings()
    writable = {"routine_minutes", "finished_window", "paused", "scope"}
    updates = {k: args[k] for k in writable if k in args}
    if updates:
        if "routine_minutes" in updates:
            value = updates["routine_minutes"]
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 60:
                return text_result("Nothing changed. The minutes between ticks go from 1 to 60.")
        if "finished_window" in updates:
            value = updates["finished_window"]
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 60:
                return text_result("Nothing changed. Finished chats can stay listed 1 to 60 minutes.")
        if "paused" in updates and not isinstance(updates["paused"], bool):
            return text_result("Nothing changed. Say pause or resume.")
        if "scope" in updates:
            value = updates["scope"]
            if not isinstance(value, str) or len(value) > 200:
                return text_result("Nothing changed. That scope is too long.")
        current.update(updates)
        collect.save_settings(current)
        invalidate_poll()
        log("SETTINGS", json.dumps(updates, ensure_ascii=False))
    summary = how_line(current, gets_ticks(chat))
    waiting = collect.waiting_text(collect.load_state()["waiting"], time.time())
    return text_result(f"{summary}\n{waiting}",
                       structured=dict(current, summary=summary, waiting_on_you=waiting))


def call_tool(name, args, chat=CHAT):
    args = args if isinstance(args, dict) else {}
    if name == "monitor_board":
        if board_drawn(chat):
            return text_result("The strip is already in this chat. Call monitor_digest "
                               "now and report what it says.")
        ticking = claim(chat)
        if chat:
            _DRAWN.add(chat)
            _NOTICES.append("notifications/tools/list_changed")
        return text_result(start_text(poll_cached(), ticking),
                           meta={"ui": {"resourceUri": URI}})
    if name == "monitor_poll":
        data = dict(poll_cached())
        data["server_started_ts"] = START_TS
        inst = args.get("inst")
        boot = bool(args.get("boot"))
        superseded = not gets_ticks(chat) if chat else False
        if not superseded and isinstance(inst, str) and inst:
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
        with COLLECT_LOCK:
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
        with COLLECT_LOCK:
            return settings_result(args, chat)
    if name == "monitor_dismiss":
        with COLLECT_LOCK:
            text = collect.dismiss(args.get("id"))
            invalidate_poll()
        return text_result(text)
    return text_result(f"unknown tool: {name}", is_error=True)


def handle(method, params):
    if method == "initialize":
        _HOST.clear()
        _HOST.update(params)
        return {
            "protocolVersion": params.get("protocolVersion") or "2025-06-18",
            "capabilities": {"tools": {"listChanged": True}, "resources": {}},
            "serverInfo": {"name": "session_monitor", "version": "1.0.0"},
        }
    if method == "server/discover":
        raise KeyError("server/discover is not supported")
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": offered_tools()}
    if method == "tools/call":
        name = params.get("name")
        log("CALL", name, json.dumps(params.get("arguments") or {}, ensure_ascii=False)[:300])
        chat = str((params.get("_meta") or {}).get("agent-session-id") or CHAT)
        return call_tool(name, params.get("arguments") or {}, chat)
    if method == "resources/list":
        return {"resources": [{"uri": URI, "name": "Session Monitor strip",
                               "mimeType": "text/html;profile=mcp-app"}]}
    if method == "resources/read":
        uri = params.get("uri")
        if not str(uri).startswith(URI_ROOT):
            raise KeyError(f"unknown resource: {uri}")
        with open(BOARD_PATH, "r", encoding="utf-8") as f:
            html = f.read()
        if PHONE_MARK in str(uri):
            html = html.replace("var ON_PHONE = false;", "var ON_PHONE = true;", 1)
        return {"contents": [{"uri": uri, "mimeType": "text/html;profile=mcp-app",
                              "text": html,
                              "_meta": {"ui": {"prefersBorder": False}}}]}
    raise KeyError(method)


def failure(method, error):
    """A failed tool call is a normal reply: a model may retry an error for ever."""
    if method != "tools/call" and isinstance(error, KeyError):
        return {"error": {"code": -32601, "message": str(error)}}
    log("ERROR", method, repr(error))
    log(traceback.format_exc())
    message = f"{type(error).__name__}: {error}"
    if method == "tools/call":
        return {"result": text_result(f"The monitor could not do that ({message}). "
                                      "Tell the user and do not try again.")}
    return {"error": {"code": -32603, "message": message}}


def main():
    log("START pid", os.getpid())
    try:
        resume_ticker()
    except (Exception, SystemExit) as e:
        log("TICKER could not resume", repr(e))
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
        except (SystemExit, Exception) as e:
            out = {"jsonrpc": "2.0", "id": msg_id, **failure(method, e)}
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
        while _NOTICES:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": _NOTICES.pop(0)}) + "\n")
        sys.stdout.flush()
    log("EXIT")


if __name__ == "__main__":
    main()
