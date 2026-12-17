# -*- coding: utf-8 -*-
"""Fix scene-scan keys that have trailing junk characters glued after sentence
punctuation (regex scan ran into following binary bytes), e.g.
  "A scythe can be used as a weapon. It currently has no other utility.M"
The real runtime label text has no trailing junk -> add cleaned keys."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
CACHE = ROOT / "mt_cache.json"
cache = json.loads(CACHE.read_text(encoding="utf-8"))

pat = re.compile(r"^(.*[.!?])([A-Za-z0-9]{1,4})$")
added = 0
for key in list(cache.keys()):
    m = pat.match(key)
    if not m:
        continue
    stem, tail = m.group(1), m.group(2)
    if len(stem) < 25:
        continue
    # exclude decimal numbers like "0.95"
    if stem[-1] == "." and len(stem) >= 2 and stem[-2].isdigit():
        continue
    if key.strip() in (stem.strip() + tail):
        pass
    if stem in cache:
        continue
    zh = cache[key]
    if zh.endswith(tail):
        zh = zh[:-len(tail)]
    cache[stem] = zh
    added += 1

CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
print("added cleaned keys:", added, "cache:", len(cache))
k = "A scythe can be used as a weapon. It currently has no other utility."
print("scythe cleaned ->", cache.get(k))
