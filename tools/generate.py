"""由知識資料庫自動產生題目（只使用通過驗證的資料）。

用法：python3 tools/generate.py [--book matthew]
輸入：books/<key>/knowledge.json、verify_report.json、book.json（分段、事件排序參數）
輸出：books/<key>/questions.json
英文（BSB，需-003）：資料有 fragment_en 時，經文定位題加 prompt_en、ref_en、explanation_en、explanation_ext_en，
事件排序卡片加 card_en、ref_en；book.json 有 name_en／sections_en 時一併輸出。沒有英文資料時輸出與以前完全相同。
中英譯本有差異（需-005）：資料有 tr_diff 時，經文定位題與排序卡片加 tr_diff: true。
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from scripture import render, render_en  # noqa: E402
from books import get_book  # noqa: E402

BOOK = None      # 由 main() 依 --book 設定
SECTIONS = []    # 關卡分段：取自 books/<key>/book.json（規格 v2.0 3.3、附錄）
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


def order_item(e):
    it = {"source": e["id"], "card": e["fragment_text"], "internal_title": e["title"], "ref": e["fragment_ref"]}
    if e.get("fragment_en_text"):
        it.update(card_en=e["fragment_en_text"], ref_en=e["fragment_en_ref"])
    if e.get("tr_diff"):
        it["tr_diff"] = True
    return it


def order_group(qid, scope, pick):
    return {
        "qid": qid, "game": "order", "scope": scope,
        "items": [order_item(e) for e in pick],
        "note": "items 已依正確順序排列；遊戲中會打亂顯示。",
    }


def tmpl_ref(t):
    """{{q:章:節:起:迄}} 或 {{qe:…}} → "章:節"。"""
    return "{}:{}".format(*t.strip("{}").split(":")[1:3])


def section_groups_multi(by_sec, oc):
    """每段組（book.json 有 section_groups 時使用；D-053、D-054）：
    - 每段出 section_groups 組；每張卡片取自不同的章。
    - 卡片數＝min(section_cards, 該段章數)；例：3 章的段落用 3 張。
    - 各組依序錯開選章，同一章優先選本段先前組未用過的事件（同一段的各組事件盡量不重複）。
    - 該段有事件的章數不足卡片數時，不出題並印出警告（須補知識資料庫）。
    不用亂數，輸出固定。"""
    groups = []
    for s in range(1, len(SECTIONS) + 1):
        a, b, name = SECTIONS[s - 1]
        n_cards = min(oc["section_cards"], b - a + 1)
        per_ch = {}
        for e in sorted(by_sec.get(s, []), key=lambda e: (e["ref"][0], e["ref"][1])):
            per_ch.setdefault(e["ref"][0], []).append(e)
        chs = sorted(per_ch)
        if len(chs) < n_cards:
            print(f"警告：第 {s} 段「{name}」只有 {len(chs)} 章有事件，每段組需要 {n_cards} 章，未出題")
            continue
        used = set()
        k = oc["section_groups"]
        for g in range(k):
            off = (g * len(chs)) // k
            rot = chs[off:] + chs[:off]
            pick_chs = sorted(rot[:n_cards])
            pick = []
            for c in pick_chs:
                fresh = [e for e in per_ch[c] if e["id"] not in used]
                e = (fresh or per_ch[c])[0]
                used.add(e["id"])
                pick.append(e)
            groups.append(order_group(f"ORD-S{s}-{g + 1}", name, pick))
    return groups


def main():
    global BOOK, SECTIONS
    BOOK = get_book(description="由知識資料庫產生題目")
    SECTIONS[:] = BOOK.sections
    oc = BOOK.cfg["order"]
    kb = BOOK.load("knowledge.json")
    rep = BOOK.load("verify_report.json")
    ok = {x["id"]: x for x in rep["results"] if x["passed"]}
    recs = [r for r in kb["records"] if r["id"] in ok]
    text = BOOK.text()
    text_en = BOOK.text_en()
    # 所有經文字句由程式從原文取出：模板一律在此展開
    for r in recs:
        for f in ("title", "note", "note_ext"):
            if r.get(f):
                r[f] = render(r[f], text)
        if r.get("fragment"):
            r["fragment_text"] = render(r["fragment"], text, brackets=False)
            r["fragment_ref"] = "{}:{}".format(*r["fragment"][4:-2].split(":")[0:2])
        if r.get("fragment_en") and text_en is not None:   # 英文（BSB）：同樣由程式從 bsb.json 取出
            r["fragment_en_text"] = render_en(r["fragment_en"], text_en, brackets=False)
            r["fragment_en_ref"] = tmpl_ref(r["fragment_en"])
            for f in ("note_en", "note_ext_en"):
                if r.get(f):
                    r[f] = render_en(r[f], text_en)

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
        if r.get("fragment_en_text"):
            locate[-1].update(prompt_en=r["fragment_en_text"], ref_en=r["fragment_en_ref"],
                              explanation_en=r.get("note_en", ""), explanation_ext_en=r.get("note_ext_en", ""))
        if r.get("tr_diff"):
            locate[-1]["tr_diff"] = True

    # 事件排序：每組 5 個不同章節的事件
    events = [r for r in recs if r["type"] == "event"]
    rng = random.Random(oc["seed"])
    order = []
    # 全書組：每組從不同關卡抽事件，確保涵蓋全書
    by_sec = {}
    for e in events:
        by_sec.setdefault(section_of(e["ref"][0])[0], []).append(e)
    for s in by_sec.values():
        rng.shuffle(s)
    for n in range(oc["full_groups"]):
        secs = rng.sample(sorted(by_sec), oc["full_cards"])
        pick = []
        for s in secs:
            cands = [e for e in by_sec[s] if e["ref"][0] not in {p["ref"][0] for p in pick}]
            pick.append(cands[n % len(cands)])
        pick.sort(key=lambda e: (e["ref"][0], e["ref"][1]))
        order.append({
            "qid": f"ORD-{n + 1:02d}", "game": "order", "scope": "全書",
            "items": [order_item(e) for e in pick],
            "note": "items 已依正確順序排列；遊戲中會打亂顯示。",
        })
    if "section_groups" in oc:
        order += section_groups_multi(by_sec, oc)
    else:
        # 舊規則（馬太福音沿用，輸出不變）：同一關卡內至少 section_min_chapters 個不同章節事件時出 1 組
        for s, evs in sorted(by_sec.items()):
            uniq = {}
            for e in sorted(evs, key=lambda e: (e["ref"][0], e["ref"][1])):
                uniq.setdefault(e["ref"][0], e)
            if len(uniq) >= oc["section_min_chapters"]:
                pick = list(uniq.values())[:oc["section_cards"]]
                order.append(order_group(f"ORD-S{s}", SECTIONS[s - 1][2], pick))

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
    for k in ("name_en", "sections_en"):     # 英文書名、段名（需-003；book.json 有才輸出）
        if k in BOOK.cfg:
            out[k] = BOOK.cfg[k]
    json.dump(out, open(BOOK.path("questions.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"經文定位 {len(locate)} 題；事件排序 {len(order)} 組；猜人物 {len(who)} 題（第二階段用）")


if __name__ == "__main__":
    main()
