#!/usr/bin/env python3
"""Build a small FTS5 index over Codex rollout transcripts.

Reads rollout JSONL files under ~/.codex/sessions strictly read-only; never
writes under ~/.codex. Writes ~/.local/share/goose/recall-codex-index.db by
building a temp DB and swapping it in atomically.

Only response_item records are indexed (messages, tool calls/outputs and
reasoning summaries). event_msg duplicates, world_state, token records and
the developer/system plumbing are dropped: they hold megabytes of raw wire
data and duplicate the response_item stream.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sqlite3
import sys
import tempfile
import time

CODEX_DIR = os.path.expanduser("~/.codex")
DEFAULT_DB = os.path.expanduser("~/.local/share/goose/recall-codex-index.db")
SCHEMA_VERSION = "1"

CHUNK = 64 * 1024
HEAD_BYTES = 1024 * 1024
BATCH = 2000
MAX_FILE_BYTES = 600 * 1_000_000

# Index-time clips, matching the Claude/Goose index so snippets from any
# source are comparable. 0 means whole body.
CLIP = {"text": 0, "thinking": 800, "tool": 500, "tool_output": 600}

SCHEMA = """
CREATE VIRTUAL TABLE msg USING fts5(
    body,
    session_id UNINDEXED,
    msg_id UNINDEXED,
    role UNINDEXED,
    kind UNINDEXED,
    ts UNINDEXED,
    tokenize = 'porter unicode61'
);
CREATE TABLE ingest_state(
    path TEXT PRIMARY KEY, dev INTEGER, ino INTEGER, size INTEGER,
    mtime_ns INTEGER, lines INTEGER, offset INTEGER,
    session_id TEXT, skipped INTEGER
);
CREATE TABLE seen(session_id TEXT, msg_id TEXT, PRIMARY KEY(session_id, msg_id));
CREATE TABLE cx_session(
    session_id TEXT PRIMARY KEY, name TEXT, cwd TEXT, model TEXT,
    originator TEXT, transcript TEXT
);
CREATE TABLE build_meta(k TEXT PRIMARY KEY, v TEXT);
"""

ROLLOUT_RE = re.compile(r"^rollout-.*-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.jsonl$")


def clip(s, n):
    s = s.strip()
    if not n or len(s) <= n:
        return s
    return s[: n - 1].rstrip() + "…"


def decode_ts(value):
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


def noise(body):
    stripped = body.lstrip()
    return (
        stripped.startswith("<turn-context>")
        or stripped.startswith("<environment_context>")
        or stripped.startswith("<system-reminder>")
    )


def block_texts(content):
    """Yield text strings from a Codex message content list."""
    if isinstance(content, str):
        yield content
        return
    if not isinstance(content, list):
        return
    for c in content:
        if isinstance(c, dict):
            t = c.get("text")
            if isinstance(t, str):
                yield t


def record_blocks(record, payload):
    """Yield (kind, block_index, body) for indexable response_item blocks."""
    ptype = payload.get("type")
    if ptype == "message":
        role = payload.get("role")
        if role not in ("user", "assistant"):
            return
        for idx, body in enumerate(block_texts(payload.get("content")), 1):
            body = clip(body, CLIP["text"])
            if body and not noise(body):
                yield "text", idx, body, role
    elif ptype == "reasoning":
        # Codex reasoning summaries are usually encrypted blobs; only a
        # minority carry readable summary text. Index those when present.
        bits = []
        for c in payload.get("summary") or []:
            if isinstance(c, dict) and isinstance(c.get("text"), str):
                bits.append(c["text"])
            elif isinstance(c, str):
                bits.append(c)
        body = clip("\n".join(bits), CLIP["thinking"])
        if body:
            yield "thinking", 1, body, "assistant"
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
        body = clip(f"{name} {args}".strip(), CLIP["tool"])
        if body:
            yield "tool", 1, body, "assistant"
    elif ptype in ("custom_tool_call_output", "function_call_output"):
        out = payload.get("output")
        if isinstance(out, str):
            body = clip(out, CLIP["tool_output"])
        else:
            body = clip("\n".join(block_texts(out)), CLIP["tool_output"])
        if body:
            yield "tool", 1, body, "user"


def rollout_paths():
    try:
        return sorted(
            glob.glob(os.path.join(CODEX_DIR, "sessions", "**", "rollout-*.jsonl"), recursive=True)
        )
    except OSError as e:
        print(f"[recall-codex] cannot scan {CODEX_DIR}/sessions: {e}", file=sys.stderr)
        return []


def rollout_sid(path):
    m = ROLLOUT_RE.match(os.path.basename(path))
    return m.group(1) if m else os.path.splitext(os.path.basename(path))[0]


def read_head_meta(path):
    """(cwd, model, originator) from the first lines of a rollout, read-only."""
    cwd = model = originator = ""
    try:
        with open(path, "rb") as f:
            # A new or malformed rollout may not contain a turn_context yet.
            remaining = HEAD_BYTES
            while remaining:
                raw = f.readline(remaining)
                if not raw.endswith(b"\n"):
                    break
                remaining -= len(raw)
                try:
                    rec = json.loads(raw.decode("utf-8", "replace"))
                except (ValueError, UnicodeError):
                    continue
                if not isinstance(rec, dict) or not isinstance(rec.get("payload"), dict):
                    continue
                pl = rec.get("payload") or {}
                if rec.get("type") == "session_meta":
                    cwd = pl.get("cwd") or cwd
                    originator = pl.get("originator") or originator
                if rec.get("type") == "turn_context":
                    model = pl.get("model") or model
                    break
    except OSError:
        pass
    return cwd, model, originator


def load_names():
    """session_id -> thread_name from ~/.codex/session_index.jsonl."""
    names = {}
    path = os.path.join(CODEX_DIR, "session_index.jsonl")
    try:
        with open(path, "rb") as f:
            for raw in f:
                try:
                    rec = json.loads(raw.decode("utf-8", "replace"))
                except (ValueError, UnicodeError):
                    continue
                if (isinstance(rec, dict) and isinstance(rec.get("id"), str)
                        and isinstance(rec.get("thread_name"), str)):
                    names[rec["id"]] = rec["thread_name"]
    except OSError:
        pass
    return names


def rollout_groups():
    """Group copies of a rollout, newest first, for both live and indexed reads."""
    groups = {}
    for path in rollout_paths():
        path = os.path.abspath(path)
        sid = rollout_sid(path)
        try:
            st = os.stat(path)
        except OSError as e:
            print(f"[recall-codex] cannot stat {path}: {e}", file=sys.stderr)
            continue
        groups.setdefault(sid, []).append((path, st))
    for sid, entries in groups.items():
        entries.sort(key=lambda e: (e[1].st_mtime_ns, e[0]), reverse=True)
        yield sid, entries


def canonical_paths(dst):
    """One rollout per logical session; duplicates are marked skipped."""
    names = load_names()
    selected = []
    duplicates = 0
    for sid, entries in rollout_groups():
        path, st = entries[0]
        selected.append((path, st, sid))
        cwd, model, originator = read_head_meta(path)
        dst.execute(
            "INSERT INTO cx_session VALUES (?,?,?,?,?,?)",
            ("cx:" + sid, names.get(sid) or "", cwd, model, originator, path),
        )
        for path, st in entries[1:]:
            duplicates += 1
            dst.execute(
                "INSERT INTO ingest_state VALUES (?,?,?,?,?,?,?,?,?)",
                (path, st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns,
                 0, st.st_size, "cx:" + sid, 1),
            )
    return selected, duplicates


def ingest_path(dst, path, st, sid, state, full):
    """Append complete new lines from the stored byte offset; defer the tail.

    Returns (lines, offset, skipped_count, inserted_count). Nothing is read
    from byte 0 when the file merely grew with the same dev/ino.
    """
    session_id = "cx:" + sid
    reset = (full or state is None or state[0] != st.st_dev or state[1] != st.st_ino
             or st.st_size < state[2] or state[6] != session_id
             or (st.st_size == state[2] and st.st_mtime_ns != state[3]))
    if reset:
        dst.execute("DELETE FROM msg WHERE session_id=?", (session_id,))
        dst.execute("DELETE FROM seen WHERE session_id=?", (session_id,))
        offset, lines, skipped = 0, 0, 0
    else:
        offset, lines, skipped = state[5], state[4], state[7]

    if not reset and (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns) == tuple(state[:4]):
        return lines, offset, skipped, 0

    start = offset
    inserts = []
    added = 0

    def flush():
        nonlocal added
        if not inserts:
            return
        dst.executemany(
            "INSERT INTO msg(body,session_id,msg_id,role,kind,ts) VALUES (?,?,?,?,?,?)",
            inserts,
        )
        added += len(inserts)
        inserts.clear()

    try:
        f = open(path, "rb")
    except OSError as e:
        print(f"[recall-codex] cannot read {path}: {e}", file=sys.stderr)
        return lines, offset, skipped, 0
    with f:
        f.seek(start)
        buf = b""
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            buf += chunk
            cut = buf.rfind(b"\n")
            if cut < 0:
                continue
            complete, buf = buf[: cut + 1], buf[cut + 1:]
            for raw in complete.split(b"\n")[:-1]:
                lines += 1
                line_no = lines
                try:
                    record = json.loads(raw.decode("utf-8", "replace"))
                except (ValueError, UnicodeError):
                    skipped += 1
                    print(f"[recall-codex] skipped corrupt line {line_no} in {path}",
                          file=sys.stderr)
                    offset += len(raw) + 1
                    continue
                if not isinstance(record, dict) or record.get("type") != "response_item":
                    offset += len(raw) + 1
                    continue
                payload = record.get("payload") or {}
                if not isinstance(payload, dict):
                    offset += len(raw) + 1
                    continue
                ts = decode_ts(record.get("timestamp"))
                for kind, block_idx, body, role in record_blocks(record, payload):
                    msg_id = f"L{line_no}:{block_idx}"
                    cur = dst.execute(
                        "INSERT OR IGNORE INTO seen(session_id,msg_id) VALUES (?,?)",
                        (session_id, msg_id),
                    )
                    if cur.rowcount:
                        inserts.append((body, session_id, msg_id, role, kind, ts))
                        if len(inserts) >= BATCH:
                            flush()
                offset += len(raw) + 1
            flush()
    flush()
    return lines, offset, skipped, added


def valid_index(path):
    """True when an existing DB has the current Codex schema and state table."""
    if not os.path.exists(path):
        return False
    try:
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            row = c.execute("SELECT v FROM build_meta WHERE k='schema_version'").fetchone()
            tables = {r[0] for r in c.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            return bool(row and row[0] == SCHEMA_VERSION
                        and {"msg", "seen", "ingest_state", "cx_session"} <= tables)
        finally:
            c.close()
    except sqlite3.Error:
        return False


def copy_index(dst, src):
    """Reuse offsets and blocks only for rollouts still selected at the same path."""
    dst.execute("ATTACH DATABASE ? AS old", (f"file:{src}?mode=ro",))
    dst.execute("""
        INSERT INTO main.ingest_state
        SELECT i.* FROM old.ingest_state i
        JOIN old.cx_session p ON p.session_id=i.session_id AND p.transcript=i.path
        JOIN main.cx_session c ON c.session_id=i.session_id AND c.transcript=i.path
    """)
    dst.execute("""
        INSERT INTO main.msg
        SELECT * FROM old.msg WHERE session_id IN (
            SELECT c.session_id FROM main.cx_session c
            JOIN old.cx_session p USING(session_id, transcript)
        ) ORDER BY rowid
    """)
    dst.execute("INSERT INTO main.seen SELECT session_id,msg_id FROM main.msg")
    dst.commit()
    dst.execute("DETACH DATABASE old")


def main():
    ap = argparse.ArgumentParser(description="build the Codex ACP recall index")
    ap.add_argument("--full", action="store_true", help="ignore previous state and rebuild")
    ap.add_argument("--db", default=DEFAULT_DB, help="destination index path")
    a = ap.parse_args()

    dst_path = os.path.abspath(a.db)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    reuse = not a.full and valid_index(dst_path)

    with tempfile.TemporaryDirectory(prefix=".recall-codex-", dir=os.path.dirname(dst_path)) as work:
        build_index(os.path.join(work, "index.db"), dst_path, reuse)


def build_index(tmp, dst_path, reuse):
    dst = sqlite3.connect(tmp, uri=True)
    dst.execute("PRAGMA journal_mode=WAL")
    dst.execute("PRAGMA synchronous=OFF")
    dst.executescript(SCHEMA)
    entries, duplicates = canonical_paths(dst)
    if reuse:
        copy_index(dst, dst_path)

    t0 = time.time()
    inserts = 0
    for path, st, sid in entries:
        if st.st_size > MAX_FILE_BYTES:
            print(f"[recall-codex] warning: {path} is {st.st_size/1e6:.0f} MB", file=sys.stderr)
        state = dst.execute(
            "SELECT dev,ino,size,mtime_ns,lines,offset,session_id,skipped "
            "FROM ingest_state WHERE path=?", (path,),
        ).fetchone()
        lines, offset, skipped, added = ingest_path(dst, path, st, sid, state, not reuse)
        dst.execute(
            "INSERT OR REPLACE INTO ingest_state VALUES (?,?,?,?,?,?,?,?,?)",
            (path, st.st_dev, st.st_ino, max(st.st_size, offset), st.st_mtime_ns,
             lines, offset, "cx:" + sid, skipped),
        )
        inserts += added

    dst.execute("INSERT OR REPLACE INTO build_meta VALUES ('schema_version',?)", (SCHEMA_VERSION,))
    dst.execute("INSERT OR REPLACE INTO build_meta VALUES ('blocks',?)",
                (str(dst.execute("SELECT count(*) FROM msg").fetchone()[0]),))
    dst.execute("INSERT OR REPLACE INTO build_meta VALUES ('files',?)", (str(len(entries)),))
    dst.execute("INSERT OR REPLACE INTO build_meta VALUES ('skipped',?)", (str(duplicates),))
    dst.execute("INSERT OR REPLACE INTO build_meta VALUES ('built_at',?)",
                (time.strftime("%Y-%m-%d %H:%M:%S"),))
    dst.commit()
    dst.execute("INSERT INTO msg(msg) VALUES('optimize')")
    dst.commit()
    dst.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    dst.close()
    os.chmod(tmp, 0o600)
    os.replace(tmp, dst_path)
    size = os.path.getsize(dst_path) / 1e6
    print(f"done: {inserts:,} new blocks, {duplicates} duplicate paths, "
          f"{len(entries)} rollouts in {time.time()-t0:.1f}s -> {dst_path} ({size:.1f} MB)")


if __name__ == "__main__":
    main()
