"""pilot 實驗常用統計工具 —— 每次手寫都可能寫錯的那幾個。

設計原則:
  * 只依賴 numpy/scipy(sklearn 選用),不綁定任何資料格式
  * 每個函式回傳 dict,可直接 json.dump 進 results/
  * 邊界情況(n 太小、常數欄、NaN)回傳 nan 而非拋例外 —— pilot 常有殘缺資料,
    一個壞欄位不該中斷整批分析;但 nan 會在報告裡現形,不會被誤當成 0。

用法:
    import sys; sys.path.insert(0, "<skill>/scripts")
    from stats_helpers import partial_corr, fdr, cohens_d, bootstrap_ci, lorenz

自我驗證:python stats_helpers.py  (跑內建 self-test)
"""

from __future__ import annotations

import numpy as np
from scipy import stats as _st

__all__ = ["partial_corr", "fdr", "holm", "cohens_d", "cliffs_delta",
           "rank_biserial", "bootstrap_ci", "lorenz", "variance_decomposition",
           "describe_group_diff"]


def _clean(*arrays):
    """對齊多個陣列並移除任一位置有 NaN 的列。"""
    arrs = [np.asarray(a, dtype=float).ravel() for a in arrays]
    n = min(len(a) for a in arrs)
    arrs = [a[:n] for a in arrs]
    mask = np.ones(n, dtype=bool)
    for a in arrs:
        mask &= np.isfinite(a)
    return [a[mask] for a in arrs]


# ── 偏相關 ────────────────────────────────────────────────────────────────
def partial_corr(x, y, covars, method: str = "pearson") -> dict:
    """控制 covars 之後 x 與 y 的偏相關。

    做法:x 與 y 各自對 covars 做線性迴歸,取殘差再算相關。
    殘差方向弄反是手寫時最常見的錯 —— 兩邊都要迴歸,不是只迴歸一邊。

    covars: (n,) 或 (n, k) —— 一個或多個控制變項。
    回傳 {r, p, n, n_covars, method}
    """
    x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel()
    C = np.asarray(covars, float)
    if C.ndim == 1:
        C = C[:, None]

    n = min(len(x), len(y), len(C))
    x, y, C = x[:n], y[:n], C[:n]
    mask = np.isfinite(x) & np.isfinite(y) & np.isfinite(C).all(axis=1)
    x, y, C = x[mask], y[mask], C[mask]

    if len(x) < C.shape[1] + 3:
        return {"r": float("nan"), "p": float("nan"), "n": int(len(x)),
                "n_covars": int(C.shape[1]), "method": method}

    if method == "spearman":                      # 秩轉換後同樣做線性殘差
        x, y = _st.rankdata(x), _st.rankdata(y)
        C = np.column_stack([_st.rankdata(c) for c in C.T])

    A = np.column_stack([np.ones(len(x)), C])     # 含截距
    rx = x - A @ np.linalg.lstsq(A, x, rcond=None)[0]
    ry = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]

    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return {"r": float("nan"), "p": float("nan"), "n": int(len(x)),
                "n_covars": int(C.shape[1]), "method": method}

    r = float(np.corrcoef(rx, ry)[0, 1])
    dof = len(x) - C.shape[1] - 2                 # 每個控制變項吃掉一個自由度
    if dof < 1 or abs(r) >= 1.0:
        p = float("nan")
    else:
        t = r * np.sqrt(dof / max(1e-12, 1 - r * r))
        p = float(2 * _st.t.sf(abs(t), dof))
    return {"r": r, "p": p, "n": int(len(x)),
            "n_covars": int(C.shape[1]), "method": method}


# ── 多重比較校正 ──────────────────────────────────────────────────────────
def fdr(pvals, alpha: float = 0.05) -> dict:
    """Benjamini–Hochberg FDR。探索階段用這個。

    回傳 {p_adjusted: [...], rejected: [...], alpha}
    p_adjusted 已做單調遞增修正(cumulative minimum from the top),
    這一步是手寫最常漏的 —— 少了它會出現「排序在後的 p 校正後反而更小」。
    """
    p = np.asarray(pvals, dtype=float)
    ok = np.isfinite(p)
    out = np.full(p.shape, np.nan)
    if ok.sum() == 0:
        return {"p_adjusted": out.tolist(), "rejected": [False] * len(p), "alpha": alpha}

    pv = p[ok]
    n = len(pv)
    order = np.argsort(pv)
    ranked = pv[order]
    adj = ranked * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]   # 單調修正
    adj = np.clip(adj, 0, 1)
    res = np.empty(n)
    res[order] = adj
    out[ok] = res
    return {"p_adjusted": out.tolist(),
            "rejected": [bool(v <= alpha) if np.isfinite(v) else False for v in out],
            "alpha": alpha}


def holm(pvals, alpha: float = 0.05) -> dict:
    """Holm–Bonferroni。確認階段/要下結論時用這個(比 FDR 嚴格)。"""
    p = np.asarray(pvals, dtype=float)
    ok = np.isfinite(p)
    out = np.full(p.shape, np.nan)
    if ok.sum() == 0:
        return {"p_adjusted": out.tolist(), "rejected": [False] * len(p), "alpha": alpha}

    pv = p[ok]
    n = len(pv)
    order = np.argsort(pv)
    ranked = pv[order]
    adj = ranked * (n - np.arange(n))
    adj = np.maximum.accumulate(adj)               # 單調修正(方向與 FDR 相反)
    adj = np.clip(adj, 0, 1)
    res = np.empty(n)
    res[order] = adj
    out[ok] = res
    return {"p_adjusted": out.tolist(),
            "rejected": [bool(v <= alpha) if np.isfinite(v) else False for v in out],
            "alpha": alpha}


# ── 效果量 ────────────────────────────────────────────────────────────────
def cohens_d(a, b) -> float:
    """pooled-SD 版 Cohen's d。正值 = a 比 b 大。"""
    a, b = _clean(a), _clean(b)
    a, b = a[0], b[0]
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return float("nan")
    s = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / s) if s > 1e-12 else float("nan")


def cliffs_delta(a, b) -> float:
    """無母數效果量,範圍 [-1, 1]。不受分布形狀影響,適合偏態資料。"""
    a, b = _clean(a), _clean(b)
    a, b = a[0], b[0]
    if len(a) == 0 or len(b) == 0:
        return float("nan")
    # 用秩計算,避免 O(na*nb) 的兩兩比較
    combined = np.concatenate([a, b])
    ranks = _st.rankdata(combined)
    ra = ranks[:len(a)].sum()
    u = ra - len(a) * (len(a) + 1) / 2.0
    return float(2.0 * u / (len(a) * len(b)) - 1.0)


def rank_biserial(a, b) -> dict:
    """Mann-Whitney U + rank-biserial 效果量。分布不常態時的標準組合。"""
    a, b = _clean(a), _clean(b)
    a, b = a[0], b[0]
    if len(a) < 1 or len(b) < 1:
        return {"u": float("nan"), "p": float("nan"), "rank_biserial": float("nan"),
                "n_a": len(a), "n_b": len(b)}
    u, p = _st.mannwhitneyu(a, b, alternative="two-sided")
    return {"u": float(u), "p": float(p),
            "rank_biserial": float(2.0 * u / (len(a) * len(b)) - 1.0),
            "n_a": int(len(a)), "n_b": int(len(b))}


# ── 不確定性 ──────────────────────────────────────────────────────────────
def bootstrap_ci(data, statistic=np.mean, n_boot: int = 5000,
                 ci: float = 95.0, seed: int = 0) -> dict:
    """任意統計量的 bootstrap 信賴區間。

    比起只報點估計,CI 讓讀者看得出這個數字有多穩 —— 小樣本分層尤其需要。
    """
    x = _clean(data)[0]
    if len(x) < 2:
        return {"estimate": float("nan"), "lo": float("nan"), "hi": float("nan"),
                "n": int(len(x)), "ci": ci}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    boots = np.array([statistic(x[i]) for i in idx])
    lo, hi = np.percentile(boots, [(100 - ci) / 2, 100 - (100 - ci) / 2])
    return {"estimate": float(statistic(x)), "lo": float(lo), "hi": float(hi),
            "n": int(len(x)), "ci": ci}


# ── 集中度 ────────────────────────────────────────────────────────────────
def lorenz(counts) -> dict:
    """錯誤/事件集中度。回答「最差 X% 的單位吃掉多少 % 的事件」。

    均勻散布與高度集中是完全不同的問題,對策也不同 —— 但總量相同,
    所以只看總數看不出來。
    """
    c = np.asarray(counts, dtype=float).ravel()
    c = c[np.isfinite(c)]
    if len(c) == 0 or c.sum() <= 0:
        return {"top10pct_share": float("nan"), "top20pct_share": float("nan"),
                "gini": float("nan"), "n_units": int(len(c)), "n_zero": 0}
    s = np.sort(c)[::-1]
    cum = np.cumsum(s) / s.sum()
    n = len(s)

    def share(frac):
        k = max(1, int(np.ceil(frac * n)))
        return float(cum[k - 1])

    asc = np.sort(c)
    gini = float((2 * np.arange(1, n + 1) - n - 1) @ asc / (n * asc.sum()))
    return {"top10pct_share": share(0.10), "top20pct_share": share(0.20),
            "gini": gini, "n_units": int(n), "n_zero": int((c == 0).sum())}


# ── 變異數分解 ────────────────────────────────────────────────────────────
def variance_decomposition(y, x_main, x_confound) -> dict:
    """把 y 的變異拆給「主變項」與「混淆變項」,量化增量貢獻。

    抑制效應的量化工具:當 r2_main 很小但 delta_r2(加在混淆之上的增量)明顯更大時,
    代表主變項的效果被混淆遮蔽了。
    """
    def _r2(Y, X):
        if X.size == 0 or len(Y) < 3:
            return 0.0
        ss_tot0 = ((Y - Y.mean()) ** 2).sum()
        if ss_tot0 <= 1e-12:            # y 是常數 → R² 無定義,別讓 lstsq 溢位
            return float("nan")
        A = np.column_stack([np.ones(len(Y)), X])
        if not np.isfinite(A).all():
            return float("nan")
        beta, *_ = np.linalg.lstsq(A, Y, rcond=None)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            resid = Y - A @ beta
        if not np.isfinite(resid).all():
            return float("nan")
        return float(1 - (resid ** 2).sum() / ss_tot0)

    y = np.asarray(y, float).ravel()
    XM = np.atleast_2d(np.asarray(x_main, float))
    XM = XM.T if XM.shape[0] == 1 and XM.shape[1] == len(y) else XM
    XC = np.atleast_2d(np.asarray(x_confound, float))
    XC = XC.T if XC.shape[0] == 1 and XC.shape[1] == len(y) else XC

    n = min(len(y), len(XM), len(XC))
    y, XM, XC = y[:n], XM[:n], XC[:n]
    mask = np.isfinite(y) & np.isfinite(XM).all(1) & np.isfinite(XC).all(1)
    y, XM, XC = y[mask], XM[mask], XC[mask]
    if len(y) < 5:
        return {k: float("nan") for k in
                ("r2_main_only", "r2_confound_only", "r2_both", "delta_r2_main")} | {"n": int(len(y))}

    r2_m, r2_c = _r2(y, XM), _r2(y, XC)
    r2_b = _r2(y, np.column_stack([XM, XC]))
    return {"r2_main_only": r2_m, "r2_confound_only": r2_c, "r2_both": r2_b,
            "delta_r2_main": r2_b - r2_c, "n": int(len(y))}


def describe_group_diff(a, b, label_a="A", label_b="B") -> dict:
    """兩組比較的完整報告:無母數檢定 + 兩種效果量 + 中位數 IQR。

    一次給齊「顯著嗎」與「差多少」,避免只報 p 值。
    """
    a_, b_ = _clean(a)[0], _clean(b)[0]
    out = {"label_a": label_a, "label_b": label_b,
           "n_a": int(len(a_)), "n_b": int(len(b_))}
    if len(a_) < 1 or len(b_) < 1:
        return out | {k: float("nan") for k in
                      ("median_a", "median_b", "p_mwu", "p_ks", "cliffs_delta", "cohens_d")}
    out["median_a"] = float(np.median(a_))
    out["median_b"] = float(np.median(b_))
    out["iqr_a"] = [float(np.percentile(a_, 25)), float(np.percentile(a_, 75))]
    out["iqr_b"] = [float(np.percentile(b_, 25)), float(np.percentile(b_, 75))]
    out["p_mwu"] = float(_st.mannwhitneyu(a_, b_, alternative="two-sided")[1])
    out["p_ks"] = float(_st.ks_2samp(a_, b_)[1])
    out["cliffs_delta"] = cliffs_delta(a_, b_)
    out["cohens_d"] = cohens_d(a_, b_)
    return out


# ── self-test ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    rng = np.random.default_rng(0)
    fails = []

    def check(name, cond, detail=""):
        print(f"  {'PASS' if cond else 'FAIL'}  {name}  {detail}")
        if not cond:
            fails.append(name)

    print("stats_helpers self-test")

    # 1. 偏相關:建構一個抑制效應 —— x 與 y 天真無關,控制 c 之後才浮現
    n = 400
    c = rng.normal(size=n)
    x = c + rng.normal(scale=0.5, size=n)
    y = c - 0.8 * x + rng.normal(scale=0.5, size=n)   # 調成 naive≈0 的抑制效應
    naive = _st.pearsonr(x, y)[0]
    pc = partial_corr(x, y, c)
    check("偏相關揪出被遮蔽的效果",
          abs(naive) < 0.25 and pc["r"] < -0.5,
          f"naive r={naive:+.3f} → partial r={pc['r']:+.3f}")

    # 2. 偏相關與已知值一致(對照 pingouin 慣例:三變項公式)
    rxy, rxc, ryc = (_st.pearsonr(x, y)[0], _st.pearsonr(x, c)[0], _st.pearsonr(y, c)[0])
    closed = (rxy - rxc * ryc) / np.sqrt((1 - rxc**2) * (1 - ryc**2))
    check("偏相關 = 三變項封閉解", abs(pc["r"] - closed) < 1e-9,
          f"{pc['r']:.6f} vs {closed:.6f}")

    # 3. FDR 單調性與已知值
    ps = [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205]
    adj = fdr(ps)["p_adjusted"]
    check("FDR 單調遞增", all(adj[i] <= adj[i+1] + 1e-12 for i in range(len(adj)-1)),
          f"{[round(a,4) for a in adj]}")
    check("FDR 首項 = p*n", abs(adj[0] - 0.001 * 8) < 1e-9, f"{adj[0]:.4f}")

    # 4. Holm 比 FDR 保守
    hadj = holm(ps)["p_adjusted"]
    check("Holm ≥ FDR(更保守)", all(h >= f - 1e-12 for h, f in zip(hadj, adj)))

    # 5. Cohen's d 已知值:相差 1 個 SD
    a = rng.normal(0, 1, 5000); b = rng.normal(1, 1, 5000)
    d = cohens_d(b, a)
    check("Cohen's d ≈ 1.0", abs(d - 1.0) < 0.1, f"d={d:.3f}")

    # 6. Cliff's delta:完全分離 = 1.0
    check("Cliff's δ 完全分離 = 1", abs(cliffs_delta([5,6,7],[1,2,3]) - 1.0) < 1e-9)
    check("Cliff's δ 同分布 ≈ 0", abs(cliffs_delta(rng.normal(size=2000),
                                                   rng.normal(size=2000))) < 0.1)

    # 7. Lorenz:完全均勻 vs 完全集中
    check("Lorenz 均勻 top20%≈20%", abs(lorenz([1]*100)["top20pct_share"] - 0.20) < 0.01)
    conc = lorenz([100] + [0]*99)
    check("Lorenz 完全集中 top10%=100%", abs(conc["top10pct_share"] - 1.0) < 1e-9)

    # 8. 變異數分解:抑制效應中 delta_r2 應大於 main-only
    vd = variance_decomposition(y, x, c)
    check("變異數分解抓到增量貢獻",
          vd["delta_r2_main"] > vd["r2_main_only"],
          f"main-only R²={vd['r2_main_only']:.3f} → ΔR²={vd['delta_r2_main']:.3f}")

    # 9. 邊界:NaN 與過小樣本不拋例外
    check("NaN 輸入回 nan 不炸", np.isnan(partial_corr([1,np.nan,3],[1,2,np.nan],[1,2,3])["r"]))
    check("常數欄回 nan 不炸", np.isnan(partial_corr([1,1,1,1,1],[1,2,3,4,5],[1,2,3,4,5])["r"]))
    check("空 lorenz 不炸", np.isnan(lorenz([])["gini"]))
    check("bootstrap CI 包含真值",
          (lambda r: r["lo"] <= 0.0 <= r["hi"])(bootstrap_ci(rng.normal(size=500))))

    print(f"\n{'全部通過' if not fails else f'{len(fails)} 項失敗: {fails}'}")
    raise SystemExit(1 if fails else 0)
