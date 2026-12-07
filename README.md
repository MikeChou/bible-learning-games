# 聖經學習遊戲（Bible Learning Games）

第一個遊戲：馬太福音「這是第幾章？」（經文定位）＋事件排序。

## 目錄
- `data/matthew_cuv.json`：和合本繁體馬太福音（ChiUn，公版；來源 scrollmapper/bible_databases @ 59b18c5，僅移除斷詞空白）
- `data/knowledge_matthew.json`：知識資料庫（事件、人物、金句、地點；每筆附章節與錨點）
- `data/verify_report.json`：錨點驗證結果
- `data/questions_matthew.json`：自動產生的題目
- `data/ai_review.json`：獨立 AI 審核結果
- `tools/verify.py`、`tools/generate.py`：驗證與出題程式

## 流程
```
python3 tools/verify.py data/matthew_cuv.json data/knowledge_matthew.json
python3 tools/generate.py
```

專案紀錄（WORK_LOG、DECISION_LOG、SESSION_LOG、正式規格）目前存於 claude.ai Project「程式設計」文件「聖經學習遊戲/」。
