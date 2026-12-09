#!/usr/bin/env python3
"""Build a small FTS5 index over goose session text.

Reads sessions.db strictly read-only. Never writes to it.
Writes ~/.local/share/goose/recall-index.db

Indexes every block type the agent can see: prose ("text"), reasoning
("thinking"), and tool activity ("toolRequest" / "toolResponse"). Blocks
goose marks agentVisible=false are skipped (they are duplicate plumbing).
Long payloads are clipped so a single tool dump cannot bloat the index.
"""
import json
import glob
import os
import sqlite3
import sys
import time

SRC = os.path.expanduser("~/.local/share/goose/sessions/sessions.db")
DST = os.path.expanduser("~/.local/share/goose/recall-index.db")
BATCH = 2000

# Clip per kind. Tool responses can be megabytes (a whole file on stdout);
# the index only needs enough to make the call findable and identifiable.
CLIP = {
    "text": 0,      # prose is indexed whole: it is what people search for
    "thinking": 800,
    "toolRequest": 500,
    "toolResponse": 600,
}

KIND = {
    "text": "text",
    "thinking": "thinking",
    "toolRequest": "tool",
    "toolResponse": "tool",
}


def clip(s, n):
    s = s.strip()
    if not n or len(s) <= n:
        return s
    return s[: n - 1].rstrip() + "\u2026"


def _flatten(v, out, depth=0):
    """Collect every string leaf, so structuredContent is still searchable."""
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


def render_tool_request(b):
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
    return clip(f"{name} {argt}".strip(), CLIP["toolRequest"])


def render_tool_response(b):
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
    return clip(f"{status} {body}".strip(), CLIP["toolResponse"])


def extract(content_json, metadata_json):
    """Return list of (kind, body) pairs worth indexing."""
    try:
        md = json.loads(metadata_json) if metadata_json else {}
    except Exception:
        md = {}
    if isinstance(md, dict) and md.get("agentVisible") is False:
        return []
    try:
        blocks = json.loads(content_json)
    except Exception:
        return []
    if not isinstance(blocks, list):
        return []
    out = []
    for b in blocks:
        if not isinstance(b, dict):
            continue
        bt = b.get("type")
        kind = KIND.get(bt)
        if kind is None:
            continue
        if bt == "text":
            body = b.get("text")
            if not isinstance(body, str):
                continue
            body = clip(body, CLIP["text"])
            if body.lstrip().startswith("<turn-context>"):
                continue
        elif bt == "thinking":
            body = b.get("thinking")
            if not isinstance(body, str):
                continue
            body = clip(body, CLIP["thinking"])
        elif bt == "toolRequest":
            body = render_tool_request(b)
        else:
            body = render_tool_response(b)
        if not body or not body.strip():
            continue
        out.append((kind, body))
    return out


def main():
    if not os.path.exists(SRC):
        sys.exit(f"no source db at {SRC}")

    tmp = f"{DST}.building.{os.getpid()}"
    for suffix in ("", "-wal", "-shm"):
        p = tmp + suffix
        if os.path.exists(p):
            os.remove(p)
    # Clean up only *stale* temp files from a crashed run. Never touch a
    # sibling build that is running right now: deleting its temp DB mid-write
    # is what produces "disk I/O error".
    cutoff = time.time() - 600
    for stale in glob.glob(f"{DST}.building*"):
        try:
            if os.path.getmtime(stale) < cutoff:
                os.remove(stale)
        except OSError:
            pass

    dst = sqlite3.connect(tmp)
    dst.execute("PRAGMA journal_mode=WAL")
    dst.execute("PRAGMA synchronous=OFF")
    dst.execute("""
        CREATE VIRTUAL TABLE msg USING fts5(
            body,
            session_id UNINDEXED,
            msg_id UNINDEXED,
            role UNINDEXED,
            kind UNINDEXED,
            ts UNINDEXED,
            tokenize = 'porter unicode61'
        )
    """)
    meta = dst.execute("CREATE TABLE build_meta(k TEXT PRIMARY KEY, v TEXT)")

    src = sqlite3.connect(f"file:{SRC}?mode=ro", uri=True)
    src.execute("PRAGMA query_only=1")

    total = src.execute("SELECT count(*) FROM messages").fetchone()[0]
    print(f"source rows: {total:,}", flush=True)

    t0 = time.time()
    rows = []
    kept = 0
    seen = 0
    max_id = 0

    cur = src.execute(
        "SELECT id, session_id, role, content_json, metadata_json, "
        "       COALESCE(created_timestamp, 0) "
        "FROM messages ORDER BY id"
    )
    for row_id, sid, role, cj, mj, ts in cur:
        seen += 1
        max_id = row_id
        for kind, text in extract(cj, mj):
            rows.append((text, sid, str(row_id), role or "", kind, ts))
            kept += 1
        if len(rows) >= BATCH:
            dst.executemany(
                "INSERT INTO msg(body,session_id,msg_id,role,kind,ts) VALUES (?,?,?,?,?,?)",
                rows,
            )
            rows.clear()
            if seen % 20000 < BATCH:
                el = time.time() - t0
                print(f"  {seen:,}/{total:,} rows, {kept:,} blocks, {el:.0f}s", flush=True)
    if rows:
        dst.executemany(
            "INSERT INTO msg(body,session_id,msg_id,role,kind,ts) VALUES (?,?,?,?,?,?)", rows
        )

    dst.commit()
    dst.execute("INSERT INTO build_meta VALUES ('source_rows', ?)", (str(total),))
    dst.execute("INSERT INTO build_meta VALUES ('blocks', ?)", (str(kept),))
    dst.execute("INSERT INTO build_meta VALUES ('built_at', ?)", (time.strftime("%Y-%m-%d %H:%M:%S"),))
    dst.execute("INSERT INTO build_meta VALUES ('max_msg_id', ?)", (str(max_id),))
    dst.commit()
    dst.execute("INSERT INTO msg(msg) VALUES('optimize')")
    dst.commit()
    # Fold the WAL into the main file and drop the journal, so nothing is
    # left to replay on next open and no sidecars survive the swap.
    dst.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    dst.close()

    os.replace(tmp, DST)
    for suffix in ("-wal", "-shm"):
        p = tmp + suffix
        if os.path.exists(p):
            os.remove(p)
    el = time.time() - t0
    size = os.path.getsize(DST) / 1e6
    print(f"done: {kept:,} blocks from {total:,} rows in {el:.0f}s -> {DST} ({size:.1f} MB)")


if __name__ == "__main__":
    main()
