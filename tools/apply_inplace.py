# -*- coding: utf-8 -*-
"""In-place #US heap patcher for Assembly-CSharp.dll (no metadata resize).

Why this works: string literals live in the #US heap as
    [compressed length][UTF-16 chars][flag byte]
In UTF-16 every BMP char (including CJK) is 2 bytes, same as an ASCII char.
So if the Chinese text is NOT longer (in UTF-16 code units) than the English
original, we pad it with U+3000 (ideographic space) to the exact same length
and overwrite the bytes in place.  The length prefix, all ldstr tokens and
every metadata offset stay valid -> no assembly rebuild needed.

Usage:
    python apply_inplace.py translations.json OUT.dll [SRC.dll]
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from us_heap import PE

SRC_DEFAULT = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data\Managed\Assembly-CSharp.dll")
PAD = "\u3000"


def encode_utf16(s: str) -> bytes:
    # UTF-16 code units without BOM
    return s.encode("utf-16-le")


def main():
    tr_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    src_path = Path(sys.argv[3]) if len(sys.argv) > 3 else SRC_DEFAULT

    pe = PE(src_path).parse()
    heap = dict(pe.us_strings())          # offset -> text
    data = bytearray(pe.buf)

    # #US heap absolute file offset (recompute from header so we write at the right place)
    us_off, us_size = pe.streams()["#US"]

    trans = json.loads(tr_path.read_text(encoding="utf-8"))
    applied = 0
    skipped = []
    for rec in trans:
        off = int(rec["offset"])
        en = rec["en"]
        zh = rec["zh"]
        if heap.get(off) != en:
            skipped.append((off, "source text mismatch", en))
            continue
        units = len(zh.encode("utf-16-le")) // 2
        orig_units = len(en.encode("utf-16-le")) // 2
        if units > orig_units:
            skipped.append((off, "translation longer (%d > %d units)" % (units, orig_units), en))
            continue
        padded = zh + PAD * (orig_units - units)
        payload = encode_utf16(padded)
        # locate the chars: offset points at the compressed length field
        p = us_off + off
        # skip the compressed length prefix (1/2/4 bytes)
        b0 = data[p]
        if b0 & 0x80 == 0:
            q = p + 1
        elif b0 & 0xC0 == 0x80:
            q = p + 2
        else:
            q = p + 4
        assert len(payload) == orig_units * 2
        data[q:q + len(payload)] = payload
        applied += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(bytes(data))

    # verify: re-parse the produced file and confirm the entries read back as Chinese
    pe2 = PE(out_path).parse()
    heap2 = dict(pe2.us_strings())
    ok = 0
    for rec in trans:
        off = int(rec["offset"])
        if off in heap2 and heap2[off].startswith(rec["zh"]) and heap2[off].strip(PAD) == rec["zh"]:
            ok += 1
    print("applied: %d / %d" % (applied, len(trans)))
    print("verified round-trip: %d" % ok)
    for s in skipped:
        print("  skipped:", s)
    print("wrote", out_path, out_path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
