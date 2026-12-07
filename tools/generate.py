"""由知識資料庫自動產生題目（只使用通過驗證的資料）。

用法：python3 tools/generate.py
輸入：data/knowledge_matthew.json、data/verify_report.json
輸出：data/questions_matthew.json
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from scripture import load_text, render  # noqa: E402

SECTIONS = [  # 規格 3.3 關卡結構
    (1, 4, "降生與預備"), (5, 7, "登山寶訓"), (8, 10, "神蹟與差遣"),
    (11, 13, "反對與天國比喻"), (14, 18, "門徒的訓練"),
    (19, 25, "往耶路撒冷"), (26, 28, "受難與復活"),
]
# 經文定位計分：依與正確章節的距離
LOCATE_SCORING = {"0": 100, "else": 0}   # 答對 100、答錯 0（D-038；原為差一章 60、差兩章 30）


def clean_verse(t):
    """金句題目清理：去掉括號注釋、句首敘述語（…說：）、引號。"""
    import re
    t = re.sub(r"（[^）]*）", "", t)
    m = re.search(r"說：", t[:15])
    if m:
        t = t[m.end():]
    t = re.sub(r"[「」『』]", "", t)
    return t.rstrip("。")


def section_of(ch):
    for i, (a, b, name) in enumerate(SECTIONS, 1):
        if a <= ch <= b:
            return i, name
    raise ValueError(ch)


def main():
    kb = json.load(open("data/knowledge_matthew.json", encoding="utf-8"))
    rep = json.load(open("data/verify_report.json", encoding="utf-8"))
    ok = {x["id"]: x for x in rep["results"] if x["passed"]}
    recs = [r for r in kb["records"] if r["id"] in ok]
    text = load_text()
    # 所有經文字句由程式從原文取出：模板一律在此展開
    for r in recs:
        for f in ("title", "note", "note_ext"):
            if r.get(f):
                r[f] = render(r[f], text)
        if r.get("fragment"):
            r["fragment_text"] = render(r["fragment"], text, brackets=False)
            r["fragment_ref"] = "{}:{}".format(*r["fragment"][4:-2].split(":")[0:2])

    locate = []
    for r in recs:
        if r["type"] not in ("event", "verse") or r.get("locate") is False:
            continue  # 人物、地點出現在多章，不適合單一章節定位
        ch = r["ref"][0]
        sec, sec_name = section_of(ch)
        # 方案 A（D-014）：題目一律是程式取出的原文片段
        prompt = render(r["fragment"], text, brackets=False)
        locate.append({
            "qid": "LOC-" + r["id"], "game": "locate", "source": r["id"],
            "prompt": prompt, "internal_title": r["title"], "answer_chapter": ch, "ref": r["fragment_ref"],
            "section": sec, "section_name": sec_name,
            "difficulty": r["difficulty"], "explanation": r.get("note", ""),
            "explanation_ext": r.get("note_ext", ""),
            "confusable": r.get("confusable", []),
        })

    # 事件排序：每組 5 個不同章節的事件
    events = [r for r in recs if r["type"] == "event"]
    rng = random.Random(20261207)
    order = []
    # 全書組：每組從不同關卡抽事件，確保涵蓋全書
    by_sec = {}
    for e in events:
        by_sec.setdefault(section_of(e["ref"][0])[0], []).append(e)
    for s in by_sec.values():
        rng.shuffle(s)
    for n in range(8):
        secs = rng.sample(sorted(by_sec), 5)
        pick = []
        for s in secs:
            cands = [e for e in by_sec[s] if e["ref"][0] not in {p["ref"][0] for p in pick}]
            pick.append(cands[n % len(cands)])
        pick.sort(key=lambda e: (e["ref"][0], e["ref"][1]))
        order.append({
            "qid": f"ORD-{n + 1:02d}", "game": "order", "scope": "全書",
            "items": [{"source": e["id"], "card": e["fragment_text"], "internal_title": e["title"],
                       "ref": e["fragment_ref"]} for e in pick],
            "note": "items 已依正確順序排列；遊戲中會打亂顯示。",
        })
    # 關卡組：同一關卡內至少 4 個不同章節事件時出題
    for s, evs in sorted(by_sec.items()):
        uniq = {}
        for e in sorted(evs, key=lambda e: (e["ref"][0], e["ref"][1])):
            uniq.setdefault(e["ref"][0], e)
        if len(uniq) >= 4:
            pick = list(uniq.values())[:5]
            order.append({
                "qid": f"ORD-S{s}", "game": "order", "scope": SECTIONS[s - 1][2],
                "items": [{"source": e["id"], "card": e["fragment_text"], "internal_title": e["title"],
                           "ref": e["fragment_ref"]} for e in pick],
                "note": "items 已依正確順序排列；遊戲中會打亂顯示。",
            })

    who = []
    for r in recs:
        if r["type"] == "person" and r.get("clue_fragments") and not r.get("pending"):
            who.append({
                "qid": "WHO-" + r["id"], "game": "who", "source": r["id"], "answer": r["title"],
                "explanation": r.get("note", ""), "explanation_ext": r.get("note_ext", ""),
                "clues": [[{"text": render(t, text, brackets=False),
                            "ref": "{}:{}".format(*t[4:-2].split(":")[0:2])} for t in clue]
                          for clue in r["clue_fragments"]],
            })

    out = {"book": kb["book"], "kb_version": kb["version"],
           "locate_scoring": LOCATE_SCORING, "sections": SECTIONS,
           "locate": locate, "order": order, "who": who,
           "display_rule": "玩家看到的題目、卡片、線索全為原文片段；internal_title 僅供內部，不顯示給玩家；explanation 顯示時標示為「說明」"}
    json.dump(out, open("data/questions_matthew.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"經文定位 {len(locate)} 題；事件排序 {len(order)} 組；猜人物 {len(who)} 題（第二階段用）")


if __name__ == "__main__":
    main()
