"""英文（BSB）工具與資料格式測試（需-003 第一期，D-081；不需瀏覽器、無參數）。

1. 子句切分自我一致：馬太福音 BSB 每一節的每個子句，用 span_en 切出後交給 verify 的英文片段檢查，
   都不得有「起點／終點」問題。
2. 臨時測試卷 zzen（複製馬太福音的 cuv.json、bsb.json、knowledge.json；先清除複製來的英文欄位，需-004）：
   - 3 筆事件加英文片段（程式從錨點節的子句選出，不手打經文）與英文說明 → verify 通過；
   - 刻意做壞的資料各一筆 → verify 擋下並顯示對應訊息：超過 20 字、起點在句中、不在資料範圍、
     指向 BSB 省略的空節、全卷不唯一、英文說明手打引號、英文說明含 5 字以上 BSB 字句、仿經文；
   - generate → questions.json 有 prompt_en、explanation_en、card_en、name_en、sections_en；
   - audit 通過；build_web 成功，網頁資料有 frag_en、ctx_en、note_en、name_en；
   - 竄改 questions.json 的英文題目後，audit 與 build_web 都失敗。
3. 測試結束刪除 books/zzen/、web/zzen/。

用法：python3 tests/t_en_tools.py
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from books import Book  # noqa: E402
from clauses import pieces_en, span_en, to_tmpl_en  # noqa: E402
from scripture import en_word_count  # noqa: E402
import verify  # noqa: E402

ZB, ZW = ROOT / "books/zzen", ROOT / "web/zzen"
fails = []


def strip_en(kb):
    """清除從馬太福音複製來的英文欄位（*_en、names_en）與 tr_diff，測試卷只保留本測試自己加的英文（需-004、需-006）。"""
    kb.pop("names_en", None)
    for r in kb["records"]:
        for k in [k for k in r if k.endswith("_en") or k == "tr_diff"]:
            del r[k]
    return kb


def check(cond, msg):
    print(("通過 " if cond else "失敗 ") + msg)
    if not cond:
        fails.append(msg)


def run(tool, *a):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--book", "zzen", *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


mt = Book("matthew")
T = mt.text_en()
BOOK_EN = "\n".join(v for c in T.values() for v in c.values())

# ---------- 1. 子句切分自我一致 ----------
bad = 0
for c, vs in T.items():
    for v, t in vs.items():
        for k in range(len(pieces_en(t))):
            a, b = span_en(t, k, k)
            if a >= b:
                continue
            _, iss = verify.check_one_fragment_en(f"{{{{qe:{c}:{v}:{a}:{b}}}}}", T, "x")
            bad += sum(("起點" in i or "終點" in i or "空白" in i) for i in iss)
check(bad == 0, f"BSB 馬太福音每個子句切出後都在子句邊界（問題 {bad} 處）")


def first_clause(c, v, need_unique=True, max_words=20):
    t = T[str(c)][str(v)]
    for k in range(len(pieces_en(t))):
        a, b = span_en(t, k, k)
        f = t[a:b]
        if 3 <= en_word_count(f) <= max_words and (not need_unique or BOOK_EN.count(f) == 1):
            return to_tmpl_en(T, c, v, k, k), f
    return None, None


try:
    ZB.mkdir(parents=True, exist_ok=True)
    for f in ("cuv.json", "bsb.json"):
        shutil.copy(mt.path(f), ZB / f)
    shutil.copytree(mt.path("pwa"), ZB / "pwa", dirs_exist_ok=True)
    cfg = dict(mt.cfg)
    cfg.update(key="zzen", name="測試卷", prefix="zn", stats_code="zn", out_dir="web/zzen",
               name_en="Test Book", sections_en=[f"Section {i}" for i in range(1, len(mt.cfg["sections"]) + 1)])
    cfg.pop("review_sheet", None)
    json.dump(cfg, open(ZB / "book.json", "w", encoding="utf-8"), ensure_ascii=False)
    kb = strip_en(mt.load("knowledge.json"))
    recs = kb["records"]

    # 正常資料：前 3 筆有片段的事件
    good = []
    for r in recs:
        if r["type"] == "event" and len(good) < 3:
            ch, av = r["anchor_ref"]
            tm, frag = first_clause(ch, av)
            if tm:
                r["fragment_en"] = tm
                r["note_en"] = f"Test note written for this check. The fragment is {tm} and it comes from chapter {ch}."
                r["note_ext_en"] = "An extra note with no scripture words."
                good.append(r["id"])
    check(len(good) == 3, f"選出 3 筆英文片段：{good}")

    # 做壞的資料：複製一筆事件、改 id
    base = next(r for r in recs if r["id"] == good[0])
    bc, bv = base["anchor_ref"]

    def bad_rec(tag, **kw):
        r = json.loads(json.dumps(base))
        r["id"] = "BAD-" + tag
        r.pop("note_en", None); r.pop("note_ext_en", None)
        r.update(kw)
        recs.append(r)
        return r["id"]

    expect = {}
    # 超過 20 字：找全卷第一節整節超過 20 字、且在資料範圍內可用的節（改資料範圍到該節）
    for c, vs in T.items():
        hit = next((v for v, t in vs.items() if t and en_word_count(t[slice(*span_en(t, 0, len(pieces_en(t)) - 1))]) > 20), None)
        if hit:
            t = T[c][hit]
            expect[bad_rec("LONG", ref=[int(c), int(hit), int(hit)], anchor_ref=[int(c), int(hit)],
                           fragment_en=to_tmpl_en(T, c, hit, 0, len(pieces_en(t)) - 1))] = "超過 20 個單字"
            break
    m = re.fullmatch(r"\{\{qe:(\d+):(\d+):(\d+):(\d+)\}\}", base["fragment_en"])
    c0, v0, a0, b0 = map(int, m.groups())
    expect[bad_rec("MID", fragment_en=f"{{{{qe:{c0}:{v0}:{a0 + 2}:{b0}}}}}")] = "起點不在子句開頭"
    other_ch = 5 if c0 != 5 else 6
    tm5, _ = first_clause(other_ch, 3)
    expect[bad_rec("RANGE", fragment_en=tm5)] = "不在資料範圍"
    expect[bad_rec("EMPTY", ref=[17, 20, 22], anchor_ref=[17, 20], fragment_en="{{qe:17:21:0:5}}")] = "空節"
    dup = None
    for c, vs in T.items():
        for v, t in vs.items():
            for k in range(len(pieces_en(t))):
                f = t[slice(*span_en(t, k, k))]
                if en_word_count(f) >= 2 and BOOK_EN.count(f) > 1:
                    dup = (c, v, k)
                    break
            if dup:
                break
        if dup:
            break
    c, v, k = dup
    expect[bad_rec("DUP", ref=[int(c), int(v), int(v)], anchor_ref=[int(c), int(v)], fragment_en=to_tmpl_en(T, c, v, k, k))] = "出現"
    expect[bad_rec("QUOTE", note_en="He said “hello” here, typed by hand.")] = "手打的雙引號"
    # 5 字以上照抄：由程式從錨點節取出 6 個單字（不手打）
    words6 = " ".join(re.findall(r"[A-Za-z’]+", T[str(bc)][str(bv)])[:6])
    expect[bad_rec("RUN", note_en=f"Summary: {words6} and more.")] = "未經模板的 BSB 字句"
    # 仿經文：程式取本章一個 9 字以上的子句，只改第 5 個字
    fz = None
    for v, t in T[str(bc)].items():
        for k in range(len(pieces_en(t))):
            w = re.findall(r"[A-Za-z]+", t[slice(*span_en(t, k, k))])
            if len(w) >= 9:
                fz = w[:9]
                break
        if fz:
            break
    fz[4] = "zzzz"
    expect[bad_rec("FUZZY", note_en=" ".join(fz) + ".")] = "疑似仿經文"
    json.dump(kb, open(ZB / "knowledge.json", "w", encoding="utf-8"), ensure_ascii=False)

    rc, out = run("verify.py")
    rep = json.load(open(ZB / "verify_report.json", encoding="utf-8"))
    res = {x["id"]: x for x in rep["results"]}
    for i in good:
        check(res[i]["passed"], f"英文正常資料 {i} 通過 verify {res[i]['issues']}")
    for i, want in expect.items():
        check(not res[i]["passed"] and any(want in s for s in res[i]["issues"]), f"{i} 被擋下（{want}）：{res[i]['issues'][:2]}")
    others = [x for x in rep["results"] if not x["passed"] and not x["id"].startswith("BAD-")]
    check(not others, f"其他資料不受影響（未通過 {len(others)} 筆）")

    rc, out = run("generate.py")
    check(rc == 0, "generate 成功")
    q = json.load(open(ZB / "questions.json", encoding="utf-8"))
    en_loc = [x for x in q["locate"] if "prompt_en" in x]
    check(len(en_loc) == 3 and all(x["explanation_en"] and "{{" not in x["explanation_en"] and "“" in x["explanation_en"] for x in en_loc),
          f"questions.json 經文定位有 3 題英文（prompt_en、展開後的 explanation_en）")
    check(all(x["prompt_en"] in T[x["ref_en"].split(":")[0]][x["ref_en"].split(":")[1]] for x in en_loc), "prompt_en 位於所標的 BSB 節")
    cards_en = [it for o in q["order"] for it in o["items"] if "card_en" in it]
    check(q.get("name_en") == "Test Book" and len(q.get("sections_en", [])) == len(q["sections"]), "questions.json 有 name_en、sections_en")
    print(f"  事件排序含英文的卡片：{len(cards_en)} 張（視亂數選到的事件而定）")
    check(all("card_en" not in it or it["card_en"] in BOOK_EN for o in q["order"] for it in o["items"]), "card_en 為 BSB 原文")

    rc, out = run("audit_scripture.py")
    check(rc == 0, "audit 通過：" + out.strip().splitlines()[0])
    rc, out = run("build_web.py")
    check(rc == 0, "build_web 成功")
    html = (ZW / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script[^>]*>\s*const DATA\s*=\s*(\{.*?\});', html, re.S).group(1).replace("<\\/", "</")) \
        if re.search(r"const DATA\s*=", html) else None
    if data is None:
        blob = html[html.index('{"book"'):]
        data = json.JSONDecoder().raw_decode(blob.replace("<\\/", "</"))[0]
    loc_en = [x for x in data["locate"] if "frag_en" in x]
    check(len(loc_en) == 3 and all(x["ctx_en"] and x["note_en"] and x["frag_en"] == T[str(x["ch"])][str(x["v_en"])][x["hl_en"][0]:x["hl_en"][1]] for x in loc_en),
          "網頁資料有 frag_en（等於 BSB 原文切片）、ctx_en、note_en")
    check(data.get("name_en") == "Test Book" and "sections_en" in data, "網頁資料有 name_en、sections_en")

    # 竄改英文題目 → audit、build 都要失敗
    qq = json.load(open(ZB / "questions.json", encoding="utf-8"))
    x = next(x for x in qq["locate"] if "prompt_en" in x)
    x["prompt_en"] = x["prompt_en"].replace("e", "a", 1)
    json.dump(qq, open(ZB / "questions.json", "w", encoding="utf-8"), ensure_ascii=False)
    check(run("audit_scripture.py")[0] != 0, "竄改英文題目後 audit 失敗")
    check(run("build_web.py")[0] != 0, "竄改英文題目後 build_web 中止")
finally:
    shutil.rmtree(ZB, ignore_errors=True)
    shutil.rmtree(ZW, ignore_errors=True)

print("全部通過" if not fails else f"失敗 {len(fails)} 項")
sys.exit(1 if fails else 0)
