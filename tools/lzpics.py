"""Compressed picture packs (archive files 768 on: cutscene pictures etc.).

Pack: a header of u32 triplets (offset, unpacked size, packed size), the first offset = header size, unused
triplets 0; each entry is LZSS: flag byte read from bit 0 up, 1 = literal byte, 0 = 2 bytes
b0 | (b1 & 0xF0) << 4 = position in a 4096-byte ring (starts zeroed, writing from 0xFEE), length (b1 & 15) + 3.
Unpacked entries are TIM pictures.

    python -X utf8 tools/lzpics.py survey [OUTDIR]     every pack -> contact sheets + index.json (work/lzpics)
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILES = os.path.join(ROOT, "work", "files")


def unlz(src, outlen):
    out = bytearray()
    ring = bytearray(4096)
    r = 0xFEE
    i = 0
    n = len(src)
    while len(out) < outlen and i < n:
        f = src[i]
        i += 1
        for b in range(8):
            if len(out) >= outlen or i >= n:
                break
            if f >> b & 1:
                c = src[i]
                i += 1
                out.append(c)
                ring[r] = c
                r = (r + 1) & 4095
            else:
                a, bb = src[i], src[i + 1]
                i += 2
                off = a | (bb & 0xF0) << 4
                for k in range((bb & 15) + 3):
                    c = ring[(off + k) & 4095]
                    out.append(c)
                    ring[r] = c
                    r = (r + 1) & 4095
    return bytes(out)


def pack_entries(d):
    """-> [(offset, unpacked, packed)] if d looks like a pack, else None."""
    if len(d) < 12:
        return None
    h = struct.unpack_from("<I", d, 0)[0]
    if h < 12 or h % 12 or h > 0x1000 or h > len(d):
        return None
    ents = []
    for k in range(0, h, 12):
        o, u, p = struct.unpack_from("<3I", d, k)
        if o == 0 and u == 0 and p == 0:
            continue
        if o < h or o + p > len(d) or p == 0 or u < p // 2 or u > 4 << 20:
            return None
        ents.append((o, u, p))
    return ents or None


def tim_rgb(b):
    """-> (rgb array, info) of a TIM, or (None, reason)."""
    import numpy as np
    if len(b) < 20 or struct.unpack_from("<I", b, 0)[0] != 0x10:
        return None, "not TIM"
    flags = struct.unpack_from("<I", b, 4)[0]
    o, pal = 8, None
    if flags & 8:
        L = struct.unpack_from("<I", b, o)[0]
        cw, ch = struct.unpack_from("<HH", b, o + 8)
        pal = np.frombuffer(b, "<u2", cw * ch, o + 12)
        o += L
    L, x, y, w, h = struct.unpack_from("<I4H", b, o)
    bpp = flags & 3
    raw = np.frombuffer(b, np.uint8, w * 2 * h, o + 12).reshape(h, w * 2)
    if bpp == 0:
        px = np.stack([raw & 15, raw >> 4], 2).reshape(h, w * 4)
        c = pal[:16][px]
    elif bpp == 1:
        c = pal[:256][raw]
    else:
        c = np.frombuffer(b, "<u2", w * h, o + 12).reshape(h, w)
    rgb = np.stack([(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3], 2).astype(np.uint8)
    return rgb, {"vram": [x, y], "bpp": [4, 8, 16][bpp], "w": rgb.shape[1], "h": rgb.shape[0]}


def survey(out):
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    index = []
    for n in range(1118):
        p = os.path.join(FILES, "%04d.bin" % n)
        if not os.path.exists(p):
            continue
        d = open(p, "rb").read()
        ents = pack_entries(d)
        if not ents:
            continue
        for k, (o, u, pk) in enumerate(ents):
            try:
                b = unlz(d[o:o + pk], u)
                rgb, info = tim_rgb(b) if len(b) == u else (None, "bad unpack")
            except (IndexError, ValueError):
                rgb, info = None, "bad unpack"
            if rgb is None:
                index.append({"file": n, "entry": k, "kind": info, "size": u})
                continue
            name = "%04d_%02d.png" % (n, k)
            Image.fromarray(rgb).save(os.path.join(out, name))
            index.append(dict(file=n, entry=k, png=name, **info))
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=0)
    pics = [e for e in index if "png" in e]
    print(len({e["file"] for e in index}), "packs,", len(index), "entries,", len(pics), "pictures")
    return index


if __name__ == "__main__":
    if sys.argv[1:2] == ["survey"]:
        survey(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "work", "lzpics"))


def lz(data):
    """LZSS-pack data for unlz (greedy longest match in the 4096-byte ring, lengths 3-18)."""
    n = len(data)
    # the ring starts zeroed with writing at 0xFEE: pretend 0xFEE zero bytes precede the data
    buf = bytes(0xFEE) + data
    base = 0xFEE
    heads = {}
    out = bytearray()
    i = 0
    while i < n:
        flagpos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if i >= n:
                break
            p = base + i
            best, bpos = 0, 0
            key = buf[p:p + 3]
            if len(key) == 3:
                for q in reversed(heads.get(key, ())):
                    if p - q > 4096 - 18:
                        break
                    m = 3
                    lim = min(18, n - i)
                    while m < lim and buf[q + m] == buf[p + m]:
                        m += 1
                    if m > best:
                        best, bpos = m, q
                        if m == 18:
                            break
                if best < 3 and p - 0xFEE < 3:
                    pass
            if best >= 3:
                off = bpos & 4095
                out += bytes((off & 255, (off >> 4) & 0xF0 | (best - 3)))
                step = best
            else:
                flags |= 1 << bit
                out.append(data[i])
                step = 1
            for k in range(step):
                kk = buf[p + k:p + k + 3]
                if len(kk) == 3:
                    heads.setdefault(kk, []).append(p + k)
            i += step
        out[flagpos] = flags
    return bytes(out)


def repack(d, new):
    """Pack file d with entries replaced: new = {entry index: unpacked bytes}. Returns the new file."""
    ents = pack_entries(d)
    h = struct.unpack_from("<I", d, 0)[0]
    blobs = []
    for k, (o, u, p) in enumerate(ents):
        if k in new:
            assert len(new[k]) == u, "entry %d: size changed" % k
            blobs.append((u, lz(new[k])))
        else:
            blobs.append((u, d[o:o + p]))
    out = bytearray(d[:h])
    pos = h
    body = bytearray()
    for k, (u, b) in enumerate(blobs):
        struct.pack_into("<3I", out, 12 * k, pos + len(body), u, len(b))
        body += b + bytes(-len(b) % 4)
    out += body
    out += bytes(-len(out) % 2048)
    return bytes(out)
