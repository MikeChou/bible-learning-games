"""人工審核表（方案 A，v0.6 起）：以「玩家看到的題目」為單位。

用法：python3 tools/build_review_sheet.py [--book matthew] [審核結果檔]
輸出：books/<key>/ 下 book.json 的 review_sheet（馬太福音：review/馬太福音題庫審核表.xlsx）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

SEV = {"high": "高", "medium": "中", "low": "低"}


def style(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="F3F3F3")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"


def dropdown(ws, col):
    dv = DataValidation(type="list", formula1='"通過,修改,刪除"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}2:{col}{max(ws.max_row, 2)}")


def main(book, review_path=None):
    review_path = review_path or book.path("review/ai_review_v06.json")
    q = book.load("questions.json")
    kb = {r["id"]: r for r in book.load("knowledge.json")["records"]}
    rv = {}
    if os.path.exists(review_path):
        for it in json.load(open(review_path, encoding="utf-8"))["items"]:
            rv.setdefault(it["id"], []).append(it)
    handled = {}
    if os.path.exists(book.path("review/review_handling.json")):
        handled = json.load(open(book.path("review/review_handling.json"), encoding="utf-8"))

    def ai(qid):
        items = rv.get(qid, [])
        flags = [i for i in items if i.get("verdict") == "flag"]
        verdict = "需注意" if flags else ("通過" if items else "未審")
        sev = ", ".join(sorted({SEV.get(i.get("severity"), "") for i in flags} - {""}))
        issue = "\n".join(i["issue"] for i in flags)
        suff = [i.get("clue_sufficient") for i in items if i.get("clue_sufficient") is not None]
        suff_s = "" if not suff else ("足夠" if all(suff) else "不足")
        return verdict, sev, issue, suff_s

    wb = Workbook()
    ws = wb.active
    ws.title = "經文定位"
    ws.append(["題號", "玩家看到的題目（原文片段）", "出處", "答案章", "AI 審核", "片段是否足以判斷", "Claude 處理",
               "你的決定", "你的意見", "AI 指出的問題", "內部標題（不顯示）", "說明（顯示時標為說明）", "經外／詮釋（需你確認）", "嚴重度"])
    for x in q["locate"]:
        v, sev, issue, suff = ai(x["qid"])
        ws.append([x["qid"], x["prompt"], x["ref"], x["answer_chapter"], v, suff, handled.get(x["qid"], ""), None, None,
                   issue, x["internal_title"], x["explanation"], x.get("explanation_ext", ""), sev])
    dropdown(ws, "H")
    style(ws, {"A": 9, "B": 34, "C": 7, "D": 6, "E": 8, "F": 10, "G": 26, "H": 9, "I": 22,
               "J": 40, "K": 26, "L": 32, "M": 28, "N": 6})

    ws2 = wb.create_sheet("事件排序")
    ws2.append(["組別", "範圍", "卡片（正確順序，遊戲中會打亂）", "AI 審核", "Claude 處理", "你的決定", "你的意見", "AI 指出的問題"])
    for o in q["order"]:
        v, sev, issue, _ = ai(o["qid"])
        cards = "\n".join(f"{k}. {it['card']}（{it['ref']}）" for k, it in enumerate(o["items"], 1))
        ws2.append([o["qid"], o["scope"], cards, v, handled.get(o["qid"], ""), None, None, issue])
    dropdown(ws2, "F")
    style(ws2, {"A": 9, "B": 12, "C": 50, "D": 8, "E": 26, "F": 9, "G": 22, "H": 40})

    ws3 = wb.create_sheet("猜人物（第二階段）")
    ws3.append(["題號", "答案", "線索（依序出現）", "AI 審核", "線索是否足以猜出", "Claude 處理",
                "你的決定", "你的意見", "AI 指出的問題", "說明", "經外／詮釋（需你確認）"])
    for w in q.get("who", []):
        v, sev, issue, suff = ai(w["qid"])
        clues = "\n".join(f"線索{k}：" + " …… ".join(f"{f['text']}（{f['ref']}）" for f in c)
                          for k, c in enumerate(w["clues"], 1))
        ws3.append([w["qid"], w["answer"], clues, v, suff, handled.get(w["qid"], ""), None, None, issue,
                    w.get("explanation", ""), w.get("explanation_ext", "")])
    for rid, r in kb.items():
        if r.get("pending"):
            ws3.append(["WHO-" + rid, r["title"], "（未出題）", "", "", "待你判斷：" + r["pending"], None, None, "", "", ""])
    dropdown(ws3, "G")
    style(ws3, {"A": 9, "B": 14, "C": 52, "D": 8, "E": 10, "F": 26, "G": 9, "H": 22, "I": 40, "J": 30, "K": 28})

    os.makedirs("review", exist_ok=True)
    out = book.path(book.cfg.get("review_sheet", f"review/{book.name}題庫審核表.xlsx"))
    wb.save(out)
    nflag = sum(1 for items in rv.values() if any(i.get("verdict") == "flag" for i in items))
    print(out, f"經文定位 {len(q['locate'])}、事件排序 {len(q['order'])}、猜人物 {len(q.get('who', []))}；AI 標記 {nflag} 題")


if __name__ == "__main__":
    b = get_book(description="產生人工審核表")
    main(b, *b.args)
