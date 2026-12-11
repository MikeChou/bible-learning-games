# 馬太福音 D-090 新增事件與 tr_diff — 獨立 AI 審核指令（v01）

（交給獨立審核代理的指令全文。準備日期：2026-12-11，Y 對話（已上線書卷線）；依據 D-090、需-005（D-087）、使用者決定 卷Q4～卷Q6。）

你是獨立審核者。你沒有參與選片段或撰寫說明，也看不到撰寫過程。請只依 repo 內的檔案審核下列項目，結果寫成 JSON 檔。

## 工作目錄與檔案
- repo 根目錄：/home/claude/bible-learning-games（分支 dev-matthew-acts）
- 題目：books/matthew/questions.json（locate＝經文定位 75 題；order＝事件排序 22 組）
- 知識資料庫：books/matthew/knowledge.json（新增事件 E52～E63；欄位 fragment、fragment_en、note、note_en、ref、anchor_ref、tr_diff）
- 書卷設定：books/matthew/book.json（sections：中文段名與章數範圍；order.section_groups = 2）
- 中文原文：books/matthew/cuv.json（和合本，"chapters" 鍵：章 → 節 → 文字）
- 英文原文：books/matthew/bsb.json（BSB，"chapters" 鍵；empty_verses 為 BSB 省略的節）
- 比對表：books/matthew/review/tr_diff_check.md（出題者對 75 筆中英片段的分類）
- 片段規則：tools/fragment_rules.json（程式已檢查通過，不必重算字數、唯一性）

## 最高原則（必須遵守）
1. 不得憑記憶寫出任何經文文字（中英文皆同，D-011）。需要看經文時，一律用程式從 cuv.json／bsb.json 讀出（例如 `python3 -c` 讀 JSON 印出某章某節）。
2. 輸出中 evidence 欄只寫章節出處（例如 "13:33; 16:6"），不要貼經文。issue、suggestion 也不要引用或改寫經文句子，需要指出某句時寫出處即可。說明文字的改寫建議可以寫，但中文不得含 6 字以上與和合本相同的字句，英文不得含 5 個字以上與 BSB 連續相同的字句。
3. 不要修改 repo 中任何既有檔案；只新增結果檔 books/matthew/review/ai_review_d090_v01.json。

## 背景
- 遊戲是「全經文模式」：題目與排序卡片全是程式從原文切出的片段；編者文字只有「說明」（note／note_en）。title 是內部標題，玩家看不到，不必審。
- 經文定位：玩家看片段，選它在第幾章；答完顯示說明。事件排序：把同組卡片排成事件先後。
- D-090：馬太福音事件排序改為「全書 8 組＋7 段 × 2 組＝22 組」。為了讓同一段的兩組卡片不重複，出題者新增 12 件事件 E52～E63（第 5、6、7、10、11、12、16、17、18、19、23、24 章各 1 件），新事件也進經文定位（75 題）。全書 8 組由程式依亂數重抽，內容與以前不同。
- 需-005：中英譯本內容不同的地方，在片段前加 †，並在關於頁說明（D-087）。使用者決定只對 E30、E33、E39 加 tr_diff（tr_diff_check.md 的 A 類）。
- 顯示模式：中／中英並列／英。英文片段外層若被一對完整引號包住，程式已去掉（網頁顯示時另加引號）。

## 請逐筆檢查

### 新增經文定位題（12 筆：LOC-E52～LOC-E63）
1. 事件與出處：中文片段、英文片段是否都在該事件範圍（knowledge.json 的 ref）內、同一章，且中英指同一件事；answer_chapter 正確。
2. 辨識度：只看片段，熟悉本書的讀者能否判斷是哪件事、哪一章？本書其他章（或其他福音書常見的平行記載造成的印象）若有易混淆字句，請列出出處（例如酵與 13:33、小孩子與 18:2–5、母雞的哀歎、迷羊）。clue_sufficient 填 true／false。
3. 切點：中英片段是否切在自然的位置、意思完整；英文以小寫連接詞開頭（例如 E59）讀起來是否可接受。
4. 說明（有 note／note_en 者：E55～E59、E61～E63）：每項事實、出處用原文核對；中英意思是否一致；英文是否自然、文法正確；「注意／Careful」提醒是否正確。無說明者判斷是否有必要加（例如容易混淆時）。
5. 譯本差異：中英片段內容是否有實質不同（數字、人數、對象等），是否應加 tr_diff。E59 中文錢幣名稱與英文不同，出題者判為「用詞不同、意思相同」不加 †，請判斷。

### 事件排序（22 筆：ORD-01～ORD-08、ORD-S1-1～ORD-S7-2）
1. 卡片順序（items 已依正確順序排列）是否就是經文中的先後（章、節），中英卡片指同一事件。
2. 同一段的兩組（ORD-Sn-1、ORD-Sn-2）卡片是否完全不重複；每張卡片單獨看能否辨識；同組中是否有兩張太相似、難以排序。
3. 全書組（ORD-01～08）彼此重複的卡片若太多請指出（例如同一張卡在兩組出現），屬程式抽法則只記錄、severity 用 low。
4. 卡片數：段落章數不足 5 時卡片數＝章數（登山寶訓、神蹟與差遣、反對與天國比喻、受難與復活各 3 張；降生與預備 4 張）。

### tr_diff（2 筆：TRDIFF-E33、TRDIFF-E39）
- 用原文核對：中英片段在此處內容是否確實不同（不是片段範圍不同），值得加 †。另外請瀏覽 tr_diff_check.md 的 B 類（E32、E59、V04、V11、V12）與「一致」類，若你認為有漏標或誤標，寫在 summary 並列出代號。

## 輸出格式（寫入 books/matthew/review/ai_review_d090_v01.json，UTF-8）
```json
{
  "reviewer": "independent-agent",
  "model": "你的模型名稱與版本（如實填寫）",
  "kb_version": "1.0+en+d090",
  "reviewed": "YYYY-MM-DD",
  "prompt_file": "books/matthew/review/ai_review_d090_v01_prompt.md",
  "summary": "整體評估（3～8 句；含對 tr_diff 漏標、誤標的看法）",
  "items": [
    {"id": "LOC-E52", "verdict": "pass 或 flag", "severity": "high／medium／low 或 null（pass 時）",
     "clue_sufficient": true, "issue": "問題說明（pass 時可簡述檢查結果）", "evidence": "章節出處",
     "suggestion": "建議怎麼改（可空字串）"}
  ]
}
```
- 共 36 筆：LOC 12、ORD 22、TRDIFF 2。ORD、TRDIFF 的 clue_sufficient 填 null。
- severity：high＝答案、片段對應或說明有錯，會誤導玩家；medium＝辨識度不足、說明不精確、英文明顯不自然、排序組有問題；low＝措辭、可改可不改。
- 寫完後用程式確認 JSON 可解析、筆數為 36，最後回報 pass／flag 數量與 high、medium 的 id。
