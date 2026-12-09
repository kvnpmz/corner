#!/usr/bin/env python3
"""Prune image payloads out of a goose session so the conversation fits the
provider's per-request limits.

Two separate limits bite, and they are not the same thing:

  * **bytes** - some providers cap the total base64 payload (31,457,280 B as
    data URLs). This is what killed `20261207_10`.
  * **count** - others cap how many image blocks may appear in one request,
    earlier turns included (deepseek-v4.1-flash-dedicated: 100). This is what
    killed `20261208_7` at 101 images, while only 11.9 MB / 31.4 MB of bytes.

So this script prunes on whichever limit is tighter. Pass --max-images when the
provider's error names a count.

Strategy
--------
Images sit inside `read_image` toolResponse content blocks as base64 blocks.
We never delete messages (that would orphan toolRequest/toolResponse pairs).
Instead each image block is swapped for a text block recording the original
path, byte size, mime type and pixel dimensions, so the model keeps the gist
and can call read_image again if it genuinely needs to look.

The most recent N images are left intact so the live working set stays visible.

  * **pixels** - a third limit, orthogonal to both: some providers reject any
    single PNG/WebP above a flat pixel area regardless of payload size
    (24,000,000 px). This is what killed `20261208_113`: 4.2 MB / 31.4 MB and
    7 images / 100, yet one 4320x7680 sheet at 33.2 Mpx 400s on its own. The
    recent-image window cannot save you here, because the offending image is
    usually the newest one. Oversized images are pruned even when they fall
    inside --keep.

    python3 prune_images.py <session>                     # dry run, both limits
    python3 prune_images.py <session> --max-images 60     # count-limited session
    python3 prune_images.py <session> --keep 6 --apply
"""
import argparse
import base64
import json
import re
import sqlite3
import sys

DB = "/root/.local/share/goose/sessions/sessions.db"
LIMIT = 31_457_280
MAX_PIXELS = 24_000_000
ANNOT = re.compile(
    r"Loaded image from (?P<path>.+?) \((?P<nbytes>\d+) bytes, "
    r"(?P<mime>[^,]+), (?P<dim>\d+x\d+)\)"
)


def image_slots(doc):
    """Yield (content_list, index, image_dict) for every image block in a message."""
    out = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "image" and "data" in node:
                out.append(node)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(doc)
    slots = []
    for item in doc if isinstance(doc, list) else []:
        if not (isinstance(item, dict) and item.get("type") == "toolResponse"):
            continue
        content = ((item.get("toolResult") or {}).get("value") or {}).get("content")
        if not isinstance(content, list):
            continue
        for i, c in enumerate(content):
            if isinstance(c, dict) and c.get("type") == "image" and "data" in c:
                slots.append((content, i))
    return slots


def measured_pixels(img):
    """(w, h) read from the image's own header, or None if unknown.

    The annotation text beside the block is the easy source, but one content
    list can hold several images and the text describes only one of them.
    Decoding the header is authoritative and costs ~32 characters of base64.
    """
    data = img.get("data") or ""
    mime = img.get("mimeType") or ""
    try:
        head = base64.b64decode(data[:256] + "=" * (-len(data[:256]) % 4))
    except Exception:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        chunk = head[12:16]
        if chunk == b"VP8X":
            w = 1 + int.from_bytes(head[24:27], "little")
            h = 1 + int.from_bytes(head[27:30], "little")
            return w, h
        if chunk == b"VP8 ":
            w = int.from_bytes(head[26:28], "little") & 0x3FFF
            h = int.from_bytes(head[28:30], "little") & 0x3FFF
            return w, h
        if chunk == b"VP8L":
            bits = int.from_bytes(head[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return None


def placeholder(content, img, reason="budget"):
    """Text block standing in for a pruned image.

    `reason` is "budget" for the byte/count prune and "pixels" for a single
    image that is over the provider's flat pixel-area cap.
    """
    for item in content:
        if isinstance(item, dict) and item.get("type") == "text":
            m = ANNOT.search(item.get("text") or "")
            if m:
                if reason == "pixels":
                    return (
                        f"[image pruned from context: {m.group('path')} "
                        f"({m.group('nbytes')} bytes, {m.group('mime')}, "
                        f"{m.group('dim')}) is over the provider's "
                        f"{MAX_PIXELS:,}-pixel cap for PNG/WebP. Re-read it "
                        f"downscaled or as JPEG if you need to look at it.]"
                    )
                return (
                    f"[image pruned from context to stay under the provider's "
                    f"per-request image budget: {m.group('path')} "
                    f"({m.group('nbytes')} bytes, {m.group('mime')}, "
                    f"{m.group('dim')}). Call read_image again if you need to "
                    f"look at it.]"
                )
    note = (f"{img.get('mimeType')}, {len(img.get('data') or '')} base64 bytes")
    if reason == "pixels":
        return (
            f"[image pruned from context: over the provider's "
            f"{MAX_PIXELS:,}-pixel cap for PNG/WebP ({note}). Re-read it "
            f"downscaled or as JPEG if you need to look at it.]"
        )
    return (
        f"[image pruned from context to stay under the provider's per-request "
        f"image budget ({note}). Call read_image again if you need to look at "
        f"it.]"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--keep", type=int, default=6,
                    help="keep the N most recent images intact (default 6)")
    ap.add_argument("--budget", type=int, default=LIMIT)
    ap.add_argument("--max-images", type=int, default=None,
                    help="provider's max image blocks per request (e.g. 100). "
                         "Prune down to this count, leaving --keep intact.")
    ap.add_argument("--max-pixels", type=int, default=MAX_PIXELS,
                    help="provider's flat pixel-area cap per PNG/WebP image "
                         "(default 24,000,000). 0 disables the check.")
    ap.add_argument("--db", default=DB, help="database path override")
    ap.add_argument("--apply", action="store_true", help="write the changes")
    args = ap.parse_args()

    con = sqlite3.connect(args.db, timeout=60)
    con.execute("PRAGMA busy_timeout=60000")
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT id, role, created_timestamp, content_json FROM messages "
        "WHERE session_id=? ORDER BY created_timestamp, id",
        (args.session,),
    ).fetchall()

    # ---- inventory -------------------------------------------------------
    parsed = []          # (row, doc, [(content, idx, img)])
    ordered = []         # (ts, msg_id, slot_key) in chronological order
    total = 0
    for r in rows:
        try:
            doc = json.loads(r["content_json"])
        except Exception:
            doc = None
        slots = []
        if doc is not None:
            for ci, (content, i) in enumerate(image_slots(doc)):
                img = content[i]
                slots.append((content, i, img))
                ordered.append((r["created_timestamp"], r["id"], (r["id"], ci)))
                total += len(img["data"])
        parsed.append((r, doc, slots))

    if not ordered:
        print(f"session {args.session}: no images found, nothing to do")
        return 0

    # How many images may survive the prune.
    #   --keep is the floor: the live working set stays visible.
    #   --max-images is the provider's hard count per request.
    # Survivors = the most recent `keep_n` blocks. If the provider's cap is
    # below --keep, the cap wins (a request that 400s shows nobody anything).
    keep_n = max(0, args.keep)
    if args.max_images is not None:
        keep_n = min(args.max_images, len(ordered))
        if args.max_images < args.keep:
            print(f"WARNING: --max-images {args.max_images} is below --keep "
                  f"{args.keep}; keeping {keep_n} (the provider's cap wins)")
    keep_keys = {k for _, _, k in ordered[-keep_n:]} if keep_n > 0 else set()
    keyed = {}
    for r, doc, slots in parsed:
        for ci, (content, i, img) in enumerate(slots):
            keyed[(r["id"], ci)] = img

    # A single image over the flat pixel-area cap 400s the whole request no
    # matter how small the payload is, and it is usually the newest image, so
    # recency must not protect it. Drop those from the survivors first.
    oversize = {}
    if args.max_pixels:
        for k, img in keyed.items():
            dim = measured_pixels(img)
            if dim and dim[0] * dim[1] > args.max_pixels:
                oversize[k] = dim
    keep_keys -= set(oversize)

    keep_bytes = sum(len(keyed[k]["data"]) for k in keep_keys)

    print(f"session           : {args.session}")
    print(f"messages          : {len(rows)}")
    print(f"image blocks      : {len(ordered)}")
    if args.max_images is not None:
        print(f"provider max/img  : {args.max_images}")
        print(f"over count by     : {max(0, len(ordered) - args.max_images)}")
    print(f"image payload     : {total:,} B")
    print(f"provider budget   : {args.budget:,} B")
    print(f"over budget by     : {max(0, total - args.budget):,} B")
    print(f"keeping           : {len(keep_keys)} most recent "
          f"({keep_bytes:,} B, {100*keep_bytes/args.budget:.1f}% of budget)")
    for k, dim in oversize.items():
        print(f"  over {args.max_pixels:,} px : {dim[0]}x{dim[1]} "
              f"({dim[0]*dim[1]:,} px) msg {k[0]}")

    # ---- rewrite ---------------------------------------------------------
    changed = 0
    freed = 0
    for r, doc, slots in parsed:
        pruned = 0
        for ci, (content, i, img) in enumerate(slots):
            if (r["id"], ci) in keep_keys:
                continue
            reason = "pixels" if (r["id"], ci) in oversize else "budget"
            content[i] = {"type": "text",
                          "text": placeholder(content, img, reason)}
            pruned += 1
            freed += len(img["data"])
        if pruned:
            changed += 1
            if args.apply:
                con.execute(
                    "UPDATE messages SET content_json=? WHERE id=?",
                    (json.dumps(doc, separators=(",", ":"), ensure_ascii=False), r["id"]),
                )

    print(f"messages rewritten: {changed}")
    print(f"bytes freed       : {freed:,} B")
    print(f"images left       : {len(keep_keys)}"
          f"  ->  {keep_bytes:,} B of {args.budget:,} B budget")

    if not args.apply:
        print("\nDRY RUN - nothing written (pass --apply)")
        con.close()
        return 0

    con.commit()
    print(f"\nAPPLIED to {args.session}")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
