#!/usr/bin/env python3
"""Minimal PNG decoder (RGB/RGBA8, non-interlaced) for read-only review."""
import struct, sys, zlib
from pathlib import Path

def decode(path):
    data = Path(path).read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos, idat, meta = 8, b'', None
    while pos < len(data):
        n = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+n]
        pos += 12 + n
        if typ == b'IHDR':
            w, h, depth, color, comp, filt, inter = struct.unpack('>IIBBBBB', chunk)
            meta = (w, h, depth, color, inter)
        elif typ == b'IDAT':
            idat += chunk
        elif typ == b'IEND':
            break
    w, h, depth, color, inter = meta
    assert depth == 8 and inter == 0 and color in (2, 6), meta
    bpp = 3 if color == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * bpp
    out, prev, p = [], bytearray(stride), 0
    for _ in range(h):
        ft = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        for i in range(stride):
            a = line[i-bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i-bpp] if i >= bpp else 0
            if ft == 1: line[i] = (line[i] + a) & 255
            elif ft == 2: line[i] = (line[i] + b) & 255
            elif ft == 3: line[i] = (line[i] + (a+b)//2) & 255
            elif ft == 4:
                pp = a+b-c
                pa, pb, pc = abs(pp-a), abs(pp-b), abs(pp-c)
                pr = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[i] = (line[i] + pr) & 255
        out.append(bytes(line)); prev = line
    return w, h, bpp, out

if __name__ == '__main__':
    ramp = ' .:-=+*#%@'
    for name in sys.argv[1:]:
        w, h, bpp, rows = decode(name)
        print('==', name, w, h)
        cols, lines = 36, 28
        for ly in range(lines):
            y = min(h-1, ly*h//lines)
            row = rows[y]
            s = ''
            for lx in range(cols):
                x = min(w-1, lx*w//cols)
                r, g, b = row[x*bpp:x*bpp+3]
                lum = (0.2126*r + 0.7152*g + 0.0722*b)/255
                s += ramp[min(9, int(lum*10))]
            print(s)
