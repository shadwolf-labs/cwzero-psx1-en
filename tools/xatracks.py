"""The 177 voice/music tracks of CDXAINF8.XA, as the game's table (main program, RAM $800773FC) lists them:
8 bytes each = disc sector (u32), interleaved length in sectors (u16), 0x10, channel (0-7). The game finds them by
number (play routine near $800431A8: number -> table -> CdlSetloc + CD filter channel).

  python -X utf8 -I tools/xatracks.py list                    number, start (from the XA file start), length, channel, seconds
  python -X utf8 -I tools/xatracks.py wav [OUTDIR] [N...]     each track as a WAV (default work/audio/tracks/tNNN.wav)
"""
import os
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TABLE_RAM = 0x800773FC
SLPM_BASE = 0x80010000 - 0x800
COUNT = 177
XA_LBA = 36969


def table(slpm=None):
    d = slpm or open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    o = TABLE_RAM - SLPM_BASE
    return [struct.unpack_from("<IHBB", d, o + 8 * i) for i in range(COUNT)]


def sectors(f, lba, n, ch):
    """raw 2352-byte audio sectors of one channel between lba and lba+n"""
    out = bytearray()
    f.seek(lba * 2352)
    raw = f.read(n * 2352)
    for i in range(0, len(raw), 2352):
        s = raw[i:i + 2352]
        if s[17] == ch and s[18] & 0x04:
            s = bytearray(s)
            s[18] &= ~0x81 & 0xFF      # clear end-of-record/file marks so ffmpeg reads to the end
            s[22] &= ~0x81 & 0xFF
            out += s
    return bytes(out)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    t = table()
    if cmd == "list":
        for i, (lba, n, _, ch) in enumerate(t):
            # 37.8 kHz stereo: 18.75 sectors a second per channel
            print(f"{i:3d} {lba - XA_LBA:6d} {n:6d} ch{ch} {n / 8 / 18.75:7.1f}s")
    elif cmd == "wav":
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(paths.ROOT, "work", "audio", "tracks")
        os.makedirs(out, exist_ok=True)
        want = [int(x) for x in sys.argv[3:]] or range(COUNT)
        with open(paths.BIN, "rb") as f:
            for i in want:
                lba, n, _, ch = t[i]
                xa = os.path.join(out, f"t{i:03d}.xa")
                open(xa, "wb").write(sectors(f, lba, n, ch))
                subprocess.run([paths.FFMPEG, "-v", "error", "-y", "-f", "psxstr", "-i", xa, os.path.join(out, f"t{i:03d}.wav")])
                os.remove(xa)
        print("done", out)


if __name__ == "__main__":
    main()
