"""產生給外部 AI（例如 ChatGPT）的審核包：審核指令＋題目＋程式取出的前後文；另附全卷原文。
所有經文一律由程式從 books/<key>/cuv.json 取出（D-011）。
用法：python3 tools/make_external_review.py --book acts 輸出資料夾
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402

book = get_book(description="產生外部 AI 審核包")
out = book.args[0] if book.args else str(book.path("review/external"))
os.makedirs(out, exist_ok=True)
text = book.text()
q = book.load("questions.json")
kb = book.load("knowledge.json")
handled = book.load("review/review_handling.json")
nch = len(text)


def v(ch, vs):
    t = text.get(str(ch), {}).get(str(vs))
    return t


def ctx(ref):
    ch, vs = map(int, ref.split(":"))
    lines = []
    for c, x in ((ch, vs - 1), (ch, vs), (ch, vs + 1)):
        t = v(c, x)
        if t is None:  # 跨章
            if x < 1 and c > 1:
                c, x = c - 1, len(text[str(c - 1)])
            elif c < nch and x > len(text[str(c)]):
                c, x = c + 1, 1
            else:
                continue
            t = v(c, x)
        mark = "▶" if (c, x) == (ch, vs) else "　"
        lines.append(f"{mark} {c}:{x} {t}")
    return "\n".join(lines)


L = []
L.append(f"# {book.name}題庫 v{kb['version']} — 外部 AI 審核包\n")
L.append("（本檔由程式產生；所有經文均由程式從和合本原文檔取出。審核時請以本檔與附檔「" + book.name + "和合本原文.md」為唯一經文依據。）\n")
L.append("""## 審核指令（請完整閱讀後開始）

你是獨立審核者，代替專案負責人做「人工審核」前的把關。這是一個中文聖經學習遊戲，題目已經過程式檢查與另一個 AI（Claude）三輪審核；請你以不同的角度再審一次。

### 遊戲說明
- 「這是第幾章？」（經文定位）：玩家只看到一段和合本原文片段，要在章節條上選出它在第幾章。答對 100 分、答錯 0 分。答完顯示出處、前後文（前一節、本節、後一節）、說明，以及標為「經外／詮釋」的補充。
- 事件排序：玩家把 3～5 張原文片段卡片排成事件發生的先後；本檔中的卡片已依正確順序排列（遊戲中會打亂）。每張放對 20 分。
- 對象：個人自學者，以及主日學老師、小組長（投影帶領團體）。
- 分段：1–7 教會誕生｜8–12 福音擴展｜13–15 宣教啟程｜16–21 福音入歐｜22–28 羅馬見證

### 原則
1. 不要憑記憶引用或改寫經文；需要看經文時，查附檔「""" + book.name + """和合本原文.md」。你的回覆中指出經文時只寫出處（例如 9:3），不要貼經文句子。
2. 片段文字本身是和合本原文，不要建議改寫片段的文字；若片段不好，請建議改選哪一節（寫出處即可）。
3. 本版和合本的分節、異文以附檔為準（例如本檔的 1:25、4:30 是來源檔的佔位內容，不是經文；8:37、28:29 是古卷異文）。

### 請逐題檢查
經文定位：
- 辨識度：熟悉本書的人只看片段，能否判斷是哪一章？其他章有沒有極易混淆的內容？
- 難度是否合適（太難到幾乎猜不到，或太簡單到沒意思）？
- 說明是否正確：事實、人物、地點、章節出處都要用附檔核對；語氣是否適合教會、主日學使用；是否有過度推論或爭議立場。
- 「經外／詮釋」是否屬常見、持平的看法。
事件排序：
- 卡片順序是否就是事件發生的先後；有沒有會引起爭議的組合（例如某張是後來的回顧或講論）。
- 每張卡片單獨看能否辨識；整組是否好玩、難度合適。

另外請整體評估：題目分布、趣味性、對帶領者是否好用；有沒有你認為應該加入的重要事件（寫出處）。

### 回覆格式
請先用 3～6 句寫整體評估，然後只輸出一個 JSON 程式碼區塊（每一題、每一組各一筆，共 """ + str(len(q["locate"]) + len(q["order"])) + """ 筆）：

```json
{
  "reviewer": "ChatGPT",
  "model": "你的模型名稱與版本",
  "kb_version": \"""" + kb["version"] + """\",
  "summary": "整體評估",
  "missing_events": ["建議加入的事件，寫出處與一句說明"],
  "items": [
    {"id": "LOC-E01", "verdict": "pass 或 flag", "severity": "high／medium／low 或 null",
     "clue_sufficient": true, "difficulty_ok": true,
     "issue": "問題說明（pass 可簡述）", "evidence": "出處，例如 1:3; 1:10-11", "suggestion": "建議"}
  ]
}
```
- severity：high＝答案或說明有錯、會誤導；medium＝辨識度不足、難度明顯不當或說明不精確；low＝措辭等小問題。
- 事件排序的 clue_sufficient 填 null。
- 如果一次輸出不完，請分段輸出，每段都是可解析的 JSON，並在最後說明共幾段。
""")
L.append("\n## 一、經文定位（" + str(len(q["locate"])) + " 題）\n")
for x in q["locate"]:
    L.append(f"### {x['qid']}　答案：第 {x['answer_chapter']} 章（第 {x['section']} 段 {x['section_name']}）")
    L.append(f"- 玩家看到的片段：{x['prompt']}")
    L.append(f"- 出處：{x['ref']}　難度：{x['difficulty']}")
    L.append(f"- 說明：{x['explanation'] or '（無）'}")
    if x.get("explanation_ext"):
        L.append(f"- 經外／詮釋：{x['explanation_ext']}")
    if handled.get(x["qid"]):
        L.append(f"- 前次審核處理：{handled[x['qid']]}")
    L.append("- 前後文（▶ 為本節）：\n```\n" + ctx(x["ref"]) + "\n```\n")
L.append("\n## 二、事件排序（" + str(len(q["order"])) + " 組）\n")
for o in q["order"]:
    L.append(f"### {o['qid']}　範圍：{o['scope']}")
    for k, it in enumerate(o["items"], 1):
        L.append(f"{k}. {it['card']}（{it['ref']}）")
    if handled.get(o["qid"]):
        L.append(f"- 前次審核處理：{handled[o['qid']]}")
    L.append("")
p1 = os.path.join(out, f"{book.name}題庫審核包_v{kb['version']}.md")
open(p1, "w", encoding="utf-8").write("\n".join(L) + "\n")

T = [f"# {book.name}和合本原文\n", "（和合本繁體 ChiUn，公版；由程式自原文檔輸出，僅移除斷詞空白。1:25、4:30 為來源檔佔位內容，非經文。）\n"]
for c, vs in text.items():
    T.append(f"\n## 第 {c} 章\n")
    for n, t in vs.items():
        T.append(f"{c}:{n} {t}")
p2 = os.path.join(out, f"{book.name}和合本原文.md")
open(p2, "w", encoding="utf-8").write("\n".join(T) + "\n")
print(p1, os.path.getsize(p1)); print(p2, os.path.getsize(p2))
