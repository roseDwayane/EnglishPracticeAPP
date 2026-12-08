"""RESULTS_REPORT.md 收口檢查 —— 機械化能機械化的部分。

檢查五類:
  1. 結構     每個 E*/ 有 README、有結果檔;報告存在
  2. 圖片     所有 ![](...) 路徑存在
  3. 錨點     所有 [](#...) 對得上實際標題(中文 slug 常錯)
  4. 段落     強制段落齊全(摘要 / 事前預測對照 / 待辦限制)
  5. 數字     ★ 報告裡的數字能否在 results 檔案中找到(防杜撰)
  6. 可攜性   腳本有無硬編相對路徑(換 cwd 就失效)

第 5 項是重點:pilot 報告的可信度建立在「每個數字都有出處」。
本檢查用寬鬆比對(容許四捨五入與百分比換算),抓的是「憑空出現的數字」,
不是精確度稽核。抓到 unverified 不必然是錯 —— 可能是推導值(如差值、比值)——
但每一個都該能說出它從哪來。

用法:
    python validate_report.py <experiments 目錄>
    python validate_report.py <experiments 目錄> --strict   # 數字未溯源也算失敗
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPORT_NAME = "RESULTS_REPORT.md"
REQUIRED_SECTIONS = [
    (r"##\s*摘要|##\s*Summary", "摘要"),
    (r"事前預測|預測\s*vs|prediction", "事前預測 vs 實際結果對照"),
    (r"待辦|限制|Limitations", "待辦與限制"),
]


def slugify(title: str) -> str:
    """GitHub/Obsidian 風格的中文相容 slug。"""
    t = title.strip().lower()
    t = re.sub(r"[^\w\s一-鿿-]", "", t)
    return re.sub(r"\s+", "-", t)


def collect_numbers(text: str) -> set[float]:
    """從結果檔抽出所有數字(絕對值)。

    只收絕對值:報告常寫 |r| 或改變符號描述方向,符號差異不算杜撰。
    比對交給 is_traceable 做「依報告精度四捨五入」的數值比對 ——
    早期版本用字串排列組合(含 ×100 / ÷100),會把 corpus 撐大到
    162k 個字串而幾乎命中任何數字,等於沒有檢查。
    """
    out: set[float] = set()
    for m in re.finditer(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", text):
        try:
            out.add(abs(float(m.group())))
        except ValueError:
            continue
    return out


def is_traceable(tok: str, corpus: set[float]) -> bool:
    """報告中的數字 tok 能否在 corpus 找到來源。

    比對規則:把來源值四捨五入到 tok 的小數位數後相等即可(容許報告簡化精度),
    並額外容許百分比換算(0.1719 ↔ 17.19)—— 但換算只對這一個 tok 做,
    不是對整個 corpus 做,所以不會炸開比對空間。
    """
    v = abs(float(tok))
    nd = len(tok.split(".")[1]) if "." in tok else 0
    for cand in (v, v / 100.0, v * 100.0):
        for src in corpus:
            if round(src, nd) == round(cand, nd):
                return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("experiments_dir")
    ap.add_argument("--strict", action="store_true",
                    help="數字未溯源也視為失敗(預設僅警告)")
    args = ap.parse_args()

    root = Path(args.experiments_dir).resolve()
    if not root.is_dir():
        print(f"FAIL  找不到目錄:{root}")
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    passed: list[str] = []

    # ── 1. 結構 ──────────────────────────────────────────────────────────
    report = root / REPORT_NAME
    if not report.exists():
        print(f"FAIL  找不到 {REPORT_NAME}(在 {root})")
        return 2
    passed.append(f"{REPORT_NAME} 存在")
    text = report.read_text(encoding="utf-8")

    exp_dirs = sorted(d for d in root.glob("E*") if d.is_dir())
    if not exp_dirs:
        warnings.append("沒有找到任何 E*/ 實驗目錄")
    for d in exp_dirs:
        if not (d / "README.md").exists():
            errors.append(f"{d.name}/ 缺 README.md")
        res = list((d / "results").glob("*")) + list((d / "outputs").rglob("*"))
        if not [f for f in res if f.is_file()]:
            errors.append(f"{d.name}/ 沒有任何結果檔(results/ 或 outputs/)")
    if exp_dirs and not errors:
        passed.append(f"{len(exp_dirs)} 個實驗目錄結構完整")

    # ── 2. 圖片 ──────────────────────────────────────────────────────────
    imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    bad_img = [t for t in imgs if not t.startswith("http")
               and not (report.parent / t.split("#")[0]).resolve().exists()]
    for t in bad_img:
        errors.append(f"圖片路徑不存在:{t}")
    if imgs and not bad_img:
        passed.append(f"{len(imgs)} 張圖片路徑全部有效")

    # ── 3. 錨點 ──────────────────────────────────────────────────────────
    heads = {slugify(h) for h in re.findall(r"^#{2,6}\s+(.+)$", text, re.M)}
    anchors = [a for _, a in re.findall(r"\[([^\]]+)\]\(#([^)]+)\)", text)]
    bad_anchor = [a for a in anchors if a not in heads]
    for a in bad_anchor:
        errors.append(f"錨點對不上任何標題:#{a}")
    if anchors and not bad_anchor:
        passed.append(f"{len(anchors)} 條錨點全部命中")

    # ── 4. 強制段落 ──────────────────────────────────────────────────────
    for pat, label in REQUIRED_SECTIONS:
        if re.search(pat, text, re.I):
            passed.append(f"強制段落存在:{label}")
        else:
            errors.append(f"缺強制段落:{label}")

    # ── 5. 數字溯源 ──────────────────────────────────────────────────────
    # 分兩級 corpus:
    #   summary = 彙總統計檔(.json 與小 csv)—— 報告的數字絕大多數該出自這裡
    #   bulk    = 逐列明細(大 csv,動輒上萬個值)
    # 為什麼要分:明細檔數量太多,4 位小數下隨機值也有 ~39% 機率誤命中,
    # 把它混進來等於讓檢查失效。故先只用 summary 判定,
    # 只在 summary 找不到時才查 bulk,並明講那是弱證據。
    summary: set[float] = set()
    bulk: set[float] = set()
    n_files = 0
    BULK_MIN = 800                     # 超過這麼多數值即視為逐列明細
    for pat in ("*.json", "*.csv", "*.txt", "*.tsv"):
        for f in root.rglob(pat):
            try:
                nums = collect_numbers(f.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
            n_files += 1
            (bulk if len(nums) > BULK_MIN else summary).update(nums)
    corpus = summary

    # 只查「像統計量」的數字:有小數點、且不是年份/圖號/章節號
    body = re.sub(r"```.*?```", "", text, flags=re.S)          # 去程式碼區塊
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)           # 去圖片
    body = re.sub(r"\[[^\]]*\]\([^)]*\)", "", body)            # 去連結
    cands = set()
    for m in re.finditer(r"(?<![\w.#-])(-?\d+\.\d+)(?![\w-])", body):
        tok = m.group(1)
        v = abs(float(tok))
        if 1900 <= v <= 2100 and tok.count(".") == 1 and len(tok.split(".")[1]) <= 1:
            continue                                           # 疑似年份
        cands.add(tok)

    from_summary = {t for t in cands if is_traceable(t, summary)}
    rest = cands - from_summary
    from_bulk = {t for t in rest if is_traceable(t, bulk)}
    unverified = sorted(rest - from_bulk)

    if cands:
        passed.append(f"數字溯源:{len(from_summary)}/{len(cands)} 出自彙總結果檔"
                      f"(掃過 {n_files} 個檔)")
        if from_bulk:
            warnings.append(
                f"{len(from_bulk)} 個數字只在逐列明細中找到,未出現在彙總檔:"
                f"{sorted(from_bulk)[:8]} —— 明細檔值多,可能是巧合命中,請確認這些數字的出處")
    for t in unverified[:15]:
        (errors if args.strict else warnings).append(
            f"數字在結果檔中找不到:{t}(可能是推導值,請確認出處)")
    if len(unverified) > 15:
        (errors if args.strict else warnings).append(
            f"…另有 {len(unverified)-15} 個未溯源數字")

    # ── 6. 腳本可攜性 ────────────────────────────────────────────────────
    # skill 要求腳本用絕對錨定路徑,可從任何 cwd 執行。硬編的相對路徑
    # (open("results/x.json") 之類)在別的 cwd 下會安靜地失敗或寫錯地方,
    # 半年後重跑時最常見的壞法就是這個。
    CWD_DEP = re.compile(
        r"""(?:open|read_csv|read_json|np\.load|joblib\.load|savefig|to_csv)\(\s*"""
        r"""f?["'](?!/)(?:\./)?(?:results|outputs|figures|features|models|data)/""")
    offenders = []
    for py in sorted(root.rglob("*.py")):
        try:
            src = py.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        hits = len(CWD_DEP.findall(src))
        if hits:
            offenders.append((py.relative_to(root), hits))
    if offenders:
        for rel, n in offenders[:8]:
            warnings.append(f"{rel} 有 {n} 處硬編相對路徑,換 cwd 就會失效"
                            f"(改用 _HERE = Path(__file__).resolve().parent 錨定)")
    elif list(root.rglob("*.py")):
        passed.append(f"{len(list(root.rglob('*.py')))} 支腳本無硬編相對路徑")

    # ── 輸出 ─────────────────────────────────────────────────────────────
    print(f"=== validate_report:{root} ===\n")
    for p in passed:
        print(f"  PASS  {p}")
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  FAIL  {e}")

    print(f"\n{len(passed)} 通過 / {len(warnings)} 警告 / {len(errors)} 失敗")
    if errors:
        print("\n報告尚未收口 —— 修掉 FAIL 再交。")
        return 1
    print("\n收口檢查通過。" + ("" if not warnings else " (WARN 請人工確認)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
