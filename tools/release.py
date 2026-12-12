"""Release: build the translated disc, make an xdelta (VCDIFF) patch against the Redump dump, check it by applying
it to the original, and write work/release/.

  python -X utf8 tools/release.py VERSION

One data track (MODE2/2352). Patch windows as in Macross VF-X (tools/vcdiff.py, xdelta3-compatible: xdelta3 /
Delta Patcher refuse a wrong source file). The archive grows, so the XA and movie files sit 32 sectors later on
the patched disc: each window takes its source from wherever the same data was on the original.
"""
import hashlib
import os
import shutil
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

SECTOR = 2352
WSEC = 16
NAME = "Cosmowarrior Zero (Japan)"
# Redump PlayStation DAT (libretro-database, checked 2026-12-12): size, crc32, md5, sha1
REDUMP = (579737424, "9CFF4EF7", "adbc77f70364e8fbeb768d03476744a0", "8a9b4a9fab2f674c0e618cb5f38516d8cf5b8e5b")


def data_key(b, off):
    return hashlib.md5(b[off + 24:off + 24 + 2048]).digest()


def make(src, tgt, log=print):
    import vcdiff
    index = {}
    for s in range(len(src) // SECTOR):
        index.setdefault(data_key(src, s * SECTOR), s)
    out = bytearray(b"\xd6\xc3\xc4\x00\x00")
    nsec = len(tgt) // SECTOR
    ssec = len(src) // SECTOR
    moved = 0
    for t0 in range(0, nsec, WSEC):
        n = min(WSEC, nsec - t0)
        tw = tgt[t0 * SECTOR:(t0 + n) * SECTOR]
        s0 = min(t0, ssec - n)
        if src[s0 * SECTOR:(s0 + n) * SECTOR] != tw:
            same = sum(src[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] ==
                       tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] for k in range(0, n, 8)) if t0 + n <= ssec else 0
            votes = {}
            for k in range(0, n, 4):
                s = index.get(data_key(tgt, (t0 + k) * SECTOR))
                if s is not None and any(tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072]):
                    votes[s - k] = votes.get(s - k, 0) + 1
            if votes:
                best = max(votes, key=votes.get)
                if votes[best] > same * 2 and 0 <= best and best + n <= ssec:
                    s0 = best
                    moved += 1
        out += vcdiff.window(src[s0 * SECTOR:(s0 + n) * SECTOR], tw, s0 * SECTOR)
    log("%d windows, %d taken from another place on the original" % ((nsec + WSEC - 1) // WSEC, moved))
    return bytes(out)


def sums(b):
    return len(b), "%08X" % zlib.crc32(b), hashlib.md5(b).hexdigest(), hashlib.sha1(b).hexdigest()


def main():
    import build
    import vcdiff
    version = sys.argv[1]
    src = open(paths.BIN, "rb").read()
    assert sums(src) == REDUMP, "not the Redump dump"
    import subprocess
    if os.path.exists(os.path.join(paths.ROOT, "work", "audio", "voice_ja.tsv")):     # fresh tables (else: from git)
        subprocess.run([sys.executable, "-X", "utf8", os.path.join(paths.ROOT, "tools", "voicetable.py")], check=True)
    subprocess.run([sys.executable, "-X", "utf8", os.path.join(paths.ROOT, "tools", "strip_script.py")], check=True)
    cue = build.build("release_" + version, log=lambda s: None)
    d = os.path.dirname(cue)
    binf = [f for f in os.listdir(d) if f.endswith(".bin")][0]
    tgt = open(os.path.join(d, binf), "rb").read()
    out = os.path.join(paths.ROOT, "work", "release")
    os.makedirs(out, exist_ok=True)
    print("translated disc: size %d, crc32 %s, md5 %s, sha1 %s" % sums(tgt))
    patch = make(src, tgt)
    assert vcdiff.apply(src, patch) == tgt, "patch does not reproduce the disc"
    pname = "%s [English %s].xdelta" % (NAME, version)
    open(os.path.join(out, pname), "wb").write(patch)
    print("patch %s: %.1f MB; applied to the Redump dump it gives the translated disc" % (pname, len(patch) / 1e6))
    shutil.copyfile(os.path.join(d, binf), os.path.join(out, "check_patched.bin"))   # for patcher tests
    shutil.rmtree(d)


if __name__ == "__main__":
    main()
