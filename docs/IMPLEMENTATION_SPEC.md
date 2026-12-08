# 第一版實作規格

> 依據：`docs/PLAN.md`（規劃定稿）｜ 日期：2026-12-08
> 方法：借用 `/implement` pipeline 的概念（三維拆解 → user story → Onion 分層 → DDD → DoD → 測試金字塔 → sprint），不跑 Knowledge 錨定、不設阻擋式 checkpoint。原本該停下來審的決定，集中列在 §9，請事後檢查。

---

## 1. 三維拆解

- **功能**：一個人、一支 iPhone。核心是「表達」這個單位在一個循環裡流動：收句 → 卡片 → 遊戲／通知反覆練 → 真實場合用出來 → 卡住的排回複習。第一版只做這個循環的前三格，加上 Gemini 練習簡報。
- **架構**：沒有後端。兩個資料源：唯讀內容庫（SQLite，建置時由 Python 產生）與使用者資料（SwiftData）。所有「會不會」「何時再出現」「今天推什麼」的判斷都是純函式，放在不碰 UI、不碰儲存的引擎層，方便測試。
- **過程**：單人開發、TestFlight 自用。風險在內容量（360 句要寫）、通知排程上限（PLAN §12 未驗證）、字典資料尚未實際下載。對策：引擎先有測試，內容先寫 Small talk 與 Meeting，字典管線先吃小型樣本。

## 2. User stories（第一版）

格式：作為自用者，我想要…，以便…。驗收條件用 Given-When-Then。`S1` 等代表預計所屬 sprint。

| ID | 標題 | Sprint |
|---|---|---|
| US-01 | 專案骨架可建置、可測試 | S1 |
| US-02 | 內容庫：種子 → SQLite → app 讀得到 | S1 |
| US-03 | 瀏覽句庫（軌道、功能、收藏） | S1 |
| US-04 | 表達詳情：中文意思、使用時機、迷你對話、朗讀、點字查字典 | S1 |
| US-05 | 間隔複習排程 | S1 |
| US-06 | Flash cards（左滑不會、右滑會） | S1 |
| US-07 | 三選一引擎與四種遊戲 | S1 |
| US-08 | 定時通知（滾動排程、依時段換語域、三個按鈕、會議提醒） | S1 |
| US-09 | Streak | S1 |
| US-10 | 收句匣（全域＋按鈕） | S1 |
| US-11 | Gemini 練習簡報 | S1 |
| US-12 | Today 分頁：今日表達與待辦 | S1 |
| US-13 | 字典管線：kaikki JSONL → SQLite＋涵蓋率報告 | S1（管線）／S2（實際資料） |
| US-14 | 內容補齊到每軌約 60 句、升級句 60 組 | S2 |
| US-15 | TestFlight 封存與上傳指令 | S2 |

### 驗收條件

**US-01 骨架**
- Given 乾淨 clone，When 執行 `xcodegen generate` 並 `xcodebuild test`，Then 建置成功且所有單元測試通過。
- Given 引擎層檔案，When 執行 `Scripts/dependency_rules.sh`，Then 只允許 `import Foundation`。

**US-02 內容庫**
- Given `content/*.json` 種子，When 執行 `python3 pipeline/build_content.py`，Then 產生 `App/Resources/content.sqlite`，且同樣輸入產生的 `.dump` 完全一致。
- Given 種子有缺欄位或重複 id，When 建置，Then 管線失敗並指出是哪一筆。
- Given app 啟動，When 讀內容庫，Then 拿到全部表達與框架，不需網路。

**US-03 句庫**
- Given 句庫分頁，When 選一條軌道，Then 只看到該軌道的表達，可再依功能篩選。
- Given 一筆表達，When 點收藏，Then 它出現在「收藏」清單，重開 app 仍在。

**US-04 詳情**
- Given 表達詳情，When 點朗讀，Then 用設定的口音（美式／英式）唸出來。
- Given 詳情裡任一個英文字，When 點它，Then 內容庫字典有資料就顯示釋義、音標、同義詞；沒有就開系統「查詢」面板。

**US-05 間隔複習**
- Given 一筆從未練過的表達，When 回答「會」，Then 下次到期是 1 天後；連續答對間隔遞增。
- Given 任何狀態，When 回答「不會」，Then 間隔重設、當天再出現、失誤次數加一（PLAN §13 已採用的預設）。

**US-06 Flash cards**
- Given 一疊卡，When 看正面，Then 只顯示情境；When 翻面，Then 顯示表達、迷你對話與中文意思。
- Given 翻面後，When 右滑／左滑，Then 分別以「會／不會」寫回複習排程。

**US-07 三選一**
- Given 任一題型，When 出題，Then 正好三個不重複選項、恰一個正確、正確答案位置隨機。
- Given 某題型素材不足三筆，When 出題，Then 跳過該題，不產生壞題。
- Given 作答，When 答錯，Then 回饋面板顯示正解、朗讀按鈕與例句，該表達排回複習。

四種題型：
| 題型 | 題目 | 正解 | 干擾項 |
|---|---|---|---|
| 接話 | 對方說的話（`cue`） | 這筆表達 | 同軌道、不同功能的表達 |
| 情境 | 表達本身 | 這筆的使用時機 | 其他功能表達的使用時機 |
| 升級 | 平淡說法 | 漂亮說法 | 手寫的不自然說法 |
| 補空 | 挖掉關鍵語塊的句子 | 關鍵語塊 | 同軌道其他語塊 |

**US-08 通知**
- Given 預設設定（每天 5 則、09:00–21:30），When 排程，Then 每天的通知平均落在時段內，且總待發數不超過上限參數（預設 60，留 4 則給系統餘裕）。
- Given 一個落在上班時段（平日、可設定）的通知，When 選內容，Then 用專業語域表達；其他時段用日常語域。
- Given 新與到期的候選都充足，When 排一整輪，Then 約六成新、四成複習；某一池空了就用另一池補。
- Given 使用者設定了每週會議時段，When 排程，Then 每次會議前 10 分鐘有一則預演提醒。
- Given 通知，When 按「記住了／收藏／練一下」，Then 分別寫回複習、加收藏、打開 app 到該表達。
- Given 開 app，When 回到前景，Then 清掉舊排程、重排未來的通知（滾動排程）。

**US-09 Streak**
- Given 今天有任何練習，When 看 Profile，Then streak 含今天；Given 昨天有、今天還沒，Then streak 不歸零（今天還有機會）。

**US-10 收句匣**
- Given 任何分頁，When 點＋、貼上一句並選軌道，Then 它變成一筆使用者表達，當天就到期，可進 Flash cards 與通知。
- Given 剪貼簿有文字，When 打開＋，Then 一鍵貼上。

**US-11 Gemini 簡報**
- Given 今日表達，When 按「產生 Small talk 練習簡報」，Then 得到一段英文指令（場合、角色、要用到的表達、糾正方式），可複製或分享。

**US-12 Today**
- Given 開 app，When 看 Today，Then 有今日表達（到期優先，再補新的，共 5 筆）與待辦（練習簡報、到期張數）。

**US-13 字典管線**
- Given 一個 kaikki 格式的 JSONL 與種子字表，When 執行管線，Then 只保留字表內的字、濾掉古舊與地區用法義項、輸出到內容庫的 `dictionary` 表，並印出欄位涵蓋率（釋義、音標、同義詞各幾成）。

## 3. 架構：Onion 四層對到目錄

| 層 | 內容 | 目錄 | 規則 |
|---|---|---|---|
| Domain | 表達、框架、複習狀態等值型別；複習排程、出題、通知規劃、streak、今日選句、Gemini 簡報等純函式 | `App/Models/`、`App/Services/Engines/` | 只能 `import Foundation`；時間與亂數由呼叫端注入 |
| Application | 把引擎和儲存接起來：練習 session、通知排程協調、收句 | `App/ViewModels/`、`App/Services/`（非 Engines） | 不直接畫 UI |
| Adapter | SQLite 讀取、SwiftData 模型、UserNotifications、AVSpeechSynthesizer、剪貼簿 | `App/Services/`（`ContentStore`、`ProgressStore`、`NotificationService`、`SpeechService`）、`App/Models/Persistence/` | 可依賴系統框架 |
| Frameworks / UI | SwiftUI 畫面、設計系統、App 進入點 | `App/Views/`、`App/DesignSystem/`、`App/EnglishPracticeApp.swift` | 不寫業務規則 |

**依賴方向**：UI → Application → Domain；Adapter 實作 Application 需要的能力。`Scripts/dependency_rules.sh` 檢查 Domain 層的 import。

**拔插測試**：把 SwiftData 換成別的儲存，或把通知換成小工具，引擎不用改；這是把「今天推什麼」寫成純函式的理由。

## 4. 領域模型（DDD 最低層級 L0）

一個人用的 app，不需要聚合根與事件。只定兩個邊界和一份詞彙表。

**兩個邊界**
- **內容（Content）**：唯讀，隨 app 更新。表達、框架、升級句、字典。主鍵是字串 id（例如 `st-001`）。
- **學習進度（Progress）**：使用者資料。複習狀態、收藏、使用者表達（收句匣）、練習日、設定。只用表達 id 參照內容，不複製內容。

使用者自己收的句子也是「表達」，id 以 `u-` 開頭，存在 Progress 邊界；對引擎來說和內容庫的表達是同一種型別（`Phrase`；不叫 `Expression` 是為了避開 Foundation 的同名型別）。

**詞彙表**
| 詞 | 程式名稱 | 意思 |
|---|---|---|
| 表達 | `Phrase` | 片語或句型，學習的最小單位 |
| 軌道 | `Track` | `igListening`、`speech`、`smallTalk`、`meeting`、`paper`、`email` |
| 功能 | `PhraseFunction` | 開場、接話、轉折、緩衝… |
| 語域 | `Register` | `casual`（日常）、`professional`（專業） |
| 情境 | `situation` | Flash card 正面的英文情境描述 |
| 接話提示 | `cue` | 對方說的話，接話題的題目 |
| 關鍵語塊 | `keyChunk` | 補空題挖掉的部分，必須是 `text` 的子字串 |
| 升級句 | `Upgrade` | 平淡 → 漂亮的一組，附干擾說法 |
| 框架 | `Framework` | 每軌一個，例如 FORD、Progress → Blockers → Next steps |
| 複習狀態 | `ReviewState` | 間隔、難易係數、連續答對、失誤、到期時間 |
| 評分 | `ReviewGrade` | `again`（不會）、`good`（會）、`easy`（很熟） |
| 題目 | `QuizQuestion` | 三選一題 |
| 規劃通知 | `PlannedNotification` | 尚未交給系統的通知 |

**何時要升級到 L1**：iCloud 同步上線、或出現第二個會改同一筆資料的入口（小工具、分享延伸）時，再補聚合與一致性規則。

## 5. 完成的定義（DoD）

| 階段 | 產出 | 完成條件 |
|---|---|---|
| 需求 | 本檔 §2 | 每條 story 有 GWT |
| 設計 | 本檔 §3、§4 | 新檔案放對層；Domain 只 `import Foundation` |
| 實作 | 程式碼與種子 | `xcodebuild build` 無錯誤；種子通過管線驗證 |
| 測試 | 單元測試 | Domain 引擎每支至少涵蓋 GWT 中的規則；`xcodebuild test` 全綠；`python3 -m unittest` 全綠 |
| 交付 | TestFlight build | 真機安裝、通知實際彈出（模擬器無法完整驗證通知按鈕） |

## 6. 測試金字塔與 CI

| 層 | 測什麼 | 工具 |
|---|---|---|
| Domain（最多） | 複習排程、出題、通知規劃、streak、今日選句、Gemini 簡報 | XCTest，注入固定時間與亂數種子 |
| Adapter | `ContentStore` 讀打包的 SQLite；SwiftData 用記憶體內設定 | XCTest（app hosted） |
| 管線 | 種子驗證、dump 可重現、字典過濾 | Python `unittest`（只用標準函式庫） |
| UI（最少） | 一支冒煙測試走過每個 v1 流程一次：Today 與 Gemini 簡報、Flash cards、四種三選一、收句匣、句庫詳情與字典、Journey 與 Profile。用 `-uiTesting` 啟動參數改用記憶體內資料庫 | XCUITest |

**CI（GitHub Actions）**：兩段，比照 Hygiea。
1. Linux：依賴規則腳本＋Python 測試＋「重建內容庫並比對 dump」，確保提交的 `content.sqlite` 與種子同步。
2. macOS：`xcodegen generate` → `xcodebuild test`。

**內容庫要不要進版控**：要。`content.sqlite` 很小，進版控讓 Xcode 建置不必依賴 Python；CI 負責比對它與種子一致。`.xcodeproj` 不進版控，一律由 `project.yml` 產生。

## 7. Sprint 規劃

| Sprint | 範圍 | 完成訊號 |
|---|---|---|
| **S1（本次）** | US-01～US-12、US-13 管線部分；種子先寫 Small talk 與 Meeting 各約 40 句，其餘四軌各約 8 句讓通知與遊戲有料 | 模擬器 build＋test 全綠 |

**S1 實際交付（2026-12-08）**：112 句（Small talk 40、Meeting 40、其餘四軌各 8）、6 個框架、20 組升級句、字典 0 筆（管線只跑過手寫樣本）。Xcode 單元測試 49 個、UI 冒煙測試 6 個、Python 測試 17 個全綠。UI 冒煙測試抓到一個只靠編譯發現不了的 bug：三選一畫面因為 `onAppear` 掛在空的 `Group` 上，永遠不會出題。
| S2 | 種子補齊到每軌約 60 句、升級句 60 組；下載 kaikki 實際資料跑涵蓋率；真機驗證通知；TestFlight 指令 | 真機用一週 |
| S3（PLAN 第二版） | 會議預演、Email 模板與改稿對照、Journey、Sprint、Game shuffle、排句子、統計圖 | — |
| S4（PLAN 第三版） | 跟讀、兩句總結、練後回報、小工具、iCloud | — |

**順序的理由**：先做骨架與引擎測試，後面每一步都有安全網；內容量是最大的工，所以 S1 只寫到「每種題型都出得了題」，S2 再補量。

## 8. 待驗證（承接 PLAN §12，新增項目標 ★）

| 項目 | 狀態 |
|---|---|
| kaikki 對種子字表的欄位涵蓋率 | 管線完成、只跑過手寫樣本，實際資料未下載 |
| 本機待發通知上限 | 未驗證；上限做成參數，預設 60 |
| 系統「查詢」面板內容 | 已接上作為字典備援，內容來源未確認 |
| Instagram 分享選單交出的內容 | 未做分享延伸，第一版先用貼上 |
| ★ 通知按鈕在背景寫入 SwiftData | 需真機驗證 |
| ★ 背景更新補排通知 | 第一版只在開 app 時補排，未接 `BGAppRefreshTask` |

## 9. 我代為做的決定（原本是 checkpoint，請檢查）

1. **app 暫定名**：target 叫 `EnglishPractice`，顯示名稱 English Practice，bundle id `com.example.EnglishPractice`（需換成你的）。
2. **DDD 用 L0**：兩個邊界加詞彙表，不做聚合根。
3. **複習演算法**：簡化版 SM-2（三種評分），不做 FSRS。
4. **長按展開迷你對話**：直接放在通知內文，系統長按就會展開；不另做通知內容延伸（要多一個 target）。
5. **內容庫進版控**，CI 比對；`.xcodeproj` 不進版控。
6. **種子格式用 JSON**（Python 標準函式庫就能讀，不用裝 PyYAML）。
7. **上班時段預設**：週一到週五 09:00–18:00，用來決定通知語域，可在 Profile 改。
8. **Journey 分頁第一版**只顯示每軌的框架步驟，章節路線與愛心機制在 S3。
9. **通知過的新表達算「已接觸」**：重排時，上一輪已送出的新表達登記進複習，隔天到期；否則滾動排程會一直推同一批新句。只記錄系統真正收下的通知。
10. **收藏不等於排進複習**：通知上按「收藏」只加收藏；「記住了」才算一次「會」。
11. **「接話」的干擾項只取開場、收尾、轉折三種功能**：緩衝句、反應句、延伸提問幾乎能接任何話，拿來當干擾項會變成兩個正解。代價是干擾項偏好猜，S2 再為有 `cue` 的句子手寫干擾項。
