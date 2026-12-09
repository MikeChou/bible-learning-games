"""把片段選擇（books/<key>/fragment_selection.json）套用到知識資料庫。

每個片段以「章、節、原文片段」指定；程式在該節原文中逐字搜尋，
找不到即停止並報錯；找到則轉成引文模板 {{q:章:節:起:迄}} 存入資料庫，
資料庫本身不保存任何手打的經文。

用法：python3 tools/apply_fragments.py [--book matthew]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402


def to_tmpl(text, ch, v, frag):
    t = text[str(ch)][str(v)]
    if frag not in t:
        sys.exit(f"找不到原文片段 {ch}:{v}「{frag}」")
    if t.count(frag) > 1:
        sys.exit(f"片段在 {ch}:{v} 出現多次，請加長以唯一定位：「{frag}」")
    a = t.index(frag)
    return f"{{{{q:{ch}:{v}:{a}:{a + len(frag)}}}}}"


def main():
    book = get_book(description="套用片段選擇")
    text = book.text()
    sel = book.load("fragment_selection.json")
    kb = book.load("knowledge.json")
    R = {r["id"]: r for r in kb["records"]}
    for rid, (ch, v, frag) in sel["events_and_verses"].items():
        R[rid]["fragment"] = to_tmpl(text, ch, v, frag)
        R[rid]["anchor_ref"] = [ch, v]
        R[rid].pop("prompt", None)
    for rid, p in sel["persons"].items():
        r = R[rid]
        r.pop("clues", None)
        r["name_terms"] = p["names"]
        r["clue_fragments"] = [[to_tmpl(text, *f) for f in clue] for clue in p["clues"]]
        if p.get("pending"):
            r["pending"] = p["pending"]
    kb["version"] = "0.6"
    kb["changelog"].append({"version": "0.6", "change": "方案 A 全經文模式（D-014）：玩家看到的題目、排序卡片、人物線索一律為程式取出的原文片段；編者標題只作內部索引"})
    json.dump(kb, open(book.path("knowledge.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已套用：事件／金句", len(sel["events_and_verses"]), "筆；人物", len(sel["persons"]), "筆")


if __name__ == "__main__":
    main()
