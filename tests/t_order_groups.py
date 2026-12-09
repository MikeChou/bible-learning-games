"""每段組新規則測試（generate.section_groups_multi；D-053、D-054）。不需瀏覽器。

用使徒行傳分段與合成事件（不含任何經文）檢查：
- 每段 2 組；卡片數＝min(5, 該段章數)，第 3 段（13–15）為 3 張
- 每組卡片各取自不同的章、依章節排序
- 同一段兩組的事件盡量不重複（每章有 2 件事件時完全不重複）
- 有事件的章數不足時不出題
用法：python3 tests/t_order_groups.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import generate  # noqa: E402
from books import Book  # noqa: E402

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


acts = Book("acts")
generate.SECTIONS[:] = acts.sections
oc = acts.cfg["order"]


def ev(ch, i):
    return {"id": f"E{ch:02d}{i}", "type": "event", "ref": [ch, i + 1],
            "title": f"t{ch}-{i}", "fragment_text": f"x{ch}-{i}", "fragment_ref": f"{ch}:{i + 1}"}


def by_sec(events):
    d = {}
    for e in events:
        d.setdefault(generate.section_of(e["ref"][0])[0], []).append(e)
    return d


# 情境 1：每章 2 件事件
full = [ev(c, i) for c in range(1, 29) for i in range(2)]
g = generate.section_groups_multi(by_sec(full), oc)
check("共 10 組（5 段 × 2）", len(g) == 10)
want_cards = {1: 5, 2: 5, 3: 3, 4: 5, 5: 5}
for s in range(1, 6):
    a, b, name = acts.sections[s - 1]
    gs = [x for x in g if x["qid"].startswith(f"ORD-S{s}-")]
    check(f"第 {s} 段 2 組", len(gs) == 2)
    for x in gs:
        chs = [int(it["ref"].split(":")[0]) for it in x["items"]]
        check(f"{x['qid']} 卡片數 {want_cards[s]}", len(chs) == want_cards[s])
        check(f"{x['qid']} 各章不同且在段內、已排序",
              len(set(chs)) == len(chs) and all(a <= c <= b for c in chs) and chs == sorted(chs))
        check(f"{x['qid']} scope＝段名", x["scope"] == name)
    ids = [[it["source"] for it in x["items"]] for x in gs]
    check(f"第 {s} 段兩組事件不重複", not set(ids[0]) & set(ids[1]))

# 情境 2：第 3 段第 14 章沒有事件 → 不出題
part = [e for e in full if e["ref"][0] != 14]
g2 = generate.section_groups_multi(by_sec(part), oc)
check("有事件的章數不足時該段不出題", not any(x["qid"].startswith("ORD-S3-") for x in g2) and len(g2) == 8)

# 情境 3：輸出固定（不用亂數）
check("重跑結果相同", generate.section_groups_multi(by_sec(full), oc) == g)

print(f"\n{'全部通過' if not fails else f'{len(fails)} 項失敗'}")
sys.exit(1 if fails else 0)
