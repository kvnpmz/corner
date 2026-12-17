#!/usr/bin/env python3
"""recall - fast, cheap retrieval from goose session history.

Uses a small FTS5 side-index (~42 MB) instead of scanning the 2 GB sessions.db.

  recall.py recent                 # what was I doing lately
  recall.py search "bunker film"   # keyword search, snippet only
  recall.py show 20261207_12       # tail of one session
  recall.py show 20261207_12 -n 20 # more lines

Every command is capped at --budget characters (default 4000 ~= 1000 tokens)
so a lookup can never blow up the context window. --budget works both before
and after the subcommand.
"""
import argparse
import datetime
import glob
import json
import os
import sqlite3
import subprocess
import sys
import re
import time

INDEX = os.path.expanduser("~/.local/share/goose/recall-index.db")
SRC = os.path.expanduser("~/.local/share/goose/sessions/sessions.db")
STAMP = os.path.expanduser("~/.local/share/goose/recall-refresh.stamp")
CLAUDE_INDEX = os.path.expanduser("~/.local/share/goose/recall-claude-index.db")
CLAUDE_STAMP = os.path.expanduser("~/.local/share/goose/recall-claude-refresh.stamp")
CLAUDE_PROJECTS = os.path.expanduser("~/.claude/projects")
CLAUDE_SESSIONS = os.path.expanduser("~/.claude/sessions")
CLAUDE_TAIL_BYTES = 256 * 1024
CODEX_INDEX = os.path.expanduser("~/.local/share/goose/recall-codex-index.db")
CODEX_STAMP = os.path.expanduser("~/.local/share/goose/recall-codex-refresh.stamp")
CODEX_SESSIONS = os.path.expanduser("~/.codex/sessions")
CODEX_TAIL_BYTES = 1024 * 1024

DEFAULT_BUDGET = 4000
TRUNC_NOTE = "\n... truncated. Narrow the query or raise --budget."
REFRESH_COOLDOWN = 300  # seconds between automatic rebuilds

_refreshed = False
_claude_refreshed = False
_codex_refreshed = False


SCHEMA_VERSION = "2"  # v2 adds the `kind` column (thinking + tool blocks)


def index_schema(c):
    """'1' for a pre-kind index, '2' for one that tracks block kinds."""
    try:
        cols = [r[1] for r in c.execute("PRAGMA table_info(msg)")]
    except sqlite3.Error:
        return None
    return SCHEMA_VERSION if "kind" in cols else "1"


def open_index():
    if not os.path.exists(INDEX):
        sys.exit(f"no index at {INDEX}\nrun: python3 {os.path.dirname(__file__)}/build_index.py")
    auto_refresh()
    c = sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    if index_schema(c) != SCHEMA_VERSION:
        sys.exit("index is from an older recall version (no thinking/tool blocks).\n"
                 f"rebuild it once: python3 {os.path.dirname(os.path.abspath(__file__))}/build_index.py")
    return c


def head_id(db_path, table):
    """Newest rowid in a table, or 0. Cheap: uses the primary key index."""
    try:
        c = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            return c.execute(f"SELECT COALESCE(MAX(id),0) FROM {table}").fetchone()[0] or 0
        finally:
            c.close()
    except Exception:
        return 0


def auto_refresh():
    """Rebuild the index in-place if messages.db has grown past it.

    Runs at most once per process, and at most once every REFRESH_COOLDOWN
    seconds across processes (via a stamp file). A rebuild is ~10 s, so the
    cooldown stops a burst of searches from each paying for one.
    Silently does nothing on failure, so a broken build can never make
    search unusable.
    """
    global _refreshed
    if _refreshed:
        return
    _refreshed = True

    try:
        idx = sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)
        try:
            row = idx.execute(
                "SELECT v FROM build_meta WHERE k='max_msg_id'"
            ).fetchone()
        finally:
            idx.close()
    except Exception:
        return

    # Older index without the high-water mark: leave it alone.
    if not row or not str(row[0]).isdigit():
        return

    indexed = int(row[0])
    live = head_id(SRC, "messages")
    if live <= indexed:
        return

    # Cross-process cooldown: skip if we rebuilt very recently.
    try:
        if os.path.exists(STAMP) and time.time() - os.path.getmtime(STAMP) < REFRESH_COOLDOWN:
            return
    except OSError:
        pass

    behind = live - indexed
    print(f"[recall] index is {behind:,} messages behind, refreshing...", file=sys.stderr)
    builder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_index.py")
    try:
        subprocess.run(
            [sys.executable, builder],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=600,
        )
        try:
            open(STAMP, "w").close()
        except OSError:
            pass
    except Exception as e:
        print(f"[recall] refresh failed ({e}); using stale index", file=sys.stderr)


def open_src():
    if not os.path.exists(SRC):
        sys.exit(f"no sessions.db at {SRC}")
    c = sqlite3.connect(f"file:{SRC}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def emit(text, budget):
    """Print text capped at budget chars, with the truncation note inside the cap."""
    if len(text) <= budget:
        print(text)
        return
    room = budget - len(TRUNC_NOTE) - 1  # -1 for print's trailing newline
    if room < 0:
        print(text[: max(0, budget)])
        return
    print(text[:room].rstrip() + TRUNC_NOTE)


SHOW_KINDS = {
    # kind key -> one-character tag used by `show`
    "text": "",
    "thinking": "\u00b7",   # reasoning turn
    "tool": "\u2192",       # tool request/response
}


def _clip(s, n):
    s = s.strip()
    if not n or len(s) <= n:
        return s
    return s[: n - 1].rstrip() + "\u2026"


def _flatten(v, out, depth=0):
    if depth > 5:
        return
    if isinstance(v, str):
        if v.strip():
            out.append(v)
    elif isinstance(v, dict):
        for val in v.values():
            _flatten(val, out, depth + 1)
    elif isinstance(v, list):
        for val in v:
            _flatten(val, out, depth + 1)


def render_tool_request(b, limit=0):
    tc = b.get("toolCall") or {}
    val = tc.get("value") if isinstance(tc.get("value"), dict) else tc
    if not isinstance(val, dict):
        return ""
    name = val.get("name") or ""
    args = val.get("arguments")
    try:
        argt = json.dumps(args, ensure_ascii=False) if args not in (None, {}) else ""
    except Exception:
        argt = str(args)
    return _clip(f"{name} {argt}".strip(), limit)


def render_tool_response(b, limit=0):
    tr = b.get("toolResult") or {}
    val = tr.get("value") if isinstance(tr.get("value"), dict) else {}
    if not isinstance(val, dict):
        val = {}
    bits = []
    for c in val.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "text":
            t = c.get("text")
            if isinstance(t, str) and t.strip():
                bits.append(t)
    if not bits:
        _flatten(val.get("structuredContent"), bits)
    body = "\n".join(bits)
    status = tr.get("status") or ""
    if val.get("isError"):
        status = (status + " error").strip()
    return _clip(f"{status} {body}".strip(), limit)


def block_kind(b):
    """Map a goose content block to (kind, body). None if not recall-relevant."""
    if not isinstance(b, dict):
        return None
    bt = b.get("type")
    if bt == "text":
        t = b.get("text")
        if not isinstance(t, str) or not t.strip():
            return None
        if t.lstrip().startswith("<turn-context>"):
            return None
        return "text", t
    if bt == "thinking":
        t = b.get("thinking")
        if not isinstance(t, str) or not t.strip():
            return None
        return "thinking", t
    if bt == "toolRequest":
        t = render_tool_request(b)
        return ("tool", t) if t else None
    if bt == "toolResponse":
        t = render_tool_response(b)
        return ("tool", t) if t else None
    return None


def text_blocks(content_json, metadata_json, kinds=None):
    """Yield (kind, text) for visible blocks: prose, reasoning and tool activity.

    `kinds` is a set drawn from {"text", "thinking", "tool"}; None means all.
    Agent-hidden rows and <turn-context> noise are always skipped.
    """
    try:
        md = json.loads(metadata_json) if metadata_json else {}
    except Exception:
        md = {}
    if isinstance(md, dict) and md.get("agentVisible") is False:
        return
    try:
        blocks = json.loads(content_json)
    except Exception:
        return
    if not isinstance(blocks, list):
        return
    for b in blocks:
        r = block_kind(b)
        if r is None:
            continue
        kind, t = r
        if kinds is not None and kind not in kinds:
            continue
        yield kind, t



def claude_index_error(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def claude_builder_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_claude_index.py")


def auto_refresh_claude():
    """Refresh the Claude index when a transcript has grown, at most every 5 min."""
    global _claude_refreshed
    if _claude_refreshed:
        return
    _claude_refreshed = True

    try:
        if (os.path.exists(CLAUDE_STAMP)
                and time.time() - os.path.getmtime(CLAUDE_STAMP) < REFRESH_COOLDOWN):
            return
    except OSError:
        pass

    try:
        idx = sqlite3.connect(f"file:{CLAUDE_INDEX}?mode=ro", uri=True)
        rows = idx.execute(
            "SELECT path,dev,ino,size,mtime_ns,offset FROM ingest_state"
        ).fetchall()
        idx.close()
    except Exception:
        return
    known = {r[0]: tuple(r[1:]) for r in rows}

    try:
        paths = glob.glob(os.path.join(CLAUDE_PROJECTS, "*", "*.jsonl"))
    except OSError as e:
        print(f"[recall] cannot scan Claude transcripts: {e}", file=sys.stderr)
        paths = []

    changed = False
    for path in paths:
        try:
            st = os.stat(path)
        except OSError:
            continue
        old = known.get(os.path.abspath(path))
        if not old or (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns) != old[:4] or st.st_size < old[4]:
            changed = True
            break
    if not changed:
        changed = any(not os.path.exists(p) for p in known)
    if not changed:
        return

    print("[recall] Claude transcripts changed, refreshing index...", file=sys.stderr)
    try:
        subprocess.run(
            [sys.executable, claude_builder_path()],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=600,
        )
        try:
            open(CLAUDE_STAMP, "w").close()
        except OSError:
            pass
    except Exception as e:
        print(f"[recall] Claude refresh failed ({e}); using stale index", file=sys.stderr)


def open_claude_index():
    if not os.path.exists(CLAUDE_INDEX):
        claude_index_error(
            f"no Claude index at {CLAUDE_INDEX}\n"
            f"run: python3 {claude_builder_path()}"
        )
    auto_refresh_claude()
    try:
        c = sqlite3.connect(f"file:{CLAUDE_INDEX}?mode=ro", uri=True)
        c.execute("PRAGMA query_only=1")
    except sqlite3.Error:
        claude_index_error(
            f"cannot read Claude index at {CLAUDE_INDEX}\n"
            f"run: python3 {claude_builder_path()}"
        )
    c.row_factory = sqlite3.Row
    try:
        row = c.execute("SELECT v FROM build_meta WHERE k='schema_version'").fetchone()
        tables = {r[0] for r in c.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
    except sqlite3.Error:
        row, tables = None, set()
    if not row or row[0] != "1" or "ingest_state" not in tables or "cc_session" not in tables:
        c.close()
        claude_index_error(
            f"Claude index at {CLAUDE_INDEX} is missing or out of date.\n"
            f"run: python3 {claude_builder_path()}"
        )
    return c


def claude_session_meta(key):
    """Find a live session by pid or UUID, reading only session JSON files."""
    want = str(key)
    if want.startswith("cc:"):
        want = want[3:]
    try:
        files = glob.glob(os.path.join(CLAUDE_SESSIONS, "*.json"))
    except OSError:
        files = []
    for path in sorted(files):
        try:
            with open(path, "rb") as f:
                meta = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(meta, dict):
            continue
        sid = meta.get("sessionId")
        if not isinstance(sid, str) or not sid:
            continue
        if want.isdigit():
            stem = os.path.splitext(os.path.basename(path))[0]
            if str(meta.get("pid")) != want and stem != want:
                continue
        elif sid != want:
            continue
        cwd = meta.get("cwd") or ""
        transcript = os.path.join(CLAUDE_PROJECTS, cwd.replace("/", "-"), sid + ".jsonl")
        if not os.path.exists(transcript):
            candidates = glob.glob(os.path.join(CLAUDE_PROJECTS, "*", sid + ".jsonl"))
            if candidates:
                transcript = max(candidates, key=os.path.getmtime)
        return {
            "sid": sid, "pid": str(meta.get("pid") or ""),
            "name": meta.get("name") or "(untitled)",
            "status": meta.get("status") or "",
            "waiting_for": meta.get("waitingFor") or "",
            "cwd": cwd, "transcript": transcript,
        }
    if not want.isdigit():
        candidates = glob.glob(os.path.join(CLAUDE_PROJECTS, "*", want + ".jsonl"))
        if candidates:
            path = max(candidates, key=os.path.getmtime)
            return {
                "sid": want, "pid": "", "name": "(untitled)", "status": "",
                "waiting_for": "", "cwd": "", "transcript": path,
            }

    # A Goose session id resolves through the same start-time rule Codex uses:
    # the record whose startedAt is nearest Goose's created_at, within 120 s.
    if re.fullmatch(r"\d{8}_\d+", want) and os.path.exists(SRC):
        started = None
        try:
            db = open_src()
            try:
                row = db.execute(
                    "SELECT created_at FROM sessions WHERE id=?", (want,)).fetchone()
            finally:
                db.close()
            started = _goose_ts_seconds(row[0]) if row else None
        except sqlite3.Error:
            started = None
        if started is not None:
            best = None
            for path in files:
                try:
                    with open(path, "rb") as f:
                        meta = json.load(f)
                except (OSError, ValueError):
                    continue
                if not isinstance(meta, dict):
                    continue
                ms = meta.get("startedAt")
                if not isinstance(ms, (int, float)):
                    continue
                delta = abs(ms / 1000.0 - started)
                if delta <= 120 and (best is None or delta < best[0]):
                    best = (delta, meta)
            if best:
                meta = best[1]
                sid = meta.get("sessionId")
                if isinstance(sid, str) and sid:
                    cwd = meta.get("cwd") or ""
                    transcript = os.path.join(
                        CLAUDE_PROJECTS, cwd.replace("/", "-"), sid + ".jsonl")
                    if not os.path.exists(transcript):
                        candidates = glob.glob(
                            os.path.join(CLAUDE_PROJECTS, "*", sid + ".jsonl"))
                        if candidates:
                            transcript = max(candidates, key=os.path.getmtime)
                    return {
                        "sid": sid, "pid": str(meta.get("pid") or ""),
                        "name": meta.get("name") or "(untitled)",
                        "status": meta.get("status") or "",
                        "waiting_for": meta.get("waitingFor") or "",
                        "cwd": cwd, "transcript": transcript,
                    }
    return None


def resolve_session(value):
    meta = claude_session_meta(value)
    if not meta:
        sys.exit(f"no Claude session for: {value}")
    return meta


def read_transcript_tail(path, size=CLAUDE_TAIL_BYTES):
    """Parse only newline-terminated lines in the last bytes of a transcript."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            end = f.tell()
            start = max(0, end - size)
            f.seek(start)
            data = f.read()
    except OSError as e:
        sys.exit(f"cannot read transcript {path}: {e}")
    parts = data.split(b"\n")
    if not data.endswith(b"\n"):
        parts = parts[:-1]
    if start:
        parts = parts[1:]
    records = []
    for raw in parts:
        if not raw.strip():
            continue
        try:
            r = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, UnicodeError):
            continue
        if isinstance(r, dict):
            records.append(r)
    return records, len(parts)


READ_AFTER_MAX = 1024 * 1024
READ_AFTER_HARD_MAX = 32 * 1024 * 1024  # longest single JSONL line we will parse


def read_after(path, offset, size=READ_AFTER_MAX):
    """Parse complete lines from byte `offset`. Returns (records, lines, cursor, reset).

    The cursor is the offset just past the last complete line read, so a
    half-written last line is read again next time and no line is lost.
    """
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            end = f.tell()
            reset = offset > end or offset < 0
            start = 0 if reset else offset
            f.seek(start)
            data = f.read(min(size, end - start))
            # One JSONL record can be far larger than `size` (a big tool
            # output). Keep reading until the line ends, so a long line cannot
            # stall the cursor with an empty chunk forever.
            while (data and data.rfind(b"\n") == -1
                   and len(data) < READ_AFTER_HARD_MAX
                   and start + len(data) < end):
                more = f.read(min(size, end - (start + len(data)),
                                  READ_AFTER_HARD_MAX - len(data)))
                if not more:
                    break
                data += more
            if (data and data.rfind(b"\n") == -1
                    and len(data) >= READ_AFTER_HARD_MAX):
                # Absurdly long single line: skip past it rather than stall.
                pos = start + len(data)
                while pos < end:
                    f.seek(pos)
                    chunk = f.read(size)
                    if not chunk:
                        break
                    cut = chunk.find(b"\n")
                    if cut != -1:
                        pos += cut + 1
                        break
                    pos += len(chunk)
                return [], 0, pos, reset
    except OSError as e:
        sys.exit(f"cannot read transcript {path}: {e}")
    consumed = data.rfind(b"\n") + 1
    parts = data[:consumed].split(b"\n")[:-1] if consumed else []
    records = []
    for raw in parts:
        if not raw.strip():
            continue
        try:
            r = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, UnicodeError):
            continue
        if isinstance(r, dict):
            records.append(r)
    return records, len(parts), start + consumed, reset


def end_cursor(path):
    """Offset just past the last complete line, for a first --after call."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            if not size:
                return 0
            f.seek(size - 1)
            if f.read(1) == b"\n":
                return size
            pos = size
            while pos > 0:
                start = max(0, pos - 65536)
                f.seek(start)
                chunk = f.read(pos - start)
                i = chunk.rfind(b"\n")
                if i >= 0:
                    return start + i + 1
                pos = start
    except OSError:
        return 0
    return 0


def claude_ts(value):
    if not isinstance(value, str) or not value:
        return 0
    try:
        s = value[:-1] + "+00:00" if value.endswith("Z") else value
        dt = datetime.datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return int(dt.timestamp())
    except (ValueError, TypeError, OverflowError):
        return 0


def render_claude_blocks(record, width=200):
    """Yield (role, kind, ts, body) for visible Claude blocks."""
    rtype = record.get("type")
    if rtype not in ("assistant", "user"):
        return []
    role = "assistant" if rtype == "assistant" else "user"
    ts = claude_ts(record.get("timestamp"))
    message = record.get("message") if isinstance(record.get("message"), dict) else {}
    content = message.get("content")
    out = []

    def add(kind, body):
        if not isinstance(body, str):
            return
        flat = " ".join(body.split())
        if flat:
            out.append((role, kind, ts, _clip(flat, width)))

    if isinstance(content, str):
        add("tool" if rtype == "user" else "text", content)
        return out
    if not isinstance(content, list):
        return out
    for b in content:
        if not isinstance(b, dict):
            continue
        bt = b.get("type")
        if bt == "text":
            add("text", b.get("text"))
        elif bt == "thinking":
            add("thinking", b.get("thinking"))
        elif bt == "tool_use":
            name = b.get("name") or ""
            try:
                args = json.dumps(b.get("input"), ensure_ascii=False)
            except (TypeError, ValueError):
                args = str(b.get("input"))
            add("tool", f"{name} {args}".strip())
        elif bt == "tool_result":
            value = b.get("content")
            if isinstance(value, str):
                add("tool", value)
            elif isinstance(value, list):
                bits = []
                for c in value:
                    if isinstance(c, dict) and isinstance(c.get("text"), str):
                        bits.append(c["text"])
                add("tool", "\n".join(bits))
    return out


def claude_tally(counts):
    return "[text:{} thinking:{} tool:{}]".format(
        *(counts.get(k, 0) for k in ("text", "thinking", "tool")))


def claude_names(db):
    names = {}
    try:
        for r in db.execute("SELECT session_id,name FROM cc_session"):
            names[r[0]] = r[1] or "(untitled)"
    except sqlite3.Error:
        pass
    return names


def claude_short(sid):
    return sid[3:] if sid.startswith("cc:") else sid


def claude_when(ts, fmt):
    return time.strftime(fmt, time.localtime(ts)) if ts else "??-??-?? ??:??:??"


# ---------------------------------------------------------------------------
# Codex ACP (rollout transcripts under ~/.codex/sessions)
# Mirrors the Claude surface: codex-recent / codex-live / codex-thinking /
# codex-search / codex-pid, backed by a separate FTS5 index that
# build_codex_index.py maintains incrementally. Goose-native sessions
# (API models such as OpenCode Go / Command Code) stay on recent/search/show.
# ---------------------------------------------------------------------------

def codex_index_error(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def codex_builder_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_codex_index.py")


def codex_reader():
    # Keep the Goose and Claude commands independent of the Codex builder.
    if __package__:
        from . import build_codex_index
    else:
        import build_codex_index
    return build_codex_index


def auto_refresh_codex():
    """Refresh the Codex index when a rollout has grown, at most every 5 min."""
    global _codex_refreshed
    if _codex_refreshed:
        return
    _codex_refreshed = True

    try:
        if (os.path.exists(CODEX_STAMP)
                and time.time() - os.path.getmtime(CODEX_STAMP) < REFRESH_COOLDOWN):
            return
    except OSError:
        pass

    try:
        idx = sqlite3.connect(f"file:{CODEX_INDEX}?mode=ro", uri=True)
        indexed_names = idx.execute("SELECT session_id,name FROM cx_session").fetchall()
        rows = idx.execute(
            "SELECT path,dev,ino,size,mtime_ns,offset FROM ingest_state"
        ).fetchall()
        idx.close()
    except Exception:
        return
    known = {r[0]: tuple(r[1:]) for r in rows}

    try:
        paths = glob.glob(os.path.join(CODEX_SESSIONS, "**", "rollout-*.jsonl"), recursive=True)
    except OSError:
        paths = []

    changed = False
    for path in paths:
        try:
            st = os.stat(path)
        except OSError:
            continue
        old = known.get(os.path.abspath(path))
        if not old or (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns) != old[:4] or st.st_size < old[4]:
            changed = True
            break
    if not changed:
        changed = any(not os.path.exists(p) for p in known)
    if not changed:
        names = codex_reader().load_names()
        changed = any(names.get(codex_short(sid), "") != name for sid, name in indexed_names)
    if not changed:
        return

    print("[recall] Codex rollouts changed, refreshing index...", file=sys.stderr)
    try:
        subprocess.run(
            [sys.executable, codex_builder_path()],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=600,
        )
        try:
            open(CODEX_STAMP, "w").close()
        except OSError:
            pass
    except Exception as e:
        print(f"[recall] Codex refresh failed ({e}); using stale index", file=sys.stderr)


def open_codex_index():
    if not os.path.exists(CODEX_INDEX):
        codex_index_error(
            f"no Codex index at {CODEX_INDEX}\n"
            f"run: python3 {codex_builder_path()}"
        )
    auto_refresh_codex()
    try:
        c = sqlite3.connect(f"file:{CODEX_INDEX}?mode=ro", uri=True)
        c.execute("PRAGMA query_only=1")
    except sqlite3.Error:
        codex_index_error(
            f"cannot read Codex index at {CODEX_INDEX}\n"
            f"run: python3 {codex_builder_path()}"
        )
    c.row_factory = sqlite3.Row
    try:
        row = c.execute("SELECT v FROM build_meta WHERE k='schema_version'").fetchone()
        tables = {r[0] for r in c.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
    except sqlite3.Error:
        row, tables = None, set()
    if not row or row[0] != "1" or not {"msg", "ingest_state", "cx_session"} <= tables:
        c.close()
        codex_index_error(
            f"Codex index at {CODEX_INDEX} is missing or out of date.\n"
            f"run: python3 {codex_builder_path()}"
        )
    return c


def codex_names(db):
    names = {}
    try:
        for r in db.execute("SELECT session_id,name FROM cx_session"):
            names[r[0]] = r[1] or "(untitled)"
    except sqlite3.Error:
        pass
    return names


def codex_short(sid):
    return sid[3:] if sid.startswith("cx:") else sid


def codex_session_meta(key):
    """Resolve a rollout without needing an index, using the builder's choice of copy."""
    bare = codex_short(str(key).strip())
    if not bare:
        return None

    reader = codex_reader()
    files = {sid: entries[0] for sid, entries in reader.rollout_groups()}
    if not files:
        return None
    names = reader.load_names()

    def meta_for(sid):
        path = files[sid][0]
        cwd, model, originator = reader.read_head_meta(path)
        return {
            "sid": sid, "name": names.get(sid) or "(untitled)",
            "cwd": cwd, "model": model, "originator": originator,
            "transcript": path,
        }

    if bare in files:
        return meta_for(bare)
    matches = [sid for sid in files if sid.startswith(bare)]
    if len(matches) > 1:
        sys.exit(f"ambiguous Codex session prefix: {bare} (use a longer prefix)")
    if matches:
        return meta_for(matches[0])

    # Goose stores UTC, rollout filenames use local time. Compare epoch seconds.
    if re.fullmatch(r"\d{8}_\d+", bare) and os.path.exists(SRC):
        try:
            db = open_src()
            try:
                row = db.execute("SELECT created_at FROM sessions WHERE id=?", (bare,)).fetchone()
            finally:
                db.close()
            started = _goose_ts_seconds(row[0]) if row else None
            if started is not None:
                candidates = []
                for sid, (path, _) in files.items():
                    ts = _rollout_file_ts_seconds(path)
                    if ts is not None:
                        candidates.append((abs(ts - started), sid))
                if candidates:
                    delta, sid = min(candidates)
                    if delta <= 120:
                        return meta_for(sid)
        except (sqlite3.Error, OSError):
            pass

    newest = sorted(files, key=lambda sid: files[sid][1].st_mtime_ns, reverse=True)
    for sid in newest:
        if bare in os.path.basename(files[sid][0]):
            return meta_for(sid)
    for sid in newest:
        if bare.lower() in names.get(sid, "").lower():
            return meta_for(sid)
    return None


def _goose_ts_seconds(created_at):
    """'2026-12-12 23:43:51' (UTC, as stored by Goose) -> epoch seconds."""
    if not isinstance(created_at, str) or not created_at:
        return None
    try:
        dt = datetime.datetime.fromisoformat(created_at.replace(" ", "T"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.timestamp()


def _rollout_file_ts_seconds(path):
    """Rollout filename stamp '2026-12-12T17-43-51' (local time) -> epoch."""
    m = re.search(r"rollout-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})-", path)
    if not m:
        return None
    try:
        dt = datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S")
    except ValueError:
        return None
    # Filenames are local wall-clock; timestamp() on a naive dt interprets
    # it as local time, which is exactly right here.
    return dt.timestamp()


def codex_read_tail(path, size=CODEX_TAIL_BYTES):
    """Parse only newline-terminated lines in the last bytes of a rollout."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            end = f.tell()
            start = max(0, end - size)
            # Check the preceding byte so a line beginning exactly at the
            # window boundary survives. Read only up to the observed EOF.
            f.seek(max(0, start - 1))
            partial = start and f.read(1) != b"\n"
            data = f.read(end - start)
    except OSError as e:
        sys.exit(f"cannot read rollout {path}: {e}")
    # The final split element is either empty or an unfinished line.
    parts = data.split(b"\n")[:-1]
    if partial:
        parts = parts[1:]
    records = []
    for raw in parts:
        if not raw.strip():
            continue
        try:
            r = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, UnicodeError):
            continue
        if isinstance(r, dict):
            records.append(r)
    return records, len(parts)


def codex_noise(body):
    stripped = body.lstrip()
    return (
        stripped.startswith("<turn-context>")
        or stripped.startswith("<environment_context>")
        or stripped.startswith("<system-reminder>")
    )


def render_codex_blocks(record, width=200):
    """Yield (role, kind, ts, body) for visible Codex blocks."""
    if record.get("type") != "response_item":
        return []
    payload = record.get("payload") or {}
    if not isinstance(payload, dict):
        return []
    ts = claude_ts(record.get("timestamp"))
    ptype = payload.get("type")
    out = []

    def add(kind, role, body):
        if not isinstance(body, str):
            return
        flat = " ".join(body.split())
        if flat and not codex_noise(flat):
            out.append((role, kind, ts, _clip(flat, width)))

    if ptype == "message":
        role = payload.get("role")
        if role not in ("user", "assistant"):
            return []
        content = payload.get("content")
        texts = []
        if isinstance(content, str):
            texts = [content]
        elif isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and isinstance(c.get("text"), str):
                    texts.append(c["text"])
        for t in texts:
            add("text", role, t)
    elif ptype == "reasoning":
        bits = []
        for c in payload.get("summary") or []:
            if isinstance(c, dict) and isinstance(c.get("text"), str):
                bits.append(c["text"])
            elif isinstance(c, str):
                bits.append(c)
        if bits:
            add("thinking", "assistant", "\n".join(bits))
    elif ptype in ("custom_tool_call", "function_call"):
        name = payload.get("name") or ""
        ns = payload.get("namespace")
        if ns:
            name = f"{ns}__{name}"
        raw = payload.get("input")
        if raw is None:
            raw = payload.get("arguments")
        if isinstance(raw, str):
            args = raw
        else:
            try:
                args = json.dumps(raw, ensure_ascii=False)
            except (TypeError, ValueError):
                args = str(raw)
        add("tool", "assistant", f"{name} {args}".strip())
    elif ptype in ("custom_tool_call_output", "function_call_output"):
        outv = payload.get("output")
        if isinstance(outv, str):
            add("tool", "user", outv)
        elif isinstance(outv, list):
            bits = []
            for c in outv:
                if isinstance(c, dict) and isinstance(c.get("text"), str):
                    bits.append(c["text"])
            if bits:
                add("tool", "user", "\n".join(bits))
    return out


def cmd_codex_pid(a):
    meta = codex_session_meta(a.target)
    if not meta:
        sys.exit(f"no Codex session for: {a.target}")
    sid = "cx:" + meta["sid"]
    counts = {"text": 0, "thinking": 0, "tool": 0}
    indexed = "-"
    if os.path.exists(CODEX_INDEX):
        try:
            db = sqlite3.connect(f"file:{CODEX_INDEX}?mode=ro", uri=True)
            for r in db.execute(
                    "SELECT kind,count(*) FROM msg WHERE session_id=? GROUP BY kind", (sid,)):
                if r[0] in counts:
                    counts[r[0]] = r[1]
            row = db.execute("SELECT v FROM build_meta WHERE k='built_at'").fetchone()
            if row:
                indexed = str(row[0])[11:19]
            db.close()
        except sqlite3.Error:
            pass
    try:
        st = os.stat(meta["transcript"])
    except OSError as e:
        sys.exit(f"cannot stat rollout {meta['transcript']}: {e}")
    updated = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))
    out = "\n".join([
        f"{'session':<10}{meta['sid']}",
        f"{'goose':<10}{('cx:' + meta['sid'])}",
        f"{'name':<10}{meta['name'][:52]}",
        f"{'model':<10}{meta['model'] or '-'}",
        f"{'cwd':<10}{meta['cwd']}",
        f"originator {meta['originator'] or '-'}",
        f"{'transcript':<11}{meta['transcript']}",
        f"{'file':<10}{st.st_size/1e6:.1f} MB  updated {updated}",
        f"{'blocks':<10}{claude_tally(counts)} indexed {indexed}",
    ])
    emit(out, a.budget)


def codex_live_data(target, lines=6, width=200, after=None):
    """Visible Codex blocks with a byte cursor for the next delta."""
    meta = codex_session_meta(target)
    if not meta:
        sys.exit(f"no Codex session for: {target}")
    reset = False
    if after is not None:
        records, nlines, cursor, reset = read_after(meta["transcript"], after, CODEX_TAIL_BYTES)
        shown = []
        for rec in records:
            shown.extend(render_codex_blocks(rec, width))
    else:
        records, nlines = codex_read_tail(meta["transcript"])
        blocks = []
        for rec in records:
            blocks.extend(render_codex_blocks(rec, width))
        shown = blocks[-lines:]
        cursor = end_cursor(meta["transcript"])

    counts = {}
    for role, kind, ts, body in shown:
        counts[kind] = counts.get(kind, 0) + 1
    session = {
        "session_id": meta["sid"], "name": meta["name"], "model": meta["model"],
        "originator": meta["originator"], "cwd": meta["cwd"],
        "transcript": meta["transcript"],
    }
    return {
        "session": session,
        "blocks": [{"at": claude_when(ts, "%H:%M:%S"), "ts": ts, "role": role,
                    "kind": kind, "label": label(role, kind), "text": body}
                   for role, kind, ts, body in shown],
        "tally": counts, "lines": nlines, "cursor": cursor, "reset": reset,
        "after": after,
    }


def cmd_codex_live(a):
    data = codex_live_data(a.target, a.lines, a.width, a.after)
    if getattr(a, "json", False):
        print(json.dumps(data, ensure_ascii=False))
        return

    meta = data["session"]
    counts = data["tally"]
    first = f"{meta['session_id']}  {meta['name'][:52]}"
    try:
        st = os.stat(meta["transcript"])
        updated = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))
    except OSError:
        updated = "??-??-?? ??:??:??"
    unit = "line" if data["lines"] == 1 else "lines"

    if a.after is not None:
        out = [first,
               f"{updated}  {meta['cwd']}  {claude_tally(counts)} "
               f"over {data['lines']} new {unit} since {a.after}"]
        for b in data["blocks"]:
            out.append(f"  {b['at']} [{b['label']}] {b['text']}")
        if not data["blocks"]:
            out.append(f"(no new blocks since cursor {a.after})")
        if data["reset"]:
            out.append("(rollout shrank; restarted from byte 0)")
        out.append(f"cursor: {data['cursor']}")
        emit("\n".join(out), a.budget)
        return

    out = [first, f"{updated}  {meta['cwd']}  {claude_tally(counts)} over last {data['lines']} {unit}"]
    if data["blocks"]:
        for b in data["blocks"]:
            out.append(f"  {b['at']} [{b['label']}] {b['text']}")
    else:
        out.append("(no conversational blocks in the last 1 MiB)")
    emit("\n".join(out), a.budget)


def cmd_codex_thinking(a):
    db = open_codex_index()
    names = codex_names(db)
    where = "kind='thinking'"
    params = []
    if a.session:
        target = a.session
        meta = codex_session_meta(target)
        sid = meta["sid"] if meta else (
            target[3:] if target.startswith("cx:") else target)
        where += " AND session_id=?"
        params.append("cx:" + sid)
    rows = db.execute(
        f"SELECT session_id,msg_id,ts,body FROM msg WHERE {where} "
        "ORDER BY ts DESC,rowid DESC LIMIT ?",
        params + [a.lines],
    ).fetchall()

    out = [f"[Codex ACP — last {len(rows)} thinking blocks across "
           f"{len({r['session_id'] for r in rows})} sessions]"]
    if not rows:
        out.append("(no thinking blocks indexed; try codex-live <id> or --session <id>)")
        emit("\n".join(out), a.budget)
        return

    order, grouped = [], {}
    for r in rows:
        sid = r["session_id"]
        if sid not in grouped:
            grouped[sid] = []
            order.append(sid)
        grouped[sid].append(r)
    for sid in order:
        hits = grouped[sid]
        tally = claude_tally({"thinking": len(hits)})
        out.append(f"{codex_short(sid)}  {names.get(sid, '(untitled)')[:52]}  "
                   f"{claude_when(hits[0]['ts'], '%Y-%m-%d %H:%M:%S')}  {tally}")
        for r in hits:
            body = " ".join((r["body"] or "").split())
            out.append(f"  {claude_when(r['ts'], '%H:%M:%S')}  {_clip(body, a.width)}")
    emit("\n".join(out), a.budget)


def cmd_codex_search(a):
    match = fts_terms(a.query)
    if not match:
        sys.exit("empty query (nothing left after stripping operators)")
    kinds = kind_set(a.kind) if a.kind else {"text", "thinking", "tool"}
    db = open_codex_index()
    names = codex_names(db)
    tail = "AND ts >= ?" if a.since else ""
    if kinds is not None:
        tail += " AND kind IN ({})".format(",".join("?" * len(kinds)))
    sql = """
        SELECT session_id,msg_id,role,kind,ts,
               snippet(msg, 0, '[', ']', '...', 18) AS sn
        FROM msg
        WHERE msg MATCH ?
        {tail}
        ORDER BY ts DESC, rowid DESC
        LIMIT ?
    """.format(tail=tail)
    params = [match]
    if a.since:
        params.append(a.since)
    if kinds is not None:
        params.extend(sorted(kinds))
    params.append(a.limit)
    try:
        rows = db.execute(sql, params).fetchall()
    except sqlite3.OperationalError as e:
        sys.exit(f"query error: {e}")
    if not rows:
        emit(f"no Codex matches for: {a.query}", a.budget)
        return

    order, grouped = [], {}
    for r in rows:
        sid = r["session_id"]
        if sid not in grouped:
            grouped[sid] = []
            order.append(sid)
        grouped[sid].append(r)
    out = [f'[Codex ACP search: "{a.query}" — {len(rows)} hits in '
           f'{len(order)} sessions]']
    for sid in order:
        hits = grouped[sid]
        shown = hits[: a.per_session]
        counts = {}
        for r in shown:
            counts[r["kind"]] = counts.get(r["kind"], 0) + 1
        out.append(f"{codex_short(sid)}  {names.get(sid, '(untitled)')[:52]}  "
                   f"{claude_tally(counts)}  ({len(hits)} hits)")
        for r in shown:
            sn = " ".join((r["sn"] or "").split())[:220]
            out.append(f"  [{label(r['role'], r['kind'])}] {sn}")
        if len(hits) > a.per_session:
            out.append(f"  ... {len(hits) - a.per_session} more in this session")
    emit("\n".join(out), a.budget)


def codex_recent_data(limit=10, within=None):
    """Indexed Codex rollouts, newest transcript first."""
    db = open_codex_index()
    sql = """
        SELECT c.session_id,c.name,c.cwd,c.model,c.originator,c.transcript,
               i.mtime_ns,
               (SELECT count(DISTINCT msg_id) FROM msg m
                 WHERE m.session_id=c.session_id) n
        FROM cx_session c JOIN ingest_state i ON i.path=c.transcript
        WHERE i.session_id=c.session_id
    """
    params = []
    if within is not None:
        sql += " AND i.mtime_ns >= ?"
        params.append(int((time.time() - within * 60) * 1e9))
    sql += " ORDER BY i.mtime_ns DESC LIMIT ?"
    params.append(limit)
    rows = db.execute(sql, params).fetchall()
    db.close()

    now = time.time()
    return [{
        "session_id": codex_short(r["session_id"]),
        "name": r["name"] or "(untitled)",
        "cwd": r["cwd"],
        "model": r["model"] or "",
        "originator": r["originator"] or "",
        "transcript": r["transcript"],
        "mtime_ns": r["mtime_ns"],
        "age_minutes": max(0, int((now - r["mtime_ns"] / 1e9) / 60)),
        "messages": r["n"],
    } for r in rows]


def cmd_codex_recent(a):
    sessions = codex_recent_data(a.limit, a.within)
    if getattr(a, "json", False):
        print(json.dumps({"sessions": sessions}, ensure_ascii=False))
        return
    if not sessions:
        emit("(no Codex sessions indexed)", a.budget)
        return

    out = []
    for r in sessions:
        minutes = r["age_minutes"]
        if minutes < 1:
            age = "now"
        elif minutes < 120:
            age = f"{minutes}m ago"
        else:
            age = f"{minutes // 60}h ago"
        out.append(f"{r['session_id']}  {r['name'][:52]}\n"
                   f"    {age:<8} {r['messages']} msgs  {r['cwd']}\n"
                   f"    {r['model']}  {r['originator']}")
    emit("\n".join(out), a.budget)


def recent_data(limit=10, within=None, exclude=None):
    """Recently touched Goose sessions, newest first."""
    db = open_src()
    sql = """
        SELECT s.id, s.name, s.working_dir,
               CAST(ROUND((julianday('now') - julianday(s.updated_at)) * 1440) AS INTEGER) mins,
               (SELECT count(*) FROM messages m WHERE m.session_id = s.id) n
        FROM sessions s
        WHERE s.session_type = 'user'
    """
    params = []
    if within is not None:
        sql += " AND s.updated_at >= datetime('now', ?)"
        params.append(f"-{int(within)} minutes")
    for sid in exclude or []:
        sql += " AND s.id != ?"
        params.append(sid)
    sql += " ORDER BY s.updated_at DESC LIMIT ?"
    params.append(limit)

    rows = db.execute(sql, params).fetchall()
    db.close()
    return [{
        "id": r["id"],
        "name": r["name"] or "(untitled)",
        "age_minutes": r["mins"] or 0,
        "messages": r["n"],
        "working_dir": r["working_dir"],
    } for r in rows]


def cmd_recent(a):
    sessions = recent_data(a.limit, a.within, a.exclude)
    if getattr(a, "json", False):
        print(json.dumps({"sessions": sessions}, ensure_ascii=False))
        return
    if not sessions:
        print("no sessions matched (try raising --within or dropping --exclude)")
        return

    out = []
    for r in sessions:
        m = r["age_minutes"]
        if m < 1:
            age = "now"
        elif m < 120:
            age = f"{m}m ago"
        else:
            age = f"{m // 60}h ago"
        out.append(f"{r['id']}  {r['name'][:52] or '(untitled)'}\n"
                   f"    {age:<8} {r['messages']} msgs  {r['working_dir']}")
    emit("\n".join(out), a.budget)


def fts_terms(query):
    """Build an OR-of-terms FTS5 expression, honouring "quoted phrases".

    Boolean keywords (AND/OR/NOT/NEAR) are dropped rather than passed through:
    bare tokens are always quoted, so a literal AND would only ever match the
    word "and" and silently swallow the user's intent.
    """
    phrases = re.findall(r'"([^"]*)"', query)
    bare = re.sub(r'"[^"]*"', " ", query)
    parts = [p for p in phrases if p.strip()]
    for tok in bare.split():
        tok = tok.strip()
        # drop FTS5 operators / metacharacters that would change meaning or error
        tok = re.sub(r'[\*\(\)\:\^\-]', " ", tok)
        tok = tok.replace('"', "")
        for piece in tok.split():
            if piece and piece.upper() not in ("AND", "OR", "NOT", "NEAR"):
                parts.append(piece)
    if not parts:
        return None
    return " OR ".join(f'"{p.replace(chr(34), chr(34)*2)}"' for p in parts)


KIND_TAGS = {
    # how a block's origin is shown next to its role
    "text": "",
    "thinking": "think",
    "tool": "tool",
}


def kind_set(values):
    """Normalise --kind flags to a set, or None for everything."""
    if not values:
        return None
    out = set()
    for v in values:
        for piece in str(v).split(","):
            piece = piece.strip().lower()
            if piece in ("all", ""):
                continue
            if piece in ("think", "thinking", "reasoning"):
                out.add("thinking")
            elif piece in ("tool", "tools", "toolcall", "toolrequest", "toolresponse"):
                out.add("tool")
            elif piece in ("text", "prose", "msg", "messages"):
                out.add("text")
            else:
                sys.exit(f"unknown --kind: {piece} (use text, thinking, tool, all)")
    return out or None


def label(role, kind):
    tag = KIND_TAGS.get(kind or "text", "")
    return f"{role}/{tag}" if tag else f"{role}"


def cmd_search(a):
    match = fts_terms(a.query)
    if not match:
        sys.exit("empty query (nothing left after stripping operators)")

    kinds = kind_set(a.kind)
    idx = open_index()
    tail = "AND ts >= ?" if a.since else ""
    if kinds is not None:
        tail += " AND kind IN ({})".format(",".join("?" * len(kinds)))
    sql = """
        SELECT session_id, msg_id, role, kind, ts,
               snippet(msg, 0, '[', ']', '...', 18) AS sn
        FROM msg
        WHERE msg MATCH ?
        {tail}
        ORDER BY ts DESC
        LIMIT ?
    """.format(tail=tail)
    params = [match]
    if a.since:
        params.append(a.since)
    if kinds is not None:
        params.extend(sorted(kinds))
    params.append(a.limit)

    try:
        rows = idx.execute(sql, params).fetchall()
    except sqlite3.OperationalError as e:
        sys.exit(f"query error: {e}")

    if not rows:
        print(f"no matches for: {a.query}")
        return

    seen, order = {}, []
    for r in rows:
        sid = r["session_id"]
        if sid not in seen:
            seen[sid] = []
            order.append(sid)
        seen[sid].append(r)

    src = open_src()
    out = []
    for sid in order:
        meta = src.execute(
            "SELECT name, datetime(updated_at,'localtime') u FROM sessions WHERE id=?", (sid,)
        ).fetchone()
        name = (meta["name"] if meta else "") or "(untitled)"
        hits = seen[sid]
        out.append(f"\n{sid}  {name[:52]}  ({len(hits)} hits)")
        for r in hits[: a.per_session]:
            sn = " ".join((r["sn"] or "").split())[:220]
            out.append(f"  [{label(r['role'], r['kind'])}] {sn}")
        if len(hits) > a.per_session:
            out.append(f"  ... {len(hits) - a.per_session} more in this session")
    emit("\n".join(out), a.budget)


def _row_ts(row):
    return int(row["epoch"]) if row is not None and row["epoch"] is not None else 0


def _row_summary(row):
    """Role, block kinds and epoch of one message row, for status decisions."""
    kinds = []
    for kind, _ in text_blocks(row["content_json"], row["metadata_json"]):
        kinds.append(kind)
    return {"role": row["role"], "kinds": kinds, "ts": _row_ts(row)}


def show_data(session_id, lines=12, scan=5000, width=200, kinds=None, after=None):
    """Blocks for one Goose session, plus the rowid cursor for the next delta."""
    db = open_src()
    meta = db.execute(
        "SELECT name, datetime(updated_at,'localtime') u, working_dir FROM sessions WHERE id=?",
        (session_id,),
    ).fetchone()
    if not meta:
        sys.exit(f"no such session: {session_id}")
    session = {
        "id": session_id,
        "name": meta["name"] or "(untitled)",
        "updated": meta["u"],
        "working_dir": meta["working_dir"],
    }
    last_row = db.execute("""
        SELECT role, content_json, metadata_json,
               CAST(strftime('%s', timestamp) AS INTEGER) epoch
        FROM messages WHERE session_id = ?
        ORDER BY created_timestamp DESC, id DESC LIMIT 1
    """, (session_id,)).fetchone()
    last = _row_summary(last_row) if last_row else None

    def collect(row):
        out = []
        for kind, txt in text_blocks(row["content_json"], row["metadata_json"], kinds):
            flat = " ".join(txt.split())
            if flat:
                out.append((row["t"][11:16], label(row["role"], kind), flat[:width],
                            kind, _row_ts(row)))
        return out

    if after is not None:
        rows = db.execute("""
            SELECT id, role, content_json, metadata_json,
                   datetime(timestamp,'localtime') t,
                   CAST(strftime('%s', timestamp) AS INTEGER) epoch
            FROM messages WHERE session_id = ? AND id > ?
            ORDER BY id ASC LIMIT ?
        """, (session_id, after, scan)).fetchall()
        blocks, per_kind = [], {}
        for r in rows:
            for at, who, txt, kind, ts in collect(r):
                per_kind[kind] = per_kind.get(kind, 0) + 1
                blocks.append({"at": at, "ts": ts, "label": who, "kind": kind, "text": txt})
        cursor = max((r["id"] for r in rows), default=after)
        db.close()
        return {"session": session, "blocks": blocks, "tally": per_kind,
                "scanned": len(rows), "cursor": cursor, "last": last,
                "after": after, "reset": False}

    want = lines
    cap = scan
    page = 400
    offset = 0
    collected = []  # newest-first
    per_kind = {}

    while len(collected) < want and offset < cap:
        rows = db.execute("""
            SELECT role, content_json, metadata_json,
                   datetime(timestamp,'localtime') t,
                   CAST(strftime('%s', timestamp) AS INTEGER) epoch
            FROM messages WHERE session_id = ?
            ORDER BY created_timestamp DESC, id DESC LIMIT ? OFFSET ?
        """, (session_id, min(page, cap - offset), offset)).fetchall()
        if not rows:
            break
        offset += len(rows)
        for r in rows:
            for at, who, txt, kind, ts in collect(r):
                per_kind[kind] = per_kind.get(kind, 0) + 1
                collected.append({"at": at, "ts": ts, "label": who,
                                  "kind": kind, "text": txt})

    blocks = list(reversed(collected))[-want:]
    cursor = db.execute(
        "SELECT COALESCE(MAX(id),0) FROM messages WHERE session_id=?",
        (session_id,)).fetchone()[0] or 0
    db.close()
    return {"session": session, "blocks": blocks, "tally": per_kind,
            "scanned": offset, "cursor": int(cursor), "last": last,
            "after": None, "reset": False}


def cmd_show(a):
    data = show_data(a.session_id, a.lines, a.scan, a.width, kind_set(a.kind), a.after)
    if getattr(a, "json", False):
        print(json.dumps(data, ensure_ascii=False))
        return

    s = data["session"]
    per_kind = data["tally"]
    tally = "  ".join(f"{k}:{per_kind[k]}" for k in ("text", "thinking", "tool") if k in per_kind)
    if a.after is not None:
        header = (f"{s['id']}  {s['name'][:52]}\n"
                  f"{s['updated']}  {s['working_dir']}"
                  + (f"  [{tally}] over {data['scanned']} new msgs since {a.after}\n" if tally
                     else f"  over {data['scanned']} new msgs since {a.after}\n"))
    else:
        header = (f"{s['id']}  {s['name'][:52]}\n"
                  f"{s['updated']}  {s['working_dir']}"
                  + (f"  [{tally}] over last {data['scanned']} msgs\n" if tally else "\n"))

    if not data["blocks"]:
        print(header)
        if a.after is not None:
            print(f"(no new blocks since cursor {a.after})")
            print(f"cursor: {data['cursor']}")
        else:
            print(f"(no matching blocks in the first {data['scanned']} rows scanned)")
        return

    body = "\n".join(f"{b['at']} [{b['label']}] {b['text']}" for b in data["blocks"])
    text = header + "\n" + body
    if a.after is not None:
        text += f"\ncursor: {data['cursor']}"
    emit(text, a.budget)



def cmd_claude_pid(a):
    meta = claude_session_meta(a.pid)
    if not meta:
        sys.exit(f"no Claude session for pid: {a.pid}")
    sid = "cc:" + meta["sid"]
    counts = {"text": 0, "thinking": 0, "tool": 0}
    indexed = "-"
    if os.path.exists(CLAUDE_INDEX):
        try:
            db = sqlite3.connect(f"file:{CLAUDE_INDEX}?mode=ro", uri=True)
            for r in db.execute(
                    "SELECT kind,count(*) FROM msg WHERE session_id=? GROUP BY kind", (sid,)):
                if r[0] in counts:
                    counts[r[0]] = r[1]
            row = db.execute("SELECT v FROM build_meta WHERE k='built_at'").fetchone()
            if row:
                indexed = str(row[0])[11:19]
            db.close()
        except sqlite3.Error:
            pass
    try:
        st = os.stat(meta["transcript"])
    except OSError as e:
        sys.exit(f"cannot stat transcript {meta['transcript']}: {e}")
    updated = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))
    out = "\n".join([
        f"{'pid':<10}{meta['pid'] or '-'}",
        f"{'session':<10}{meta['sid']}",
        f"{'name':<10}{meta['name'][:52]}",
        f"{'status':<10}{meta['status'] or '(unknown)'}",
        f"{'cwd':<10}{meta['cwd']}",
        f"{'transcript':<11}{meta['transcript']}",
        f"{'file':<10}{st.st_size/1e6:.1f} MB  updated {updated}",
        f"{'blocks':<10}{claude_tally(counts)} indexed {indexed}",
    ])
    emit(out, a.budget)


def claude_live_data(target, lines=6, width=200, after=None):
    """Visible Claude blocks with a byte cursor for the next delta."""
    meta = resolve_session(target)
    reset = False
    if after is not None:
        records, nlines, cursor, reset = read_after(meta["transcript"], after, CLAUDE_TAIL_BYTES)
        shown = []
        for rec in records:
            shown.extend(render_claude_blocks(rec, width))
    else:
        records, nlines = read_transcript_tail(meta["transcript"])
        blocks = []
        for rec in records:
            blocks.extend(render_claude_blocks(rec, width))
        shown = blocks[-lines:]
        cursor = end_cursor(meta["transcript"])

    counts = {}
    for role, kind, ts, body in shown:
        counts[kind] = counts.get(kind, 0) + 1
    session = {
        "session_id": meta["sid"], "pid": meta["pid"], "name": meta["name"],
        "status": meta["status"], "waiting_for": meta["waiting_for"],
        "cwd": meta["cwd"], "transcript": meta["transcript"],
    }
    return {
        "session": session,
        "blocks": [{"at": claude_when(ts, "%H:%M:%S"), "ts": ts, "role": role,
                    "kind": kind, "label": label(role, kind), "text": body}
                   for role, kind, ts, body in shown],
        "tally": counts, "lines": nlines, "cursor": cursor, "reset": reset,
        "after": after,
    }


def cmd_claude_live(a):
    data = claude_live_data(a.target, a.lines, a.width, a.after)
    if getattr(a, "json", False):
        print(json.dumps(data, ensure_ascii=False))
        return

    meta = data["session"]
    counts = data["tally"]
    status = meta["status"] or "(unknown)"
    if meta["waiting_for"]:
        status += f"  ({meta['waiting_for']})"
    first = f"{meta['session_id']}  {meta['name'][:52]}"
    if meta["pid"]:
        first += f"  pid={meta['pid']}"
    first += f"  {status}"
    try:
        st = os.stat(meta["transcript"])
        updated = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))
    except OSError:
        updated = "??-??-?? ??:??:??"

    if a.after is not None:
        out = [first,
               f"{updated}  {meta['cwd']}  {claude_tally(counts)} "
               f"over {data['lines']} new lines since {a.after}"]
        for b in data["blocks"]:
            out.append(f"  {b['at']} [{b['label']}] {b['text']}")
        if not data["blocks"]:
            out.append(f"(no new blocks since cursor {a.after})")
        if data["reset"]:
            out.append("(transcript shrank; restarted from byte 0)")
        out.append(f"cursor: {data['cursor']}")
        emit("\n".join(out), a.budget)
        return

    out = [first, f"{updated}  {meta['cwd']}  {claude_tally(counts)} over last {data['lines']} lines"]
    if data["blocks"]:
        for b in data["blocks"]:
            out.append(f"  {b['at']} [{b['label']}] {b['text']}")
    else:
        out.append("(no conversational blocks in the last 256 KiB)")
    emit("\n".join(out), a.budget)


def cmd_claude_thinking(a):
    db = open_claude_index()
    names = claude_names(db)
    where = "kind='thinking'"
    params = []
    if a.session:
        target = a.session
        meta = claude_session_meta(target) if target.isdigit() else None
        sid = meta["sid"] if meta else (target[3:] if target.startswith("cc:") else target)
        where += " AND session_id=?"
        params.append("cc:" + sid)
    rows = db.execute(
        f"SELECT session_id,msg_id,ts,body FROM msg WHERE {where} "
        "ORDER BY ts DESC,msg_id DESC LIMIT ?",
        params + [a.lines],
    ).fetchall()

    out = [f"[Claude Code — last {len(rows)} thinking blocks across "
           f"{len({r['session_id'] for r in rows})} sessions]"]
    if not rows:
        out.append("(no thinking blocks indexed; try claude-live <pid> or --session <id>)")
        emit("\n".join(out), a.budget)
        return

    order, grouped = [], {}
    for r in rows:
        sid = r["session_id"]
        if sid not in grouped:
            grouped[sid] = []
            order.append(sid)
        grouped[sid].append(r)
    for sid in order:
        hits = grouped[sid]
        tally = claude_tally({"thinking": len(hits)})
        out.append(f"{claude_short(sid)}  {names.get(sid, '(untitled)')[:52]}  "
                   f"{claude_when(hits[0]['ts'], '%Y-%m-%d %H:%M:%S')}  {tally}")
        for r in hits:
            body = " ".join((r["body"] or "").split())
            out.append(f"  {claude_when(r['ts'], '%H:%M:%S')}  {_clip(body, a.width)}")
    emit("\n".join(out), a.budget)


def cmd_claude_search(a):
    match = fts_terms(a.query)
    if not match:
        sys.exit("empty query (nothing left after stripping operators)")
    kinds = kind_set(a.kind) if a.kind else {"thinking"}
    db = open_claude_index()
    names = claude_names(db)
    tail = "AND ts >= ?" if a.since else ""
    if kinds is not None:
        tail += " AND kind IN ({})".format(",".join("?" * len(kinds)))
    sql = """
        SELECT session_id,msg_id,role,kind,ts,
               snippet(msg, 0, '[', ']', '...', 18) AS sn
        FROM msg
        WHERE msg MATCH ?
        {tail}
        ORDER BY ts DESC
        LIMIT ?
    """.format(tail=tail)
    params = [match]
    if a.since:
        params.append(a.since)
    if kinds is not None:
        params.extend(sorted(kinds))
    params.append(a.limit)
    try:
        rows = db.execute(sql, params).fetchall()
    except sqlite3.OperationalError as e:
        sys.exit(f"query error: {e}")
    if not rows:
        print(f"no Claude matches for: {a.query}")
        return

    order, grouped = [], {}
    for r in rows:
        sid = r["session_id"]
        if sid not in grouped:
            grouped[sid] = []
            order.append(sid)
        grouped[sid].append(r)
    out = [f'[Claude Code search: "{a.query}" — {len(rows)} hits in '
           f'{len(order)} sessions]']
    for sid in order:
        hits = grouped[sid]
        shown = hits[: a.per_session]
        counts = {}
        for r in shown:
            counts[r["kind"]] = counts.get(r["kind"], 0) + 1
        out.append(f"{claude_short(sid)}  {names.get(sid, '(untitled)')[:52]}  "
                   f"{claude_tally(counts)}  ({len(hits)} hits)")
        for r in shown:
            sn = " ".join((r["sn"] or "").split())[:220]
            out.append(f"  [{label(r['role'], r['kind'])}] {sn}")
        if len(hits) > a.per_session:
            out.append(f"  ... {len(hits) - a.per_session} more in this session")
    emit("\n".join(out), a.budget)


def claude_recent_data(limit=10, within=None):
    """Indexed Claude sessions, newest transcript first."""
    db = open_claude_index()
    sql = """
        SELECT c.session_id,c.name,c.pid,c.status,c.waiting_for,c.cwd,c.transcript,
               i.mtime_ns,
               (SELECT count(DISTINCT msg_id) FROM msg m
                 WHERE m.session_id=c.session_id) n
        FROM cc_session c JOIN ingest_state i ON i.path=c.transcript
        WHERE i.skipped=0
    """
    params = []
    if within is not None:
        sql += " AND i.mtime_ns >= ?"
        params.append(int((time.time() - within * 60) * 1e9))
    sql += " ORDER BY i.mtime_ns DESC LIMIT ?"
    params.append(limit)
    rows = db.execute(sql, params).fetchall()
    db.close()

    now = time.time()
    return [{
        "session_id": claude_short(r["session_id"]),
        "name": r["name"] or "(untitled)",
        "pid": r["pid"],
        "status": r["status"] or "",
        "waiting_for": r["waiting_for"] or "",
        "cwd": r["cwd"],
        "transcript": r["transcript"],
        "mtime_ns": r["mtime_ns"],
        "age_minutes": max(0, int((now - r["mtime_ns"] / 1e9) / 60)),
        "messages": r["n"],
    } for r in rows]


def cmd_claude_recent(a):
    sessions = claude_recent_data(a.limit, a.within)
    if getattr(a, "json", False):
        print(json.dumps({"sessions": sessions}, ensure_ascii=False))
        return
    if not sessions:
        print("(no Claude sessions indexed)")
        return

    out = []
    for r in sessions:
        minutes = r["age_minutes"]
        if minutes < 1:
            age = "now"
        elif minutes < 120:
            age = f"{minutes}m ago"
        else:
            age = f"{minutes // 60}h ago"
        status = r["status"] or "(unknown)"
        if r["waiting_for"]:
            status += f"  ({r['waiting_for']})"
        out.append(f"{r['session_id']}  {r['name'][:52]}\n"
                   f"    {age:<8} {r['messages']} msgs  {r['cwd']}\n"
                   f"    pid={r['pid']}  {status}")
    emit("\n".join(out), a.budget)


def positive_int(s):
    try:
        v = int(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {s!r}")
    if v < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1, got {v}")
    return v


def nonneg_int(s):
    try:
        v = int(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {s!r}")
    if v < 0:
        raise argparse.ArgumentTypeError(f"must be >= 0, got {v}")
    return v


def main():
    common = argparse.ArgumentParser(add_help=False)
    # SUPPRESS so a --budget given BEFORE the subcommand survives the
    # subparser's own parse (its default would otherwise clobber it).
    common.add_argument("--budget", type=positive_int, default=argparse.SUPPRESS,
                        help=f"max output chars (default {DEFAULT_BUDGET})")

    p = argparse.ArgumentParser(description="fast cheap goose session recall",
                                parents=[common])
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("recent", parents=[common], help="list recently active sessions")
    r.add_argument("-l", "--limit", type=positive_int, default=10)
    r.add_argument("--within", type=int, default=None,
                   help="only sessions updated in the last N minutes")
    r.add_argument("--exclude", action="append", default=[],
                   help="skip a session id (repeatable, e.g. this session)")
    r.add_argument("--json", action="store_true",
                   help="print the session list as JSON")
    r.set_defaults(fn=cmd_recent)

    s = sub.add_parser("search", parents=[common], help="keyword search across history")
    s.add_argument("query")
    s.add_argument("-l", "--limit", type=positive_int, default=8)
    s.add_argument("--since", type=int, default=None,
                   help="only messages after this unix timestamp")
    s.add_argument("--per-session", type=positive_int, default=4,
                   help="max hits shown per session (default 4)")
    s.add_argument("--kind", action="append", default=None, metavar="K",
                   help="only one kind of block: text | thinking | tool "
                        "(repeatable or comma-separated; default all)")
    s.set_defaults(fn=cmd_search)

    w = sub.add_parser("show", parents=[common], help="tail of one session")
    w.add_argument("session_id")
    w.add_argument("-n", "--lines", type=positive_int, default=12)
    w.add_argument("--scan", type=positive_int, default=5000,
                   help="max raw rows to scan back (default 5000)")
    w.add_argument("--width", type=positive_int, default=200)
    w.add_argument("--kind", action="append", default=None, metavar="K",
                   help="only one kind of block: text | thinking | tool | all "
                        "(repeatable or comma-separated; default all)")
    w.add_argument("--after", type=nonneg_int, default=None, metavar="CURSOR",
                   help="only messages newer than this message rowid")
    w.add_argument("--json", action="store_true",
                   help="print blocks and the next cursor as JSON")
    w.set_defaults(fn=cmd_show)


    cp = sub.add_parser("claude-pid", parents=[common], help="Claude session for a PID")
    cp.add_argument("pid")
    cp.set_defaults(fn=cmd_claude_pid)

    cl = sub.add_parser("claude-live", parents=[common],
                        help="tail a live Claude transcript without an index")
    cl.add_argument("target", help="pid or session id")
    cl.add_argument("-n", "--lines", type=positive_int, default=6)
    cl.add_argument("--width", type=positive_int, default=200)
    cl.add_argument("--after", type=nonneg_int, default=None, metavar="CURSOR",
                    help="only bytes newer than this transcript offset")
    cl.add_argument("--json", action="store_true",
                    help="print blocks and the next cursor as JSON")
    cl.set_defaults(fn=cmd_claude_live)

    ct = sub.add_parser("claude-thinking", parents=[common],
                        help="newest Claude thinking blocks from the index")
    ct.add_argument("-n", "--lines", type=positive_int, default=10)
    ct.add_argument("--session", default=None, help="restrict to a session id or pid")
    ct.add_argument("--width", type=positive_int, default=200)
    ct.set_defaults(fn=cmd_claude_thinking)

    cs = sub.add_parser("claude-search", parents=[common],
                        help="keyword search in Claude transcripts (thinking by default)")
    cs.add_argument("query")
    cs.add_argument("-l", "--limit", type=positive_int, default=8)
    cs.add_argument("--kind", action="append", default=None, metavar="K",
                    help="block kind: thinking (default) | text | tool | all")
    cs.add_argument("--since", type=int, default=None,
                    help="only blocks after this unix timestamp")
    cs.add_argument("--per-session", type=positive_int, default=4,
                    help="max hits shown per session (default 4)")
    cs.set_defaults(fn=cmd_claude_search)

    cr = sub.add_parser("claude-recent", parents=[common],
                        help="list indexed Claude sessions with name and status")
    cr.add_argument("-l", "--limit", type=positive_int, default=10)
    cr.add_argument("--within", type=int, default=None,
                    help="only transcripts modified in the last N minutes")
    cr.add_argument("--json", action="store_true",
                    help="print the session list as JSON")
    cr.set_defaults(fn=cmd_claude_recent)

    cp2 = sub.add_parser("codex-pid", parents=[common], help="Codex session for an id, Goose session id, or name fragment")
    cp2.add_argument("target")
    cp2.set_defaults(fn=cmd_codex_pid)

    cl2 = sub.add_parser("codex-live", parents=[common],
                         help="tail a live Codex rollout without an index")
    cl2.add_argument("target", help="rollout session id, Goose session id (e.g. 20261212_25), or name fragment")
    cl2.add_argument("-n", "--lines", type=positive_int, default=6)
    cl2.add_argument("--width", type=positive_int, default=200)
    cl2.add_argument("--after", type=nonneg_int, default=None, metavar="CURSOR",
                     help="only bytes newer than this rollout offset")
    cl2.add_argument("--json", action="store_true",
                     help="print blocks and the next cursor as JSON")
    cl2.set_defaults(fn=cmd_codex_live)

    ct2 = sub.add_parser("codex-thinking", parents=[common],
                         help="newest Codex thinking blocks from the index")
    ct2.add_argument("-n", "--lines", type=positive_int, default=10)
    ct2.add_argument("--session", default=None, help="restrict to a session id")
    ct2.add_argument("--width", type=positive_int, default=200)
    ct2.set_defaults(fn=cmd_codex_thinking)

    cs2 = sub.add_parser("codex-search", parents=[common],
                         help="keyword search in Codex rollouts (text, thinking, tool)")
    cs2.add_argument("query")
    cs2.add_argument("-l", "--limit", type=positive_int, default=8)
    cs2.add_argument("--kind", action="append", default=None, metavar="K",
                     help="block kind: text (default all) | thinking | tool | all")
    cs2.add_argument("--since", type=int, default=None,
                     help="only blocks after this unix timestamp")
    cs2.add_argument("--per-session", type=positive_int, default=4,
                     help="max hits shown per session (default 4)")
    cs2.set_defaults(fn=cmd_codex_search)

    cr2 = sub.add_parser("codex-recent", parents=[common],
                         help="list indexed Codex sessions with name and model")
    cr2.add_argument("-l", "--limit", type=positive_int, default=10)
    cr2.add_argument("--within", type=int, default=None,
                     help="only rollouts modified in the last N minutes")
    cr2.add_argument("--json", action="store_true",
                     help="print the session list as JSON")
    cr2.set_defaults(fn=cmd_codex_recent)

    a = p.parse_args()
    if not hasattr(a, "budget"):
        a.budget = DEFAULT_BUDGET
    a.fn(a)


if __name__ == "__main__":
    main()
