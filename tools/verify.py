"""驗證知識資料庫（D-011：經文一律由程式從原文取出）。

檢查項目：
1. ref 章節範圍存在；anchor_ref（錨點節）落在範圍內。錨點文字不儲存，一律由程式從原文取出。
2. 引文模板 {{q:章:節:起:迄}} 指向存在的經文且範圍有效。
3. 編者文字（標題、線索、解說、自訂題目）不得含手打的「」，
   也不得含與經文逐字相同 >= 6 字的片段（必須改用引文模板）；人物、地點名稱除外。

用法：python3 tools/verify.py data/matthew_cuv.json data/knowledge_matthew.json
輸出：data/verify_report.json
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from scripture import Q_RE, find_runs, render  # noqa: E402

EDITOR_FIELDS = ("title", "note", "note_ext", "prompt")
PUNCT = re.compile(r"[\s，。、；：？！「」『』（）─－•．,.;:?!()]")
FUZZY_MIN, FUZZY_RATIO = 6, 0.75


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


def main(text_path, kb_path, out_path="data/verify_report.json"):
    text = json.load(open(text_path, encoding="utf-8"))["chapters"]
    kb = json.load(open(kb_path, encoding="utf-8"))
    names = {r["title"] for r in kb["records"] if r["type"] in ("person", "place")}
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
    sys.exit(main(*sys.argv[1:]))
