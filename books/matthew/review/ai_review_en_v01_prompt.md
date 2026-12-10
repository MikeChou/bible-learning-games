# 馬太福音英文題庫（BSB）第一版 — 獨立 AI 審核指令

（交給獨立審核代理的指令全文，依規格第 4.2 節存入 repo。準備日期：2026-12-10，W 對話；依據 太D-001、需-003、D-081、D-084、D-085。）

你是獨立審核者。你沒有參與選片段或撰寫英文說明，也看不到撰寫過程。請只依 repo 內的檔案審核「馬太福音」的**英文**題庫與英文介面字串，結果寫成 JSON 檔。中文題庫已於先前審核完成，本輪不審中文。

## 工作目錄與檔案
- repo 根目錄：/home/claude/bible-learning-games（分支 dev-matthew-acts）
- 題目：books/matthew/questions.json
  - locate＝經文定位 63 題：英文欄位 prompt_en（英文片段）、ref_en（片段所在節）、explanation_en、explanation_ext_en
  - order＝事件排序 11 組：每張卡片的 card_en、ref_en
  - 頂層 name_en、sections_en
- 英文原文：books/matthew/bsb.json（Berean Standard Bible，章 → 節 → 文字；固定來源 scrollmapper/bible_databases commit 59b18c5，CC0）。**這是英文經文的唯一依據。** empty_verses 列出 BSB 省略的節（17:21、18:11、23:14）。
- 中文原文：books/matthew/cuv.json（和合本），只用來對照英文片段是否與中文題指的是同一件事。
- 知識資料庫：books/matthew/knowledge.json（fragment_en、note_en、note_ext_en、names_en；中文 fragment、note 為對照）
- 書卷設定：books/matthew/book.json（name_en、sections_en；sections 為中文段名與章數範圍）
- 英文介面字串：web/template.html 中 `const T = {` 的 `en:` 區塊（約第 309 行起）
- 片段規則：tools/fragment_rules.json 的 `en`

## 最高原則（必須遵守）
1. 不得憑記憶寫出任何經文文字（中英文皆同，D-011）。需要看經文時，一律用程式從 bsb.json／cuv.json 讀出（例如 `python3 -c` 讀 JSON 印出某章某節）。
2. 輸出中 evidence 欄只寫章節出處（例如 "14:21; 15:38"），不要貼經文。issue、suggestion 欄也不要引用或改寫經文句子；需要指出某句時寫出處即可。英文說明的改寫建議可以寫，但不得含 5 個字以上與 BSB 連續相同的字句。
3. 不要修改 repo 中任何既有檔案；只新增結果檔 books/matthew/review/ai_review_en_v01.json。

## 背景
- 顯示模式（D-085）：「中」只顯示中文；「中英」題目、前後文、說明中英並列；「英」全英文（介面也英文）。英文模式只出有英文片段的題，本卷 63 題、11 組都已有英文。
- 英文片段由程式從 bsb.json 切出（{{qe:章:節:起:迄}}），原則上與中文題同一節；中文片段所在節切不出合格英文片段時改選同一事件範圍（knowledge.json 的 ref）內的其他節。已知改節：E38（中文 25:1，英文 25:2，因 25:1 整節超過 20 字且中間沒有子句界線）。
- 片段規則（程式已檢查通過，不必重算）：每段 ≤ 20 個英文單字、從子句開頭切到子句結尾、全卷唯一、不含括號。若發現片段意思殘缺、斷句不自然、以小寫連接詞開頭讀起來奇怪，請指出。
- 片段外層若被一對完整的引號包住，程式已去掉外層引號（網頁顯示時會另加 “ ”）。
- 英文說明由 AI 撰寫，程式已檢查：不含手打雙引號、不含 5 字以上與 BSB 相同的字句、無仿經文。英文說明是中文 note／note_ext 的英文版（意思應相同，不必逐字）；中文以「注意：」開頭者，英文以 “Careful:” 開頭（網頁已有 “Note” 標籤，避免重複）。
- 英文段名 sections_en 與中文段名一一對應。

## 請逐筆檢查
### 經文定位（locate，每題一筆，id 用 qid，例如 LOC-E01）
1. 對應：英文片段（prompt_en）與中文片段（prompt）是否指同一件事（同一節或同一事件範圍）；ref_en 與 answer_chapter 是否同章。
2. 辨識度：只看英文片段，熟悉本書的英語讀者能否判斷是哪件事、哪一章？其他章若有幾乎相同或極易混淆的英文字句（BSB 用字可能與和合本不同，造成和合本沒有的混淆），請列出出處。clue_sufficient 填 true／false。
3. 說明正確：explanation_en、explanation_ext_en 每項事實與出處，都用 bsb.json 核對；與中文 explanation 意思是否一致；英文是否自然、文法正確、用語持平。explanation_ext_en 屬詮釋，請判斷是否常見、持平並提醒人工確認。
4. 說明中引用的 {{qe:…}}（已展開）是否切在恰當的位置。

### 事件排序（order，每組一筆，id 用 qid，例如 ORD-01）
1. 卡片順序是否就是事件先後（英文卡片與中文卡片指同一事件，順序沿用中文題）。
2. 每張英文卡片單獨看能否辨識是哪件事；中英模式卡片變長，若某張特別長或不易辨識請指出。

### 書卷資訊（一筆，id 用 BOOK-EN）
- name_en、sections_en：段名是否準確、自然、彼此風格一致，與中文段名及章數範圍相符。

### 英文介面字串（一筆，id 用 UI-EN）
- 讀 web/template.html 的 T.en：文法、拼字、用語一致（例如 chapter／Chapter 大小寫、Solo／Leader 用詞）、語氣是否適合教會小組與個人；是否有漏翻或殘留中文；與 T.zh 意思是否一致。
- 逐項列在 issue（可多項，以「；」分隔，寫字串鍵名）；本線不能改 template.html，你的建議會轉給總規劃線。

## 輸出格式（寫入 books/matthew/review/ai_review_en_v01.json，UTF-8）
```json
{
  "reviewer": "independent-agent",
  "model": "你的模型名稱與版本（如實填寫）",
  "kb_version": "1.0+en",
  "reviewed": "YYYY-MM-DD",
  "prompt_file": "books/matthew/review/ai_review_en_v01_prompt.md",
  "summary": "整體評估（3～6 句）",
  "items": [
    {"id": "LOC-E01", "verdict": "pass 或 flag", "severity": "high／medium／low 或 null（pass 時）",
     "clue_sufficient": true, "issue": "問題說明（pass 時可簡述檢查結果）", "evidence": "章節出處",
     "suggestion": "建議怎麼改（可空字串）"}
  ]
}
```
- 共 76 筆：locate 63、order 11、BOOK-EN 1、UI-EN 1。order、BOOK-EN、UI-EN 的 clue_sufficient 填 null。
- severity：high＝答案、片段對應或說明有錯，會誤導玩家；medium＝辨識度不足、說明不精確、英文明顯不自然；low＝措辭、可改可不改。
- 寫完後用程式確認 JSON 可解析、筆數為 76，最後回報 pass／flag 數量與 high、medium 的題號。
