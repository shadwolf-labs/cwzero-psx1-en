"""Strict Shift-JIS text finder: 0-terminated strings made only of JIS level-1 characters (lead 0x81-0x98),
ASCII and newlines, with enough kana to be real Japanese text. Much less noise than sjisscan.py on pictures/code.
  python -X utf8 -I tools/textscan.py [--min N] FILE...   -> FILE<TAB>offset<TAB>text (newlines shown as |)
"""
import sys


def strings(d, minc=2):
    i, n = 0, len(d)
    while i < n:
        j, k, kana = i, 0, 0
        while j < n:
            b = d[j]
            if 0x81 <= b <= 0x98 and j + 1 < n and 0x40 <= d[j + 1] <= 0xFC and d[j + 1] != 0x7F:
                if b in (0x82, 0x83):
                    kana += 1
                if b == 0x81 and d[j + 1] > 0xAC and not (0xB8 <= d[j + 1] <= 0xBF or 0xC8 <= d[j + 1] <= 0xCE or 0xDA <= d[j + 1] <= 0xE8 or 0xF0 <= d[j + 1] <= 0xF7 or d[j + 1] == 0xFC):
                    break
                if b == 0x84 and d[j + 1] > 0xBE:
                    break
                if 0x85 <= b <= 0x87 or (b == 0x88 and d[j + 1] < 0x9F):
                    break
                j += 2
                k += 1
            elif 0x20 <= b < 0x7F or b == 0x0A:
                j += 1
            else:
                break
        if k >= minc and j < n and d[j] == 0 and kana * 3 >= k:
            yield i, d[i:j].decode("cp932", "replace")
            i = j + 1
        else:
            i = max(j, i + 1) if j > i and k == 0 else i + 1


def main():
    a = sys.argv[1:]
    minc = 2
    if "--min" in a:
        k = a.index("--min"); minc = int(a[k + 1]); del a[k:k + 2]
    for p in a:
        d = open(p, "rb").read()
        for off, t in strings(d, minc):
            print(f"{p}\t{off:06X}\t{t.replace(chr(10), '|')}")


if __name__ == "__main__":
    main()
