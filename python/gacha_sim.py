"""Monte Carlo 模擬：逐抽照遊戲規則跑，和 gacha_exact.py 的精確解互相驗證。

刻意不共用精確解的程式碼（不呼叫 pmf_from_hazard、convolve），只照規則逐抽模擬，
這樣兩邊同時出錯的機會很低。所有模擬同時向量化進行（每個陣列元素是一位玩家）。
"""
from __future__ import annotations

import numpy as np


def rate_at(counter, mech):
    """已連續 counter 抽沒出貨，這一抽（第 counter+1 抽）的出貨機率。照規則直接寫。"""
    n = counter + 1
    kind = mech["kind"]
    p = mech.get("p", 0.0)
    # 注意：不能在 kind == "geometric" 時提早 return，否則「純機率＋硬保底」的 pity 會被跳過（E02）
    q = np.full(n.shape, p, dtype=float)
    if kind == "soft":
        q = p + np.clip(n - mech["soft_start"] + 1, 0, None) * mech["soft_step"]
    elif kind == "piecewise":
        for a, b, d in mech["steps"]:
            q = q + np.clip(np.minimum(n, b) - a + 1, 0, None) * d
    q = np.minimum(q, 1.0)
    if "pity" in mech:
        q = np.where(n >= mech["pity"], 1.0, q)
    return q


def sim_pool(mech, n_targets, n_sim, rng, featured_rate=1.0):
    """模擬一個卡池：拿到 n_targets 個目標需要幾抽。
    出貨後保底歸零；出貨時以 featured_rate 機率是目標，沒中則下一次出貨必為目標。"""
    pulls = np.zeros(n_sim, dtype=np.int64)
    counter = np.zeros(n_sim, dtype=np.int64)
    guaranteed = np.zeros(n_sim, dtype=bool)
    got = np.zeros(n_sim, dtype=np.int64)
    active = np.ones(n_sim, dtype=bool)
    while active.any():
        idx = np.flatnonzero(active)
        pulls[idx] += 1
        hit = rng.random(idx.size) < rate_at(counter[idx], mech)
        counter[idx] = np.where(hit, 0, counter[idx] + 1)
        h = idx[hit]
        if h.size:
            win = guaranteed[h] | (rng.random(h.size) < featured_rate)
            got[h[win]] += 1
            guaranteed[h] = ~win
        active = got < n_targets
    return pulls


def sim_capture(mech, n_targets, n_sim, rng, win=(0.5, 0.5, 0.75, 1.0)):
    """原神角色池含「捕獲明光」：逐抽模擬。lost 記錄跨角色的連續歪次數，
    非大保底時出五星以 win[lost] 機率是 UP；歪了則 lost + 1 並進入大保底，中了 lost 歸零。"""
    win = np.asarray(win)
    pulls = np.zeros(n_sim, dtype=np.int64)
    counter = np.zeros(n_sim, dtype=np.int64)
    guaranteed = np.zeros(n_sim, dtype=bool)
    lost = np.zeros(n_sim, dtype=np.int64)
    got = np.zeros(n_sim, dtype=np.int64)
    active = np.ones(n_sim, dtype=bool)
    while active.any():
        idx = np.flatnonzero(active)
        pulls[idx] += 1
        hit = rng.random(idx.size) < rate_at(counter[idx], mech)
        counter[idx] = np.where(hit, 0, counter[idx] + 1)
        h = idx[hit]
        if h.size:
            g = guaranteed[h]
            lucky = rng.random(h.size) < win[np.minimum(lost[h], len(win) - 1)]
            up = g | lucky
            got[h[up]] += 1
            # 只有「非大保底時的判定」會改變連續歪次數
            lost[h[~g & lucky]] = 0
            lost[h[~g & ~lucky]] += 1
            guaranteed[h] = ~up
        active = got < n_targets
    return pulls


def sim_spark(p, spark_points, n_targets, n_sim, rng):
    """點數兌換：每抽 1 點，每滿 spark_points 點兌換 1 個目標；自然抽中不清空點數。"""
    pulls = np.zeros(n_sim, dtype=np.int64)
    got = np.zeros(n_sim, dtype=np.int64)
    active = np.ones(n_sim, dtype=bool)
    while active.any():
        idx = np.flatnonzero(active)
        pulls[idx] += 1
        got[idx] += (rng.random(idx.size) < p).astype(np.int64)
        got[idx] += (pulls[idx] % spark_points == 0).astype(np.int64)
        active = got < n_targets
    return pulls


def sim_box(box_size, n_sim, rng):
    """箱池：把 N 個物品洗牌，目標的位置就是所需抽數。"""
    return np.array([np.flatnonzero(rng.permutation(box_size) == 0)[0] + 1 for _ in range(n_sim)])


def sim_progress(inc_values, inc_probs, threshold, n_sim, rng):
    """隨機進度：每抽依分布獲得進度，累積到門檻為止。"""
    pulls = np.zeros(n_sim, dtype=np.int64)
    prog = np.zeros(n_sim, dtype=np.int64)
    active = np.ones(n_sim, dtype=bool)
    vals = np.asarray(inc_values)
    while active.any():
        idx = np.flatnonzero(active)
        pulls[idx] += 1
        prog[idx] += rng.choice(vals, size=idx.size, p=inc_probs)
        active = prog < threshold
    return pulls


def summarize(x):
    x = np.asarray(x, float)
    return {
        "mean": x.mean(),
        "sd": x.std(ddof=1),
        "se_mean": x.std(ddof=1) / np.sqrt(len(x)),
        "median": float(np.quantile(x, 0.5, method="inverted_cdf")),
        "p90": float(np.quantile(x, 0.9, method="inverted_cdf")),
        "p99": float(np.quantile(x, 0.99, method="inverted_cdf")),
        "max": x.max(),
    }
