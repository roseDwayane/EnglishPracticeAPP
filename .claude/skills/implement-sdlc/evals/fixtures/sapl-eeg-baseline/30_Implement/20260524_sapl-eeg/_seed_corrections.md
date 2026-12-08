# Seed Corrections Log — SAPL-EEG

> 每個 Step 0 之 2D Intuitive Seed 與正式版（Step 3 / 5 / 6）之差異紀錄；bidirectional 連結（Step 0 之 Seed 段落會回鏈至此檔對應節）。
>
> 此檔由 Step 3 建立並由 Step 5 / 6 沿用追加。請勿刪除既有列，僅追加新發現。

---

## DDD Seed → `step3_ddd_model.md`（Step 3 — 2026-05-24）

### Step 0 原始 Seed（節錄）

> 預估 3 個 Bounded Context（界限上下文）：（i）**Pretraining Data Pipeline**（負責 6 語料同化 + 強制對齊 + subject-level split）、（ii）**Foundation Model Training**（三目標聯合最佳化、含 GRL 排程與骨幹 forward）、（iii）**Evaluation & Benchmark Harness**（fine-tune、BLEU/BCI-IV-2a/TUH 評估、消融比對）。三者透過 Anti-Corruption Layer（防腐層）解耦——資料側不知模型側，模型側不知評估指標細節（derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F22_LEM_Pretraining_Objective]] + [[F25_LEM_Evaluation_Benchmarking]]）。

### Step 3 修正

#### ✅ Confirmed（確認支持）

- **3 個 Bounded Context 之數量**：Step 3 維持 3 個 context，與 Seed 預估完全一致
- **3 個 context 之主題切分**：「資料工程 / 模型訓練 / 評估部署」三分法成立
- **Seed 所列 Knowledge 錨點**（[[F20]] / [[F22]] / [[F25]]）皆為 Step 3 對應 context 之必要錨點

#### 🔁 Refined（精修）

1. **Context 命名微調**（→ Step 3 §Phase B）
   - Seed: `Pretraining Data Pipeline` → Step 3: **Pretraining Data Engineering Context**
     - 採 [[F20_LEM_Pretraining_Data_Engineering]] 卡片之 plane 名稱以與 Knowledge 完全對齊；`Pipeline` 屬實作詞而非領域詞，依 `references/bounded_context_design_rules.md` 之 naming convention 應採領域詞
   - Seed: `Evaluation & Benchmark Harness` → Step 3: **Evaluation & Deployment Context**
     - 補入 Story 4（檢查點發佈）之職責；`Benchmark Harness` 為 [[P118_Brain4FMs]] 屬下之子能力，但本 context 還含開放詞彙評估與 HuggingFace Hub 發佈兩項，故拓寬範疇至「評估與部署」

2. **Story 3（通道彈性 adapter）與 UC-6（消融）之歸屬精修**（→ Step 3 §Phase B 衝突點處置記錄）
   - Seed 未提及 Story 3 / UC-6 之歸屬
   - Step 3 明確將其各自拆兩半：
     - Story 3：channel_layout 規範屬 Context 1；channel_as_sentence_adapter / four_d_physical_pe impl 屬 Context 2
     - UC-6：3 組 leave-one-out **訓練** 屬 Context 2；對照表 + bootstrap CI + 視覺化屬 Context 3

3. **新增 4 個 Aggregate Root**（→ Step 3 §Phase C）
   - Seed 未提及 aggregate；Step 3 為 L1 級別補上 4 個 root：
     - `CorpusUnificationJob`（Context 1）：4 條 invariants
     - `PretrainingRun`（Context 2）：5 條 invariants
     - `AblationStudy`（Context 2）：4 條 invariants
     - `EvaluationRun`（Context 3）：4 條 invariants
   - 共 17 條核心 invariants（不變式），逐條對應至 Step 1 之 Gherkin Scenarios 或 step8 §Risk

#### 🔄 Overturned（推翻）

##### 🔄 SEED CORRECTION 1 — Anti-Corruption Layer 之引入時機

- **Step 0 預測**：「三者透過 Anti-Corruption Layer（防腐層）解耦」
- **Step 3 推翻**：本步驟採 **L1 級別**，依 `references/ddd_evolution_levels.md` 規範，ACL 屬 L2 之機制，**L1 不引入 ACL**。三 context 之解耦改採「跨 aggregate 之 ID-only 引用 + 跨 context Value Object（`Checkpoint`）」即可滿足當前一致性與獨立性需求。
- **理由**：
  1. Step 0 之直覺判斷高估了當前耦合風險。實際上三 context 屬同一主團隊、同一 codebase、同步單向流程
  2. ACL 之主要價值在於「翻譯外部 / legacy vocabulary」與「隔離 async 變動」；本系統 vocabulary 已透過 step2 之 Adapter 層處理 fat-entity（MNE `Raw` → `EEGSegment`、HF `Tokenizer` → `AbstractTextEncoder`、Whisper output → `PhonemeOnset`），無 legacy vocabulary 衝突
  3. 流程為同步單向（Pretraining Data → Foundation Model Training → Evaluation & Deployment），無 async event 互動風險
  4. L2 ACL 之引入時機已寫入 Step 3 §Phase F § T2.2 trigger，待 future signal 觸發再行升級
- **影響**：
  - 下游 Step 5（DevOps）不需規劃 ACL 模組之 CI 測試
  - 下游 Step 6（Sprint Plan）不需排入 ACL 開發 sprint
  - 若 Phase F §T2.2 trigger 觸發（如後續加入機構 IRB 系統整合、或外部 evaluation API），再行補上 ACL

---

## 附註

- Step 0 之 DevOps Seed 與 Agile Seed 之修正將分別於 Step 5 / Step 6 完成後補入本檔
- 本檔之 Step 3 段落與 `step0_three_dim_decomposition.md` §DDD Seed 之 backlink 行已雙向連結
