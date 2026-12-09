"""最終稽核：玩家會看到的所有文字中，凡標為經文的（「」內引文、金句題目），
必須逐字出現在和合本原文中。

用法：python3 tools/audit_scripture.py [--book matthew]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402

book = get_book(description="稽核玩家會看到的經文片段")
text = book.text()
q = book.load("questions.json")
kb = {r["id"]: r for r in book.load("knowledge.json")["records"]}
book = "".join(v for c in text.values() for v in c.values())
book_noq = re.sub(r"[「」『』]", "", book)

checked, bad = 0, []
for x in q["locate"]:
    strings = [x["prompt"], x["explanation"], x.get("explanation_ext", "")]
    # 方案 A：每一題的題目都必須是原文片段，且位於所標的節
    checked += 1
    c, v = x["ref"].split(":")
    if x["prompt"] not in text[c][v]:
        bad.append((x["qid"], "題目不是該節原文", x["prompt"]))
    for s in strings:
        for frag in re.findall(r"「([^」]+)」", s):
            checked += 1
            if frag not in book:
                bad.append((x["qid"], "引文不是原文", frag))
for o in q["order"]:
    for it in o["items"]:
        checked += 1
        c, v = it["ref"].split(":")
        if it["card"] not in text[c][v]:
            bad.append((o["qid"], "排序卡片不是該節原文", it["card"]))
for w in q.get("who", []):
    for clue in w["clues"]:
        for f in clue:
            checked += 1
            c, v = f["ref"].split(":")
            if f["text"] not in text[c][v]:
                bad.append((w["qid"], "人物線索不是該節原文", f["text"]))
print(f"稽核經文片段 {checked} 處，不符 {len(bad)} 處")
for b in bad:
    print(*b)
sys.exit(1 if bad else 0)
