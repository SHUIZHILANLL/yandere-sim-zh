# -*- coding: utf-8 -*-
"""Glossary pass over the MT cache (only touches entries whose source matches)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
CACHE = ROOT / "mt_cache.json"
cache = json.loads(CACHE.read_text(encoding="utf-8"))

n_senpai = n_rival = n_osana = 0
for en, zh in list(cache.items()):
    low = en.lower()
    if "senpai" in low:
        z2 = zh.replace("学长", "前辈").replace("学姐", "前辈")
        if z2 != zh:
            cache[en] = z2
            zh = z2
            n_senpai += 1
    if "rival" in low:
        z2 = zh.replace("对手", "情敌")
        if z2 != zh:
            cache[en] = z2
            zh = z2
            n_rival += 1
    if "osana" in low:
        z2 = zh.replace("大萨娜", "Osana").replace("奥萨娜", "Osana")
        if z2 != zh:
            cache[en] = z2
            n_osana += 1

CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
print("senpai fixes:", n_senpai, "rival fixes:", n_rival, "osana fixes:", n_osana)
