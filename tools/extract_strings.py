# -*- coding: utf-8 -*-
"""Dump Assembly-CSharp.dll #US string literals and flag likely UI text.

Output:
  strings_all.json      -- every #US entry: {offset, length, text}
  ui_candidates.tsv     -- heuristic subset that looks player-facing
  stats.txt             -- counts
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from us_heap import PE

DLL = Path(r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data\Managed\Assembly-CSharp.dll")
OUT = Path(__file__).parent

CJK = re.compile(r"[\u4e00-\u9fff]")
DEBUG_PAT = re.compile(
    r"(\{\d|::|Debug|SFX|sfx|Sound|Audio|Error|error|Warning|Exception|Unable|Could not|could not|"
    r"Failed|failed|Invalid|invalid|Missing|missing|Null|Not found|not found|"
    r"index out of|out of range|has been|was not|does not|do not have|"
    r"^\s*\[|^\s*/|\.png$|\.jpg$|\.txt$|\.json$|http|\\\\|/Assets/|"
    r"[A-Za-z0-9]+\.[A-Za-z0-9]+\.(cs|dll)|\bcamera\b|\btransform\b|\bobject\b|"
    r"\bScript\b|\bComponent\b|\bAnimation\b|\bRenderer\b|\bCollider\b)",
    re.IGNORECASE,
)
CODEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
LOGISH = re.compile(r"^[a-z][a-zA-Z]*(\s+[a-zA-Z]+)+[.:]?$")  # lowercase-start sentences


def looks_ui(s: str) -> bool:
    t = s.strip()
    if not t:
        return False
    if CJK.search(t):
        return False
    if CODEY.match(t):                      # pure identifier
        return False
    if DEBUG_PAT.search(t):
        return False
    if LOGISH.match(t):                     # lowercase debug sentence
        return False
    if "%" in t or "\\n" in t:
        return False
    if len(t) > 160:
        return False
    # must contain at least one letter
    if not re.search(r"[A-Za-z]", t):
        return False
    return True


def main():
    pe = PE(DLL).parse()
    items = list(pe.us_strings())
    out = []
    cand = []
    seen = set()
    for off, s in items:
        rec = {"offset": off, "chars": len(s), "text": s}
        out.append(rec)
        if s in seen:
            continue
        seen.add(s)
        if looks_ui(s):
            cand.append(rec)
    (OUT / "strings_all.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    with open(OUT / "ui_candidates.tsv", "w", encoding="utf-8") as fh:
        fh.write("offset\tchars\ttext\n")
        for r in cand:
            fh.write("%d\t%d\t%s\n" % (r["offset"], r["chars"], r["text"].replace("\t", " ")))
    lines = [
        "US entries: %d" % len(out),
        "unique texts: %d" % len(seen),
        "ui candidates (unique): %d" % len(cand),
        "ui candidate chars: %d" % sum(r["chars"] for r in cand),
    ]
    (OUT / "stats.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    # print 60 random candidates for eyeballing
    step = max(1, len(cand) // 60)
    for r in cand[::step][:60]:
        print("  %6d %s" % (r["chars"], r["text"][:110]))


if __name__ == "__main__":
    main()
