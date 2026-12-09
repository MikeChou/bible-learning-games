"""驗證知識資料庫（D-011：經文一律由程式從原文取出）。

檢查項目：
1. ref 章節範圍存在；anchor_ref（錨點節）落在範圍內。錨點文字不儲存，一律由程式從原文取出。
2. 引文模板 {{q:章:節:起:迄}} 指向存在的經文且範圍有效。
3. 編者文字（標題、線索、解說、自訂題目）不得含手打的「」，
   也不得含與經文逐字相同 >= 6 字的片段（必須改用引文模板）；人物、地點名稱除外。

用法：python3 tools/verify.py [--book matthew]
輸入：books/<key>/cuv.json、books/<key>/knowledge.json
輸出：books/<key>/verify_report.json
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from scripture import Q_RE, find_runs, render  # noqa: E402
from books import get_book  # noqa: E402

EDITOR_FIELDS = ("title", "note", "note_ext", "prompt")
PUNCT = re.compile(r"[\s，。、；：？！「」『』（）─－•．,.;:?!()]")
FUZZY_MIN, FUZZY_RATIO = 6, 0.75
PLACEHOLDER = re.compile(r"[A-Za-z]{1,2}")   # 來源檔中只有一兩個英文字母的節＝佔位，不是經文


def normalized_hits(segment_text, chapters_text):
    """去掉標點與引號後，找與經文逐字相同 >= 6 字的片段（抓夾著標點的照抄）。"""
    s = PUNCT.sub("", segment_text)
    hits, i = [], 0
    while i + 6 <= len(s):
        if s[i:i + 6] in chapters_text:
            j = i + 6
            while j < len(s) and s[i:j + 1] in chapters_text:
                j += 1
            hits.append(s[i:j])
            i = j
        else:
            i += 1
    return hits


def fuzzy_hits(segment_text, verses):
    """仿經文偵測：編者文字的子句與某節經文相似度 >= 0.75，卻不是原文。"""
    out = []
    for clause in re.split(r"[，。；：、！？]", segment_text):
        c = PUNCT.sub("", clause)
        if len(c) < FUZZY_MIN:
            continue
        for vt in verses:
            v = PUNCT.sub("", vt)
            if c in v:
                continue
            for k in range(0, max(1, len(v) - len(c) + 1)):
                w = v[k:k + len(c) + 2]
                if difflib.SequenceMatcher(None, c, w).ratio() >= FUZZY_RATIO:
                    out.append((clause, w))
                    break
            else:
                continue
            break
    return out


RULES = json.load(open(os.path.join(os.path.dirname(__file__), "fragment_rules.json"), encoding="utf-8"))


def frag_len(s):
    return len(PUNCT.sub("", s)) if RULES["count_excludes_punctuation"] else len(s)


def check_one_fragment(tmpl, text, label, ref=None):
    """方案 A 片段檢查：模板、長度、斷句、禁用字元、範圍。回傳 (片段文字, 問題清單)。"""
    out = []
    m = Q_RE.fullmatch(tmpl)
    if not m:
        return "", [f"{label} 不是單一引文模板"]
    ch, v, a, b = map(int, m.groups())
    t = text.get(str(ch), {}).get(str(v))
    if t is None or not (0 <= a < b <= len(t)):
        return "", [f"{label} 模板指向無效位置"]
    frag = t[a:b]
    bc = RULES["clause_boundary_chars"]
    if a > 0 and t[a - 1] not in bc:
        out.append(f"{label} 起點不在句子開頭：…{t[max(0, a - 3):a]}｜{frag[:6]}")
    if b < len(t) and t[b] not in bc and frag[-1] not in bc:
        out.append(f"{label} 終點斷在半句：{frag[-6:]}｜{t[b:b + 3]}…")
    if frag_len(frag) > RULES["max_chars_per_fragment"]:
        out.append(f"{label} 超過 {RULES['max_chars_per_fragment']} 字（{frag_len(frag)} 字）")
    for c in RULES["forbid_in_fragment"]:
        if c in frag:
            out.append(f"{label} 含禁用字元「{c}」（括號注釋）")
    if ref is not None:
        rc, rs, re_ = ref
        if ch != rc or not (rs <= v <= re_):
            out.append(f"{label} 的經文 {ch}:{v} 不在資料範圍 {rc}:{rs}-{re_} 內")
    return frag, out


def check_fragments(r, text):
    issues = []
    book = "".join(vv for c in text.values() for vv in c.values())
    if r["type"] in ("event", "verse"):
        if not r.get("fragment"):
            issues.append("缺少題目片段（方案 A）")
        else:
            frag, iss = check_one_fragment(r["fragment"], text, "題目片段", r["ref"])
            issues += iss
            if frag and RULES["locate_fragment_must_be_unique_in_book"] and book.count(frag) > 1:
                issues.append(f"題目片段在本卷出現 {book.count(frag)} 次，經文定位答案會有爭議")
    if r["type"] == "person" and not r.get("pending"):
        clues = r.get("clue_fragments", [])
        if not clues:
            issues.append("缺少人物線索")
        for k, clue in enumerate(clues, 1):
            if len(clue) > RULES["max_fragments_per_clue"]:
                issues.append(f"線索{k} 超過 {RULES['max_fragments_per_clue']} 段")
            total = 0
            for j, tm in enumerate(clue, 1):
                frag, iss = check_one_fragment(tm, text, f"線索{k}-{j}")
                issues += iss
                total += frag_len(frag)
                for n in r.get("name_terms", []):
                    if n in frag:
                        issues.append(f"線索{k}-{j} 洩漏答案名字「{n}」")
            if total > RULES["max_chars_per_clue"]:
                issues.append(f"線索{k} 合計超過 {RULES['max_chars_per_clue']} 字（{total} 字）")
    return issues


def main(book):
    text = book.text()
    kb = book.load("knowledge.json")
    out_path = book.path("verify_report.json")
    names = {r["title"] for r in kb["records"] if r["type"] in ("person", "place")}
    names |= set(kb.get("names", []))   # 知識資料庫另列的人名、地名（編者文字提到時不算照抄經文）
    results, ids = [], set()
    for r in kb["records"]:
        issues = []
        if r["id"] in ids:
            issues.append("重複的 id")
        ids.add(r["id"])
        ch, vs, ve = r["ref"]
        chap = text.get(str(ch))
        if chap is None or str(vs) not in chap or str(ve) not in chap or vs > ve:
            issues.append(f"章節範圍 {ch}:{vs}-{ve} 不存在")
        ach, av = r.get("anchor_ref", [None, None])
        if ach != ch or not (vs <= (av or 0) <= ve):
            issues.append("anchor_ref 不在所標範圍內")
        anchor_text = text.get(str(ach), {}).get(str(av), "")
        # 來源檔的佔位節（例：使徒行傳 1:25、4:30 原檔只有「a」）：遊戲會顯示前後文，錨點不得緊鄰或就是佔位節
        for dv in (-1, 0, 1):
            if PLACEHOLDER.fullmatch(text.get(str(ach), {}).get(str((av or 0) + dv), "-")):
                issues.append(f"錨點 {ach}:{av} 緊鄰來源檔佔位節 {ach}:{(av or 0) + dv}（前後文會顯示錯誤）")

        fields = [(f, r.get(f)) for f in EDITOR_FIELDS]
        fields += [(f"clue{k + 1}", c) for k, c in enumerate(r.get("clues", []))]
        for f, s in fields:
            if not s:
                continue
            for m in Q_RE.finditer(s):
                qc, qv, a, b = map(int, m.groups())
                t = text.get(str(qc), {}).get(str(qv))
                if t is None or not (0 <= a < b <= len(t)):
                    issues.append(f"{f} 的引文模板無效：{m.group(0)}")
            if "「" in Q_RE.sub("", s) or "」" in Q_RE.sub("", s):
                issues.append(f"{f} 含手打的引號（引文必須用模板）")
            if r["type"] in ("person", "place") and f == "title":
                continue
            masked = s
            for n in sorted(names, key=len, reverse=True):
                masked = masked.replace(n, "\0" * len(n))
            runs = find_runs(masked, text, [(ch, v) for v in range(vs, ve + 1)])
            for i, j, *_ in runs:
                issues.append(f"{f} 含未經模板的經文字句：{masked[i:j]}")
            plain = Q_RE.sub("", masked).replace("\0", "")
            chap_text = PUNCT.sub("", "".join(text[str(ch)].values()))
            for h in normalized_hits(plain, chap_text):
                issues.append(f"{f} 含夾著標點的經文字句（需用模板）：{h}")
            for clause, w in fuzzy_hits(plain, list(text[str(ch)].values())):
                issues.append(f"{f} 疑似仿經文（與原文相似卻不同）：{clause} ≈ {w}")
        issues += check_fragments(r, text)
        results.append({
            "id": r["id"], "type": r["type"],
            "title": render(r["title"], text), "ref": f"{ch}:{vs}" + ("" if vs == ve else f"-{ve}"),
            "anchor_ref": f"{ach}:{av}", "anchor_text": anchor_text,
            "passed": not issues, "issues": issues,
        })
    passed = sum(x["passed"] for x in results)
    report = {"total": len(results), "passed": passed,
              "failed": len(results) - passed, "results": results}
    json.dump(report, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"共 {len(results)} 筆，通過 {passed}，未通過 {len(results) - passed}")
    for x in results:
        if not x["passed"]:
            print(x["id"], x["title"], x["ref"], "｜", "；".join(x["issues"]))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(get_book(description="驗證知識資料庫")))
