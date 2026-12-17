# -*- coding: utf-8 -*-
"""Scan Unity scene files (level*) for plain-UTF-8 text fields (TMP m_text etc.).

Scene text is stored as UTF-8 strings inside MonoBehaviour data, e.g. the
YouTubeWarningScene strings.  These never appear in Assembly-CSharp #US heap,
so XUnity can only translate them if they are in the translation table.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DATA = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data")
OUT = ROOT / "scene_strings.json"

STR_RE = re.compile(rb"[\x20-\x7E]{6,}")
BAD = re.compile(
    r"(/|\\|\.png|\.jpg|\.cs$|\.dll$|\.json$|\.txt$|Assets|Library|unity|"
    r"^[A-Za-z_][A-Za-z0-9_]*$|^[0-9.:xXa-fA-F ]+$)")
WORD_RE = re.compile(r"[A-Za-z]{2,}")


def looks_text(s: str) -> bool:
    t = s.strip()
    if len(t) < 6 or len(t) > 400:
        return False
    if BAD.search(t):
        return False
    if not WORD_RE.search(t):
        return False
    # sentence-ish: has a space or ends with punctuation
    if " " not in t and not t.endswith((".", "!", "?", ":", "...")):
        return False
    if t.count(" ") < 1:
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
            if looks_text(t):
                found.setdefault(t, []).append([fn, m.start()])
    OUT.write_text(json.dumps(found, ensure_ascii=False, indent=0), encoding="utf-8")
    print("unique scene text candidates:", len(found))
    for t in list(found)[:25]:
        print("  ", found[t][0][0], "|", t[:110])


if __name__ == "__main__":
    main()
