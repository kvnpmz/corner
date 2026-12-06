"""faststart.py - move the moov box in front of mdat, correctly.

This machine's ffmpeg corrupts a stream when asked for `-movflags +faststart` (a clean
900-frame encode decodes as 20 frames afterwards, and re-muxing a *clean* file with
+faststart corrupts it too - see evidence/faststart-bug.txt).  So the master is encoded
without it and the moov is relocated here instead.

Moving moov in front of mdat shifts every byte of the media data later by delta, so every
sample's chunk offset recorded in the moov's stco (32-bit) or co64 (64-bit) boxes has to be
raised by delta.  That is the whole operation, done exactly:

  1. walk the top-level boxes of the file;
  2. new order: ftyp, moov, mdat (any other box keeps its relative place around them);
  3. delta = byte offset of the first media byte after the move - before the move;
  4. add delta to every entry of every stco/co64 found inside the moov (walking into
     trak/mdia/minf/stbl).

usage: python3 evidence/faststart.py IN.mp4 OUT.mp4
"""
import struct
import sys

CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts", b"udta", b"mvex"}


def boxes(buf, start, end):
    """Yield (type, box_start, header_len, box_end) for the boxes in buf[start:end]."""
    i = start
    while i + 8 <= end:
        size = struct.unpack(">I", buf[i:i + 4])[0]
        typ = bytes(buf[i + 4:i + 8])
        hdr = 8
        if size == 1:                       # 64-bit size
            size = struct.unpack(">Q", buf[i + 8:i + 16])[0]
            hdr = 16
        elif size == 0:                     # to end of file
            size = end - i
        if size < hdr or i + size > end:
            break
        yield typ, i, hdr, i + size
        i += size


def patch_offsets(moov, delta):
    """Add delta to every stco/co64 entry in the moov's sample tables.  In place."""
    hits = 0

    def walk(start, end):
        nonlocal hits
        for typ, bs, hdr, be in boxes(moov, start, end):
            body = bs + hdr
            if typ in CONTAINERS:
                walk(body, be)
            elif typ in (b"stco", b"co64"):
                n = struct.unpack(">I", moov[body + 4:body + 8])[0]
                fmt = ">I" if typ == b"stco" else ">Q"
                w = 4 if typ == b"stco" else 8
                for k in range(n):
                    p = body + 8 + k * w
                    v = struct.unpack(fmt, moov[p:p + w])[0]
                    if typ == b"stco" and v + delta > 0xFFFFFFFF:
                        raise ValueError("stco overflow: need co64")
                    moov[p:p + w] = struct.pack(fmt, v + delta)
                    hits += 1

    walk(0, len(moov))
    return hits


def main():
    src, dst = sys.argv[1], sys.argv[2]
    buf = bytearray(open(src, "rb").read())
    top = list(boxes(buf, 0, len(buf)))
    kinds = [t for t, *_ in top]
    if b"moov" not in kinds or b"mdat" not in kinds:
        raise SystemExit(f"{src}: not an mp4 with moov and mdat (found {kinds})")
    moov = next(b for b in top if b[0] == b"moov")
    mdat = next(b for b in top if b[0] == b"mdat")
    if moov[1] < mdat[1]:
        open(dst, "wb").write(bytes(buf))
        print(f"{src}: moov already before mdat, copied unchanged")
        return

    # the order we want: everything that was before moov, then moov, then mdat, then rest
    before = [b for b in top if b[1] < moov[1] and b[0] != b"mdat"]
    after = [b for b in top if b[1] > mdat[3]]
    order = before + [moov, mdat] + after

    # where the first media byte lands after the move
    new_mdat_body = sum(b[3] - b[1] for b in before) + (moov[3] - moov[1]) + mdat[2]
    old_mdat_body = mdat[1] + mdat[2]
    delta = new_mdat_body - old_mdat_body
    if delta < 0:
        raise SystemExit(f"unexpected negative delta {delta}")

    moov_bytes = bytearray(buf[moov[1]:moov[3]])
    hits = patch_offsets(moov_bytes, delta)

    out = bytearray()
    for b in order:
        if b[0] == b"moov":
            out += moov_bytes
        else:
            out += buf[b[1]:b[3]]
    open(dst, "wb").write(bytes(out))
    print(f"{dst}: moov moved before mdat; delta {delta} bytes; "
          f"{hits} chunk offsets patched; {len(out)} bytes")


if __name__ == "__main__":
    main()
