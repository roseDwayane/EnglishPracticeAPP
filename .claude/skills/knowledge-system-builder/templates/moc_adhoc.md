---
schema_version: "1.0"
id: "{YYYYMMDD}_{topic_short}"
type: moc
name: "Adhoc: {Question/Topic}"
description: "{原始問題或主題}"

# === MOC 專屬 ===
moc_kind: adhoc
generated_by: reader_subagent  # reader_subagent | manual
original_query: "{Cary 提的原文}"

# === 三層 Tag ===
tags: []
domain: []

# === 生命週期 ===
status: ephemeral        # ephemeral(預設,用完即丟)| stable(升格成靜態 MOC 後)
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Adhoc MOC: {Topic}

> **原始問題**:「{Cary 提的原文}」
> **生成時間**:{timestamp}
> **狀態**:ephemeral(用完即丟,除非升格成 static MOC)
> **儲存位置**:`20_Knowledge/_MOC/_adhoc/`

---

## 拓樸排序學習路徑

按 `depends_on` 從前置到後置排:

1. [[P{NN}_{Name}]] — {為什麼這是入門前置}
2. [[P{NN}_{Name}]] — {承接前站什麼}
3. [[P{NN}_{Name}]] — ...
4. ...

**預估閱讀時間**:{N 分鐘}

---

## 旁路補充(非必須但相關)

- **對立爭議**:[[D{NN}_{Topic}]] — 路徑中某段有未收斂的 debate
- **譜系背景**:[[E{NN}_{Topic}]] — 想知道為什麼變成這樣
- **跨域類比**:[[A{NN}_{Topic}]] — 類似結構在別領域出現
- **整面深入**:[[F{NN}_{Plane}]] — 想完整掌握所屬面

---

## 升格條件

若這個 ad-hoc MOC 經常被回頭看(>3 次),走升格流程:

1. 重新編 ID:`MOC_{Topic}`(去掉日期前綴)
2. 改 `moc_kind: static`
3. 改 `status: stable`
4. 移到 `20_Knowledge/_MOC/`(離開 `_adhoc/`)
5. 補寫 audience / 為什麼值得獨立成 MOC / 維護紀錄
6. 用 `00-Templates/moc_static.md` 作為轉換目標的格式

---

<!--
撰寫要點:
1. Adhoc MOC = reader subagent 生成或手動寫的一次性視角
2. 預設 ephemeral(可丟);只有反覆使用才升格成 static
3. 拓樸排序:用 [[P{NN}]] 的 frontmatter `depends_on` 找出最短路徑
4. 不在這寫深入解釋——本檔只是「導航地圖」,深入內容在被連結的卡裡
5. 詳見 _META.md §6.1 閱讀模式
-->
