---
name: pilot-experiment
description: >-
  用小規模實證快速證偽一個研究假設 —— 把「明確的研究問題」變成一份含圖表、統計與理論回接的
  RESULTS_REPORT.md。以 10_Research/ 的規劃文件與 20_Knowledge/ 的知識卡作為背景知識支撐,
  從內建實驗型錄(T1–T8/T10)選配 3–5 個實驗組裝成 pipeline,強制 pilot 先驗實作再批次放大。
  Trigger 當使用者說「跑個 pilot / 做個小實驗 / 先驗證這個假設 / 這個假設站得住嗎 / 這個想法有搞頭嗎 /
  先做個 P0 / 快速驗證一下 / 做個 sanity check 看看值不值得投入」「/pilot-experiment」,
  或剛從 /research 拿到 hypothesis 想知道「接下來怎麼驗」,或手上有資料集想問「X 跟 Y 有沒有關係」
  而需要真的跑數字來回答時。也在使用者描述一個可證偽的猜想並想用現有資料檢驗時主動提議。
  本 skill 的價值是「便宜的證偽器」:用 1–2 天而非數週,判斷一個方向該不該繼續 ——
  **否證是成功的輸出,不是失敗**。NOT for 文獻研究(/research)、NOT for 正式工程化進 src/
  (/lem-implement)、NOT for 寫論文(/journal)、NOT for 知識卡晉升(/research-to-knowledge)、
  NOT for 大規模模型訓練(pilot 的定義是 1–2 天能跑完)。
---

# pilot-experiment — 便宜的證偽器

把一個**可證偽的研究問題**變成一份可信的 `RESULTS_REPORT.md`。

這個 skill 的價值不在於做出漂亮結果,而在於**用 1–2 天而不是 3 週,判斷一個方向該不該繼續**。

> **黃金原則:否證是成功的輸出。**
> 一個被乾淨否證的假設,比一個含糊證實的假設有用得多 —— 它把注意力導向下一個該問的問題。
> 報告模板必須讓「假設不成立」寫得跟成立一樣體面。任何把 null result 藏起來、
> 或事後改寫問題讓結果看起來成功的行為,都摧毀了這個 skill 的全部價值。

**參考實例**:`40_SourceCode/20260820_eeg-dataset-quality-three-axis/experiments/`
(E1–E5 + RESULTS_REPORT.md)是這套流程跑出來的第一個完整成品。不確定某步該長什麼樣時,去看它。

---

## 1. 三層背景知識(evidence base)

啟動時先建立背景,**這是本 skill 與「隨手做個實驗」的根本差異**。三層依優先序,上游覆寫下游:

| 層 | 來源 | 提供什麼 | 缺了會怎樣 |
|---|---|---|---|
| **L1 研究規劃** | `10_Research/<session>/` 的 PLAN / `step7_gap_analysis.md` / `step8_hypothesis*.md` | 研究問題、**事前預測**、已知偏誤、陷阱清單 | 不知道要控什麼混淆,結果無法證偽 |
| **L2 知識庫** | `20_Knowledge/` 的 `10-Points/` `20-Lines/` `30-Planes/` | 理論框架、既有爭議、方法論約束 | 結果無法接回理論,淪為孤立數字 |
| **L3 既有程式** | `40_SourceCode/<session>/src/` 與既有 `experiments/` | 可重用的資料讀取、domain 合約、指標實作 | 重寫一份不相容的資料讀取 |

L2 的掃法:用研究問題的關鍵詞 grep 卡片標題與 `description` frontmatter,挑 3–8 張真正相關的讀進來。
不要全讀(188+ 張),也不要不讀。

### L1 缺席時怎麼辦

不是每次都有完整規劃。分三種情況:

- **有完整 PLAN** → 直接抽研究問題/預測/陷阱,Step 1 只做確認。
- **只有 hypothesis** → 用它當研究問題,但**必須**在 Step 1 補齊「事前預測」與「已知混淆」。
- **什麼都沒有** → **不要直接開跑**。先問使用者三個問題,把答案寫成 `step0_pilot_plan.md`:
  1. 研究問題是什麼?怎樣算被否證?
  2. 你預測會看到什麼?
  3. 什麼東西可能造成假相關?

> 為什麼堅持要有事前預測:**沒有事前預測的實驗無法證偽,只能事後編故事。**
> 人腦非常擅長為任何結果編出合理解釋,先寫下預測是唯一的解藥。

---

## 2. 七步流程與四個 checkpoint

| Step | 名稱 | 產出 | 停? |
|---|---|---|---|
| 0 | session 初始化 | `step0_pilot_config.json` + evidence base | |
| 1 | **研究問題定式化** | `step1_question.md` | ★ **CP1** |
| 2 | **實驗設計(型錄選配)** | `step2_design.md` | ★ **CP2** |
| 3 | **Pilot 實作(小樣本)** | `E*/scripts/*.ipynb` + 健全性檢查 | ★ **CP3** |
| 4 | Batch 放大 | `E*/results/` `E*/outputs/` | |
| 5 | 分析與圖表 | `*.png` + 統計 JSON | |
| 6 | **理論回接 + 報告** | 知識卡草稿 + `RESULTS_REPORT.md` | ★ **CP4** |

四個 checkpoint 都停下來等人確認。它們各自擋掉一種「錯了就全白做」的失敗:
CP1 擋問題問錯、CP2 擋答非所問、CP3 擋垃圾進垃圾出、CP4 擋報告失真。

**進度判定沿用「唯一真相 = 實際檔案」**:不維護 progress.json,從 `experiments/` 下實際存在的檔案反推走到哪。
文件會宣稱做完了,檔案不會騙人。

---

## 3. Step 1 — 研究問題定式化

產出 `step1_question.md`,**六個欄位缺一不可**:

| 欄位 | 說明 | 實例(2026-08-30) |
|---|---|---|
| 研究問題 | 一句話,白話 | 資料品質分數越高,分類正確率越高? |
| **可證偽的形式** | 什麼觀察會推翻它 | 記錄級 S1–S8 與該記錄正確率的相關 ≠ 0 |
| Input / Output | 資料進什麼、產出什麼 | In: 518 EDF + 113k 片段 / Out: 相關結構 + 誤差結構 + 劑量響應 |
| **事前預測** | 你賭會看到什麼 | 訊號軸兩者接近;主要瓶頸在標籤軸 |
| **已知混淆** | 什麼可能造成假相關 | TUEV 自帶 artf/eyem 類別佔 19% |
| 陷阱清單 | 這個領域已知的坑 | 不可 epoch-level split;不可合成單一分數 |

「事前預測」沒填不要進 Step 2 —— 它是 Step 6 誠實對照的唯一依據。

**CP1**:使用者確認問題形式與預測。這裡改一個字,後面五步全部不同。

---

## 4. Step 2 — 實驗設計:從型錄選配

**不要自由發明實驗設計。** 從 [references/experiment-catalog.md](references/experiment-catalog.md) 的型錄選 3–5 個組裝。
理由:自由設計會讓每次結果不可比、不可重跑;型錄則累積經驗(每個型別都記錄了何時該用、何時不該用、常見陷阱)。

型錄速覽(細節看型錄檔):

| 型別 | 一句話 |
|---|---|
| **T1 描述性剖析** | 建立量測,看清資料長什麼樣 |
| **T2 任務基線** | 建立「表現」這個依變項 |
| **T3 關聯分析** | 自變項與依變項有關嗎(必配混淆控制) |
| **T4 誤差解剖** | 錯的樣本有什麼特徵 |
| **T5 主動擾動** | 注入已知劑量,驗因果方向 |
| **T6 消融** | 拿掉某成分,看表現掉多少 |
| **T7 分層/子群** | 效果在誰身上成立 |
| **T8 跨資料集遷移** | 在 A 訓練、在 B 測試,量 domain gap |
| **T10 特徵重要度歸因** | 哪些特徵在驅動決策 |

**選配規則**(這是把經驗顯性化,不是形式主義):

- 「A 與 B 有關嗎」→ **T3 必須配 T7**。只報總體相關會漏掉「只在子群成立」的效果 ——
  2026-08-30 的關鍵發現(品質只傷特異度、不傷敏感度)就是分層才看見的。
- **T3 出現 null result → 強制接 T4**。這是最有價值的轉折:發現「沒關係」之後改問「那誤差在哪」,
  當天正是這一步把主因從訊號軸導向標籤軸。
- 問題含因果字眼(導致/影響/造成)→ **必須有 T5 或 T6**。純觀察不足以支持因果。
- **T2 之前一定要有 T1**。沒有可信量測就沒有可信表現。
- 型錄裡每個型別都寫了「何時不該用」—— **判斷不適用就跳過並說明理由**,硬湊型別比少做一個更糟。

產出 `step2_design.md`:選了哪些型別、各自的自變項/依變項/控制變項、預期產出、
**預先聲明的統計方法**(見 §7)。預先聲明是防 p-hacking 的關鍵 —— 事後挑一個顯著的方法報,等於沒做檢定。

**CP2**:使用者核准設計。

---

## 5. Step 3 — Pilot 實作(skill 名稱的由來)

**先 notebook 單樣本,再 batch。不要直接寫批次腳本。**

為什麼這條值得當硬規則:2026-08-30 的 pilot 抓到 TUH 的 EDF 把 EKG/PHOTIC 全標成 EEG kind,
**一條 EKG(PTP≈400µV)就把 S1/S2 毒化成 100%**。直接寫批次腳本會產出一份**看似合理的垃圾 CSV**,
而且很可能一路帶到報告都沒人發現 —— 因為批次輸出只有數字,沒有中間過程可看。

pilot 階段三項健全性檢查,細節見 [references/sanity-checks.md](references/sanity-checks.md):

1. **目視原始資料** —— 至少一張圖(逐通道幅度、分布、PSD 之類),先看再算
2. **逐指標人工核對** —— 每個數字問「這合理嗎」;極端值(0%、100%、恰好 0.5)一律追到底
3. **敏感度手感測試** —— 手動注入已知劣化,確認該動的指標動、不該動的不動

**CP3**:使用者確認實作可信。這是唯一能擋住垃圾進垃圾出的閘門。

---

## 6. Step 4–5 — Batch 放大與分析

**batch 不重寫指標邏輯,直接 import pilot 驗過的函式。**
兩份實作會悄悄分岔,產生「notebook 對、批次錯」的裂痕,而且極難發現。

其他工程紀律:
- 失敗的樣本留一列 `status=error`,**不要靜默跳過** —— 靜默跳過會讓 N 悄悄縮水
- 逐列即時寫入,中斷不失已完成部分
- 固定 seed;每個 (樣本, 劑量) 用可重現的 seed,使不同條件可配對比較
- 腳本用**絕對錨定路徑**(`_HERE = Path(__file__).resolve().parent`),可從任何 cwd 執行

圖表規則見 [references/figure-rules.md](references/figure-rules.md)。核心三條:
一張圖回答一個問題(標題寫結論,不寫「XX 分布圖」);多 panel 的順序 = 論證順序;
**null result 要畫出來**,它是論證的起點不是失敗的證據。

---

## 7. 統計紀律

完整清單與反面教材見 [references/stats-discipline.md](references/stats-discipline.md)。

`scripts/stats_helpers.py` 提供偏相關、FDR/Holm、Cohen's d、Cliff's δ、bootstrap CI、
Lorenz 集中度、變異數分解 —— **用它而不是每次手寫**:偏相關的殘差方向(兩邊都要迴歸)
與 FDR 的單調修正是每次手寫都可能寫錯、且錯了不會報錯的地方。

```python
import sys; sys.path.insert(0, ".claude/skills/pilot-experiment/scripts")
from stats_helpers import partial_corr, fdr, cohens_d, bootstrap_ci, lorenz, variance_decomposition

pc = partial_corr(quality, accuracy, covars=pos_rate)      # {'r':…, 'p':…, 'n':…}
adj = fdr([r["p"] for r in results])["p_adjusted"]         # 已含單調修正
vd = variance_decomposition(accuracy, quality, pos_rate)   # ΔR² 抓抑制效應
```

跑 `python scripts/stats_helpers.py` 可執行內建 self-test(15 項,含與封閉解對照)。

最常被違反的四條:

- **多重比較必校正**(探索用 FDR,確認用 Holm)
- **報效果量,不只 p 值** —— p 值受 n 驅動,效果量才回答「有多大」
- **相關前先想混淆** —— 否則你測到的是混淆。當天 S1 從 r=−0.017 變成偏相關 −0.225 就是這麼來的
- **分析單位 = 抽樣單位** —— 相鄰 epoch 高度相關,epoch-level split 給虛高結果

兩條反面教材,都是真的踩過的:

- **null result 不等於沒效果** —— 宣告「沒關係」之前,**三條排除法一條都不能省**:
  1. **被混淆遮蔽**(抑制效應)→ 做偏相關 + 變異數分解
  2. **只在子群成立** → 做分層(**T7**)
  3. **量測不夠敏感** → 做主動擾動(**T5**),看注入已知劑量時指標動不動
  三條都排除完還是 null,那才是**可信的 null** —— 而可信的 null 是有價值的結果,值得完整寫進報告。
- **指標塌陷 ≠ 模型失效** —— 固定閾值下的 balanced accuracy 會把「分數分布平移」誤報成「模型失效」。
  當天刪通道 bacc 恰好 0.5000,實為分數 sd 從 1.68 壓縮到 0.08 造成的校準假象。
  **凡閾值相關指標,必配閾值無關指標(AUROC)一起報。**

---

## 8. Step 6 — 理論回接 + 報告

**兩個動作,順序不能反:先回接理論,再寫報告。**
先寫報告會讓理論回接淪為事後補的裝飾段落;先回接,結論段才有骨頭。

**理論回接**掃 L2 知識庫回答三問:

1. 這個結果**支持或挑戰**哪張既有卡片?
2. 對哪個 Line 爭議**提供了新的裁決角度**?
3. 有沒有**該新增的卡片**?

產出草稿放 session 的 `knowledge_system/`,**不直接寫進 `20_Knowledge/`** ——
晉升涉及 ID 編號與雙向接線慣例,是 `/research-to-knowledge` 或人工的工作。

**報告**用 [references/report-template.md](references/report-template.md)。兩個強制段落:

- **事前預測 vs 實際結果對照** —— 逐條標「符合 / 不符 / 未測」
- **待辦與限制** —— 誠實記錄沒做到的部分

> 沒有限制段落的報告不可信,因為每個真實實驗都有限制。誠實寫出「軸②③ 未動、跨資料集比較尚不存在」
> 不會削弱報告,反而是它可信的理由。

寫完跑 `python scripts/validate_report.py <experiments 目錄>` 做機械收口:
檢查圖片路徑、錨點、強制段落、以及**報告中的每個數字能否在某個 results 檔案裡找到**(防杜撰)。

**CP4**:報告核准。

---

## 9. 產出結構

```
40_SourceCode/<session>/experiments/
├── RESULTS_REPORT.md          ★ 主報告
├── README.md                  依賴鏈 + 實驗索引表
├── E1_<slug>/                 一實驗一夾
│   ├── README.md              問題 → 方法 → 結論(可獨立閱讀)
│   ├── scripts/               pilot .ipynb + batch .py + plot .py
│   └── results/               .json / .csv / .png
└── _shared/                   跨實驗共用特徵與模型(+ .gitignore 擋大檔)
```

共用產物集中 `_shared/` 不複製多份 —— 複製會在重訓後悄悄分岔,共用則重訓即全體同步。
大二進位(.npz/.joblib)gitignore,結果檔(.json/.csv/.png)入庫。

**這是探索性程式碼**,自由參數可以就地拍。要正式化(進 `src/`、走 registry 與測試)是 `/lem-implement` 的工作,
不要在 pilot 階段追求生產級品質 —— 那會讓 1 天的實驗變成 1 週。

---

## 10. 指令

| 指令 | 動作 |
|---|---|
| `/pilot-experiment new <問題>` | 從 Step 0 開始新 session |
| `/pilot-experiment continue` | 從實際檔案反推進度,接著跑 |
| `/pilot-experiment status` | 顯示走到哪、下一步是什麼 |
| `/pilot-experiment step <N>` | 重跑某一步(調整參數後常用) |
| `/pilot-experiment report` | 只重產報告(實驗已跑完時) |

無子指令時:有 session 就當 `continue`,沒有就當 `new`。

---

## 11. 常見失敗模式

| 失敗模式 | 防呆 |
|---|---|
| 垃圾進垃圾出(指標實作錯,整條分析白做) | Step 3 pilot 強制 + CP3 |
| HARKing(事後把發現說成本來就要找的) | Step 1 強制事前預測 + Step 6 強制對照 |
| p-hacking(試到顯著為止) | Step 2 預先聲明統計方法 + 強制校正 |
| 答非所問(做了一堆圖但沒回答問題) | CP2 + 報告摘要強制回到原問題 |
| 把 null result 藏起來 | 報告強制明說證實/否證;T3 null → 強制接 T4 |
| 範圍蔓延(pilot 做成正式系統) | 產出定位為探索性程式碼,正式化走 /lem-implement |
| 理論脫節(結果跟知識庫沒連結) | Step 6 先回接再寫報告 |
| 不可重跑(半年後自己看不懂) | 絕對路徑錨定 + 固定 seed + 每夾 README |
