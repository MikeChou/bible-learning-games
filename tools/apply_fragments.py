"""把片段選擇（books/<key>/fragment_selection.json）套用到知識資料庫。

片段有兩種指定方式，都轉成引文模板 {{q:章:節:起:迄}} 存入資料庫，資料庫本身不保存任何手打的經文：
- [章, 節, 起句, 迄句]（整數，建議）：依 tools/clauses.py 印出的子句編號選取，不必打任何經文字（使徒行傳起使用）。
- [章, 節, "原文片段"]（馬太福音沿用）：程式在該節原文中逐字搜尋，找不到即停止並報錯。

用法：python3 tools/apply_fragments.py [--book matthew] [--version 版本 --change 說明]
  --version、--change：同時寫入知識資料庫的 version 與 changelog（不給則不改）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402
import clauses  # noqa: E402


def sel_tmpl(text, f):
    """f＝[章, 節, 起句, 迄句] 或 [章, 節, "原文片段"]。"""
    if len(f) == 4 and all(isinstance(x, int) for x in f):
        return clauses.to_tmpl(text, *f)
    return to_tmpl(text, *f)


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
    args = book.args
    for rid, f in sel["events_and_verses"].items():
        if rid not in R:
            sys.exit(f"片段選擇中的 {rid} 不在知識資料庫")
        R[rid]["fragment"] = sel_tmpl(text, f)
        R[rid]["anchor_ref"] = [f[0], f[1]]
        R[rid].pop("prompt", None)
        if R[rid]["type"] == "verse":
            R[rid]["title"] = R[rid]["fragment"]   # 金句的內部標題即該片段（模板）
    for rid, p in sel.get("persons", {}).items():
        r = R[rid]
        r.pop("clues", None)
        r["name_terms"] = p["names"]
        r["clue_fragments"] = [[sel_tmpl(text, f) for f in clue] for clue in p["clues"]]
        if p.get("pending"):
            r["pending"] = p["pending"]
    if "--version" in args:
        ver = args[args.index("--version") + 1]
        kb["version"] = ver
        kb.setdefault("changelog", []).append(
            {"version": ver, "change": args[args.index("--change") + 1] if "--change" in args else ""})
    json.dump(kb, open(book.path("knowledge.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已套用：事件／金句", len(sel["events_and_verses"]), "筆；人物", len(sel.get("persons", {})), "筆")


if __name__ == "__main__":
    main()
