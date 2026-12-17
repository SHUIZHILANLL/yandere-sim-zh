# -*- coding: utf-8 -*-
"""Build a starter translation file (UI basics) from strings_all.json."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
strings = json.loads((ROOT / "strings_all.json").read_text(encoding="utf-8"))
by_text = {}
for r in strings:
    by_text.setdefault(r["text"], []).append(r["offset"])

PAIRS = {
    "Yes": "是", "No": "否", "Ok": "好", "Okay": "好的", "Cancel": "取消",
    "Quit": "退出", "Exit": "退出", "Continue": "继续", "Load": "读取", "Save": "保存",
    "Skip": "跳过", "Start": "开始", "Back": "返回", "Confirm": "确认", "Accept": "接受",
    "Choose": "选择", "Random": "随机", "Unknown": "未知", "Language": "语言",
    "English": "英语", "Music": "音乐", "Sound": "音效", "Pause": "暂停",
    "Play again": "再玩一次", "Mission": "任务", "Student": "学生", "Teacher": "教师",
    "Nurse": "护士", "Coach": "教练", "Nemesis": "宿敌", "Return": "返回",
    "Toggle": "切换", "Change": "更改", "Join": "加入", "Delete": "删除",
    "Edit": "编辑", "Close": "关闭", "Open": "打开", "Reset": "重置",
    "Default": "默认", "Warning": "警告", "Locked": "未解锁",
    "Play": "开始游戏", "New Game": "新游戏", "Challenges": "挑战", "Custom": "自定义",
    "Player": "玩家", "Quit": "退出", "Load Game": "读取存档", "Send": "发送",
    "Name": "名字", "Hard": "困难", "Play as ": "扮演",
}

out = []
missing = []
for en, zh in PAIRS.items():
    offs = by_text.get(en)
    if not offs:
        missing.append(en)
        continue
    for off in offs:
        out.append({"offset": off, "en": en, "zh": zh})

(ROOT / "translations").mkdir(exist_ok=True)
p = ROOT / "translations" / "zh_CN.starter.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("entries:", len(out), "not found:", missing)
