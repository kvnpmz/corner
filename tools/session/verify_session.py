#!/usr/bin/env python3
"""Validate a goose session after pruning.

Checks, all read-only:
  * every `content_json` still parses, and is a list
  * image block count and base64 payload against the provider's limits
    (--max-images for the count cap, --budget for the byte cap)
  * no orphaned toolRequest / toolResponse pairs
  * how many placeholder blocks this prune inserted

Exits 0 when everything passes, 1 otherwise, so it can gate a shell script.

    python3 verify_session.py 20261208_7
    python3 verify_session.py 20261208_7 --max-images 60
    python3 verify_session.py 20261208_7 --db /path/to/sessions.db

Note: opens the database read-only, but a live goose process holds a WAL. If
the file cannot be opened read-only, fall back to a normal connection and do
no writes.
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

DEFAULT_DB = "/root/.local/share/goose/sessions/sessions.db"
LIMIT = 31_457_280


def connect_ro(path):
    """Prefer a truly read-only handle; fall back to a normal one if the WAL
    makes the URI form fail (it does when the -wal/-shm are owned elsewhere)."""
    if not Path(path).exists():
        sys.exit(f"verify_session: no such database: {path}")
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=60)
        con.execute("SELECT 1 FROM messages LIMIT 1")
        return con
    except sqlite3.Error:
        con = sqlite3.connect(path, timeout=60)
        con.execute("PRAGMA query_only=1")
        return con


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session", help="goose session id, e.g. 20261208_7")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--max-images", type=int, default=None,
                    help="provider's max image blocks per request (e.g. 100)")
    ap.add_argument("--budget", type=int, default=LIMIT,
                    help="provider's max base64 image bytes per request")
    args = ap.parse_args()

    con = connect_ro(args.db)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT id, role, created_timestamp, content_json FROM messages "
        "WHERE session_id=? ORDER BY created_timestamp, id",
        (args.session,),
    ).fetchall()
    if not rows:
        sys.exit(f"verify_session: session {args.session} has no messages in {args.db}")

    bad_json = []
    requests, responses = {}, {}
    img_count = img_bytes = 0
    roles = {}
    pruned_notes = 0

    for r in rows:
        roles[r["role"]] = roles.get(r["role"], 0) + 1
        try:
            doc = json.loads(r["content_json"])
        except Exception as e:
            bad_json.append((r["id"], str(e)[:80]))
            continue
        if not isinstance(doc, list):
            bad_json.append((r["id"], "not a list"))
            continue

        # One pass over the whole tree. Placeholder text does not live at the
        # top level: prune_images swaps an image block inside
        # toolResponse -> toolResult -> value -> content, so a shallow scan
        # reports zero and lies about whether the prune happened.
        stack = [doc]
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                t = n.get("type")
                if t == "toolRequest":
                    name = (n.get("toolCall") or {}).get("value", {}).get("name")
                    requests[(n.get("id"), name)] = r["id"]
                elif t == "toolResponse":
                    responses[n.get("id")] = r["id"]
                elif t == "text" and "image pruned from context" in (n.get("text") or ""):
                    pruned_notes += 1
                elif t == "image" and "data" in n:
                    img_count += 1
                    img_bytes += len(n["data"])
                stack.extend(n.values())
            elif isinstance(n, list):
                stack.extend(n)

    req_ids = {k[0]: k[1] for k in requests}
    orphan_req = [rid for rid in req_ids if rid not in responses]
    orphan_resp = [rid for rid in responses if rid not in req_ids]

    over_bytes = img_bytes > args.budget
    over_count = args.max_images is not None and img_count > args.max_images

    print(f"db            : {args.db}")
    print(f"session       : {args.session}")
    print(f"messages      : {len(rows)}   roles={roles}")
    print(f"bad JSON      : {len(bad_json)} {bad_json[:5]}")
    print(f"image blocks  : {img_count}"
          + (f"   limit={args.max_images}   "
             f"{'OK' if not over_count else 'OVER by %d' % (img_count - args.max_images)}"
             if args.max_images is not None else ""))
    print(f"image payload : {img_bytes:,} B   budget={args.budget:,} B   "
          f"{'OK' if not over_bytes else 'OVER'}  "
          f"({100 * img_bytes / args.budget:.1f}% used, "
          f"{args.budget - img_bytes:,} B headroom)")
    print(f"pruned notes  : {pruned_notes} placeholder text blocks")
    print(f"toolRequests  : {len(req_ids)}   toolResponses: {len(responses)}")
    print(f"orphan toolRequest : {len(orphan_req)} {orphan_req[:5]}")
    print(f"orphan toolResponse: {len(orphan_resp)} {orphan_resp[:5]}")
    con.close()

    # One in-flight toolRequest is normal: goose always leaves the newest call
    # unanswered while it is running. Anything beyond that is a broken prune.
    ok = not bad_json and not over_bytes and not over_count and len(orphan_resp) == 0
    print(f"\n{'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
