# 馬太福音英文題庫（BSB）— 第二輪再審指令（只審第一輪後修改的部分）

（交給獨立審核代理的指令全文；準備日期 2026-12-10，W 對話。依使用者決定 卷Q2-a。）

你是獨立審核者，沒有參與出題或修改。第一輪結果在 books/matthew/review/ai_review_en_v01.json。出題者依其中 low 意見修改了下列資料，請只審核受影響的項目：

- LOC-E04：英文片段改為 2:14 整節（含主詞）
- LOC-E07：英文片段改為 3:16 後兩個子句（加上天開了）
- LOC-E09：英文片段改用 4:18（看見兄弟二人，含兩人名字）；事件範圍 4:18-20 不變
- LOC-E38：英文片段改用 25:3（愚拙的童女、燈與油）；事件範圍 25:1-13 不變
- LOC-E21：英文說明改為「集中收錄許多」的意思
- BOOK-EN：第 3 段英文段名改為 Miracles and the Sending of the Twelve
- 受影響的排序組：ORD-02（含 E04）、ORD-04（含 E09）、ORD-05（含 E07）

不在本輪處理（已另行轉交，不必再審）：LOC-E30／ORD-02／ORD-S5 的 18:22 譯本差異（改用「中英差異標記＋關於頁說明」，屬引擎修改，已提需求單）；UI-EN（已轉總規劃）；ORD-08 長卡片（在 20 字內，維持）。

## 規則
- 審核規則、最高原則、檢查項目與 books/matthew/review/ai_review_en_v01_prompt.md 相同，請先完整閱讀該檔。
- 不得憑記憶寫出經文；看經文一律用程式從 books/matthew/bsb.json、cuv.json（"chapters" 鍵）讀出；evidence 只寫章節出處，issue、suggestion 不引用經文句子。
- 特別檢查：新片段單看能否辨識該事件、是否與其他章混淆（例如 E09 與 10:2、E38 與其他比喻、E07 與 17:5）；排序組卡片順序與辨識度。
- 不要修改任何既有檔案；只新增 books/matthew/review/ai_review_en_v02.json（"kb_version": "1.0+en"，"prompt_file": "books/matthew/review/ai_review_en_v02_prompt.md"，items 9 筆：LOC-E04、LOC-E07、LOC-E09、LOC-E21、LOC-E38、ORD-02、ORD-04、ORD-05、BOOK-EN）。輸出欄位同第一輪。
- 寫完用程式確認 JSON 可解析、筆數為 9，回報結果。
