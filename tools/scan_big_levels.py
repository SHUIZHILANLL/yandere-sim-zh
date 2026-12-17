# -*- coding: utf-8 -*-
"""Scan the two big scene files that were skipped earlier (>200MB):
level12 (357MB, SchoolScene) and level63 (210MB).  Same newline-aware rules
as scan_scene_texts2.py."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DATA = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data")
OUT = ROOT / "scan_big.json"

STR_RE = re.compile(rb"[\x20-\x7E\r\n]{8,}")
BAD = re.compile(r"(/|\\|\.png|\.jpg|\.cs$|\.dll$|\.json$|\.txt$|Assets|Library|unity|"
                 r"^[A-Za-z_][A-Za-z0-9_]*$|^[0-9.:xXa-fA-F ]+$)")
WORD_RE = re.compile(r"[A-Za-z]{2,}")
LOWER_RE = re.compile(r"\b[a-z]{2,}\b")
TOKEN = re.compile(r"^[A-Za-z0-9\"'()\[\]\.,!?;:\-–—_…&%$#@*+/<>~`]+$")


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


def main():
    found = {}
    for fn in ("level12", "level63"):
        fp = DATA / fn
        print("scan", fn, fp.stat().st_size // 1024 // 1024, "MB", flush=True)
        st = {"size": fp.stat().st_size}
        import mmap
        with open(fp, "rb") as fh:
            mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
            for m in STR_RE.finditer(mm):
                try:
                    t = m.group().decode("ascii")
                except Exception:
                    continue
                t = t.strip("\r\n")
                if looks_text(t):
                    found.setdefault(t, fn)
            mm.close()
        print("  running total:", len(found), flush=True)
    OUT.write_text(json.dumps(found, ensure_ascii=False, indent=0), encoding="utf-8")
    print("candidates:", len(found))


if __name__ == "__main__":
    main()
