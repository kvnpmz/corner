#!/usr/bin/env python3
"""Session Monitor collector.

Read-only towards every watched session. Polls Goose, Claude Code ACP and
Codex ACP from one place, keeps a cursor per session and turns what is new
into a short digest. No model is involved here; the MCP server calls in.

  python3 collect.py --dry-run   # print the digest, keep every cursor
  python3 collect.py --consume   # print the digest and move the cursors
  python3 collect.py             # poll() as JSON, no cursor movement

State lives in ~/.local/share/goose/session-monitor/state.json.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RECALL_DIR = os.path.abspath(os.path.join(HERE, "..", "recall"))
if RECALL_DIR not in sys.path:
    sys.path.insert(0, RECALL_DIR)
import recall  # noqa: E402

HOME = os.path.expanduser("~")
STATE_DIR = os.path.join(HOME, ".local/share/goose/session-monitor")
STATE_PATH = os.path.join(STATE_DIR, "state.json")
SETTINGS_PATH = os.path.join(STATE_DIR, "settings.json")

WINDOW_MIN = 60
RUNNING_SECS = 90
STALL_SECS = 600
STALE_NEEDS_SECS = WINDOW_MIN * 60
TAIL_LINES = 8
READ_DELTA_MAX = 32 * 1024 * 1024
PER_SESSION_CHARS = 1200
DIGEST_CHARS = 6000
BLOCK_CHARS = 200000
TEXT_CHARS = 400
ASK_CHARS = 140
WAITING_KEEP_SECS = 12 * 3600
WAITING_LINES = 20
MOVED_ON_SECS = 60
THREAD_PREFIX = {"claude": "cc:", "codex": "cx:"}
REPLY_LOOKBACK = "-3 days"
PROMPT_SCAN_MAX = 4 * 1024 * 1024

DEFAULT_SETTINGS = {
    "routine_minutes": 5,
    "finished_window": 5,
    "paused": False,
    "scope": "all",
}

SELF_TITLES = ("Session Monitor",)

VERDICT_PATTERNS = [
    re.compile(r"^(PASS|FAIL)\b"),
    re.compile(r"Traceback"),
    re.compile(r"Error|AssertionError"),
    re.compile(r"^Encoded .* [0-9.]+$"),
    re.compile(r"status (pass|fail)", re.I),
    re.compile(r"verification_seconds"),
    re.compile(r"^[0-9a-fA-F]{64}$"),
    re.compile(r"RESULT "),
    re.compile(r"verdict", re.I),
    re.compile(r"approv", re.I),
    re.compile(r"reject", re.I),
]

SECRET_RES = [
    re.compile(r"sk-[A-Za-z0-9_-]{8,}"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{8,}"),
    re.compile(r"(?i)\b(api[_-]?key|token)\s*[=:]\s*[^\s\"',;]+"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
]



def _blank_state():
    return {
        "version": 1,
        "started_ts": int(time.time()),
        "last_digest_ts": None,
        "pending_digest": False,
        "cursors": {},
        "sessions": {},
        "waiting": {},
        "dismissed": {},
        "seen": {"claude": {}},
    }


def load_state():
    try:
        with open(STATE_PATH, "rb") as f:
            state = json.load(f)
        if not isinstance(state, dict):
            return _blank_state()
    except (OSError, ValueError):
        return _blank_state()
    base = _blank_state()
    for key, value in base.items():
        state.setdefault(key, value)
    for key in ("cursors", "sessions", "waiting", "dismissed"):
        if not isinstance(state.get(key), dict):
            state[key] = {}
    if not isinstance(state.get("seen"), dict):
        state["seen"] = {"claude": {}}
    state["seen"].setdefault("claude", {})
    _move_chat_cursors(state)
    return state


def _thread_key(path):
    """State key of the Claude or Codex thread that writes a transcript."""
    name = os.path.basename(path)
    if name.startswith("rollout-"):
        return "cx:" + recall.codex_reader().rollout_sid(path)
    return "cc:" + os.path.splitext(name)[0]


def _move_chat_cursors(state):
    """Byte cursors once sat under the chat id, but a chat can hold several threads.

    Move each to its thread, and note on the chat which thread its saved text
    came from.
    """
    for key, entry in list(state["cursors"].items()):
        if not (re.fullmatch(r"\d{8}_\d+", key) and entry.get("kind") == "bytes"
                and entry.get("path")):
            continue
        thread = _thread_key(entry["path"])
        kept = state["cursors"].get(thread)
        if not kept or kept.get("offset", 0) < entry.get("offset", 0):
            state["cursors"][thread] = entry
        del state["cursors"][key]
        if key in state["sessions"]:
            state["sessions"][key].setdefault("thread", thread)


def save_state(state):
    os.makedirs(STATE_DIR, exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE_PATH)


def load_settings():
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_PATH, "rb") as f:
            data = json.load(f)
        if isinstance(data, dict):
            settings.update({k: data[k] for k in DEFAULT_SETTINGS if k in data})
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings):
    merged = dict(DEFAULT_SETTINGS)
    merged.update({k: settings[k] for k in DEFAULT_SETTINGS if k in settings})
    os.makedirs(STATE_DIR, exist_ok=True)
    tmp = SETTINGS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    os.replace(tmp, SETTINGS_PATH)
    return merged



_SECRET_CACHE = {"mtime": None, "values": []}


def _secret_values():
    paths = [os.path.join(HOME, ".opencode-key"),
             os.path.join(HOME, ".commandcode-key"),
             os.path.join(HOME, ".git-credentials")]
    stamps = []
    for path in paths:
        try:
            stamps.append(os.path.getmtime(path))
        except OSError:
            stamps.append(0)
    if _SECRET_CACHE["mtime"] == tuple(stamps):
        return _SECRET_CACHE["values"]

    values = set()
    for path in paths:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if len(line) >= 8:
                values.add(line)
            for tok in re.split(r"[\s:]+", line):
                if len(tok) >= 16:
                    values.add(tok)
    ordered = sorted(values, key=len, reverse=True)
    _SECRET_CACHE["mtime"] = tuple(stamps)
    _SECRET_CACHE["values"] = ordered
    return ordered


def redact(text):
    if not text:
        return ""
    out = str(text)
    for secret in _secret_values():
        if secret:
            out = out.replace(secret, "[redacted]")
    for pattern in SECRET_RES:
        out = pattern.sub("[redacted]", out)
    return out



def clip(text, n):
    text = " ".join(str(text or "").split())
    if len(text) <= n:
        return text
    return text[: n - 1].rstrip() + "\u2026"


def tally_str(tally):
    return "[text:%d thinking:%d tool:%d]" % (
        tally.get("text", 0), tally.get("thinking", 0), tally.get("tool", 0))


def tally_add(tally, kind, n=1):
    tally[kind] = tally.get(kind, 0) + n


def age_label(minutes):
    if minutes < 1:
        return "now"
    if minutes < 120:
        return f"{minutes}m"
    return f"{minutes // 60}h"


def recipe_title(raw):
    try:
        data = json.loads(raw or "{}")
    except (TypeError, ValueError):
        return ""
    return data.get("title") or "" if isinstance(data, dict) else ""


def goose_ts(value):
    return recall._goose_ts_seconds(value) or 0


def last_assistant_text(blocks, fallback=""):
    for b in reversed(blocks):
        if b.get("role") == "assistant" and b.get("kind") == "text":
            return b.get("text") or ""
    return fallback


def newest_reasoning(blocks):
    for b in reversed(blocks):
        if b.get("role") == "assistant" and b.get("kind") == "thinking":
            return b.get("text") or ""
    return ""


def newest_user_text(blocks):
    for b in reversed(blocks):
        if b.get("role") == "user" and b.get("kind") == "text":
            text = b.get("text") or ""
            if text.lstrip().startswith("<turn-context>"):
                continue
            return text
    return ""


def is_final_assistant(last):
    if not last:
        return False
    kinds = set(last.get("kinds") or [])
    return last.get("role") == "assistant" and "text" in kinds and "tool" not in kinds


NEEDS_PATTERNS = [
    re.compile(r"\bshould i\b"),
    re.compile(r"\bwould you like\b"),
    re.compile(r"\bdo you want\b"),
    re.compile(r"\bwhich one\b"),
    re.compile(r"\bchoose\b"),
    re.compile(r"\blet me know\b"),
    re.compile(r"\bshall i\b"),
    re.compile(r"\bconfirm\b"),
    re.compile(r"\bapprove\b"),
    re.compile(r"\byour call\b"),
    re.compile(r"\bpick one\b"),
    re.compile(r"\bwaiting on you\b"),
    re.compile(r"\bneed your\b"),
    re.compile(r"\btell me which\b"),
]


QUOTED_BLOCK = re.compile(r"(`{3,}).*?\1", re.S)
SIGN_OFFS = re.compile(
    r"\b(?:please )?(?:let me know|feel free to (?:ask|reach out)) if you (?:need|have) "
    r"(?:anything(?: else)?|any(?: other| more| further)? questions)\b[.!]?"
    r"|\bis there anything else (?:i can (?:help|do)"
    r"|you(?:['\u2019]d like| would like| need| want))\b[^?.!]*\?",
    re.I)


def _asks(text):
    if re.sub(r"[\s*_\"'\u201d\u2019)\]]+$", "", text).endswith("?"):
        return True
    tail = " ".join(text[-500:].lower().split())
    return any(p.search(tail) for p in NEEDS_PATTERNS)


def ask_line(text):
    """The sentence that waits on the user, or "" when nothing does.

    Quoted prompts and stock sign-offs are not questions to the user.
    """
    text = SIGN_OFFS.sub(" ", QUOTED_BLOCK.sub(" ", str(text or ""))).strip()
    if not text or not _asks(text):
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text[-600:])
    picked = next((s for s in reversed(sentences) if _asks(s)), text[-ASK_CHARS:])
    return clip(picked, ASK_CHARS)


def needs_user(text):
    return bool(ask_line(text))


def _verdict_priority(line):
    """PASS/FAIL and crashes first, then explicit results, then mentions."""
    if re.match(r"^(PASS|FAIL)\b", line):
        return 0
    if "Traceback" in line or "AssertionError" in line:
        return 0
    if re.match(r"^Encoded .* [0-9.]+$", line):
        return 1
    if re.search(r"status (pass|fail)", line, re.I):
        return 1
    if "verification_seconds" in line:
        return 1
    if re.match(r"^[0-9a-fA-F]{64}$", line):
        return 1
    if "RESULT " in line:
        return 1
    if re.search(r"Error", line):
        return 2
    return 3


def verdict_lines(text, seen=None):
    """Corner's 7.3 rules plus RESULT/verdict/approv/reject, line by line."""
    out = []
    for line in str(text or "").splitlines():
        line = line.strip()
        if not line or len(line) > 300:
            continue
        if not any(p.search(line) for p in VERDICT_PATTERNS):
            continue
        if seen is not None:
            if line in seen:
                continue
            seen.add(line)
        out.append(line[:240])
    return out


def tool_name(text):
    name = str(text or "").strip().split(" ")[0]
    if "__" in name:
        name = name.rsplit("__", 1)[-1]
    return name or "tool"


def tool_effect(text):
    """A short, human effect line for a tool request, never a raw payload."""
    raw = str(text or "")
    body = raw.split(" ", 1)[1] if " " in raw else ""
    if not body:
        return ""
    try:
        args = json.loads(body)
    except (ValueError, TypeError):
        args = None
    if isinstance(args, dict):
        for key in ("command", "cmd", "path", "file_path", "filename", "pattern",
                    "query", "url", "description", "prompt", "cell_id"):
            if key in args:
                value = args[key]
                if isinstance(value, (list, dict)):
                    value = json.dumps(value, ensure_ascii=False)
                return clip(str(value), 90)
        for value in args.values():
            if isinstance(value, str) and value.strip():
                return clip(value, 90)
    return clip(body, 90)



def _goose_rows(within=WINDOW_MIN, extra_ids=()):
    db = recall.open_src()
    sql = """
        SELECT id, name, session_type, parent_session_id, provider_name, working_dir,
               created_at, updated_at, recipe_json, archived_at
        FROM sessions
        WHERE session_type IN ('user','sub_agent')
          AND (updated_at >= datetime('now', ?)
               {extra})
    """.format(extra=" OR id IN ({})".format(",".join("?" * len(extra_ids)))
               if extra_ids else "")
    params = [f"-{int(within)} minutes"] + list(extra_ids)
    sql += " ORDER BY updated_at DESC"
    rows = db.execute(sql, params).fetchall()
    db.close()
    return rows


def goose_candidates(within=WINDOW_MIN, keep=()):
    rows = _goose_rows(within, [k for k in keep if re.fullmatch(r"\d{8}_\d+", k)])
    by_id = {r["id"]: r for r in rows}

    parents = [r["parent_session_id"] for r in rows if r["parent_session_id"]]
    missing = [p for p in dict.fromkeys(parents) if p not in by_id]
    if missing:
        for r in _goose_rows(within=10 ** 6, extra_ids=missing):
            by_id[r["id"]] = r

    own = {sid for sid, r in by_id.items()
           if recipe_title(r["recipe_json"]) in SELF_TITLES}

    out = []
    for r in by_id.values():
        if r["session_type"] == "hidden" or r["archived_at"]:
            continue
        if (r["provider_name"] or "").lower() in ("claude-acp", "codex-acp"):
            continue
        if r["id"] in own:
            continue
        if r["parent_session_id"] in own:
            continue
        if recipe_title(r["recipe_json"]) in SELF_TITLES:
            continue
        out.append({
            "goose_id": r["id"],
            "name": r["name"] or "(untitled)",
            "session_type": r["session_type"],
            "parent_id": r["parent_session_id"],
            "provider": r["provider_name"] or "goose",
            "working_dir": r["working_dir"],
            "created_ts": goose_ts(r["created_at"]),
            "updated_ts": goose_ts(r["updated_at"]),
        })
    return out


def _claude_transcript(meta):
    sid = meta.get("sessionId")
    cwd = meta.get("cwd") or ""
    if not isinstance(sid, str) or not sid:
        return None
    path = os.path.join(recall.CLAUDE_PROJECTS, cwd.replace("/", "-"), sid + ".jsonl")
    if os.path.exists(path):
        return path
    candidates = glob.glob(os.path.join(recall.CLAUDE_PROJECTS, "*", sid + ".jsonl"))
    if candidates:
        return max(candidates, key=os.path.getmtime)
    return None


def _is_claude_process(pid):
    try:
        with open(f"/proc/{int(pid)}/cmdline", "rb") as f:
            return b"claude" in f.read()
    except (OSError, TypeError, ValueError):
        return False


def claude_candidates(within=WINDOW_MIN, keep=()):
    now = time.time()
    cutoff = now - within * 60
    found = {}
    for path in sorted(glob.glob(os.path.join(recall.CLAUDE_SESSIONS, "*.json"))):
        try:
            with open(path, "rb") as f:
                meta = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(meta, dict):
            continue
        sid = meta.get("sessionId")
        transcript = _claude_transcript(meta)
        if not isinstance(sid, str) or not sid or not transcript:
            continue
        try:
            mtime = os.path.getmtime(transcript)
        except OSError:
            continue
        status = meta.get("status") or ""
        if status != "busy" and mtime < cutoff and sid not in keep:
            continue
        kept = found.get(sid)
        if (kept and status != "busy" and kept["status"] == "busy"
                and _is_claude_process(kept["pid"])):
            continue
        found[sid] = {
            "pid": meta.get("pid"),
            "sid": sid,
            "name": meta.get("name") or "(Claude)",
            "status": status,
            "waiting_for": meta.get("waitingFor") or "",
            "started_ts": (meta.get("startedAt") or 0) / 1000.0,
            "status_ts": (meta.get("statusUpdatedAt") or 0) / 1000.0,
            "cwd": meta.get("cwd") or "",
            "transcript": transcript,
            "mtime": mtime,
            "origin": "record",
        }

    try:
        paths = glob.glob(os.path.join(recall.CLAUDE_PROJECTS, "*", "*.jsonl"))
    except OSError:
        paths = []
    for path in paths:
        sid = os.path.splitext(os.path.basename(path))[0]
        if sid in found:
            continue
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            continue
        if mtime < cutoff and sid not in keep:
            continue
        last_ts = _jsonl_last_ts(path)
        if last_ts < cutoff and sid not in keep:
            continue
        found[sid] = {
            "sid": sid, "name": "(Claude)", "status": "", "waiting_for": "",
            "started_ts": _transcript_start_ts(path), "status_ts": 0, "cwd": "",
            "transcript": path, "mtime": mtime, "origin": "transcript",
        }
    return list(found.values())


CODEX_TASK_EVENTS = ("task_started", "task_complete", "turn_aborted")
CODEX_ACTIVITY_SCAN_MAX = 4 * 1024 * 1024


def _codex_activity_ts(path, max_scan=CODEX_ACTIVITY_SCAN_MAX, chunk=262144):
    """Timestamp of the newest real Codex activity in a rollout.

    Bookkeeping rows (token_count, item_completed, thread_settings_applied)
    are ignored: Codex writes those when an old thread is opened, with no new
    conversation. Scan backwards only as far as needed.
    """
    try:
        size = os.path.getsize(path)
    except OSError:
        return 0
    scanned = 0
    leftover = b""
    try:
        with open(path, "rb") as f:
            pos = size
            while pos > 0 and scanned < max_scan:
                step = min(chunk, pos)
                pos -= step
                f.seek(pos)
                data = f.read(step) + leftover
                lines = data.split(b"\n")
                if pos > 0:
                    leftover = lines[0]
                    full = lines[1:]
                else:
                    leftover = b""
                    full = lines
                for raw in reversed(full):
                    if not raw.strip():
                        continue
                    try:
                        rec = json.loads(raw.decode("utf-8", "replace"))
                    except (ValueError, UnicodeError):
                        continue
                    if not isinstance(rec, dict):
                        continue
                    rtype = rec.get("type")
                    keep = rtype == "response_item"
                    if rtype == "event_msg":
                        payload = rec.get("payload") or {}
                        keep = (isinstance(payload, dict)
                                and payload.get("type") in CODEX_TASK_EVENTS)
                    if not keep:
                        continue
                    ts = recall.claude_ts(rec.get("timestamp"))
                    if ts:
                        return ts
                scanned += step
    except OSError:
        return 0
    return 0


def _codex_task_state_from_file(path, max_scan=64 * 1024 * 1024, chunk=262144):
    """Newest task_started/task_complete event in a rollout, from the end.

    The first read only sees a rollout tail; a long-running task may have its
    task_started far earlier. Scan back for the newest task boundary once and
    let the caller persist it in state.
    """
    try:
        size = os.path.getsize(path)
    except OSError:
        return None
    scanned = 0
    leftover = b""
    try:
        with open(path, "rb") as f:
            pos = size
            while pos > 0 and scanned < max_scan:
                step = min(chunk, pos)
                pos -= step
                f.seek(pos)
                data = f.read(step) + leftover
                lines = data.split(b"\n")
                if pos > 0:
                    leftover = lines[0]
                    full = lines[1:]
                else:
                    leftover = b""
                    full = lines
                for raw in reversed(full):
                    if (b'"event_msg"' not in raw
                            or (b'task_started' not in raw
                                and b'task_complete' not in raw)):
                        continue
                    try:
                        rec = json.loads(raw.decode("utf-8", "replace"))
                    except (ValueError, UnicodeError):
                        continue
                    if not isinstance(rec, dict) or rec.get("type") != "event_msg":
                        continue
                    payload = rec.get("payload") or {}
                    kind = payload.get("type") if isinstance(payload, dict) else ""
                    if kind == "task_started":
                        return "started"
                    if kind == "task_complete":
                        return "complete"
                scanned += step
    except OSError:
        return None
    return None


def codex_candidates(within=WINDOW_MIN, keep=()):
    reader = recall.codex_reader()
    names = reader.load_names()
    now = time.time()
    cutoff = now - within * 60
    out = []
    for sid, entries in reader.rollout_groups():
        path, st = entries[0]
        if st.st_mtime < cutoff and sid not in keep:
            continue
        if _codex_activity_ts(path) < cutoff and sid not in keep:
            continue
        cwd, model, originator = reader.read_head_meta(path)
        out.append({
            "sid": sid,
            "name": names.get(sid) or "(Codex)",
            "cwd": cwd,
            "model": model,
            "originator": originator,
            "transcript": path,
            "mtime": st.st_mtime,
            "started_ts": recall._rollout_file_ts_seconds(path) or 0,
        })
    return out


def _jsonl_last_ts(path, tail_bytes=262144):
    """Timestamp of the newest timestamped record in a JSONL transcript."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - tail_bytes))
            data = f.read()
    except OSError:
        return 0
    newest = 0
    for raw in data.split(b"\n"):
        if not raw.strip():
            continue
        try:
            rec = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, UnicodeError):
            continue
        if isinstance(rec, dict):
            ts = recall.claude_ts(rec.get("timestamp"))
            if ts > newest:
                newest = ts
    return newest


def _transcript_start_ts(path):
    """Approximate start from the first timestamped record in a transcript."""
    try:
        with open(path, "rb") as f:
            data = f.read(65536)
    except OSError:
        return 0
    for raw in data.split(b"\n"):
        try:
            rec = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, UnicodeError):
            continue
        if isinstance(rec, dict):
            ts = recall.claude_ts(rec.get("timestamp"))
            if ts:
                return ts
    return 0


def _goose_for_agent(provider, started_ts):
    """The Goose row that hosts an ACP agent started at `started_ts`.

    A session can change provider after it starts (a Claude ACP session
    resumed on another model), so an exact provider match is preferred but
    not required; the nearest start time within 120 s still wins.
    """
    if not started_ts:
        return None
    try:
        db = recall.open_src()
        try:
            row = db.execute("""
                SELECT id, name, created_at, updated_at, provider_name
                FROM sessions
                WHERE created_at BETWEEN datetime(?, 'unixepoch', '-120 seconds')
                                     AND datetime(?, 'unixepoch', '+120 seconds')
                ORDER BY (provider_name = ?) DESC,
                         ABS(julianday(created_at) - julianday(datetime(?, 'unixepoch')))
                LIMIT 1
            """, (started_ts, started_ts, provider, started_ts)).fetchone()
        finally:
            db.close()
    except sqlite3.Error:
        return None
    return _chat_row(row) if row else None


def _chat_row(row):
    return {
        "goose_id": row["id"],
        "name": row["name"] or "(untitled)",
        "created_ts": goose_ts(row["created_at"]),
        "updated_ts": goose_ts(row["updated_at"]),
    }


def _chats_by_reply():
    """{thread id: Goose chat id}. Goose saves the thread id on each ACP reply.

    A thread copied into a later chat stays with the chat made first.
    """
    try:
        db = recall.open_src()
        try:
            rows = db.execute("""
                SELECT m.session_id AS chat,
                       json_extract(m.metadata_json,
                                    '$.inference.providerSessionId') AS thread
                FROM sessions s CROSS JOIN messages m ON m.session_id = s.id
                WHERE s.updated_at >= datetime('now', ?)
                  AND m.role = 'assistant'
                  AND instr(m.metadata_json, 'providerSessionId')
                GROUP BY s.id, thread
                ORDER BY s.created_at DESC
            """, (REPLY_LOOKBACK,)).fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        return {}
    return {r["thread"]: r["chat"] for r in rows if r["thread"]}


def _prompt_in(raw, kind):
    """(epoch, texts) when a transcript line is something the user sent, else (0, empty)."""
    nothing = 0, set()
    if b'"user"' not in raw:
        return nothing
    try:
        rec = json.loads(raw.decode("utf-8", "replace"))
    except (ValueError, UnicodeError):
        return nothing
    if not isinstance(rec, dict) or rec.get("isMeta") or rec.get("isCompactSummary"):
        return nothing
    if kind == "codex":
        wanted, message = "response_item", rec.get("payload")
    else:
        wanted, message = "user", rec.get("message")
    if (rec.get("type") != wanted or not isinstance(message, dict)
            or message.get("role") != "user"):
        return nothing
    content = message.get("content")
    if isinstance(content, str):
        content = [{"text": content}]
    texts = {" ".join(str(b.get("text") or "").split())
             for b in content or [] if isinstance(b, dict)}
    texts = {t for t in texts if t and not t.startswith("<")}
    return (recall.claude_ts(rec.get("timestamp")), texts) if texts else nothing


def _first_prompt(path, kind):
    """(epoch, texts) of the first thing a thread was asked, or (0, empty)."""
    scanned = 0
    try:
        with open(path, "rb") as f:
            for raw in f:
                scanned += len(raw)
                if scanned > PROMPT_SCAN_MAX:
                    break
                asked, texts = _prompt_in(raw, kind)
                if texts:
                    return asked, texts
    except OSError:
        pass
    return 0, set()


def _chat_by_prompt(path, kind):
    """The one chat holding the thread's first prompt as a user message.

    Covers a thread with no saved reply yet. Goose saves the message just
    before it hands it to the agent.
    """
    asked, texts = _first_prompt(path, kind)
    if not asked:
        return None
    try:
        db = recall.open_src()
        try:
            rows = db.execute("""
                SELECT session_id, content_json FROM messages
                WHERE role = 'user'
                  AND timestamp BETWEEN datetime(?, 'unixepoch')
                                    AND datetime(?, 'unixepoch')
            """, (asked - 120, asked + 5)).fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        return None
    chats = set()
    for row in rows:
        try:
            blocks = json.loads(row["content_json"])
        except (TypeError, ValueError):
            continue
        if any(b.get("type") == "text"
               and " ".join(str(b.get("text") or "").split()) in texts
               for b in blocks):
            chats.add(row["session_id"])
    return chats.pop() if len(chats) == 1 else None


def _host_chat(agent, kind, by_reply):
    """The Goose chat a Claude or Codex thread belongs to, best evidence first.

    A chat gets a new thread when it is picked up again, long after the chat
    was made, so start time alone can name a neighbouring chat.
    """
    chat = by_reply.get(agent["sid"]) or _chat_by_prompt(agent["transcript"], kind)
    if chat:
        try:
            db = recall.open_src()
            try:
                row = db.execute(
                    "SELECT id, name, created_at, updated_at FROM sessions"
                    " WHERE id = ?", (chat,)).fetchone()
            finally:
                db.close()
        except sqlite3.Error:
            row = None
        if row:
            return _chat_row(row)
    return _goose_for_agent(kind + "-acp", agent["started_ts"])


def _thread_activity(agent):
    newest = _codex_activity_ts if agent["thread_kind"] == "codex" else _jsonl_last_ts
    return (newest(agent["transcript"]) or agent["mtime"], agent["started_ts"])


def _still_working(agent, now):
    if agent["thread_kind"] == "claude":
        return agent.get("status") == "busy"
    return (agent["mtime"] > now - STALL_SECS
            and _codex_task_state_from_file(agent["transcript"]) == "started")



def _last_prompt_ts(path, kind, max_scan=64 * 1024 * 1024, chunk=262144):
    """Epoch of the newest thing the user sent a thread, or 0. Reads from the end."""
    try:
        with open(path, "rb") as f:
            pos = f.seek(0, os.SEEK_END)
            floor = max(0, pos - max_scan)
            leftover = b""
            while pos > floor:
                step = min(chunk, pos - floor)
                pos -= step
                f.seek(pos)
                lines = (f.read(step) + leftover).split(b"\n")
                leftover = lines.pop(0) if pos > 0 else b""
                for raw in reversed(lines):
                    asked = _prompt_in(raw, kind)[0]
                    if asked:
                        return asked
    except OSError:
        pass
    return 0


def _held_open(path):
    target = os.path.realpath(path)
    for fd in glob.iglob("/proc/[0-9]*/fd/*"):
        try:
            if os.readlink(fd) == target:
                return True
        except OSError:
            continue
    return False


def _running_now(agent):
    """On a task in a process that still exists. A killed thread never says it stopped."""
    if agent["thread_kind"] == "claude":
        return agent.get("status") == "busy" and _is_claude_process(agent.get("pid"))
    return (_held_open(agent["transcript"])
            and _codex_task_state_from_file(agent["transcript"]) == "started")


def _newest_reply(chat_id):
    """(epoch, thread id) of the last reply Goose saved in a chat."""
    try:
        db = recall.open_src()
        try:
            row = db.execute("""
                SELECT created_timestamp AS at,
                       json_extract(metadata_json,
                                    '$.inference.providerSessionId') AS thread
                FROM messages
                WHERE session_id = ? AND role = 'assistant'
                  AND instr(metadata_json, 'providerSessionId')
                ORDER BY created_timestamp DESC LIMIT 1
            """, (chat_id,)).fetchone()
        finally:
            db.close()
    except sqlite3.Error:
        return 0, ""
    if not row:
        return 0, ""
    at = float(row["at"] or 0)
    return (at / 1000 if at > 1e11 else at), row["thread"] or ""


def _has_unseen_worker(group, chat_id):
    """Whether a thread is still working after another one has replied in its chat.

    Only a saved reply counts as the chat moving on. A newer thread on its own
    could be a tool's own session that was matched to the chat by start time.
    """
    answered, thread = _newest_reply(chat_id)
    for agent in group:
        if not thread or agent["sid"] == thread or not _running_now(agent):
            continue
        heard = _last_prompt_ts(agent["transcript"], agent["thread_kind"])
        if heard and answered > heard + MOVED_ON_SECS:
            return True
    return False


def _bytes_blocks(reader, path, cursor, lines):
    """Blocks newer than a byte cursor, or the tail when the cursor is new."""
    if cursor is None:
        records, nlines = reader(path)
        blocks = []
        for rec in records:
            blocks.extend(rec)
        return blocks[-lines:] if lines else blocks, recall.end_cursor(path), nlines, False
    records, nlines, new_cursor, reset = recall.read_after(path, cursor)
    blocks = []
    for rec in records:
        blocks.extend(rec)
    return blocks, new_cursor, nlines, reset


def _read_after_loop(path, cursor):
    """Read from the cursor until the backlog is caught up (bounded).

    A poll may arrive after a long stall, or after a few very large records;
    one read_after call returns at most 1 MiB, so loop until we reach the end
    or a byte budget. A single call still reads just the next complete line.
    """
    records = []
    new_cursor = cursor
    reset = False
    budget = READ_DELTA_MAX
    while budget > 0:
        chunk, _nlines, nc, rst = recall.read_after(path, new_cursor)
        reset = reset or rst
        if chunk:
            records.extend(chunk)
        if nc == new_cursor:
            break
        budget -= abs(nc - new_cursor)
        new_cursor = nc
    return records, new_cursor, reset


def read_claude(item, cursor, lines=TAIL_LINES):
    path = item["transcript"]
    if cursor is None:
        records, nlines = recall.read_transcript_tail(path)
        blocks = []
        for rec in records:
            blocks.extend(recall.render_claude_blocks(rec, BLOCK_CHARS))
        return blocks[-lines:], recall.end_cursor(path), nlines, False
    records, new_cursor, reset = _read_after_loop(path, cursor)
    blocks = []
    for rec in records:
        blocks.extend(recall.render_claude_blocks(rec, BLOCK_CHARS))
    return blocks, new_cursor, len(records), reset


def read_codex(item, cursor, lines=TAIL_LINES):
    path = item["transcript"]
    if cursor is None:
        records, nlines = recall.codex_read_tail(path)
        blocks = []
        for rec in records:
            blocks.extend(recall.render_codex_blocks(rec, BLOCK_CHARS))
        return blocks[-lines:], recall.end_cursor(path), nlines, False, records
    records, new_cursor, reset = _read_after_loop(path, cursor)
    blocks = []
    for rec in records:
        blocks.extend(recall.render_codex_blocks(rec, BLOCK_CHARS))
    return blocks, new_cursor, len(records), reset, records


def _codex_task_state(records, previous):
    state = previous
    for rec in records:
        if rec.get("type") != "event_msg":
            continue
        payload = rec.get("payload") or {}
        if not isinstance(payload, dict):
            continue
        kind = payload.get("type")
        if kind == "task_started":
            state = "started"
        elif kind == "task_complete":
            state = "complete"
    return state


def _goose_item_delta(item, cursor, state):
    data = recall.show_data(
        item["goose_id"],
        lines=TAIL_LINES if cursor is None else 0,
        scan=4000, width=BLOCK_CHARS,
        after=None if cursor is None else cursor,
    )
    return data["blocks"], data["cursor"], data["scanned"], data["last"], data["tally"]


def blocks_to_dicts(blocks):
    out = []
    for b in blocks:
        if isinstance(b, dict):
            role = b.get("role") or (b.get("label") or "").split("/")[0]
            kind, ts, body = b.get("kind"), b.get("ts"), b.get("text")
        else:
            role, kind, ts, body = b
        flat = " ".join(str(body or "").split())
        if flat:
            out.append({"role": role, "kind": kind, "ts": ts or 0, "text": flat})
    return out



def _read_item(item, cursor, state):
    """Blocks past the cursor for one candidate, whichever agent wrote them."""
    last = None
    records = None
    reset = False
    try:
        if item["kind"] == "goose":
            blocks, new_cursor, _, last, _ = _goose_item_delta(item, cursor, state)
        elif not item.get("transcript") or not os.path.exists(item["transcript"]):
            blocks, new_cursor = [], cursor
            records = [] if item["kind"] == "codex" else None
        elif item["kind"] == "claude":
            blocks, new_cursor, _, reset = read_claude(item, cursor)
        else:
            blocks, new_cursor, _, reset, records = read_codex(item, cursor)
    except SystemExit:
        blocks, new_cursor, reset, records = [], cursor, False, None
    return blocks_to_dicts(blocks), new_cursor, last, reset, records


def collect(now=None):
    """Read every candidate and return the observed rows plus change flags."""
    now = now or time.time()
    state = load_state()
    settings = load_settings()
    finished_window = int(settings.get("finished_window", 5)) * 60
    rows = {}
    listed = state["waiting"]
    by_reply = _chats_by_reply()
    wanted = {k[3:] for k in listed if k.startswith(("cc:", "cx:"))}
    wanted |= {str((state["sessions"].get(k) or {}).get("thread") or "")[3:]
               for k in listed}
    wanted |= {thread for thread, chat in by_reply.items() if chat in listed}
    goose = goose_candidates(keep=listed)
    claude = claude_candidates(keep=wanted)
    codex = codex_candidates(keep=wanted)
    waiting = {}
    dismissed = {}
    used_claude = set()
    used_codex = set()

    by_goose = {r["goose_id"]: r for r in goose}

    for r in goose:
        key = r["goose_id"]
        item = dict(r, key=key, kind="goose", acp_sid=None, transcript=None,
                    status_hint="", waiting_for="")
        provider = (r["provider"] or "").lower()
        if provider == "claude-acp":
            item["kind"] = "claude"
            cached = state["seen"]["claude"].get(key)
            meta = None
            try:
                meta = recall.claude_session_meta(key)
            except SystemExit:
                meta = None
            if meta:
                item["acp_sid"] = meta["sid"]
                item["transcript"] = meta["transcript"]
                item["status_hint"] = meta.get("status") or ""
                item["waiting_for"] = meta.get("waiting_for") or ""
                state["seen"]["claude"][key] = {
                    "sid": meta["sid"], "transcript": meta["transcript"],
                }
            elif cached and os.path.exists(cached.get("transcript", "")):
                item["acp_sid"] = cached.get("sid")
                item["transcript"] = cached.get("transcript")
            if item["acp_sid"]:
                used_claude.add(item["acp_sid"])
        elif provider == "codex-acp":
            item["kind"] = "codex"
            try:
                meta = recall.codex_session_meta(key)
            except SystemExit:
                meta = None
            if meta:
                item["acp_sid"] = meta["sid"]
                item["transcript"] = meta["transcript"]
                item["model"] = meta.get("model") or ""
                item["cwd"] = meta.get("cwd") or item.get("working_dir") or ""
            if item["acp_sid"]:
                used_codex.add(item["acp_sid"])
        rows[key] = item

    threads = {}
    for kind, found, used in (("claude", claude, used_claude),
                              ("codex", codex, used_codex)):
        for agent in found:
            if agent["sid"] in used:
                continue
            host = _host_chat(agent, kind, by_reply)
            thread = THREAD_PREFIX[kind] + agent["sid"]
            key = host["goose_id"] if host else thread
            threads.setdefault(key, []).append(
                dict(agent, thread=thread, thread_kind=kind, host=host))

    for key, group in threads.items():
        host_id = group[0]["host"]["goose_id"] if group[0]["host"] else None
        unseen = bool(host_id) and _has_unseen_worker(group, host_id)
        if key in rows:
            rows[key]["unseen"] = unseen
            rows[key]["mtime"] = max([rows[key].get("mtime") or 0]
                                     + [t["mtime"] for t in group])
            continue
        group.sort(key=_thread_activity)
        current, others = group[-1], group[:-1]
        kind, host = current["thread_kind"], current["host"]
        rows[key] = {
            "key": key, "kind": kind, "goose_id": host["goose_id"] if host else None,
            "acp_sid": current["sid"], "transcript": current["transcript"],
            "thread": current["thread"], "others": others,
            "name": host["name"] if host else current["name"],
            "provider": kind + "-acp", "session_type": "user",
            "created_ts": host["created_ts"] if host else current["started_ts"],
            "updated_ts": current["mtime"], "mtime": current["mtime"],
            "working_dir": current["cwd"], "cwd": current["cwd"],
            "status_hint": current.get("status") or "",
            "waiting_for": current.get("waiting_for") or "",
            "model": current.get("model") or "",
            "originator": current.get("originator") or "",
            "unseen": unseen,
        }

    folded = {}
    for key, item in list(rows.items()):
        parent = item.get("parent_id")
        if item.get("session_type") == "sub_agent" and parent and parent in rows:
            folded.setdefault(parent, []).append(item)
            del rows[key]

    observed = []
    for key, item in rows.items():
        thread = item.get("thread")
        cursor_entry = state["cursors"].get(thread or key) or {}
        if cursor_entry.get("path") and cursor_entry.get("path") != item.get("transcript"):
            cursor = None
        else:
            cursor = cursor_entry.get("id", cursor_entry.get("offset"))

        blocks, new_cursor, last, reset, codex_records = _read_item(item, cursor, state)
        conversation = [b for b in blocks if b["kind"] != "tool"]
        extra_cursors = {}
        others_working = False
        for other in item.get("others") or []:
            entry = state["cursors"].get(other["thread"]) or {}
            if entry.get("path") != other["transcript"]:
                offset = recall.end_cursor(other["transcript"])
            else:
                more, offset = _read_item(
                    {"kind": other["thread_kind"], "transcript": other["transcript"]},
                    entry.get("offset"), state)[:2]
                blocks = more + blocks
            extra_cursors[other["thread"]] = {
                "kind": "bytes", "offset": offset, "path": other["transcript"]}
            others_working = others_working or _still_working(other, now)

        tally = {}
        for b in blocks:
            tally_add(tally, b["kind"])

        last_text = last_assistant_text(conversation)
        reasoning = newest_reasoning(conversation)
        user_text = newest_user_text(conversation)
        verdict_candidates = []
        seen_verdicts = set()
        for b in blocks:
            if b["kind"] == "thinking":
                continue
            for v in verdict_lines(b["text"], seen=seen_verdicts):
                verdict_candidates.append((_verdict_priority(v), v))
        verdict_candidates.sort(key=lambda c: c[0])
        verdicts = [v for _, v in verdict_candidates[:6]]

        tools = {}
        tool_effects = {}
        for b in blocks:
            if b["role"] == "assistant" and b["kind"] == "tool":
                name = tool_name(b["text"])
                tools[name] = tools.get(name, 0) + 1
                effects = tool_effects.setdefault(name, [])
                effect = tool_effect(b["text"])
                if effect and effect not in effects and len(effects) < 3:
                    effects.append(effect)

        previous = state["sessions"].get(key) or {}
        switched = bool(thread and previous and previous.get("thread") != thread)
        if switched:
            previous = {k: v for k, v in previous.items() if k not in
                        ("ask", "last_text", "last_real_ts", "codex_task",
                         "finished_at")}
        prev_status = previous.get("status") or ""

        block_activity = max([b["ts"] for b in blocks if b.get("ts")] or [0])
        activity = block_activity
        for stamp in (item.get("updated_ts") or 0, item.get("mtime") or 0,
                      item.get("status_ts") or 0):
            activity = max(activity, stamp or 0)

        real_activity = max(previous.get("last_real_ts") or 0, block_activity)
        if (not real_activity and (switched or previous.get("last_text"))
                and item.get("transcript")):
            if item["kind"] == "claude":
                real_activity = _jsonl_last_ts(item["transcript"])
            elif item["kind"] == "codex":
                real_activity = _codex_activity_ts(item["transcript"])
        codex_task = previous.get("codex_task")
        if item["kind"] == "codex" and codex_records is not None:
            codex_task = _codex_task_state(codex_records, codex_task)
            if codex_task is None and item.get("transcript"):
                codex_task = _codex_task_state_from_file(item["transcript"])

        if item["kind"] == "claude":
            if item.get("status_hint") == "busy":
                running = True
            elif item.get("status_hint"):
                running = False
            else:
                running = (item.get("mtime") or 0) > now - RUNNING_SECS
            idle = not running
        elif item["kind"] == "codex":
            if codex_task == "started":
                running = True
            elif codex_task == "complete":
                running = False
            else:
                running = (item.get("mtime") or 0) > now - RUNNING_SECS
            idle = not running
        else:
            if last:
                running = not is_final_assistant(last)
            else:
                running = (item.get("updated_ts") or 0) > now - RUNNING_SECS
            idle = not running

        if others_working:
            running, idle = True, False

        seen_text = previous.get("last_text") or ""
        if last_text:
            ask = ask_line(last_text)
        elif "ask" in previous:
            ask = previous["ask"]
        else:
            if idle and (previous or cursor is not None):
                tail = _read_item(item, None, state)[0]
                seen_text = last_assistant_text(tail, seen_text)
            ask = ask_line(seen_text)
        final_text = clip(last_text or seen_text, TEXT_CHARS)

        blocked = idle and item["kind"] == "claude" and bool(
            item.get("status_hint") == "waiting" or item.get("waiting_for"))
        dropped = state["dismissed"].get(key)
        if dropped is not None and real_activity <= dropped:
            dismissed[key] = dropped
        limit = WAITING_KEEP_SECS if key in listed else STALE_NEEDS_SECS
        stale = bool(real_activity) and now - real_activity > limit

        if running and activity and now - activity > STALL_SECS:
            status = "stalled"
        elif running:
            status = "running"
        elif blocked and key not in dismissed:
            status = "needs"
            ask = "waiting for: " + (item.get("waiting_for") or "your answer")
        elif ask and not stale and key not in dismissed:
            status = "needs"
        else:
            status = "idle"

        question = ask if status == "needs" else ""
        if status == "needs":
            waiting[key] = {
                "id": item.get("goose_id") or item.get("acp_sid") or key,
                "name": item.get("name") or "(untitled)",
                "ask": ask,
                "since": ((not switched and (listed.get(key) or {}).get("since"))
                          or real_activity or now),
                "last_real_ts": real_activity,
            }
        age_min = int(max(0, now - (item.get("created_ts") or activity or now)) / 60)

        report = list(previous.get("report") or [])
        material = bool(previous.get("material"))
        if prev_status in ("running", "stalled") and idle:
            if "finished" not in report:
                report.append("finished")
            material = True
        if status == "needs" and prev_status != "needs":
            if "needs" not in report:
                report.append("needs")
            material = True
        if status == "stalled" and prev_status != "stalled":
            if "stalled" not in report:
                report.append("stalled")
            material = True
        unseen = bool(item.get("unseen"))
        if unseen and not previous.get("unseen"):
            if "unseen" not in report:
                report.append("unseen")
            material = True

        finished_at = previous.get("finished_at")
        if running:
            finished_at = None
        if "finished" in report and not finished_at:
            finished_at = now
        if status == "idle" and finished_at and now - finished_at <= finished_window:
            status = "finished"

        changed = bool(blocks) or "unseen" in report or (
            prev_status != status
            and not (prev_status == "needs" and status == "idle"))
        if verdicts:
            new_verdicts = [v for v in verdicts if v not in (previous.get("verdicts") or [])]
            if new_verdicts:
                material = True
                changed = True

        observed.append({
            "key": key,
            "id": item.get("goose_id") or item.get("acp_sid") or key,
            "name": item.get("name") or "(untitled)",
            "provider": item.get("provider") or "goose",
            "kind": item["kind"],
            "status": status,
            "running": running,
            "age_minutes": age_min,
            "last_activity": int(activity or now),
            "last_real_ts": int(real_activity or 0),
            "created_ts": item.get("created_ts") or 0,
            "finished_at": finished_at,
            "blocks": blocks,
            "tally": tally,
            "tools": tools,
            "tool_effects": tool_effects,
            "text": final_text,
            "ask": ask,
            "reasoning": reasoning,
            "user_text": user_text,
            "verdicts": verdicts,
            "question": question,
            "changed": changed,
            "report": report,
            "material": material,
            "unseen": unseen,
            "subs": [],
            "cursor": None if cursor is None else cursor,
            "new_cursor": new_cursor,
            "thread": thread or "",
            "extra_cursors": extra_cursors,
            "reset": reset,
            "codex_task": codex_task,
            "updated_ts": item.get("updated_ts") or 0,
            "transcript": item.get("transcript") or "",
        })

    by_key = {row["key"]: row for row in observed}
    for parent, subs in folded.items():
        if parent not in by_key:
            continue
        for sub in subs:
            sub_cursor = (state["cursors"].get(sub["key"]) or {}).get("id")
            sub_blocks, sub_cursor_new, _, sub_last, sub_tally = _goose_item_delta(
                sub, sub_cursor, state)
            sub_blocks = blocks_to_dicts(sub_blocks)
            sub_candidates = []
            seen_verdicts = set()
            for b in sub_blocks:
                if b["kind"] == "thinking":
                    continue
                for v in verdict_lines(b["text"], seen=seen_verdicts):
                    sub_candidates.append((_verdict_priority(v), v))
            sub_candidates.sort(key=lambda c: c[0])
            sub_verdicts = [v for _, v in sub_candidates[:4]]
            if sub_verdicts:
                by_key[parent]["material"] = True
                by_key[parent]["changed"] = True
            by_key[parent]["subs"].append({
                "id": sub["goose_id"],
                "name": sub["name"],
                "tools": sum(1 for b in sub_blocks
                             if b["role"] == "assistant" and b["kind"] == "tool"),
                "tally": sub_tally,
                "verdicts": sub_verdicts,
                "cursor": sub_cursor_new,
                "new_cursor": sub_cursor_new,
                "report": [],
            })

    visible = []
    for row in observed:
        if row["status"] in ("running", "stalled", "needs") or row["unseen"]:
            visible.append(row)
        elif row.get("finished_at") and now - row["finished_at"] <= finished_window:
            visible.append(row)

    changed = any(row["changed"] for row in observed) or any(
        row["key"] not in state["sessions"] for row in observed)
    material = any(row["material"] for row in observed)
    pending = bool(state.get("pending_digest")) or changed or material
    return {
        "now": int(now),
        "rows": observed,
        "visible": visible,
        "changed": bool(changed),
        "material": bool(material),
        "pending_digest": pending,
        "settings": settings,
        "waiting": waiting,
        "dismissed": dismissed,
    }


def waiting_list(waiting):
    """Everything listed as waiting on the user, oldest first, safe to print."""
    return [{"id": w["id"], "name": clip(redact(w["name"]), 40),
             "ask": clip(redact(w["ask"]), ASK_CHARS), "since": int(w["since"])}
            for w in sorted(waiting.values(), key=lambda w: w["since"])]


def waiting_text(waiting, now):
    entries = waiting_list(waiting)
    if not entries:
        return "waiting on you: nothing"
    lines = [f"waiting on you ({len(entries)}):"]
    for w in entries[:WAITING_LINES]:
        minutes = int(max(0, now - w["since"]) / 60)
        lines.append(f'  {w["id"]} "{w["name"]}" {age_label(minutes)}: "{w["ask"]}"')
    if len(entries) > WAITING_LINES:
        names = ", ".join(w["name"] for w in entries[WAITING_LINES:])
        lines.append(f"  and also: {clip(names, 600)}")
    return "\n".join(lines)


def dismiss(target):
    """Take one session off the waiting list until it says something new."""
    target = str(target or "").strip()
    state = load_state()
    for key, entry in list(state["waiting"].items()):
        if target not in (key, entry["id"]):
            continue
        del state["waiting"][key]
        state["dismissed"][key] = entry.get("last_real_ts") or 0
        seen = state["sessions"].get(key)
        if seen:
            seen.update(status="idle", question="")
        save_state(state)
        return (f'Dropped "{clip(redact(entry["name"]), 40)}".\n'
                + waiting_text(state["waiting"], time.time()))
    return ("Nothing on the waiting list has that id.\n"
            + waiting_text(state["waiting"], time.time()))


def _commit_poll(result):
    """Persist statuses and cursors for poll(), without moving cursors."""
    state = load_state()
    for row in result["rows"]:
        entry = state["sessions"].setdefault(row["key"], {})
        entry.update({
            "status": row["status"],
            "last_activity": row["last_activity"],
            "last_real_ts": row.get("last_real_ts") or 0,
            "last_text": row["text"],
            "ask": row["ask"],
            "tally": row["tally"],
            "verdicts": row["verdicts"],
            "report": row["report"],
            "material": row["material"],
            "codex_task": row.get("codex_task"),
            "finished_at": row["finished_at"],
            "name": row["name"],
            "provider": row["provider"],
            "age_minutes": row["age_minutes"],
            "question": row["question"],
            "thread": row["thread"],
            "unseen": row["unseen"],
            "last_seen": result["now"],
        })
        for thread, cursor in row["extra_cursors"].items():
            state["cursors"].setdefault(thread, cursor)
    state["pending_digest"] = bool(result["pending_digest"])
    state["waiting"] = result["waiting"]
    state["dismissed"] = result["dismissed"]
    save_state(state)


def poll():
    result = collect()
    _commit_poll(result)
    return {
        "now": result["now"],
        "changed": result["changed"],
        "material": result["material"],
        "pending_digest": result["pending_digest"],
        "last_digest_ts": load_state().get("last_digest_ts"),
        "settings": result["settings"],
        "waiting": waiting_list(result["waiting"]),
        "sessions": [_board_row(r, result["now"]) for r in result["visible"]],
    }


def _board_row(row, now):
    return {
        "id": row["id"],
        "key": row["key"],
        "name": row["name"],
        "provider": row["provider"],
        "status": row["status"],
        "age_minutes": row["age_minutes"],
        "tally": row["tally"],
        "tally_text": tally_str(row["tally"]),
        "verdict": row["verdicts"][0] if row["verdicts"] else "",
        "changed": row["changed"],
        "material": row["material"],
        "question": row["question"],
        "finished_at": row["finished_at"],
        "unseen": row["unseen"],
        "subs": [{"id": s["id"], "name": s["name"], "tools": s["tools"],
                  "verdicts": s["verdicts"]} for s in row["subs"]],
    }



def _session_block(row):
    flag = {"needs": "!", "running": "*", "stalled": "~", "finished": "-"}.get(
        row["status"], "-")
    age = age_label(row["age_minutes"])
    head = (f'{flag} {row["id"]} "{clip(row["name"], 40)}" {row["provider"]} '
            f'{row["status"]} {age} {tally_str(row["tally"])}')
    if row["status"] == "needs":
        head += " NEEDS YOU"
    lines = [head]
    if row["question"]:
        lines.append(f'  asks: "{clip(redact(row["question"]), 200)}"')

    if row["tools"]:
        counts = ", ".join(f"{name} {n}" for name, n in
                           sorted(row["tools"].items(), key=lambda kv: (-kv[1], kv[0])))
        detail = f'  {sum(row["tools"].values())} tools ({counts})'
        thinks = newest_reasoning(row["blocks"]) or row.get("reasoning") or ""
        texts = row["text"] or ""
        if thinks:
            detail += f'  think: "{clip(redact(thinks), 160)}"'
        if texts and row["status"] != "needs":
            detail += f'  text: "{clip(redact(texts), 160)}"'
        lines.append(detail)
    elif row["text"] and row["status"] != "needs":
        lines.append(f'  text: "{clip(redact(row["text"]), 200)}"')
    if row["user_text"]:
        lines.append(f'  user: "{clip(redact(row["user_text"]), 140)}"')
    if row["verdicts"]:
        picked = " | ".join(clip(redact(v), 120) for v in row["verdicts"][:4])
        lines.append(f"  verdicts: {picked}")
    if "finished" in row["report"] and row["text"]:
        lines.append(f'  final: "{clip(redact(row["text"]), 200)}"')
    for sub in row["subs"]:
        extra = f"  verdicts: {' | '.join(sub['verdicts'][:2])}" if sub["verdicts"] else ""
        lines.append(f'  sub {sub["id"]} "{clip(sub["name"], 28)}": '
                     f'{sub["tools"]} tools{extra}')
    text = "\n".join(lines)
    if len(text) > PER_SESSION_CHARS:
        text = text[: PER_SESSION_CHARS - 1].rstrip() + "\u2026"
    return text


def _digest_rows(result):
    rows = []
    for row in result["rows"]:
        if row["changed"] or row["report"] or row["verdicts"]:
            rows.append(row)
    rows.sort(key=lambda r: (not r["material"], -r["last_activity"]))
    return rows


def heads_up(rows):
    return [f'Heads up: "{clip(redact(row["name"]), 40)}" has an older session still '
            "working that Goose isn't showing you."
            for row in rows if row["unseen"]]


def format_digest(result):
    rows = _digest_rows(result)
    warnings = heads_up(result["rows"])
    waiting = "\n".join(warnings + [waiting_text(result["waiting"], result["now"])])
    if not rows:
        return waiting if warnings else "No change.\n" + waiting
    state = load_state()
    since = state.get("last_digest_ts") or state.get("started_ts") or result["now"]
    stamp = time.strftime("%H:%M", time.localtime(result["now"]))
    since_stamp = time.strftime("%H:%M", time.localtime(since))
    needs = sum(1 for r in rows if r["status"] == "needs")
    head = (f"monitor digest {stamp} (since {since_stamp}): "
            f"{len(rows)} session{'s' if len(rows) != 1 else ''}")
    if needs:
        head += f", {needs} needs you"
    out = [head]
    total = len(head) + len(waiting) + 1
    omitted = 0
    for row in rows:
        block = _session_block(row)
        if total + len(block) + 2 <= DIGEST_CHARS:
            out.append(block)
            total += len(block) + 2
            continue
        one = (f'{row["id"]} "{clip(row["name"], 30)}" {row["provider"]} '
               f'{row["status"]} {age_label(row["age_minutes"])} {tally_str(row["tally"])}')
        if total + len(one) + 2 <= DIGEST_CHARS:
            out.append(one)
            total += len(one) + 2
        else:
            omitted += 1
    if omitted:
        out.append(f"(+{omitted} more session{'s' if omitted != 1 else ''})")
    out.append(waiting)
    return "\n".join(out)


def _has_material(rows):
    return any(r["material"] or r["verdicts"] for r in rows)


def digest():
    """Return the delta text, then commit cursors and clear pending flags."""
    result = collect()
    text = format_digest(result)
    state = load_state()
    for row in result["rows"]:
        new_cursor = row.get("new_cursor")
        if new_cursor is None:
            continue
        if row["kind"] == "goose":
            state["cursors"][row["key"]] = {"kind": "goose", "id": new_cursor}
        else:
            state["cursors"][row["thread"] or row["key"]] = {
                "kind": "bytes", "offset": new_cursor,
                "path": row.get("transcript") or "",
            }
        state["cursors"].update(row["extra_cursors"])
        for sub in row["subs"]:
            if sub.get("new_cursor") is not None:
                state["cursors"][sub["id"]] = {"kind": "goose", "id": sub["new_cursor"]}
        entry = state["sessions"].setdefault(row["key"], {})
        entry.update({
            "status": row["status"],
            "last_activity": row["last_activity"],
            "last_real_ts": row.get("last_real_ts") or 0,
            "last_text": row["text"],
            "ask": row["ask"],
            "tally": row["tally"],
            "verdicts": row["verdicts"],
            "report": [],
            "material": False,
            "codex_task": row.get("codex_task"),
            "finished_at": row["finished_at"],
            "name": row["name"],
            "provider": row["provider"],
            "age_minutes": row["age_minutes"],
            "question": row["question"],
            "thread": row["thread"],
            "unseen": row["unseen"],
            "last_seen": result["now"],
        })
    finished_window = int(result["settings"].get("finished_window", 5)) * 60
    for key, entry in list(state["sessions"].items()):
        if entry.get("report"):
            continue
        last = entry.get("last_seen") or 0
        if entry.get("status") == "finished" and last and result["now"] - last > finished_window:
            del state["sessions"][key]
    state["waiting"] = result["waiting"]
    state["dismissed"] = result["dismissed"]
    state["last_digest_ts"] = result["now"]
    state["pending_digest"] = False
    save_state(state)
    return text


def main():
    p = argparse.ArgumentParser(description="Session Monitor collector")
    p.add_argument("--dry-run", action="store_true",
                   help="print the digest without moving cursors")
    p.add_argument("--consume", action="store_true",
                   help="print the digest and move the cursors")
    a = p.parse_args()
    started = time.time()
    if a.consume:
        print(digest())
    elif a.dry_run:
        print(format_digest(collect()))
    else:
        print(json.dumps(poll(), ensure_ascii=False, indent=1))
    if os.environ.get("SESSION_MONITOR_TIMING"):
        sys.stderr.write(f"collect {time.time() - started:.2f}s\n")


if __name__ == "__main__":
    main()
