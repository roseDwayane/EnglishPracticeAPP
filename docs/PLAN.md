# English Practice App 規劃

> 狀態：規劃定稿，尚未動工（2026-12-08）
> 參考：`Vocabulary/` 內 27 張截圖（只借鏡遊戲化機制，不沿用名稱、插畫與內容）

---

## 1. 目標

用一個自用的 iOS app，練英文的聽說讀寫，涵蓋日常與專業兩種語域：

| 技能 | 場景 | 語域 |
|---|---|---|
| 聽 | Instagram 短影音 | 日常 |
| 聽 | Speech（演講、研討會、Keynote） | 專業 |
| 說 | Small talk | 日常 |
| 說 | 固定會議報告 | 專業 |
| 讀 | 期刊論文 | 專業 |
| 寫 | Email | 專業 |

原則：不額外擠時間「念英文」，而是**把輸入（聽、讀）轉成輸出（說、寫）的素材，嵌進日常流程**。

## 2. 已定案的限制

- **原生開發**：Swift / SwiftUI，環境與慣例比照 `/Users/kyc/PythonProject/Hygiea/Hygiea-iOS`。
- **沒有後端**：不架 AWS 之類的伺服器，所有內容與進度都在手機上。
- **完全自用**：透過 TestFlight 裝在自己的 iPhone。
- **可以用 XcodeGen** 產生專案檔。
- **對話練習交給 Gemini app**：app 內不做 AI 對話，只產生給 Gemini 的練習指令。
- **定時通知**是最想保留的 Vocabulary 功能，放進第一版。

---

## 3. 核心架構：一種單位、一個循環、六條軌道

目的是避免做成六個互不相干的小 app。

- **一種單位：「表達」**（片語或句型）。每筆標上：
  - 軌道：IG、Speech、Small talk、Meeting、Paper、Email
  - 功能：開場、接話、轉折、強調、緩衝、請求、收尾、謹慎下結論…
  - 語域：日常或專業
- **一個循環**：收句 → 變成卡片 → 遊戲與通知反覆練 → 在真實場合用出來 → 回報卡住的地方，排回複習。
- **全軌道共用**：遊戲引擎、間隔複習、通知。
- **每條軌道只多三樣東西**：一個句庫、一個框架、最多一個專屬工具。

### 3.1 六條軌道

| 軌道 | 句庫內容 | 框架 | 專屬工具 |
|---|---|---|---|
| 聽 · Instagram | 口語反應句、連音與弱讀（gonna、kind of） | 三遍法：盲聽 → 對字幕 → 跟讀 15–30 秒 | 跟讀錄音 |
| 聽 · Speech | 開場、轉折、強調、收尾的路標句 | 聽完用兩句英文總結 | 兩句總結練習 |
| 說 · Small talk | 開場、接話、延伸提問 | FORD；回答＋補一句＋反問 | Gemini 練習簡報 |
| 說 · Meeting | 進度報告句、問答緩衝句 | Progress → Blockers → Next steps | 兩分鐘預演錄音 |
| 讀 · Paper | 指出缺口、謹慎下結論、對比結果 | 三階段掃讀 | 論文句型收集 |
| 寫 · Email | 約時間、催進度、寄報告、會後 recap、感謝 | BLUF；兩項以上一律條列 | 模板與改稿對照 |

### 3.2 學習建議的三種落地方式

多數建議是學習習慣，不是 app 功能：

- **app 直接做**：句庫與複習、FORD 與緩衝句練習、會議預演的計時錄音、Email 模板與 BLUF 練習、定時通知。
- **app 輔助**（給步驟、提示、紀錄）：IG 三遍法、演講兩句總結、論文三階段掃讀的清單與計時、AI 語氣檢查的指令與改動紀錄。
- **留在 app 外**：看 IG、聽演講、讀論文本身，以及和 Gemini 對話。

**Instagram 的限制**：app 無法播放或轉錄 Reels。IG 分享選單會交給外部 app 什麼內容尚未驗證，所以設計成「記下你聽到的那句」，不處理影片本身。

### 3.3 從 Vocabulary 借來的遊戲機制

四種遊戲都是同一個「三選一」引擎，只換題目與選項：

| 原遊戲 | 改成 |
|---|---|
| Guess the word | 對方說了這句，選最自然的回應 |
| Meaning match | 這句表達用在哪個情境 |
| Match synonyms | 選出更漂亮、更自然的說法 |
| Fill in the gap | 補上句子裡缺的語塊 |

另外：

- **新增「排句子」**：點語塊排成完整句，練快速組織語言。
- **Flash cards**：正面是情境，背面是表達、迷你對話和中文意思；左滑不會、右滑會。
- **答題回饋面板**：顯示正確答案、朗讀和例句。
- **限制模式**：Journey 三顆愛心、Sprint 60 秒、Game shuffle 混合出題。
- **Journey**：每條軌道一條章節路線，依框架排序（例如 Small talk：開場 → 回應 → 延續 → 轉話題 → 收尾）。

**刪除**：43 個單字主題、GRE/SAT/Spelling、字源、其他語言單字、主題、App icon、桌布、鬧鐘、Practice lock。

---

## 4. 日常節奏與觸發方式

| 場景 | 技能 | 做法 | 時間 | app 的觸發 |
|---|---|---|---|---|
| 通勤、滑手機 | 聽 IG＋說 Small talk | 一支短片做三遍法，記下一句口語 | 5–10 分 | 非上班時段推日常語域通知；分享選單或貼上收句 |
| 吃飯、運動 | 聽 Speech | 聽一段演講，用兩句英文總結 | 15–20 分 | 聽完開 app 寫或說兩句總結 |
| 讀文獻 | 讀 Paper | 先掃圖表與結構，收兩個學術句型 | 融入日常 | 上班時段推專業語域通知；讀到好句收進句庫 |
| 固定會議前 | 說 Meeting | 用三段框架錄音預演一次 | 5 分 | 會前 10 分鐘通知提醒預演 |
| 寫重要 Email | 寫 Email | BLUF 自寫初稿，AI 改語氣，記下被改的用字 | 融入日常 | 開模板寫初稿，貼回 AI 版本看差異 |

會議時間先由使用者手動輸入每週固定時段，之後再考慮讀取行事曆。

---

## 5. 定時通知（第一版）

- **頻率與時段**：預設每天 5 則、09:00–21:30，可自訂。
- **依時段換語域**：上班時段推專業表達，其他時段推日常表達。
- **內容**：標題是表達，內文是使用時機加中文意思；長按展開迷你對話。
- **按鈕**：記住了、收藏、練一下。
- **新舊比例**：約六成新表達、四成到期複習。
- **會議提醒**：依設定的會議時段，會前 10 分鐘提醒預演。
- **全部本機排程**：系統對待發通知有上限（常見說法 64 則，待確認），採滾動排程，開 app 與背景更新時補排。

---

## 6. 內容與資料

### 6.1 字典：Wiktionary 結構化匯出（kaikki.org）

建置時用 Python 處理成 SQLite，打包進 app，離線可查。用途是點任何字看釋義、音標、同義詞。

已抓三筆樣本（`break the ice`、`how are you`、`adversity`）確認：

- **有片語條目**，且有用法標籤（如 idiomatic）。
- **有音標與發音檔**，英式、美式都有。
- **有同義說法**：`how are you` 附了 `how's it going?`、`what's up?` 等。

其他候選不選的原因：

| 候選 | 問題 |
|---|---|
| Oxford Dictionaries API | 付費，免費沙盒僅 500 次呼叫；OED 是另一個產品 |
| dictionaryapi.dev | 需連網，查無正式條款與流量限制 |
| Open English WordNet | CC BY 4.0、約 10 MB，但沒有音標，欄位未驗證；列為備選 |

**已知工作量**：樣本中出現 1600 年代引文、地區用法、冷僻同義詞，所以「挑義項、濾例句」要寫進管線。管線第一步先量種子清單的欄位涵蓋率。

**授權**：完全自用，不需處理。

**系統內建「查詢」面板**：iOS 內建字典可能就是牛津內容，實作時確認；它只能顯示，拿不到資料。

### 6.2 自編內容

框架、升級句、迷你對話、Email 模板，任何字典都沒有，由開發時編寫成 repo 裡的種子檔，使用者抽查修改，建置時打包。

| 項目 | 數量 |
|---|---|
| 每軌表達 | 約 60 句，共約 360 句 |
| 框架說明與練習 | 6 個 |
| 「平淡 → 漂亮」升級句 | 約 60 組 |
| Email 模板 | 5 種情境 |

- Small talk 的場合先用：實驗室、研討會、聚會。
- 論文句庫：自編加上使用者收集。[Academic Phrasebank](https://www.phrasebank.manchester.ac.uk/) 只放連結，不打包其文字。

### 6.3 資料分層

- **內容庫**（唯讀 SQLite，隨 app 更新）：表達、標籤、框架、模板、字典。
- **使用者資料**（SwiftData）：收藏、收句匣、複習排程、練習紀錄、錄音、streak、設定。

分開存，更新內容時不會洗掉學習紀錄。跨裝置同步之後可接 iCloud，不需要伺服器。

---

## 7. AI 橋接（Gemini）

不在 app 內做對話，沿用「產生指令 → 複製 → 貼到 Gemini」：

- **Small talk**：依今日表達產生情境練習簡報，含要用到的表達與糾正方式。
- **Email**：語氣檢查指令；改完貼回 app，比對差異，被改掉的用字可存成卡片。
- **演講總結**：請 AI 評你的兩句總結。
- **練後回報**：勾選哪些表達用上了、哪些卡住，卡住的排進複習。

先用剪貼簿與分享選單，不假設 Gemini 有可用的直接連結。

---

## 8. 畫面

| 分頁 | 內容 |
|---|---|
| Today | 今日表達卡片、今天的待辦（預演、練習簡報） |
| Library | 依六條軌道與功能瀏覽，含收藏與收句匣 |
| Journey | 每條軌道一條章節路線 |
| Practice | Flash cards、四種遊戲、排句子、Sprint、Game shuffle |
| Profile | streak、統計、通知與會議時段設定、發音口音 |

另有全域「＋」按鈕：貼上或輸入一句話，自動查字典並排進複習。

視覺沿用截圖的調性（深灰底、青綠主色、鮭紅與米白點綴、襯線標題、厚底邊卡片、浮動分頁列），插畫先用自有風格的簡化圖示。

---

## 9. 技術架構（比照 Hygiea）

| | 做法 |
|---|---|
| 相同 | Swift/SwiftUI、iOS 17+、MVVM 搭配 `@Observable`、async/await |
| 相同 | `Services/ Views/ ViewModels/ Models/ DesignSystem/ Utils/` 目錄結構 |
| 相同 | XCTest、`docs/`、`CLAUDE.md`、GitHub Actions |
| 相同 | 建置指令用 `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild ...` |
| 不同 | 沒有後端、沒有 CocoaPods、不加第三方套件 |
| 不同 | 用 XcodeGen（`project.yml`）產生專案檔 |
| 不同 | repo 內有 Python 內容管線 |

使用到的系統框架：SwiftUI、SwiftData、SQLite、UserNotifications、AVFoundation（錄音、朗讀）、Speech（逐字稿，待驗證）。

### 9.1 預計目錄

```
EnglishPracticeAPP/
├── project.yml          # XcodeGen 設定
├── App/                 # app 原始碼（名稱待定）
│   ├── Models/
│   ├── Services/        # 內容庫、複習排程、通知、錄音、字典查詢
│   ├── ViewModels/
│   ├── Views/
│   ├── DesignSystem/
│   ├── Utils/
│   └── Resources/       # content.sqlite
├── AppTests/
├── content/             # 自編種子內容（YAML/JSON）
├── pipeline/            # Python：字典處理、內容建置、涵蓋率報告
├── docs/                # PLAN.md 等文件
├── Vocabulary/          # 參考截圖
└── CLAUDE.md
```

---

## 10. 開發階段

### 第一版
- XcodeGen 專案、設計系統、Python 管線、種子內容、內容庫
- 五個分頁的基本畫面、表達詳情（點字查字典、朗讀）
- 三選一遊戲引擎與四種遊戲、Flash cards、間隔複習
- 定時通知、streak
- 收句匣
- Gemini 練習簡報

### 第二版
- 會議預演（三段提示、兩分鐘計時、錄音重聽）
- Email 模板與改稿對照
- Journey、Sprint、Game shuffle、排句子、統計圖

### 第三版
- 跟讀錄音、演講兩句總結
- 練後回報
- 主畫面與鎖定畫面小工具、iCloud 同步

### 選配
- **說出口練習**：看提示後限時開口，用裝置端語音辨識比對有沒有說出關鍵語塊。
- **裝置端 AI 回饋**：用 Apple 裝置端模型評語回答，需要 iOS 26 與支援 Apple Intelligence 的機型。
- **Mac 端收句**：若論文主要在 Mac 上讀。

**工具順序的理由**：收句匣一個功能同時服務 IG、論文、Email；會議預演自成一體且每週固定用得到；跟讀與總結較輕，往後排。

---

## 11. TestFlight 自用

- **90 天期限**：每個 build 最多可測 90 天，新 build 重新計算。至少每 90 天重傳一版，封存與上傳會寫成一個指令。
- **不用送審**：只給內部測試員的 build 不需要審查。
- **需由本人完成**：
  - 在 App Store Connect 建立 app 紀錄
  - 把自己加為內部測試員
  - 提供簽署用的憑證或 App Store Connect API 金鑰
- 假設沿用 Hygiea 的付費開發者帳號。

---

## 12. 待驗證

| 項目 | 影響 |
|---|---|
| kaikki 資料對種子清單的欄位涵蓋率 | 字典查詢的完整度 |
| 裝置端語音辨識處理兩分鐘錄音的效果 | 會議預演能否產生逐字稿 |
| 本機待發通知上限 | 滾動排程的頻率 |
| Instagram 分享選單交出的內容 | 收句匣能自動帶入多少 |
| 系統「查詢」面板是否為牛津內容 | 是否另做字典畫面 |

## 13. 待決定

1. **第一版最優先的軌道**：預設 Small talk 與 Meeting，它們的內容先寫、寫得最完整。
2. **論文在哪裡讀**：若在 Mac，手機收句會漏掉；先做貼上與分享選單，Mac 端列為選配。
3. **app 名稱**：先用暫定名。

### 已採用的預設
- 表達附繁體中文意思與使用時機。
- 答錯或標記不會的表達自動排回複習，通知也會帶到。
- 最低版本 iOS 17。

---

## 參考來源

- [kaikki.org 原始資料下載頁](https://kaikki.org/dictionary/rawdata.html)
- [wiktextract（GitHub）](https://www.github.com/tatuylonen/wiktextract)
- [Open English WordNet 下載頁](https://en-word.net/downloads)
- [Oxford Dictionaries API 產品頁](https://languages.oup.com/products/api/)
- [Oxford Dictionaries API FAQ](https://developer.oxforddictionaries.com/faq)
- [Free Dictionary API README](https://cdn.jsdelivr.net/gh/meetdeveloper/freedictionaryapi@master/README.md)
- [TestFlight overview（Apple）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)
- [Add internal testers（Apple）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/add-internal-testers/)
- [Academic Phrasebank](https://www.phrasebank.manchester.ac.uk/)
