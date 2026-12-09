#!/usr/bin/env python3
"""Read-only inventory of image payloads embedded in a goose session."""
import json
import sqlite3
import sys
from collections import Counter

DB = "/root/.local/share/goose/sessions/sessions.db"
SESSION = sys.argv[1] if len(sys.argv) > 1 else "20261207_10"

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute(
    "SELECT id, role, created_timestamp, content_json FROM messages "
    "WHERE session_id=? ORDER BY created_timestamp, id",
    (SESSION,),
).fetchall()

total_rows = len(rows)
msg_bytes = sum(len(r["content_json"]) for r in rows)

images = []          # (msg_id, role, ts, where, mime, datalen, ctx)
per_msg = Counter()
kinds = Counter()


def walk(msg_id, role, ts, node, path, ctx):
    if isinstance(node, dict):
        t = node.get("type")
        if t == "image" and "data" in node:
            images.append({
                "msg_id": msg_id, "role": role, "ts": ts,
                "where": path, "mime": node.get("mimeType"),
                "len": len(node["data"]), "ctx": ctx,
            })
            per_msg[msg_id] += len(node["data"])
            kinds[node.get("mimeType")] += 1
        for k, v in node.items():
            walk(msg_id, role, ts, v, f"{path}.{k}", ctx)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(msg_id, role, ts, v, f"{path}[{i}]", ctx)


for r in rows:
    try:
        doc = json.loads(r["content_json"])
    except Exception:
        continue
    # harvest nearby text so we know which file each image came from
    texts = []
    for item in doc if isinstance(doc, list) else []:
        if isinstance(item, dict):
            if item.get("type") == "text":
                texts.append(item.get("text", ""))
            tr = item.get("toolResult") or {}
            val = tr.get("value") or {}
            for c in val.get("content", []) or []:
                if isinstance(c, dict) and c.get("type") == "text":
                    texts.append(c.get("text", ""))
    ctx = " | ".join(t.strip().splitlines()[0][:110] for t in texts if t.strip())[:180]
    walk(r["id"], r["role"], r["created_timestamp"],
         doc, "$", ctx)

img_total = sum(i["len"] for i in images)
print(f"session        : {SESSION}")
print(f"messages       : {total_rows}")
print(f"content bytes  : {msg_bytes:,}")
print(f"image blocks   : {len(images)}")
print(f"image bytes    : {img_total:,}  (base64 payload only)")
print(f"images as data-URL bytes (approx, +22% hdr): {int(img_total*1.0):,}")
print(f"limit          : 31,457,280")
print(f"over by        : {max(0, img_total-31_457_280):,}")
print(f"mime kinds     : {dict(kinds)}")
print()
print("--- images per message (largest first) ---")
for mid, b in per_msg.most_common():
    row = next(i for i in images if i["msg_id"] == mid)
    ts = row["ts"]
    print(f"  msg {mid:<8} {row['role']:<9} {b:>10,} B  n={sum(1 for i in images if i['msg_id']==mid):<3} ts={ts}  ctx={row['ctx'][:90]}")
print()
print("--- all image blocks in session order ---")
for i in images:
    print(f"  msg {i['msg_id']:<8} {i['role']:<9} {i['len']:>10,} B  {i['mime']:<10} {i['where']}")
    if i["ctx"]:
        print(f"        ctx: {i['ctx'][:120]}")
con.close()
