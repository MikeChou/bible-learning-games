"""最終稽核：玩家會看到的所有文字中，凡標為經文的（「」內引文、金句題目），
必須逐字出現在和合本原文中。英文（需-003）：prompt_en、card_en 須在 BSB 所標的節，
英文說明中 “…” 引文須出現在 BSB 原文中，且不得殘留未展開的模板。

用法：python3 tools/audit_scripture.py [--book matthew]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402

book = get_book(description="稽核玩家會看到的經文片段")
BOOK = book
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
text_en = BOOK.text_en()
book_en = "\n".join(v for c in (text_en or {}).values() for v in c.values())
en_items = [("locate", x["qid"], x["prompt_en"], x["ref_en"], [x.get("explanation_en", ""), x.get("explanation_ext_en", "")])
            for x in q["locate"] if "prompt_en" in x]
en_items += [("order", o["qid"], it["card_en"], it["ref_en"], []) for o in q["order"] for it in o["items"] if "card_en" in it]
if en_items and text_en is None:
    bad.append(("-", "有英文題目但本卷沒有 bsb.json", ""))
for kind, qid, frag, ref, notes in (en_items if text_en is not None else []):
    checked += 1
    c, v = ref.split(":")
    if frag not in text_en[c][v]:
        bad.append((qid, "英文題目／卡片不是該節 BSB 原文", frag))
    for s in notes:
        if "{{" in s:
            bad.append((qid, "英文說明殘留未展開的模板", s))
        for f in re.findall(r"“([^”]+)”", s):
            checked += 1
            if f not in book_en:
                bad.append((qid, "英文引文不是 BSB 原文", f))
print(f"稽核經文片段 {checked} 處，不符 {len(bad)} 處")
for b in bad:
    print(*b)
sys.exit(1 if bad else 0)
