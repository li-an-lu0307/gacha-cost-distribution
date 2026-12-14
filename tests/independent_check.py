"""獨立驗算：精確計算測試案例的抽數分布與形狀指標，用來核對 skill 的輸出。
執行：python tests/independent_check.py
pmf 陣列的索引就是抽數（index 0 = 0 抽，機率 0），摺積才不會錯位。
"""
import math
import numpy as np


def shape(pm):
    x = np.arange(len(pm))
    m = (x * pm).sum()
    v = ((x - m) ** 2 * pm).sum()
    sd = math.sqrt(v)
    c = np.cumsum(pm)

    def q(a):
        return int(x[np.searchsorted(c, a - 1e-12)])

    med = q(0.5)
    return {
        "pmf總和": round(float(pm.sum()), 12),
        "平均": round(m, 3),
        "標準差": round(sd, 3),
        "變異係數CV": round(sd / m, 3),
        "偏態": round(((x - m) ** 3 * pm).sum() / sd ** 3, 3),
        "超額峰態": round(((x - m) ** 4 * pm).sum() / v ** 2 - 3, 3),
        "中位數": med,
        "90%分位": q(0.9),
        "99%分位": q(0.99),
        "p90/中位數": round(q(0.9) / med, 3),
        "p99/中位數": round(q(0.99) / med, 3),
        "P(X>2×平均)": round(float(pm[x > 2 * m].sum()), 4),
    }


def from_hazard(h, n_max):
    """由每抽條件出貨機率 h(n) 推出 pmf（索引 = 抽數）。"""
    pm = np.zeros(n_max + 1)
    surv = 1.0
    for n in range(1, n_max + 1):
        q = h(n)
        pm[n] = surv * q
        surv *= 1 - q
    return pm


def featured_5050(pm, rate=0.5):
    """限定角色：出貨時 rate 機率是 UP；歪了下一次出貨必定是 UP。"""
    two = np.convolve(pm, pm)
    one = np.zeros(len(two))
    one[: len(pm)] = pm
    return rate * one + (1 - rate) * two


def copies(d, k):
    out = d.copy()
    for _ in range(k - 1):
        out = np.convolve(out, d)
    return out


if __name__ == "__main__":
    soft = from_hazard(lambda n: min(1.0, 0.006 + max(0, n - 73) * 0.06), 90)
    t1 = featured_5050(soft)
    print("測試1 軟保底+50/50 目標 1 隻限定角色（0 命）：", shape(t1))
    print("測試1 延伸 目標 7 隻限定角色（6 命）：", shape(copies(t1, 7)))

    p, n_max = 0.001, 40000  # 截斷到 4 萬抽，剩餘尾端機率約 4e-18
    g = np.zeros(n_max + 1)
    n = np.arange(1, n_max + 1)
    g[1:] = p * (1 - p) ** (n - 1)
    print("測試2 純機率 p=0.001：", shape(g))
