#!/usr/bin/env python3
"""Audit every session: how much of its context is image data vs plain text.

The point of this split: prune_images.py only rewrites `type:image` blocks.
A session whose bulk is a giant TEXT blob (e.g. base64 pasted in by `cat`, or
a dumped DB) is untouched by it and needs a different fix.
"""
import json
import sqlite3
import sys

DB = "/root/.local/share/goose/sessions/sessions.db"
CC_LIMIT = 31_457_280   # CommandCode: 30 MiB of data-URL images per request

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row

sessions = con.execute(
    "SELECT id, name, session_type, provider_name, updated_at "
    "FROM sessions ORDER BY updated_at DESC"
).fetchall()

rows = []
for s in sessions:
    msgs = con.execute(
        "SELECT content_json FROM messages WHERE session_id=?", (s["id"],)
    ).fetchall()
    img_b = txt_b = other_b = 0
    n_img = 0
    biggest_text = 0

    def walk(n, in_text=False):
        global img_b, txt_b, n_img, biggest_text
        if isinstance(n, dict):
            t = n.get("type")
            if t == "image" and "data" in n:
                img_b += len(n["data"])
                n_img += 1
                return
            if t == "text" and isinstance(n.get("text"), str):
                L = len(n["text"])
                txt_b_holder.append(L)
                if L > biggest_text:
                    biggest_text = L
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)

    for m in msgs:
        raw = m["content_json"]
        txt_b_holder = []
        try:
            walk(json.loads(raw))
        except Exception:
            pass
        txt_b += sum(txt_b_holder)
        other_b += len(raw)

    rows.append({
        "id": s["id"], "name": s["name"], "type": s["session_type"],
        "prov": s["provider_name"], "upd": s["updated_at"],
        "img": img_b, "n_img": n_img, "txt": txt_b,
        "raw": other_b, "big_text": biggest_text,
    })

print(f"{'session':<14} {'type':<10} {'provider':<20} {'imgs':>5} "
      f"{'img MB':>7} {'txt MB':>7} {'raw MB':>7}  {'flags'}")
print("-" * 108)
for r in sorted(rows, key=lambda x: -(x["img"] + x["txt"]))[:22]:
    flags = []
    if r["img"] > CC_LIMIT:
        flags.append("OVER-CC-IMAGE")
    elif r["img"] > CC_LIMIT * 0.8:
        flags.append("near-CC-image")
    if r["big_text"] > 2_000_000:
        flags.append(f"one-text-blob={r['big_text']//1_000_000}MB")
    if r["raw"] > CC_LIMIT and r["img"] < 1_000_000:
        flags.append("bloat-is-not-images")
    print(f"{r['id']:<14} {r['type']:<10} {(r['prov'] or '')[:19]:<20} {r['n_img']:>5} "
          f"{r['img']/1048576:>7.1f} {r['txt']/1048576:>7.1f} {r['raw']/1048576:>7.1f}  "
          f"{','.join(flags)}")
con.close()
