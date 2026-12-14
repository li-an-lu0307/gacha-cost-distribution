"""精確計算：各獎池機制下取得目標所需抽數的機率分布。

約定：所有 pmf 都是 numpy 陣列，**索引 = 抽數**（index 0 代表 0 抽，機率為 0）。
這樣摺積結果的索引自然就是抽數，不會錯位（見 docs/error_log.md E01）。
"""
from __future__ import annotations

import math
import numpy as np

# ---------------------------------------------------------------- hazard 函數
# h(n) = 已經連續 n-1 抽沒出貨時，第 n 抽出貨的條件機率


def hazard_constant(p):
    return lambda n: p


def hazard_hard(p, pity):
    return lambda n: 1.0 if n >= pity else p


def hazard_soft(p, pity, soft_start, soft_step):
    """第 soft_start 抽起，每抽在基礎機率上加 soft_step；第 pity 抽必出。"""
    def h(n):
        if n >= pity:
            return 1.0
        return min(1.0, p + max(0, n - soft_start + 1) * soft_step)
    return h


def hazard_piecewise(p, pity, steps):
    """分段軟保底。steps = [[起抽, 迄抽, 每抽增量], ...]；第 pity 抽必出。"""
    def h(n):
        if n >= pity:
            return 1.0
        q = p
        for a, b, d in steps:
            if n >= a:
                q += (min(n, b) - a + 1) * d
        return min(1.0, q)
    return h


def pmf_from_hazard(h, n_max, tail_tol=1e-12):
    """由 hazard 推出單一出貨所需抽數的 pmf。無上限時算到剩餘機率 < tail_tol。"""
    pm = [0.0]
    surv = 1.0
    n = 0
    while True:
        n += 1
        q = h(n)
        pm.append(surv * q)
        surv *= 1 - q
        if surv < tail_tol or (n_max is not None and n >= n_max):
            break
    return np.array(pm), surv  # surv = 截斷後剩餘的尾端機率


# ---------------------------------------------------------------- 各機制


def geometric(p, tail_tol=1e-12):
    pm, rest = pmf_from_hazard(hazard_constant(p), None, tail_tol)
    return pm


def hard_pity(p, pity):
    return pmf_from_hazard(hazard_hard(p, pity), pity)[0]


def soft_pity(p, pity, soft_start, soft_step):
    return pmf_from_hazard(hazard_soft(p, pity, soft_start, soft_step), pity)[0]


def piecewise_pity(p, pity, steps):
    return pmf_from_hazard(hazard_piecewise(p, pity, steps), pity)[0]


def box(box_size):
    """箱池：N 個物品不放回，目標 1 個；所需抽數為 1..N 的離散均勻分布。"""
    pm = np.zeros(box_size + 1)
    pm[1:] = 1.0 / box_size
    return pm


def box_cost(box_size, cost_fn):
    """成本遞增箱池：回傳 (成本值陣列, 機率陣列)。第 k 抽的相對成本為 cost_fn(k)。"""
    c = np.cumsum([cost_fn(k) for k in range(1, box_size + 1)])
    return c, np.full(box_size, 1.0 / box_size)


def random_progress(inc_values, inc_probs, threshold):
    """每抽獲得隨機進度，累積到 threshold 時取得目標。用動態規劃算精確分布。
    P(N > n) = P(S_n < threshold)，S_n 為前 n 抽的累積進度。"""
    inc = np.zeros(max(inc_values) + 1)
    for v, w in zip(inc_values, inc_probs):
        inc[v] += w
    f = np.zeros(threshold)  # 尚未達門檻時，累積進度 = 0..threshold-1 的機率
    f[0] = 1.0
    surv = [1.0]
    while surv[-1] > 1e-15:
        f = np.convolve(f, inc)[:threshold]
        surv.append(f.sum())
    surv = np.array(surv)
    pm = np.zeros(len(surv))
    pm[1:] = surv[:-1] - surv[1:]
    return pm


def featured(pm_single, rate):
    """UP 規則：出貨時以 rate 機率為目標；沒中的話下一次出貨必為目標。
    適用 50/50 大保底（rate = 0.5）、原神武器定軌 1 點（rate = 0.375）、必為 UP 的卡池（rate = 1）。"""
    if rate >= 1:
        return pm_single.copy()
    two = np.convolve(pm_single, pm_single)
    one = np.zeros(len(two))
    one[: len(pm_single)] = pm_single
    return rate * one + (1 - rate) * two


CAPTURE_WIN = (0.5, 0.5, 0.75, 1.0)  # 原神「捕獲明光」：依連續歪的次數 0、1、2、3 的不歪機率


def featured_capture(pm_single, k=1, win=CAPTURE_WIN, c0=0):
    """原神角色池含「捕獲明光」：k 個 UP 角色所需抽數。
    每取得一個 UP 只經歷一次「小保底判定」：以 win[c] 機率直接中（所需 Y 抽，連續歪次數歸零），
    否則歪一次、下一個五星必中（所需 Y1 + Y2 抽，連續歪次數 + 1）。c 是跨角色累積的連續歪次數，
    所以 k 個角色不是獨立同分布，改用「抽數 × 連續歪次數」的動態規劃。
    win[3] = 1 對應官方「連續三次歪後必定觸發」；win[2] = 0.75 為社群估計，使長期不歪率為 55%。"""
    one = pm_single
    two = np.convolve(pm_single, pm_single)
    C = len(win)
    state = {c0: np.array([1.0])}
    for _ in range(k):
        new = {}
        for c, dist in state.items():
            w = win[min(c, C - 1)]
            for nc, prob, pm in ((0, w, one), (min(c + 1, C - 1), 1 - w, two)):
                if prob <= 0:
                    continue
                add = prob * np.convolve(dist, pm)
                if nc in new:
                    L = max(len(new[nc]), len(add))
                    new[nc] = np.pad(new[nc], (0, L - len(new[nc]))) + np.pad(add, (0, L - len(add)))
                else:
                    new[nc] = add
        state = new
    L = max(len(v) for v in state.values())
    return sum(np.pad(v, (0, L - len(v))) for v in state.values())


def copies(pm, k):
    """取得 k 個目標：每個目標的週期獨立同分布（出貨後保底歸零），所以是 k 次摺積。"""
    out = np.zeros(1)
    out[0] = 1.0
    for _ in range(k):
        out = np.convolve(out, pm)
    return out


def spark_copies(p, spark_points, k):
    """點數兌換（井）：每抽 1 點，每滿 spark_points 點可兌換 1 個目標；自然抽中**不會**清空點數。
    P(N ≤ n) = P(Binomial(n, p) + floor(n / spark_points) ≥ k)。"""
    from scipy.stats import binom
    n_max = k * spark_points
    n = np.arange(n_max + 1)
    need = np.maximum(k - n // spark_points, 0)
    cdf = np.where(need <= 0, 1.0, binom.sf(need - 1, n, p))
    cdf[0] = 0.0 if k > 0 else 1.0
    pm = np.diff(cdf, prepend=0.0)
    return pm


def combine(*pms):
    """不同卡池（例：角色池＋武器池）所需抽數相加 → 摺積。"""
    out = np.array([1.0])
    for pm in pms:
        out = np.convolve(out, pm)
    return out


# ---------------------------------------------------------------- 形狀指標


def shape(pm, values=None):
    """pm：機率陣列；values：對應的數值（預設為索引 = 抽數）。"""
    x = np.arange(len(pm), dtype=float) if values is None else np.asarray(values, float)
    pm = np.asarray(pm, float)
    m = float((x * pm).sum())
    v = float(((x - m) ** 2 * pm).sum())
    sd = math.sqrt(v)
    order = np.argsort(x)
    xs, ps = x[order], pm[order]
    c = np.cumsum(ps)

    def q(a):
        return float(xs[min(np.searchsorted(c, a - 1e-12), len(xs) - 1)])

    med = q(0.5)
    support = xs[ps > 1e-15]
    return {
        "pmf_sum": float(pm.sum()),
        "mean": m,
        "sd": sd,
        "cv": sd / m,
        "skew": float(((x - m) ** 3 * pm).sum() / sd ** 3) if sd > 0 else 0.0,
        "ex_kurt": float(((x - m) ** 4 * pm).sum() / v ** 2 - 3) if v > 0 else 0.0,
        "min": float(support.min()),
        "median": med,
        "p90": q(0.9),
        "p99": q(0.99),
        "p90_over_median": q(0.9) / med,
        "p99_over_median": q(0.99) / med,
        "tail_2x_mean": float(pm[x > 2 * m].sum()),
        "max": float(support.max()),
    }


def normal_ks(pm):
    """與同平均、同標準差常態分布（連續性校正）的最大 CDF 差距（Kolmogorov 距離）。"""
    from scipy.stats import norm
    s = shape(pm)
    n = np.arange(len(pm))
    cdf = np.cumsum(pm)
    ncdf = norm.cdf(n + 0.5, s["mean"], s["sd"])
    return float(np.max(np.abs(cdf - ncdf)))


def solve_mean(make_pm, lo, hi, target, tol=1e-10):
    """二分法：找參數 θ 使 make_pm(θ) 的平均 = target（平均需隨 θ 單調）。"""
    f = lambda t: shape(make_pm(t))["mean"] - target
    flo = f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        fm = f(mid)
        if abs(fm) < tol:
            return mid
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2
