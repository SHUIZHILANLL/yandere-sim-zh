# -*- coding: utf-8 -*-
"""Second scene-text scan: allow embedded CR/LF so multi-paragraph labels
(which XUnity splits at newlines) are captured as one string."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DATA = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data")
OUT = ROOT / "scene_strings2.json"

STR_RE = re.compile(rb"[\x20-\x7E\r\n]{8,}")
BAD = re.compile(r"(/|\\|\.png|\.jpg|\.cs$|\.dll$|\.json$|\.txt$|Assets|Library|unity|"
                 r"^[A-Za-z_][A-Za-z0-9_]*$|^[0-9.:xXa-fA-F ]+$)")
WORD_RE = re.compile(r"[A-Za-z]{2,}")
LOWER_RE = re.compile(r"\b[a-z]{2,}\b")
TOKEN = re.compile(r"^[A-Za-z0-9\"'()\[\]\.,!?;:\-–—_…&%$#@*+/<>~`]+$")


def looks_text(t: str) -> bool:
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
    for fn in sorted(os.listdir(DATA)):
        if not fn.startswith("level") or fn.endswith(".resS"):
            continue
        fp = DATA / fn
        if fp.stat().st_size > 200_000_000:
            continue
        data = fp.read_bytes()
        for m in STR_RE.finditer(data):
            try:
                t = m.group().decode("ascii")
            except Exception:
                continue
            t = t.strip("\r\n")
            if looks_text(t):
                found.setdefault(t, [])
                if len(found[t]) < 3:
                    found[t].append([fn, m.start()])
    OUT.write_text(json.dumps(found, ensure_ascii=False, indent=0), encoding="utf-8")
    multi = [k for k in found if "\n" in k]
    print("candidates:", len(found), "with newline:", len(multi))
    for k in multi[:8]:
        print("  len=%d %r" % (len(k), k[:90]))


if __name__ == "__main__":
    main()
