"""Build a Cosmowarrior Zero test disc: a NEW image made from the original (only read) with some files replaced.

  python -X utf8 -I tools/build_cwz.py NAME [--slpm FILE] [--file N=FILE ...] [--all]
      -> test_NAME/CWZ_NAME.bin + .cue
      --all  rewrites every archive file and the main program unchanged (check: result must equal the original)

As a library: build(name, slpm=bytes|None, files={N: bytes}) -> path of the .cue

How the disc is laid out (NOTES.md "Archive"): SLPM_864.84 (sectors 24-263), CDROMINF.BIN (264-36968, 1118 files
found through the (start, count) table in SLPM at $80076284), CDXAINF8.XA (36969-, 177 voice/music tracks through the
table at $800773FC: absolute sectors), OPG.STR (227337-), 150 empty sectors.
- Archive files are packed in order; a file that does not grow keeps its sector count, so with nothing growing
  every file stays where it was. If the archive grows, the XA file, the movie and the empty sectors move later by
  the extra sectors (rounded to 16), and every position the game uses is updated: the archive table and the XA
  table in SLPM, the ISO directory (sizes, positions) and the volume size. Moved sectors get their new address and,
  for Form 1 sectors that had correct checksums, new EDC/ECC. (Assumed safe: the game finds XA tracks only through
  its table and the movie by name; to check in the emulator each time it moves.)
- The main program can be replaced and may grow (whole sectors): the archive then starts later (its directory
  record and every table entry follow).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import cwzfs
import xatracks
from cdsector import fix_form1

SECTOR = 2352
SLPM_LBA, SLPM_SECTORS = 24, 240
ARCH_LBA, XA_LBA = 264, 36969
XA_SECTORS, OPG_LBA = 190368, 227337


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def data_sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b"\x00" + b"\xff" * 10 + b"\x00"
    s[12:16] = msf(lba)
    sub = bytes((0, 0, 0x89 if last else 0x08, 0))
    s[16:24] = sub + sub
    s[24:24 + len(data)] = data
    return fix_form1(s)


def moved(raw, lba):
    """a raw sector given a new address (checksums redone for Form 1 sectors that had correct ones)"""
    s = bytearray(raw)
    if s[18] & 0x20:                       # Form 2: the EDC does not cover the address
        s[12:16] = msf(lba)
        return s
    ok = bytes(fix_form1(bytearray(raw))) == raw
    s[12:16] = msf(lba)
    return fix_form1(s) if ok else s


def build(name, slpm=None, files=None, log=print, all_files=False, extra=0):
    """extra: empty sectors added after the archive (test of the moving code)"""
    files = dict(files or {})
    src = open(paths.BIN, "rb")
    orig_slpm = open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    slpm = bytearray(slpm or orig_slpm)
    if len(slpm) < len(orig_slpm) or len(slpm) % 2048:
        raise SystemExit("main program: at least its old size, whole sectors")
    slpm_sectors = len(slpm) // 2048
    table = cwzfs.table(orig_slpm)
    arch = open(os.path.join(paths.DISCDIR, "CDROMINF.BIN"), "rb")
    # new archive layout
    datas, lay, lba = [], [], SLPM_LBA + slpm_sectors
    for i, (l0, n0) in enumerate(table):
        if i in files:
            d = files[i]
            n = max(n0, (len(d) + 2047) // 2048) if len(d) <= n0 * 2048 else (len(d) + 2047) // 2048
        else:
            arch.seek((l0 - ARCH_LBA) * 2048)
            d = arch.read(n0 * 2048) if all_files else None
            n = n0
        datas.append(d)
        lay.append((lba, n))
        lba += n
    end = lba
    arch_end = lba
    lba += extra
    end = lba
    delta = 0 if end <= XA_LBA else (end - XA_LBA + 15) // 16 * 16
    if delta:
        log(f"archive grows by {end - XA_LBA} sectors: XA, movie and the rest move {delta} sectors later")
    new_xa = XA_LBA + delta
    # tables in the main program
    for i, (l, n) in enumerate(lay):
        struct.pack_into("<HH", slpm, cwzfs.TABLE_OFF + 4 * i, l, n)
    struct.pack_into("<HH", slpm, cwzfs.TABLE_OFF + 4 * len(lay), new_xa, 0)        # end marker
    if delta:
        if new_xa > 0xFFFF:
            raise SystemExit("archive positions are 16-bit")
        o = xatracks.TABLE_RAM - xatracks.SLPM_BASE
        for k in range(xatracks.COUNT):
            v = struct.unpack_from("<I", slpm, o + 8 * k)[0]
            struct.pack_into("<I", slpm, o + 8 * k, v + delta)
    total = os.path.getsize(paths.BIN) // SECTOR + delta

    outdir = os.path.join(paths.ROOT, f"test_{name}")
    os.makedirs(outdir, exist_ok=True)
    binp = os.path.join(outdir, f"CWZ_{name}.bin")
    out = open(binp, "wb")

    def raw(l):
        src.seek(l * SECTOR)
        return src.read(SECTOR)

    # system area + volume descriptors + directory (0-23), with the directory updated
    head = [bytearray(raw(l)) for l in range(SLPM_LBA)]
    vol = head[16]
    struct.pack_into("<I", vol, 24 + 80, total)
    struct.pack_into(">I", vol, 24 + 84, total)
    head[16] = fix_form1(vol)
    arch_size = (end - SLPM_LBA - slpm_sectors) * 2048
    for l in range(17, SLPM_LBA):
        s, pos, changed = head[l], 24, False
        while pos < 24 + 2048 and s[pos]:
            n = s[pos]
            nm = bytes(s[pos + 33:pos + 33 + s[pos + 32]])
            if nm.startswith(b"CDROMINF.BIN"):
                a0 = SLPM_LBA + slpm_sectors
                struct.pack_into("<I", s, pos + 2, a0); struct.pack_into(">I", s, pos + 6, a0)
                struct.pack_into("<I", s, pos + 10, arch_size); struct.pack_into(">I", s, pos + 14, arch_size); changed = True
            if nm.startswith(b"SLPM_864.84"):
                struct.pack_into("<I", s, pos + 10, len(slpm)); struct.pack_into(">I", s, pos + 14, len(slpm)); changed = True
            if delta and (nm.startswith(b"CDXAINF8.XA") or nm.startswith(b"OPG.STR")):
                l0 = struct.unpack_from("<I", s, pos + 2)[0] + delta
                struct.pack_into("<I", s, pos + 2, l0); struct.pack_into(">I", s, pos + 6, l0); changed = True
            pos += n
        if changed:
            head[l] = fix_form1(s)
    for s in head:
        out.write(s)
    # main program
    for k in range(slpm_sectors):
        out.write(data_sector(SLPM_LBA + k, slpm[k * 2048:(k + 1) * 2048], k == slpm_sectors - 1))
    # archive
    for i, ((l, n), d) in enumerate(zip(lay, datas)):
        if d is None:                       # unchanged and unmoved: original sectors
            l0, n0 = table[i]
            src.seek(l0 * SECTOR)
            blk = src.read(n0 * SECTOR)
            if l0 == l:
                out.write(blk)
            else:
                for k in range(n0):
                    out.write(moved(blk[k * SECTOR:(k + 1) * SECTOR], l + k))
            continue
        d = d.ljust(n * 2048, b"\0")
        for k in range(n):
            out.write(data_sector(l + k, d[k * 2048:(k + 1) * 2048], l + k == arch_end - 1))
    # gap (if the archive shrank or grew within the rounding)
    for l in range(arch_end, new_xa):
        out.write(data_sector(l, b"", False))
    # XA, movie, empty end
    rest = os.path.getsize(paths.BIN) // SECTOR - XA_LBA
    src.seek(XA_LBA * SECTOR)
    for k in range(0, rest, 4096):
        blk = src.read(min(4096, rest - k) * SECTOR)
        if not delta:
            out.write(blk)
        else:
            for j in range(len(blk) // SECTOR):
                out.write(moved(blk[j * SECTOR:(j + 1) * SECTOR], new_xa + k + j))
    out.close()
    cue = os.path.join(outdir, f"CWZ_{name}.cue")
    open(cue, "w").write(f'FILE "CWZ_{name}.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    log(f"{cue}: {total} sectors, {len(files)} archive files replaced")
    return cue


def main():
    a = sys.argv[1:]
    name = a.pop(0)
    slpm, files, allf, extra = None, {}, False, 0
    while a:
        k = a.pop(0)
        if k == "--slpm":
            slpm = open(a.pop(0), "rb").read()
        elif k == "--file":
            n, p = a.pop(0).split("=", 1)
            files[int(n)] = open(p, "rb").read()
        elif k == "--extra":
            extra = int(a.pop(0))
        elif k == "--all":
            allf = True
    if allf and slpm is None:
        slpm = open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    build(name, slpm, files, all_files=allf, extra=extra)


if __name__ == "__main__":
    main()
