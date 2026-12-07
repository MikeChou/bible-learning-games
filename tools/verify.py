"""驗證知識資料庫：每筆資料的錨點必須逐字出現在所標章節範圍內。

用法：python3 tools/verify.py data/matthew_cuv.json data/knowledge_matthew.json
輸出：data/verify_report.json，並在終端機列出未通過項目。
"""
import json
import sys


def main(text_path, kb_path, out_path="data/verify_report.json"):
    text = json.load(open(text_path, encoding="utf-8"))["chapters"]
    kb = json.load(open(kb_path, encoding="utf-8"))
    results = []
    ids = set()
    for r in kb["records"]:
        issues = []
        if r["id"] in ids:
            issues.append("重複的 id")
        ids.add(r["id"])
        ch, vs, ve = r["ref"]
        chap = text.get(str(ch))
        if chap is None:
            issues.append(f"第 {ch} 章不存在")
            found = []
        else:
            if str(vs) not in chap or str(ve) not in chap or vs > ve:
                issues.append(f"節數範圍 {vs}-{ve} 不存在於第 {ch} 章（共 {len(chap)} 節）")
            found = [int(v) for v in range(vs, ve + 1)
                     if str(v) in chap and r["anchor"] in chap[str(v)]]
            if not found:
                # 錨點可能跨節：把範圍內經文接起來再找
                joined = "".join(chap.get(str(v), "") for v in range(vs, ve + 1))
                if r["anchor"] not in joined:
                    issues.append("錨點未出現在所標範圍內")
                    # 協助修正：找出錨點在全書實際出現的位置
                    elsewhere = [f"{c}:{v}" for c, cv in text.items()
                                 for v, t in cv.items() if r["anchor"] in t]
                    if elsewhere:
                        issues.append("錨點實際出現於：" + "、".join(elsewhere[:8]))
        if r.get("prompt") and chap is not None:
            joined = "".join(chap.get(str(v), "") for v in range(vs, ve + 1))
            if r["prompt"] not in joined.replace("「", "").replace("」", ""):
                issues.append("自訂題目文字（prompt）不是所標經文的逐字片段")
        if r["type"] == "verse" and not issues:
            r_text = "".join(chap[str(v)] for v in range(vs, ve + 1))
        else:
            r_text = None
        results.append({
            "id": r["id"], "type": r["type"], "title": r["title"],
            "ref": f"{ch}:{vs}" + ("" if vs == ve else f"-{ve}"),
            "anchor": r["anchor"], "anchor_verses": found,
            "verse_text": r_text,
            "passed": not issues, "issues": issues,
        })
    passed = sum(x["passed"] for x in results)
    report = {"total": len(results), "passed": passed,
              "failed": len(results) - passed, "results": results}
    json.dump(report, open(out_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"共 {len(results)} 筆，通過 {passed}，未通過 {len(results) - passed}")
    for x in results:
        if not x["passed"]:
            print(x["id"], x["title"], x["ref"], "｜", "；".join(x["issues"]))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
