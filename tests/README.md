# 網頁測試腳本（Playwright，Python）

需先執行 `python3 tools/build_web.py` 產生 web/index.html；截圖存到 tests/out/（不入 repo）。
所有腳本的第一個參數是 index.html 的**絕對路徑**。

| 腳本 | 測什麼 |
|---|---|
| t_setup.py | 帶領者設定頁各欄位可點、可改（手機 390px／桌面 1200px） |
| t_avail.py | 帶領者範圍選單：兩種玩法 × 全書＋各段的可用題數與「開始」狀態；停用的段落（D-033）只列出不選 |
| t_sim.py `<路徑> new` | 模擬瀏覽器預設白色欄位文字（深色系統主題），檢查欄位文字仍為深色（D-030）；作答畫面按鈕可讀 |
| t_turn.py | 帶領者輪流作答（D-034）：作答遮住、公布後算分與鎖定、每題換組先答、時間到自動送出、未動卡片＝沒有作答、範圍題數不足提示 |
| t_shots.py | 帶領者畫面截圖、橫向溢出、JS 錯誤 |
| t_look.py | 主要畫面截圖（首頁、範圍、答對／答錯、帶領者）＋計分：答對 100、答錯 0（D-038） |

例：`mkdir -p tests/out && python3 tests/t_turn.py "$PWD/web/index.html"`
| t_pwa.py `<web 資料夾>` | PWA（D-042）：manifest 無錯誤、可安裝、Service Worker 控制頁面、離線重新載入仍可玩、框架內（claude.ai 試玩頁）不啟用 |
| t_pwa_ios.py `<web 資料夾>` | iPhone 瀏覽器：「安裝」按鈕顯示加入主畫面說明 |

PWA 相關檔案：原始檔在 books/<key>/pwa/（manifest.webmanifest、icons/，圖示由 tools/make_icons.py 產生）；tools/build_web.py 複製到輸出位置，並由 web/sw.template.js 產生 sw.js（版本＝網頁與圖示雜湊）。
| t_pwa_ua.py `<web 資料夾>` | 各瀏覽器（Android Chrome、LINE 內建瀏覽器、Samsung、iPhone Safari、電腦）都顯示「安裝」按鈕與對應說明 |
| t_multibook.py | 多卷引擎（規格 v2.0）：建立臨時「測試卷」（馬太福音 1–9 章、3 段、前綴 zz），檢查網頁不寫死馬太福音、章節條格數與段數、馬太福音輸出不受影響，以及兩卷 Service Worker 範圍、本機紀錄、離線快取互不干擾；結束後自動刪除測試卷 |
| t_order_groups.py | 每段組新規則（D-053、D-054；不需瀏覽器、無參數）：使徒行傳分段＋合成事件，每段 2 組、3 章段落 3 張、各章不同、兩組事件不重複、事件不足不出題、輸出固定 |
| t_acts.py | 使徒行傳網頁與兩卷並存（無參數）：馬太福音 manifest／圖示與 v0.7.1 相同、存檔與快取名稱不變；使徒行傳標題、ac- 前綴、manifest 解析為 /acts/；前後文括號成對（8:37、28:29）；兩卷 Service Worker、紀錄、快取互不干擾 |
| t_round.py | 每局題數上限（Q70～Q72）：經文定位每局＝min(10, 範圍題數的一半)；帶領者經文定位不超過範圍的一半並提示；事件排序不受限 |
| t_bgm.py | 背景音樂（Q75～Q77）：預設關、開啟後播放並記住、帶領者模式隱藏並停止、重新載入後等使用者點畫面才播、到背景暫停；手機與桌面頁首不溢出 |
| t_stats.py | 匿名使用統計與關於頁（共用/上線管理規範 v1.0；無參數，兩卷都測）：本機檔案不送出；攔截正式網址時各事件名稱與次數（mt/、acts/ 前綴）、放棄不算完成；關於頁意見回饋連結、統計說明、來源與授權；LICENSE 內容。book.json 沒有 feedback_url 時會失敗（不可部署） |
| t_strip.py | 章節條版面（需-001，D-079；無參數）：建立臨時 50 章測試卷，三卷 × 320／360／390／1200 寬 × 首頁、經文定位、帶領者：不溢出、28 章維持原排法、50 章每列 10 格 5 列與段落圖例、章格寬度；KEEP=1 保留測試卷供人工檢視 |
| t_en_tools.py | 英文（BSB）工具與資料格式（需-003 第一期，D-081；無參數、不需瀏覽器）：子句切分自我一致；臨時測試卷的英文片段、英文說明通過 verify，刻意做壞的資料逐項被擋；generate／audit／build_web 輸出英文欄位；竄改英文題目時 audit 與 build 失敗 |
