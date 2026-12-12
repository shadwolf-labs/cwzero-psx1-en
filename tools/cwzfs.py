"""The CDROMINF.BIN archive: 1118 files, found by number. The table of (start sector, sector count) pairs is in the
main program at RAM $80076284 (SLPM file offset 0x66A84); entry 1118 is the end marker (36969 = start of the XA file).
Start sectors are absolute disc sectors (CDROMINF.BIN starts at sector 264).

  python -X utf8 -I tools/cwzfs.py list                  one line per file: number, sector, sectors, kind
  python -X utf8 -I tools/cwzfs.py extract [OUTDIR]       every file to OUTDIR (default work/files/NNNN.bin)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TABLE_RAM = 0x80076284
SLPM_BASE = 0x80010000 - 0x800           # RAM address of SLPM file offset 0
TABLE_OFF = TABLE_RAM - SLPM_BASE
COUNT = 1118
ARCHIVE_LBA = 264


def table(slpm=None):
    d = slpm or open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    return [struct.unpack_from("<HH", d, TABLE_OFF + 4 * i) for i in range(COUNT)]


def kind(b):
    if b[:4] == b"\x10\0\0\0" and b[4] in (0, 1, 2, 3, 8, 9):
        return "TIM"
    if b[:8] == b"PS-X EXE":
        return "EXE"
    if b[:4] == b"pBAV" or b[:4] == b"VABp":
        return "VAB"
    if b[:4] == b"SEQp" or b[:4] == b"pQES":
        return "SEQ"
    # MIPS code: many words look like jal/lui/addiu/sw
    w = struct.unpack_from("<64I", b.ljust(256, b"\0"))
    ops = sum(1 for x in w if (x >> 26) in (0x03, 0x0F, 0x09, 0x2B, 0x23) or x == 0x03E00008)
    if ops > 30:
        return "CODE"
    return "?"


def files(archive=None):
    a = archive or open(os.path.join(paths.DISCDIR, "CDROMINF.BIN"), "rb")
    out = []
    for i, (lba, n) in enumerate(table()):
        a.seek((lba - ARCHIVE_LBA) * 2048)
        out.append(a.read(n * 2048))
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    t = table()
    fs = files()
    if cmd == "list":
        for i, ((lba, n), b) in enumerate(zip(t, fs)):
            print(f"{i:4d} {lba:6d} {n:5d} {kind(b)}")
    elif cmd == "extract":
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(paths.ROOT, "work", "files")
        os.makedirs(out, exist_ok=True)
        for i, b in enumerate(fs):
            open(os.path.join(out, f"{i:04d}.bin"), "wb").write(b)
        print(len(fs), "files to", out)


if __name__ == "__main__":
    main()
