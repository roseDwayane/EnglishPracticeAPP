# _seed_corrections.md — Step 0 種子與 Step 3 正式版差異紀錄

> 目的：記錄 Step 0 DDD Seed 中 LLM 初步直覺與 Step 3 正式 DDD 模型之差異，供日後審計與學習。
> 原則：種子非錯誤，僅為「未充分對齊 Step 1 / Step 2 證據之前的直覺」。

---

## DDD Seed（Step 0）原文

> 預估 3 個 Bounded Context（界限上下文）：
> （i）**Pretraining Data Pipeline**（負責 6 語料同化 + 強制對齊 + subject-level split）、
> （ii）**Foundation Model Training**（三目標聯合最佳化、含 GRL 排程與骨幹 forward）、
> （iii）**Evaluation & Benchmark Harness**（fine-tune、BLEU/BCI-IV-2a/TUH 評估、消融比對）。
> 三者透過 Anti-Corruption Layer（防腐層）解耦——資料側不知模型側，模型側不知評估指標細節
> （derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F22_LEM_Pretraining_Objective]] + [[F25_LEM_Evaluation_Benchmarking]]）。

## Step 3 正式版差異

| 項目 | Step 0 Seed | Step 3 正式 | 差異原因 / 證據 |
|------|-------------|-------------|----------------|
| BC 數 | 3 | **4** | 新增 **BC-4 Model Distribution**：[[F24]] setup-agnostic 部署服務獨立 stakeholder（其他 LEM 研究團隊），且 Story 4 INVEST 評分（I=3、S=4、E=4）顯示其可獨立交付、不應與 Eval 混在同一 BC |
| BC-2 消融位置 | 隱含於 Foundation Model Training | 顯式為 BC-2 內 **AR-3 AblationStudy** | UC-6 之四列完整性不變量需要聚合根治理（種子未及於戰術層） |
| ACL 描述 | 「三者透過 ACL 解耦」泛指 | 顯式 **R1（MNE → Domain）、R5（Brain4FMs → Domain）、R6（Domain → HF Hub OHS）** | Step 2 D1 已盤點所有 adapter；Step 3 將其昇華為 Context Map 關係類型 |
| 戰術模式 | 未提 | **5 個 AR + 12 個不變量 + 7 個 Domain Event** | L1 演化等級要求；Step 1 UC-2 / UC-8 / UC-6 之 Scenario 暗示需 AR 治理狀態變更 |
| 通用語言 | 未提 | **18 條共享術語 + 8 條 anti-language 對照** | L1 必備治理；研究領域跨論文用詞分歧需明確 |
| 演化觸發 | 未提 | **T1 / T2 / T3 三條** | L1 標準輸出（升 L2 之外部事件清單） |

## 評估

種子在「BC 大致範圍」上準確（3/4 命中），但低估了：
1. Model Distribution 應獨立為 BC（種子混入「Training」未分離）
2. 戰術層（AR / Event / 不變量）需求（種子完全未提）
3. 通用語言治理之必要性（種子未提）

正式版未否定種子，僅在其上 **增量精細化**。
