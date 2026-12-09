# 使徒行傳題庫 v0.3 — 第三輪再審指令（D-013，只審第二輪後再改的題目）

（交給獨立審核代理的指令全文，依規格 v2.0 第 4.2 節存入 repo。審核日期：2026-12-09。）

你是獨立審核者，沒有參與出題或前兩輪的修改。第二輪再審（books/acts/review/ai_review_v03.json）標記了 LOC-E42（medium）與 LOC-E37（low），出題者已再修改。請只審核下列 3 筆：

- LOC-E42（片段、事件範圍 ref、內部標題、說明都已改）
- LOC-E37（片段已改）
- ORD-08（因 LOC-E42 換卡片）

## 規則
- 審核規則、檢查項目、最高原則、輸出欄位與 /home/claude/bible-learning-games/books/acts/review/ai_review_v02_prompt.md 相同，請先完整閱讀該檔。
- 不得憑記憶寫出經文；看經文一律用程式從 books/acts/cuv.json 讀出；evidence 只寫章節出處，issue、suggestion 不引用經文句子。
- 可參考 ai_review_v03.json 的意見與 review_handling.json 的處理說明，但請獨立判斷。
- 特別檢查：LOC-E42 新片段單看能否辨識、是否與其他章（例如 13:1-3、20 章）混淆；說明中的地名、順序與出處是否與 14:21-27 相符；ORD-08 的卡片順序是否正確、能否辨識。
- 不要修改任何既有檔案；只新增結果檔 books/acts/review/ai_review_v04.json（"kb_version": "0.3"，"prompt_file": "books/acts/review/ai_review_v04_prompt.md"，items 3 筆）。
- 寫完後用程式確認 JSON 可解析、筆數為 3，回報結果。
