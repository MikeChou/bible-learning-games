# 馬太福音 D-090 新增事件 — 第二輪再審指令（只審第一輪後修改的部分）

（交給獨立審核代理的指令全文；準備日期 2026-12-11，Y 對話。）

你是獨立審核者，沒有參與出題或修改。第一輪結果在 books/matthew/review/ai_review_d090_v01.json，處理紀錄在 books/matthew/review/review_handling_d090.json。出題者依第一輪意見修改了下列資料，請只審核這些項目：

- LOC-E57：英文片段起點前移，含耶穌吩咐伸手的子句（12:13）
- LOC-E61：中英說明依 19:13 改寫，加注意 18:2–5
- LOC-E55：說明改為先列名單（10:2–4）、10:5 起為差遣教導
- LOC-E59：中文說明補 17:25–26；英文改稱收殿稅的人
- LOC-E60：新加中英說明（注意 12:11）
- ORD-S4-2、ORD-05：含 E57 的排序組（英文卡片辨識度）

## 規則
- 審核規則、最高原則、檢查項目與 books/matthew/review/ai_review_d090_v01_prompt.md 相同，請先完整閱讀該檔。
- 不得憑記憶寫出經文；看經文一律用程式從 books/matthew/cuv.json、bsb.json（"chapters" 鍵）讀出；evidence 只寫章節出處，issue、suggestion 不引用經文句子。
- 不要修改任何既有檔案、不要 commit；只新增 books/matthew/review/ai_review_d090_v02.json（"kb_version": "1.0+en+d090"，"prompt_file": "books/matthew/review/ai_review_d090_v02_prompt.md"，items 7 筆：LOC-E55、LOC-E57、LOC-E59、LOC-E60、LOC-E61、ORD-05、ORD-S4-2）。輸出欄位同第一輪。
- 寫完用程式確認 JSON 可解析、筆數為 7，回報結果。
