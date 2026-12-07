# 聖經學習遊戲（Bible Learning Games）

第一個遊戲：馬太福音「這是第幾章？」（經文定位）＋事件排序。

## 目錄
- `data/matthew_cuv.json`：和合本繁體馬太福音（ChiUn，公版；來源 scrollmapper/bible_databases @ 59b18c5，僅移除斷詞空白）
- `data/knowledge_matthew.json`：知識資料庫（事件、人物、金句、地點；每筆附章節與錨點）
- `data/verify_report.json`：錨點驗證結果
- `data/questions_matthew.json`：自動產生的題目
- `data/ai_review.json`：獨立 AI 審核結果
- `tools/verify.py`、`tools/generate.py`：驗證與出題程式
- `web/template.html`、`tools/build_web.py`：MVP 網頁（經文定位＋事件排序；個人／帶領者模式）。`build_web.py` 從原文檔切出所有片段與前後文並逐筆核對，產生單一檔案 `web/index.html`

## 經文規則（D-011）
經文一律由程式從 `data/matthew_cuv.json` 取出，不由人或 AI 輸入。
- 錨點只存章節（anchor_ref），文字由程式取出。
- 編者文字（標題、線索、解說）中的引文一律寫成模板 `{{q:章:節:起:迄}}`，顯示時由 `tools/scripture.py` 從原文取出。
- `tools/verify.py` 會擋下手打的「」與任何未經模板、與經文逐字相同 6 字以上的片段；`tools/audit_scripture.py` 再稽核玩家會看到的所有經文片段。

## 流程
```
python3 tools/verify.py data/matthew_cuv.json data/knowledge_matthew.json
python3 tools/generate.py
python3 tools/audit_scripture.py
python3 tools/build_review_sheet.py
python3 tools/build_web.py
```

專案紀錄（WORK_LOG、DECISION_LOG、SESSION_LOG、正式規格）目前存於 claude.ai Project「程式設計」文件「聖經學習遊戲/」。
