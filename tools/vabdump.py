"""Sound banks: every VAB header (VH, "pBAV") in the archive with its body (VB) in the next file; each sample
(VAG) decoded to a WAV, to look for speech (battle shouts, announcer).

    python -X utf8 -I tools/vabdump.py [OUTDIR]      default work/audio/vab -> NNNN_vKK.wav + list.tsv

Sample rate: from the first tone that plays the sample: 44100 * 2^((60 - centre note) / 12) with the fine tune,
the usual libsnd convention (pitch played at note 60). Only for listening/recognition: nothing is changed.
"""
import os
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILES = os.path.join(ROOT, "work", "files")
F = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]


def adpcm(d):
    out, s1, s2 = [], 0, 0
    for k in range(0, len(d) - 15, 16):
        b = d[k:k + 16]
        shift, filt = b[0] & 15, min(b[0] >> 4, 4)
        f0, f1 = F[filt]
        for i in range(28):
            n = (b[2 + i // 2] >> ((i & 1) * 4)) & 15
            if n >= 8:
                n -= 16
            v = ((n << 12) >> shift) + ((s1 * f0 + s2 * f1 + 32) >> 6)
            v = max(-32768, min(32767, v))
            out.append(v)
            s2, s1 = s1, v
        if b[1] & 1 and k:
            break
    return out


def bank(n):
    """-> [(vag number, rate, samples)] for the VH in file n and the VB in file n + 1."""
    h = open(os.path.join(FILES, "%04d.bin" % n), "rb").read()
    assert h[:4] == b"pBAV"
    ps, ts, vs = struct.unpack_from("<HHH", h, 0x12)
    tones = 0x20 + 0x800
    sizes_at = tones + ps * 0x200
    sizes = [x << 3 for x in struct.unpack_from("<256H", h, sizes_at)]
    rate = {}
    for p in range(ps):
        for t in range(16):
            o = tones + p * 0x200 + t * 0x20
            centre, shift = h[o + 4], h[o + 5]
            vag = struct.unpack_from("<H", h, o + 0x16)[0]
            if vag and vag not in rate:
                rate[vag] = int(44100 * 2 ** ((60 - centre - shift / 128) / 12))
    body = open(os.path.join(FILES, "%04d.bin" % (n + 1)), "rb").read()
    out, pos = [], sizes[0]
    for v in range(1, vs + 1):
        seg = body[pos:pos + sizes[v]]
        pos += sizes[v]
        out.append((v, rate.get(v, 22050), adpcm(seg)))
    return out


def vh_files():
    return [n for n in range(1118) if os.path.exists(os.path.join(FILES, "%04d.bin" % n)) and
            open(os.path.join(FILES, "%04d.bin" % n), "rb").read(4) == b"pBAV"]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "work", "audio", "vab")
    os.makedirs(out, exist_ok=True)
    rows = []
    for n in vh_files():
        for v, rate, s in bank(n):
            peak = max(map(abs, s)) if s else 0
            name = "%04d_v%02d" % (n, v)
            rows.append((name, rate, round(len(s) / rate, 2), peak))
            if peak < 200 or len(s) / rate < 0.25:
                continue
            with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(struct.pack("<%dh" % len(s), *s))
    with open(os.path.join(out, "list.tsv"), "w", encoding="utf8") as f:
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    print(len(rows), "samples;", sum(1 for r in rows if r[2] >= 0.25 and r[3] >= 200), "written to", out)


if __name__ == "__main__":
    main()
