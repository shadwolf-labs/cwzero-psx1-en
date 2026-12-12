"""Find RAM that is zero (or unchanged) in every dump. python -X utf8 -I tools/ramfree.py MINKB DIR... -> runs."""
import sys, glob, os
mink = int(sys.argv[1]); files = [f for d in sys.argv[2:] for f in sorted(glob.glob(os.path.join(d, "*.ram")))]
B = 256
zero = None; same = None; first = None
for f in files:
    d = open(f, "rb").read()
    z = [not any(d[i:i + B]) for i in range(0, len(d), B)]
    if first is None:
        first = d; zero = z; same = [True] * len(z)
    else:
        zero = [a and b for a, b in zip(zero, z)]
        same = [s and d[i * B:(i + 1) * B] == first[i * B:(i + 1) * B] for i, s in enumerate(same)]
print(len(files), "dumps")
for name, m in (("always zero", zero), ("never changes", same)):
    print("--", name)
    i = 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]: j += 1
            if (j - i) * B >= mink * 1024:
                print("  $%08X-$%08X %6.1f KB" % (0x80000000 + i * B, 0x80000000 + j * B, (j - i) * B / 1024))
            i = j
        else:
            i += 1
