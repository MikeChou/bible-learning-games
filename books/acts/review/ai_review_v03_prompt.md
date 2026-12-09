# 使徒行傳題庫 v0.3 — 重寫部分再審指令（D-013）

（交給獨立審核代理的指令全文，依規格 v2.0 第 4.2 節存入 repo。審核日期：2026-12-09。）

你是獨立審核者，沒有參與出題或第一輪審核的修改。第一輪審核（books/acts/review/ai_review_v02.json，指令見 ai_review_v02_prompt.md）標記了 19 筆，出題者已修改其中一部分。請只審核下列「已修改」的題目與題組，確認修改正確、沒有產生新問題。

## 審核範圍（共 15 筆）
- 經文定位：LOC-E16、LOC-E20、LOC-E32、LOC-E37、LOC-E39、LOC-E42、LOC-E45、LOC-E47、LOC-E57、LOC-E67、LOC-E71、LOC-E81
- 事件排序：ORD-03、ORD-07、ORD-08

## 規則
- 所有審核規則、檢查項目、最高原則與 ai_review_v02_prompt.md 相同，請先完整閱讀該檔（路徑：/home/claude/bible-learning-games/books/acts/review/ai_review_v02_prompt.md）。
- 重點：不得憑記憶寫出經文；看經文一律用程式從 books/acts/cuv.json 讀出；evidence 只寫章節出處，issue、suggestion 不引用經文句子。
- 可參考出題者的處理說明：books/acts/review/review_handling.json；以及第一輪的意見 ai_review_v02.json。但請獨立判斷，不要只因處理說明寫「已修正」就判通過。
- 題目檔 books/acts/questions.json 與知識資料庫 books/acts/knowledge.json 已是修改後的版本（kb_version 0.3）。
- 不要修改任何既有檔案；只新增結果檔 books/acts/review/ai_review_v03.json。

## 輸出格式
與 ai_review_v02_prompt.md 相同，但：
- "kb_version": "0.3"，"prompt_file": "books/acts/review/ai_review_v03_prompt.md"
- items 只含上列 15 筆，每筆一項。
- 寫完後用程式確認 JSON 可解析、筆數為 15，回報 pass／flag 數量與所有 flag 的題號、嚴重度、一句話摘要。
