# -*- coding: utf-8 -*-
"""Comprehensive static scan: every non-level asset file + StreamingAssets JSON,
collect text candidates not already covered by the translation tables."""
import json
import mmap
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DATA = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data")

STR_RE = re.compile(rb"[\x20-\x7E\r\n]{8,}")
LOWER_RE = re.compile(r"\b[a-z]{2,}\b")
WORD_RE = re.compile(r"[A-Za-z]{2,}")
TOKEN = re.compile(r"^[A-Za-z0-9\"'()\[\]\.,!?;:\-–—_…&%$#@*+/<>~`]+$")
BAD = re.compile(r"(\.png|\.jpg|\.cs$|\.dll$|\.json$|\.txt$|Assets/|Library/|unity::|"
                 r"^[A-Za-z_][A-Za-z0-9_]*$)")


def looks_text(t):
    t = t.strip("\r\n")
    if len(t) < 8 or len(t) > 2000:
        return False
    if BAD.search(t):
        return False
    if not WORD_RE.search(t):
        return False
    if not LOWER_RE.search(t):
        return False
    toks = t.split()
    if len(toks) < 2:
        return False
    ok = sum(1 for x in toks if TOKEN.match(x))
    if ok / float(len(toks)) < 0.85:
        return False
    return True


def scan_file(fp, out, source):
    try:
        if os.path.getsize(fp) < 2000:
            return
        with open(fp, "rb") as fh:
            mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
            for m in STR_RE.finditer(mm):
                try:
                    t = m.group().decode("ascii")
                except Exception:
                    continue
                t = t.strip("\r\n")
                if looks_text(t):
                    out.setdefault(t, source)
            mm.close()
    except Exception as e:
        print("  err", os.path.basename(fp), e)


def main():
    out = {}
    files = []
    for fn in sorted(os.listdir(DATA)):
        if fn.startswith("level") and not fn.endswith(".resS"):
            continue
        if fn.endswith(".resS") or fn.endswith(".resource"):
            continue
        if fn.endswith(".assets") or fn in ("globalgamemanagers", "sharedassets0.assets"):
            files.append(fn)
    # already-scanned level candidates still count as "covered" input
    for s in json.loads((ROOT / "scene_strings2.json").read_text(encoding="utf-8")):
        out.setdefault(s, "level")

    for fn in files:
        src = fn
        print("scan", fn, os.path.getsize(DATA / fn) // 1024 // 1024, "MB")
        scan_file(DATA / fn, out, src)

    # StreamingAssets JSON string values
    js = DATA / "StreamingAssets" / "JSON"
    if js.exists():
        for fn in os.listdir(js):
            if not fn.endswith(".json"):
                continue
            try:
                d = json.loads((js / fn).read_text(encoding="utf-8-sig", errors="replace"))
            except Exception as e:
                print("  json err", fn, e)
                continue

            def walk(o):
                if isinstance(o, str):
                    t = o.strip()
                    if looks_text(t):
                        out.setdefault(t, "JSON/" + fn)
                elif isinstance(o, dict):
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)

            walk(d)

    (ROOT / "scan_all.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print("total candidates:", len(out))


if __name__ == "__main__":
    main()
