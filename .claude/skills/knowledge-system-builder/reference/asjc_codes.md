# ASJC 4-digit Codes — Cary 領域常用對照

> Scopus All Science Journal Classification (ASJC) 4-digit codes for the most-relevant fields.
> 完整列表:從 SCImago Journal Rank 或 Elsevier 官方 ASJC list 匯入。
> 使用方式:在卡片 frontmatter 填 `asjc: [1702, 1707]` + `asjc_label: [AI, CV]` 雙欄位。

---

## 1. Computer Science(17xx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 1700 | Computer Science(general) | 跨子領域 |
| 1702 | Artificial Intelligence | LLM / Deep Learning / 一般 AI |
| 1703 | Computational Theory and Mathematics | 算法理論 |
| 1705 | Computer Networks and Communications | 網路 |
| 1706 | Computer Science Applications | 應用 ML / 工程實作 |
| 1707 | Computer Vision and Pattern Recognition | LVM / ViT / DiT / 影像 |
| 1708 | Hardware and Architecture | GPU / TPU / IC 設計 |
| 1709 | Human-Computer Interaction | HCI / BCI 介面 |
| 1710 | Information Systems | DB / 資料系統 |
| 1711 | Signal Processing | EEG / 音訊 / 影像底層 |
| 1712 | Software | 工程化 |

---

## 2. Engineering(2xxx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 2200 | Engineering(general) | 跨子領域 |
| 2207 | Control and Systems Engineering | 控制系統 |
| 2208 | Electrical and Electronic Engineering | 電子 / 電路 / 嵌入式 |
| 2611 | Modeling and Simulation | 建模 |

---

## 3. Neuroscience / Health(28xx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 2800 | Neuroscience(general) | 一般神經科學 |
| 2801 | Neuroscience(miscellaneous) | 跨主題 |
| 2802 | Behavioral Neuroscience | 行為神經 |
| 2803 | Biological Psychiatry | 精神病學 |
| 2804 | Cellular and Molecular Neuroscience | 細胞分子神經 |
| 2805 | Cognitive Neuroscience | **認知神經(EEG / fMRI 主要)** |
| 2806 | Developmental Neuroscience | 發育神經 |
| 2807 | Endocrine and Autonomic Systems | 內分泌 / 自主神經 |
| 2808 | Neurology | 神經學(臨床) |
| 2809 | Sensory Systems | 感覺系統 |

---

## 4. Mathematics(26xx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 2600 | Mathematics(general) | 一般數學 |
| 2604 | Applied Mathematics | 應用數學 |
| 2605 | Computational Mathematics | 計算數學 |
| 2613 | Statistics and Probability | 統計 / 機率 |
| 2614 | Theoretical Computer Science | 理論計算機 |

---

## 5. Physics & Materials(31xx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 3100 | Physics and Astronomy(general) | 一般物理 |
| 3107 | Mathematical Physics | 數學物理 |
| 3110 | Surfaces and Interfaces | 表面 / 介面物理 |

---

## 6. Health Sciences(27xx 系列)

| Code | 名稱 | 對應主題 |
|---|---|---|
| 2700 | Medicine(general) | 一般醫學 |
| 2718 | Health Informatics | 健康資訊 |
| 2741 | Radiology, Nuclear Medicine and Imaging | 醫學影像 |

---

## 使用建議

1. **一張卡通常 1-3 個 ASJC**:不要太多——只列出**核心相關**的領域代碼
2. **跨領域卡值得列多個**:例如 EEG Foundation Model 同時是 1702 (AI) + 2805 (Cognitive Neuroscience) + 1711 (Signal Processing)
3. **`asjc_label:` 欄位是給人看的**,實際 query 用 `asjc:` 數字
4. **新領域出現時不要硬塞舊代碼**:留空,在 `_LAB.md` 紀錄「需要新增 ASJC 對應」並等待官方更新

---

## 完整列表來源

- [SCImago Journal Rank](https://www.scimagojr.com/journalsearch.php?clean=0)
- [Elsevier ASJC list](https://service.elsevier.com/app/answers/detail/a_id/15181/supporthub/scopus/)
- 完整 ASJC 官方 csv 可從上述網站下載

每年更新一次,新增代碼納入後在 `CHANGELOG.md` 紀錄。
