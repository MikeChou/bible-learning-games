"""最終稽核：玩家會看到的所有文字中，凡標為經文的（「」內引文、金句題目），
必須逐字出現在和合本原文中。

用法：python3 tools/audit_scripture.py
"""
import json
import re
import sys

text = json.load(open("data/matthew_cuv.json", encoding="utf-8"))["chapters"]
q = json.load(open("data/questions_matthew.json", encoding="utf-8"))
kb = {r["id"]: r for r in json.load(open("data/knowledge_matthew.json", encoding="utf-8"))["records"]}
book = "".join(v for c in text.values() for v in c.values())
book_noq = re.sub(r"[「」『』]", "", book)

checked, bad = 0, []
for x in q["locate"]:
    strings = [x["prompt"], x["explanation"], x.get("explanation_ext", "")]
    if kb[x["source"]]["type"] == "verse":  # 金句題目整句都必須是原文
        checked += 1
        if x["prompt"] not in book_noq:
            bad.append((x["qid"], "金句題目不是原文", x["prompt"]))
    for s in strings:
        for frag in re.findall(r"「([^」]+)」", s):
            checked += 1
            if frag not in book:
                bad.append((x["qid"], "引文不是原文", frag))
for o in q["order"]:
    for it in o["items"]:
        for frag in re.findall(r"「([^」]+)」", it["title"]):
            checked += 1
            if frag not in book:
                bad.append((o["qid"], "引文不是原文", frag))
print(f"稽核經文片段 {checked} 處，不符 {len(bad)} 處")
for b in bad:
    print(*b)
sys.exit(1 if bad else 0)
