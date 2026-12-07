"""把資料庫、驗證結果、AI 審核合併成人工審核表（.xlsx）。

用法：python3 tools/build_review_sheet.py
輸出：review/馬太福音題庫審核表.xlsx
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from scripture import render  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

PENDING = {"P09": "三條線索也適用於另一位馬利亞（雅各和約西的母親），馬太福音裡沒有只屬於抹大拉馬利亞的細節。建議：刪除這筆，或改成問「哪兩位婦女」"}
TYPE_ZH = {"event": "事件", "person": "人物", "verse": "金句", "place": "地點"}


def main():
    kb = json.load(open("data/knowledge_matthew.json", encoding="utf-8"))
    ver = {x["id"]: x for x in json.load(open("data/verify_report.json", encoding="utf-8"))["results"]}
    rev = json.load(open("data/ai_review_v04.json", encoding="utf-8"))
    rv = {}
    for it in rev["items"]:
        rv.setdefault(it["id"], []).append(it)
    q = json.load(open("data/questions_matthew.json", encoding="utf-8"))
    text = json.load(open("data/matthew_cuv.json", encoding="utf-8"))["chapters"]

    wb = Workbook()
    ws = wb.active
    ws.title = "資料審核"
    head = ["編號", "類型", "標題（v0.5）", "章節", "AI 審核", "Claude 處理", "你的決定", "你的意見",
            "AI 指出的問題", "經外／詮釋說明（需你確認）", "解說（經文可驗證）", "線索（人物）", "錨點經文（程式取自原文）", "嚴重度", "程式驗證"]
    ws.append(head)
    order = {"high": 0, "medium": 1, "low": 2, None: 3}
    for r in kb["records"]:
        items = rv.get(r["id"], [])
        flags = [i for i in items if i.get("verdict") == "flag"]
        verdict = "需注意" if flags else ("通過" if items else "未審")
        sev = min((i.get("severity") for i in flags), key=lambda s: order.get(s, 3), default=None)
        v = ver[r["id"]]
        anchor_text = f'{v["anchor_ref"]} {v["anchor_text"]}' 
        if r["id"] in PENDING:
            handled = "待你判斷：" + PENDING[r["id"]]
        elif r.get("note_ext"):
            handled = "已把經外／詮釋內容拆到 J 欄，請確認是否保留"
        elif flags:
            handled = "已依建議修正（v0.5）"
        else:
            handled = ""
        if r.get("locate") is False:
            handled = (handled + "；" if handled else "") + "已排除於經文定位題：" + r.get("locate_excluded_reason", "")
        ws.append([
            r["id"], TYPE_ZH[r["type"]], render(r["title"], text), v["ref"], verdict, handled, None, None,
            "\n".join(i["issue"] for i in flags), render(r.get("note_ext", ""), text), render(r.get("note", ""), text),
            "\n".join(render(c, text) for c in r.get("clues", [])), anchor_text,
            {"high": "高", "medium": "中", "low": "低"}.get(sev, ""),
            "通過" if v["passed"] else "未通過",
        ])
    n = ws.max_row
    dv = DataValidation(type="list", formula1='"通過,修改,刪除"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{n}")

    # 題目層級的標記（經文定位、事件排序）
    ws2 = wb.create_sheet("題目標記")
    ws2.append(["題號", "目前題目（v0.5）", "AI 指出的問題", "Claude 處理", "你的決定", "你的意見", "嚴重度"])
    qmap = {x["qid"]: x for x in q["locate"]}
    qmap.update({x["qid"]: x for x in q["order"]})
    for qid, items in rv.items():
        if not (qid.startswith("LOC-") or qid.startswith("ORD-")):
            continue
        for i in items:
            if i.get("verdict") != "flag":
                continue
            qq = qmap.get(qid)
            if qq is None:
                prompt, handled = "（已排除，不出這題）", "已排除於經文定位題"
            else:
                prompt = qq.get("prompt") or " → ".join(it["title"] for it in qq.get("items", []))
                handled = "已依建議修正（v0.5）"
            ws2.append([qid, prompt, i["issue"], handled, None, None,
                        {"high": "高", "medium": "中", "low": "低"}.get(i.get("severity"), "")])
    dv2 = DataValidation(type="list", formula1='"通過,修改,刪除"', allow_blank=True)
    ws2.add_data_validation(dv2)
    dv2.add(f"E2:E{max(ws2.max_row, 2)}")

    widths = {"A": 7, "B": 6, "C": 28, "D": 9, "E": 8, "F": 30, "G": 9, "H": 24,
              "I": 40, "J": 32, "K": 36, "L": 36, "M": 48, "N": 6, "O": 8}
    for sh, wmap in ((ws, widths), (ws2, {"A": 9, "B": 40, "C": 44, "D": 22, "E": 9, "F": 24, "G": 6})):
        for col, w in wmap.items():
            sh.column_dimensions[col].width = w
        for c in sh[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="F3F3F3")
        for row in sh.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        sh.freeze_panes = "B2"

    os.makedirs("review", exist_ok=True)
    out = "review/馬太福音題庫審核表.xlsx"
    wb.save(out)
    flagged = sum(1 for r in kb["records"] if any(i.get("verdict") == "flag" for i in rv.get(r["id"], [])))
    print(out, "資料", len(kb["records"]), "筆，需注意", flagged, "筆；題目標記", ws2.max_row - 1, "筆")


if __name__ == "__main__":
    main()
