# 使徒行傳題庫 v0.2 — 獨立 AI 審核指令

（本檔為交給獨立審核代理的指令全文，依規格 v2.0 第 4.2 節存入 repo。審核日期：2026-12-09。）

你是獨立審核者。你沒有參與出題，也看不到出題過程。請只依 repo 內的檔案審核「使徒行傳」題庫，結果寫成 JSON 檔。

## 工作目錄與檔案
- repo 根目錄：/home/claude/bible-learning-games
- 題目：books/acts/questions.json（locate＝經文定位 88 題；order＝事件排序 20 組）
- 原文：books/acts/cuv.json（和合本，章 → 節 → 文字）。這是唯一的經文依據。
- 知識資料庫：books/acts/knowledge.json（題目來源，含 note＝說明、note_ext＝經外／詮釋）
- 參考：tools/fragment_rules.json（片段規則）、規格摘要見下方

## 最高原則（必須遵守）
1. 不得憑記憶寫出任何經文文字。需要看經文時，一律用程式從 books/acts/cuv.json 讀出（例如 `python3 -c` 讀 JSON 印出某章某節）。
2. 你的輸出中，evidence 欄只寫章節出處（例如 "9:3; 22:6"），不要貼經文文字。issue、suggestion 欄也不要引用或改寫經文句子；需要指出某句時，寫出處即可。
3. 不要修改 repo 中任何既有檔案；只新增結果檔 books/acts/review/ai_review_v02.json。

## 背景
- 遊戲「這是第幾章？」：玩家只看到一段原文片段（prompt），要在章節條上選出它在第幾章；答完顯示出處、前後文（前一節、本節、後一節）、說明（explanation）與經外／詮釋（explanation_ext）。
- 事件排序：玩家把幾張原文片段卡片排成正確先後；items 已依正確順序排列（遊戲中會打亂）。
- 片段規則：每段最多 25 字（標點不計）、從句首切到句尾、全卷唯一、不含括號注釋。這些已由程式檢查通過，你不必重算字數，但若發現片段意思殘缺、斷句不自然，請指出。
- 來源檔的 1:25、4:30 是佔位內容（只有字母 a），不是經文；題目已避開，若你發現有題目的前後文會碰到它們，請指出。

## 請逐題檢查
### 經文定位（questions.json 的 locate，每題一筆，id 用 qid，例如 LOC-E01）
1. 片段辨識度：只看片段，熟悉本書的人能否判斷是哪一件事、哪一章？若其他章有幾乎相同或極易混淆的內容（例如同一事件在後面章節被重述），請指出並列出那些出處。clue_sufficient 填 true／false。
2. 答案正確：answer_chapter 與片段實際所在章一致（以 ref 對照 cuv.json）。
3. 說明正確：explanation 與 explanation_ext 中的每一項事實敘述與章節出處，都要用 cuv.json 核對。出處寫錯、人物或地點弄錯、敘述與經文不符、過度推論，都要指出。explanation_ext 是詮釋性文字，請判斷是否屬常見、持平的看法，並提醒需人工確認。
4. 說明的用字：不應照抄或仿寫經文句子（程式已檢查，若你仍看到明顯仿寫請指出）。
5. internal_title（內部標題，不顯示給玩家）是否與片段內容相符。

### 事件排序（questions.json 的 order，每組一筆，id 用 qid，例如 ORD-01、ORD-S3-1）
1. 卡片順序是否就是事件發生的先後；有沒有哪兩張的先後會引起爭議（例如某張是後來的回顧或講論）。
2. 每張卡片單獨看，是否能辨識是哪件事。
3. scope 為段名時，卡片是否都在該段範圍內（各段：1–7 教會誕生、8–12 福音擴展、13–15 宣教啟程、16–21 福音入歐、22–28 羅馬見證）。

## 輸出格式（寫入 books/acts/review/ai_review_v02.json，UTF-8）
```json
{
  "reviewer": "independent-agent",
  "model": "你的模型名稱與版本（如實填寫）",
  "kb_version": "0.2",
  "reviewed": "2026-12-09",
  "prompt_file": "books/acts/review/ai_review_v02_prompt.md",
  "summary": "整體評估（3～6 句）",
  "items": [
    {"id": "LOC-E01", "verdict": "pass 或 flag", "severity": "high／medium／low 或 null（pass 時）",
     "clue_sufficient": true, "issue": "問題說明（pass 時可簡述檢查結果）", "evidence": "章節出處，例如 1:3; 1:10-11",
     "suggestion": "建議怎麼改（可空字串）"}
  ]
}
```
- 每一題、每一組都要有一筆（共 108 筆）。order 的 clue_sufficient 填 null。
- severity：high＝答案或說明有錯、會誤導玩家；medium＝辨識度不足或說明不精確；low＝措辭、可改可不改。
- 寫完後用程式確認 JSON 可解析、筆數為 108，最後回報 pass／flag 數量與 high 的題號。
