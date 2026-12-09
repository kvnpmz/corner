#!/usr/bin/env python3
"""Build a small FTS5 index over Claude Code transcripts.

Reads transcript JSONL files and session metadata strictly read-only; never
writes under ~/.claude. Writes ~/.local/share/goose/recall-claude-index.db by
building a temp DB and swapping it in atomically.

Only assistant/user records are indexed. Plumbing records (api-request-blob in
particular) are dropped: they hold megabytes of raw wire data.
"""
import argparse
import datetime
import glob
import json
import os
import sqlite3
import sys
import time

PROJECTS = os.path.expanduser("~/.claude/projects")
SESSIONS = os.path.expanduser("~/.claude/sessions")
DEFAULT_DB = os.path.expanduser("~/.local/share/goose/recall-claude-index.db")
SCHEMA_VERSION = "1"

CHUNK = 64 * 1024
BATCH = 2000
MAX_FILE_BYTES = 600 * 1_000_000
ALLOWED_RECORDS = ("assistant", "user")

# Index-time clips, matching the Goose index so snippets from either source
# are comparable. 0 means whole body.
CLIP = {"text": 0, "thinking": 800, "tool": 500, "tool_result": 600}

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
CREATE TABLE cc_session(
    session_id TEXT PRIMARY KEY, pid INTEGER, name TEXT, cwd TEXT,
    status TEXT, waiting_for TEXT, transcript TEXT
);
CREATE TABLE build_meta(k TEXT PRIMARY KEY, v TEXT);
"""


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
    return stripped.startswith("<turn-context>") or stripped.startswith("<system-reminder>")


def tool_text(value):
    """Flatten a tool_result content field or a plain-string user message."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        bits = []
        for c in value:
            if isinstance(c, dict):
                t = c.get("text")
                if isinstance(t, str) and t.strip():
                    bits.append(t)
        return "\n".join(bits)
    return ""


def record_blocks(record):
    """Yield (kind, block_index, body) for indexable blocks in one record."""
    rtype = record.get("type")
    if rtype not in ALLOWED_RECORDS:
        return
    message = record.get("message") if isinstance(record.get("message"), dict) else {}
    content = message.get("content")
    if isinstance(content, str):
        if rtype == "user":
            body = clip(tool_text(content), CLIP["tool_result"])
            if body and not noise(body):
                yield "tool", 1, body
        else:
            body = clip(content, CLIP["text"])
            if body and not noise(body):
                yield "text", 1, body
        return
    if not isinstance(content, list):
        return
    for idx, b in enumerate(content, 1):
        if not isinstance(b, dict):
            continue
        bt = b.get("type")
        if bt == "text":
            body = b.get("text")
            if not isinstance(body, str):
                continue
            kind, body = "text", clip(body, CLIP["text"])
        elif bt == "thinking":
            body = b.get("thinking")
            if not isinstance(body, str):
                continue
            kind, body = "thinking", clip(body, CLIP["thinking"])
        elif bt == "tool_use":
            name = b.get("name") or ""
            try:
                args = json.dumps(b.get("input"), ensure_ascii=False)
            except (TypeError, ValueError):
                args = str(b.get("input"))
            kind = "tool"
            body = clip(f"{name} {args}".strip(), CLIP["tool"])
        elif bt == "tool_result":
            kind = "tool"
            body = clip(tool_text(b.get("content")), CLIP["tool_result"])
        else:
            continue
        if not body or noise(body):
            continue
        yield kind, idx, body


def load_sessions(dst):
    """Populate cc_session and return path->sessionId, sessionId->transcript maps."""
    by_path, transcript_for = {}, {}
    try:
        files = glob.glob(os.path.join(SESSIONS, "*.json"))
    except OSError as e:
        print(f"[recall-claude] cannot read {SESSIONS}: {e}", file=sys.stderr)
        return by_path, transcript_for
    for path in sorted(files):
        try:
            with open(path, "rb") as f:
                meta = json.load(f)
        except (OSError, ValueError) as e:
            print(f"[recall-claude] cannot read {path}: {e}", file=sys.stderr)
            continue
        if not isinstance(meta, dict):
            continue
        sid = meta.get("sessionId")
        if not isinstance(sid, str) or not sid:
            continue
        try:
            pid = int(meta.get("pid") or os.path.splitext(os.path.basename(path))[0])
        except (TypeError, ValueError):
            pid = 0
        cwd = meta.get("cwd") or ""
        transcript = os.path.join(PROJECTS, cwd.replace("/", "-"), sid + ".jsonl")
        if not os.path.exists(transcript):
            try:
                alts = glob.glob(os.path.join(PROJECTS, "*", sid + ".jsonl"))
            except OSError:
                alts = []
            if alts:
                transcript = max(alts, key=lambda p: os.path.getmtime(p))
        dst.execute(
            "INSERT OR REPLACE INTO cc_session VALUES (?,?,?,?,?,?,?)",
            ("cc:" + sid, pid, meta.get("name") or "", cwd,
             meta.get("status") or "", meta.get("waitingFor") or "", transcript),
        )
        by_path[os.path.abspath(transcript)] = sid
        transcript_for[sid] = os.path.abspath(transcript)
    return by_path, transcript_for


def canonical_paths(dst):
    """One transcript per logical session; duplicate paths are marked skipped."""
    try:
        paths = sorted(glob.glob(os.path.join(PROJECTS, "*", "*.jsonl")))
    except OSError as e:
        print(f"[recall-claude] cannot read {PROJECTS}: {e}", file=sys.stderr)
        return [], 0
    by_path, transcript_for = load_sessions(dst)
    groups = {}
    for path in paths:
        path = os.path.abspath(path)
        sid = by_path.get(path) or os.path.splitext(os.path.basename(path))[0]
        try:
            st = os.stat(path)
        except OSError as e:
            print(f"[recall-claude] cannot stat {path}: {e}", file=sys.stderr)
            continue
        groups.setdefault(sid, []).append((path, st))

    selected = []
    duplicates = 0
    for sid, entries in groups.items():
        preferred = transcript_for.get(sid)
        choice = next((e for e in entries if e[0] == preferred), None)
        if choice is None:
            choice = max(entries, key=lambda e: e[1].st_mtime_ns)
        for path, st in entries:
            if (path, st) == choice:
                selected.append((path, st, sid))
            else:
                duplicates += 1
                try:
                    dst.execute(
                        "INSERT OR REPLACE INTO ingest_state VALUES (?,?,?,?,?,?,?,?,?)",
                        (path, st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns,
                         0, st.st_size, "cc:" + sid, 1),
                    )
                except sqlite3.Error:
                    pass
    return selected, duplicates


def ingest_path(dst, path, st, sid, state, full):
    """Append complete new lines from the stored byte offset; defer the tail.

    Returns (lines, offset, skipped_count, inserted_count). Nothing is read
    from byte 0 when the file merely grew with the same dev/ino.
    """
    session_id = "cc:" + sid
    reset = (full or state is None or state[0] != st.st_dev or state[1] != st.st_ino
             or st.st_size < state[2] or state[6] != session_id)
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
        print(f"[recall-claude] cannot read {path}: {e}", file=sys.stderr)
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
            complete, buf = buf[: cut + 1], buf[cut + 1 :]
            for raw in complete.split(b"\n")[:-1]:
                lines += 1
                line_no = lines
                try:
                    record = json.loads(raw.decode("utf-8", "replace"))
                except (ValueError, UnicodeError):
                    skipped += 1
                    print(f"[recall-claude] skipped corrupt line {line_no} in {path}",
                          file=sys.stderr)
                    offset += len(raw) + 1
                    continue
                if not isinstance(record, dict):
                    offset += len(raw) + 1
                    continue
                rtype = record.get("type")
                role = "assistant" if rtype == "assistant" else "user"
                ts = decode_ts(record.get("timestamp"))
                rec_sid = record.get("sessionId") if isinstance(record.get("sessionId"), str) else sid
                rec_session = "cc:" + rec_sid
                for kind, block_idx, body in record_blocks(record):
                    msg_id = f"L{line_no}:{block_idx}"
                    cur = dst.execute(
                        "INSERT OR IGNORE INTO seen(session_id,msg_id) VALUES (?,?)",
                        (rec_session, msg_id),
                    )
                    if cur.rowcount:
                        inserts.append((body, rec_session, msg_id, role, kind, ts))
                        if len(inserts) >= BATCH:
                            flush()
                offset += len(raw) + 1
            flush()
    flush()
    return lines, offset, skipped, added


def valid_index(path):
    """True when an existing DB has the current Claude schema and state table."""
    if not os.path.exists(path):
        return False
    try:
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            row = c.execute("SELECT v FROM build_meta WHERE k='schema_version'").fetchone()
            tables = {r[0] for r in c.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            return bool(row and row[0] == SCHEMA_VERSION and "ingest_state" in tables)
        finally:
            c.close()
    except sqlite3.Error:
        return False


def copy_index(dst, src):
    """Carry forward an incremental index into the temp DB being built."""
    old = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    old.row_factory = None
    try:
        for table, cols in (
            ("msg", "body,session_id,msg_id,role,kind,ts"),
            ("ingest_state", "path,dev,ino,size,mtime_ns,lines,offset,session_id,skipped"),
            ("seen", "session_id,msg_id"),
            ("cc_session", "session_id,pid,name,cwd,status,waiting_for,transcript"),
        ):
            cur = old.execute(f"SELECT {cols} FROM {table}")
            marks = ",".join("?" * len(cols.split(",")))
            while True:
                rows = cur.fetchmany(BATCH)
                if not rows:
                    break
                dst.executemany(f"INSERT OR IGNORE INTO {table}({cols}) VALUES ({marks})", rows)
    finally:
        old.close()


def main():
    ap = argparse.ArgumentParser(description="build the Claude Code recall index")
    ap.add_argument("--full", action="store_true", help="ignore previous state and rebuild")
    ap.add_argument("--db", default=DEFAULT_DB, help="destination index path")
    a = ap.parse_args()

    dst_path = os.path.abspath(a.db)
    reuse = not a.full and valid_index(dst_path)

    tmp = f"{dst_path}.building.{os.getpid()}"
    for suffix in ("", "-wal", "-shm"):
        p = tmp + suffix
        if os.path.exists(p):
            os.remove(p)
    cutoff = time.time() - 600
    for stale in glob.glob(f"{dst_path}.building*"):
        try:
            if os.path.getmtime(stale) < cutoff:
                os.remove(stale)
        except OSError:
            pass

    dst = sqlite3.connect(tmp, uri=True)
    dst.execute("PRAGMA journal_mode=WAL")
    dst.execute("PRAGMA synchronous=OFF")
    dst.executescript(SCHEMA)
    if reuse:
        copy_index(dst, dst_path)

    paths = canonical_paths(dst)
    if not reuse:
        dst.execute("DELETE FROM msg")
        dst.execute("DELETE FROM seen")
        dst.execute("DELETE FROM ingest_state")
        paths = canonical_paths(dst)

    entries, duplicates = paths
    t0 = time.time()
    inserts = 0
    for path, st, sid in entries:
        if st.st_size > MAX_FILE_BYTES:
            print(f"[recall-claude] warning: {path} is {st.st_size/1e6:.0f} MB", file=sys.stderr)
        state = dst.execute(
            "SELECT dev,ino,size,mtime_ns,lines,offset,session_id,skipped "
            "FROM ingest_state WHERE path=?", (path,),
        ).fetchone()
        lines, offset, skipped, added = ingest_path(dst, path, st, sid, state, a.full or not reuse)
        inserted = added
        dst.execute(
            "INSERT OR REPLACE INTO ingest_state VALUES (?,?,?,?,?,?,?,?,?)",
            (path, st.st_dev, st.st_ino, max(st.st_size, offset), st.st_mtime_ns,
             lines, offset, "cc:" + sid, skipped),
        )
        inserts += inserted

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
    os.replace(tmp, dst_path)
    for suffix in ("-wal", "-shm"):
        p = tmp + suffix
        if os.path.exists(p):
            os.remove(p)
    size = os.path.getsize(dst_path) / 1e6
    print(f"done: {inserts:,} new blocks, {duplicates} duplicate paths, "
          f"{len(entries)} transcripts in {time.time()-t0:.1f}s -> {dst_path} ({size:.1f} MB)")


if __name__ == "__main__":
    main()
