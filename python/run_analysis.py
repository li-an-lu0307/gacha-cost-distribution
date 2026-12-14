"""主分析：四類比較＋真實案例＋敏感度分析；精確解與模擬互相驗證；輸出表格與圖。
執行：python python/run_analysis.py   （在 repo 根目錄）
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gacha_exact as E
import gacha_sim as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output")
TAB = os.path.join(OUT, "tables")
FIG = os.path.join(OUT, "figures")
os.makedirs(TAB, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

SEED = 1151
N_SIM = 100_000
rng = np.random.default_rng(SEED)

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.edgecolor": "#888888",
                     "figure.dpi": 150, "savefig.bbox": "tight"})
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # 固定順序
LS = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1))]

VALID = []  # 驗證紀錄


def validate(name, pm, sims):
    ex = E.shape(pm)
    sm = S.summarize(sims)
    z = (sm["mean"] - ex["mean"]) / sm["se_mean"]
    VALID.append({
        "scenario": name, "exact_mean": ex["mean"], "sim_mean": sm["mean"], "z": z, "pass_3se": abs(z) < 3,
        "exact_sd": ex["sd"], "sim_sd": sm["sd"], "exact_median": ex["median"], "sim_median": sm["median"],
        "exact_p90": ex["p90"], "sim_p90": sm["p90"], "exact_p99": ex["p99"], "sim_p99": sm["p99"],
        "exact_max": ex["max"], "sim_max": sm["max"], "pmf_sum": ex["pmf_sum"],
    })
    return sims


def row(name, pm, values=None, **extra):
    s = E.shape(pm, values)
    s = {"機制": name, **extra, **s}
    return s


def hazard_of(pm):
    surv = 1 - np.cumsum(pm)
    prev = np.concatenate([[1.0], surv[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(prev > 1e-12, pm / prev, np.nan)
    return h


def fmt_table(df, path):
    df.to_csv(path, index=False, encoding="utf-8-sig")


# =====================================================================
# 共同基準：所有自訂機制的平均都校準為 100 抽
M0 = 100.0
CAP = 150  # 硬保底與點數兌換的上限
# 自訂軟保底：第 136 抽起每抽 +5%，第 155 抽必得；基礎機率解出使平均 = 100
SOFT_SHAPE = dict(pity=155, soft_start=136, soft_step=0.05)
p_soft = E.solve_mean(lambda q: E.soft_pity(q, **SOFT_SHAPE), 1e-4, 0.05, M0)
SOFT = dict(p=p_soft, **SOFT_SHAPE)
pm_soft = E.soft_pity(**SOFT)

# ---------------------------------------------------------------- A 類：有沒有上限
p_geo = 1 / M0  # = 1%
pm_geo = E.geometric(p_geo)
p_hard = E.solve_mean(lambda p: E.hard_pity(p, CAP), 1e-5, 0.2, M0)
pm_hard = E.hard_pity(p_hard, CAP)
BOX_N = 199  # (N+1)/2 = 100
pm_box = E.box(BOX_N)

A = [
    row("純機率（幾何分布）", pm_geo, 參數=f"p = {p_geo:.4%}"),
    row("硬保底", pm_hard, 參數=f"p = {p_hard:.4%}，第 {CAP} 抽必得"),
    row("點數兌換（井）", pm_hard, 參數=f"同硬保底：單一目標時數學上等價（K = {CAP}）"),
    row("箱池", pm_box, 參數=f"N = {BOX_N}"),
    row("軟保底", pm_soft, 參數=f"p = {p_soft:.3%}，第 136 抽起每抽 +5%，第 155 抽必得"),
]
fmt_table(pd.DataFrame(A), os.path.join(TAB, "A_upper_bound.csv"))

validate("A 純機率", pm_geo, S.sim_pool({"kind": "geometric", "p": p_geo}, 1, N_SIM, rng))
validate("A 硬保底", pm_hard, S.sim_pool({"kind": "geometric", "p": p_hard, "pity": CAP}, 1, N_SIM, rng))
validate("A 點數兌換 k=1", E.spark_copies(p_hard, CAP, 1), S.sim_spark(p_hard, CAP, 1, N_SIM, rng))
validate("A 箱池", pm_box, S.sim_box(BOX_N, N_SIM, rng))
validate("B 軟保底", pm_soft, S.sim_pool({"kind": "soft", **SOFT}, 1, N_SIM, rng))

# ---------------------------------------------------------------- B 類：機率怎麼變
B = [
    row("純機率（基準）", pm_geo, 參數=f"p = {p_geo:.4%}"),
    row("硬保底", pm_hard, 參數=f"第 {CAP} 抽必得"),
    row("軟保底", pm_soft, 參數="第 136 抽起每抽 +5%"),
    row("箱池", pm_box, 參數=f"N = {BOX_N}"),
]
fmt_table(pd.DataFrame(B), os.path.join(TAB, "B_hazard_shape.csv"))

# ---------------------------------------------------------------- C 類：抽數 vs 成本
cost_fn = lambda k: 1 + 0.01 * (k - 1)
cost_vals, cost_probs = E.box_cost(BOX_N, cost_fn)
Cc = [
    row("箱池：抽數（每抽成本 1）", np.full(BOX_N, 1 / BOX_N), values=np.arange(1, BOX_N + 1), 單位="抽"),
    row("箱池：成本（第 k 抽成本 1 + 0.01(k−1)）", cost_probs, values=cost_vals, 單位="相對成本"),
]
fmt_table(pd.DataFrame(Cc), os.path.join(TAB, "C_draws_vs_cost.csv"))

# ---------------------------------------------------------------- D 類：多個目標
pm_lim = E.featured(pm_soft, 0.5)  # 大小保底（以自訂軟保底為底）
D_rows, KS = [], []
for k in range(1, 8):
    pk = E.copies(pm_lim, k)
    r = row(f"{k} 個目標（大小保底）", pk)
    r["常態近似最大 CDF 差"] = E.normal_ks(pk)
    D_rows.append(r)
fmt_table(pd.DataFrame(D_rows), os.path.join(TAB, "D_copies_clt.csv"))
validate("D 大小保底 k=1", pm_lim, S.sim_pool({"kind": "soft", **SOFT}, 1, N_SIM, rng, 0.5))
validate("D 大小保底 k=7", E.copies(pm_lim, 7), S.sim_pool({"kind": "soft", **SOFT}, 7, N_SIM, rng, 0.5))

# 點數兌換 vs 硬保底：多個目標時是否還等價
SP = []
for k in [1, 2, 3, 5, 7]:
    ph = E.copies(pm_hard, k)
    ps = E.spark_copies(p_hard, CAP, k)
    SP.append({"目標數": k, **{f"硬保底_{a}": E.shape(ph)[a] for a in ("mean", "sd", "p99", "max")},
               **{f"點數兌換_{a}": E.shape(ps)[a] for a in ("mean", "sd", "p99", "max")}})
fmt_table(pd.DataFrame(SP), os.path.join(TAB, "D_spark_vs_pity.csv"))
validate("D 點數兌換 k=5", E.spark_copies(p_hard, CAP, 5), S.sim_spark(p_hard, CAP, 5, N_SIM, rng))
validate("D 硬保底 k=5", E.copies(pm_hard, 5), S.sim_pool({"kind": "geometric", "p": p_hard, "pity": CAP}, 5, N_SIM, rng))

# ---------------------------------------------------------------- 延伸研究：原神完整規則
GI_CHAR = dict(kind="soft", p=0.006, pity=90, soft_start=74, soft_step=0.06)
GI_WEAP = dict(kind="soft", p=0.007, pity=80, soft_start=63, soft_step=0.07)
pm_gi_c = E.soft_pity(0.006, 90, 74, 0.06)
pm_gi_w = E.soft_pity(0.007, 80, 63, 0.07)
GI_W_RATE = 0.375  # 原神武器：出貨 75% 為兩把 UP 之一（指定那把 37.5%）＋定軌 1 點（待查證）

cases = {
    "原神": (E.featured(pm_gi_c, 0.5), E.featured(pm_gi_w, GI_W_RATE)),
}
REAL, TGT = [], {}
for game, (c1, w1) in cases.items():
    for label, nc, nw in [("0+1", 1, 1), ("3+1", 4, 1), ("6+1", 7, 1), ("6+5", 7, 5)]:
        # 角色池用含「捕獲明光」的完整規則（從未連續歪的狀態開始）；武器池為定軌 1 點
        pm = E.combine(E.featured_capture(pm_gi_c, nc), E.copies(w1, nw))
        TGT[(game, label)] = pm
        REAL.append(row(f"{game} {label}", pm, 遊戲=game, 目標=label, 角色數=nc, 武器數=nw))
fmt_table(pd.DataFrame(REAL), os.path.join(TAB, "R_targets_genshin.csv"))

CH = []
for k in (1, 7):
    CH.append(row(f"原神 {k} 個限定角色（大小保底，不歪率 50%）", E.copies(cases["原神"][0], k), 角色數=k, 規則="50%"))
    CH.append(row(f"原神 {k} 個限定角色（含捕獲明光）", E.featured_capture(pm_gi_c, k), 角色數=k, 規則="捕獲明光"))
CH.append(row("原神 單一五星", pm_gi_c, 角色數=1, 規則="單一五星"))
_lr = E.featured_capture(pm_gi_c, 200)
CH.append(row("原神 長期每個限定角色平均（200 個平均）", _lr, 角色數=200, 規則="捕獲明光長期"))
fmt_table(pd.DataFrame(CH), os.path.join(TAB, "R_char_banner.csv"))

validate("R 原神 0+1", TGT[("原神", "0+1")],
         S.sim_capture(GI_CHAR, 1, N_SIM, rng) + S.sim_pool(GI_WEAP, 1, N_SIM, rng, GI_W_RATE))
validate("R 原神 6+5", TGT[("原神", "6+5")],
         S.sim_capture(GI_CHAR, 7, N_SIM, rng) + S.sim_pool(GI_WEAP, 5, N_SIM, rng, GI_W_RATE))
validate("R 原神 7 個角色（捕獲明光）", E.featured_capture(pm_gi_c, 7), S.sim_capture(GI_CHAR, 7, N_SIM, rng))

# ---------------------------------------------------------------- 敏感度分析（自訂軟保底＋大小保底；基礎機率固定）
SEN = []
for ss in [126, 131, 136, 141, 146]:
    for st in [0.04, 0.05, 0.06]:
        s = E.shape(E.featured(E.soft_pity(p_soft, 200, ss, st), 0.5))
        SEN.append({"軟保底起始抽": ss, "每抽增量": st, "平均": s["mean"], "標準差": s["sd"],
                    "中位數": s["median"], "p90": s["p90"], "p99": s["p99"]})
fmt_table(pd.DataFrame(SEN), os.path.join(TAB, "S_sensitivity_soft.csv"))

# ---------------------------------------------------------------- 驗證報告
V = pd.DataFrame(VALID)
fmt_table(V, os.path.join(TAB, "validation.csv"))
with open(os.path.join(OUT, "validation.md"), "w", encoding="utf-8") as f:
    f.write(f"# 精確解與模擬比對\n\n模擬次數 {N_SIM:,}、種子 {SEED}。通過標準：|模擬平均 − 精確平均| < 3 個標準誤。\n\n")
    f.write("| 情境 | 精確平均 | 模擬平均 | z | 通過 | 精確 p99 | 模擬 p99 | pmf 總和 |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n")
    for _, r in V.iterrows():
        f.write(f"| {r.scenario} | {r.exact_mean:.3f} | {r.sim_mean:.3f} | {r.z:+.2f} | {'PASS' if r.pass_3se else 'FAIL'} | {r.exact_p99:.0f} | {r.sim_p99:.0f} | {r.pmf_sum:.12f} |\n")

# =====================================================================
# 圖
def save(fig, name):
    fig.savefig(os.path.join(FIG, name))
    plt.close(fig)


def caption(ax, txt):
    fig = ax.figure
    fig.tight_layout()
    fig.text(0.01, -0.01, txt, fontsize=7.5, color="#666666", va="top", ha="left", wrap=True)


# 圖 1：A 類（累積機率）
fig, ax = plt.subplots(figsize=(7, 3.8))
for i, (nm, pm) in enumerate([("純機率", pm_geo), ("硬保底（＝單一目標的點數兌換）", pm_hard), ("箱池", pm_box), ("軟保底", pm_soft)]):
    x = np.arange(len(pm))
    cdf = np.cumsum(pm)
    xx = np.arange(0, 501)
    yy = np.interp(xx, x, cdf, right=1.0)
    ax.step(xx, yy, where="post", color=C[i], ls=LS[i], lw=1.8, label=nm)
ax.axvline(M0, color="#999999", lw=0.8)
ax.text(M0 + 3, 0.05, f"共同平均 {M0:.0f} 抽", fontsize=8, color="#555555")
ax.axhline(0.99, color="#bbbbbb", lw=0.6, ls=":")
ax.text(495, 0.965, "99%", fontsize=7.5, color="#777777", ha="right")
ax.set_xlim(0, 500)
ax.set_ylim(0, 1.02)
ax.set_xlabel("抽數 n")
ax.set_ylabel("n 抽內取得目標的機率")
ax.set_title("平均相同時，四種上限形式的累積機率")
ax.legend(frameon=False, fontsize=8, loc="lower right")
caption(ax, "精確計算；所有機制平均皆校準為 100 抽。純機率在 500 抽時仍有約 0.7% 沒拿到。")
save(fig, "fig1_upper_bound.png")

# 圖 2：hazard
fig, ax = plt.subplots(figsize=(7, 3.8))
for i, (nm, pm) in enumerate([("純機率", pm_geo), ("硬保底", pm_hard), ("箱池", pm_box), ("軟保底", pm_soft)]):
    h = hazard_of(pm)
    x = np.arange(len(h))
    m = (x >= 1) & (x <= 200) & ~np.isnan(h)
    ax.plot(x[m], h[m], color=C[i], ls=LS[i], lw=1.8, label=nm)
ax.set_ylim(-0.02, 1.02)
ax.set_xlabel("第 n 抽")
ax.set_ylabel("條件出貨機率 h(n)")
ax.set_title("各機制的條件出貨機率（hazard）")
ax.legend(frameon=False, fontsize=8, loc="upper left")
caption(ax, "h(n)：前 n−1 抽都沒拿到時，第 n 抽拿到的機率；由精確 pmf 推出。所有機制平均皆為 100 抽。")
save(fig, "fig2_hazard.png")

# 圖 3：B 類 pmf
fig, ax = plt.subplots(figsize=(7, 3.8))
for i, (nm, pm) in enumerate([("純機率", pm_geo), ("硬保底", pm_hard), ("箱池", pm_box), ("軟保底", pm_soft)]):
    x = np.arange(len(pm))
    ax.plot(x[1:261], pm[1:261], color=C[i], ls=LS[i], lw=1.6, label=nm, drawstyle="steps-mid")
ax.set_xlabel("取得目標所需抽數")
ax.set_ylabel("機率")
YL3 = 1.15 * pm_soft.max()
ax.set_ylim(0, YL3)
ax.annotate(f"硬保底：第 {CAP} 抽集中 {pm_hard[CAP]:.0%}（超出圖框）", xy=(CAP, YL3 * 0.98), xytext=(165, YL3 * 0.85), fontsize=8, color="#555555",
            arrowprops=dict(arrowstyle="->", color="#999999", lw=0.8))
ax.set_title("hazard 形狀不同，分布形狀跟著不同")
ax.legend(frameon=False, fontsize=8)
caption(ax, "精確計算；所有機制平均皆為 100 抽。")
save(fig, "fig3_hazard_pmf.png")

# 圖 4：C 類（抽數 vs 成本，線圖）
fig, axs = plt.subplots(1, 2, figsize=(8, 3.5))
nn = np.arange(0, BOX_N + 1)
axs[0].plot(nn, nn, color=C[0], ls=LS[0], lw=1.8, label="每抽成本固定（成本 = 抽數）")
axs[0].plot(nn, nn + 0.01 * nn * (nn - 1) / 2, color=C[1], ls=LS[1], lw=1.8, label="每抽成本遞增")
for n0 in (100, 199):
    c0 = n0 + 0.01 * n0 * (n0 - 1) / 2
    axs[0].plot([n0], [c0], "o", color=C[1], ms=4)
    axs[0].annotate(f"第 {n0} 抽：累積成本 {c0:.0f}", xy=(n0, c0), xytext=(n0 - 80, c0 + 30) if n0 == 100 else (n0 - 120, c0 - 5), fontsize=7.5, color="#555555")
axs[0].set_xlabel("抽數 n"); axs[0].set_ylabel("累積成本（第 1 抽 = 1）")
axs[0].set_title("(a) 抽數換算成本", fontsize=10)
axs[0].legend(frameon=False, fontsize=7.5, loc="lower right")
# (b) 以各自平均標準化後的機率密度
s_d = E.shape(pm_box); md = s_d["mean"]
mc = float(np.sum(cost_vals * cost_probs))
xd = np.arange(1, BOX_N + 1) / md
yd = np.full(BOX_N, 1 / BOX_N) * md
dc = np.diff(np.concatenate([[0.0], cost_vals]))  # 第 k 抽的成本 = 相鄰累積成本差
xc = cost_vals / mc
yc = cost_probs / dc * mc
axs[1].plot(xd, yd, color=C[0], ls=LS[0], lw=1.8, label="抽數")
axs[1].plot(xc, yc, color=C[1], ls=LS[1], lw=1.8, label="成本")
axs[1].axvline(1, color="#999999", lw=0.8)
axs[1].set_ylim(0, max(yd.max(), yc.max()) * 1.15)
axs[1].set_xlabel("抽數或成本 ÷ 各自平均"); axs[1].set_ylabel("機率密度 × 平均")
axs[1].set_title("(b) 抽數與成本的分布形狀", fontsize=10)
axs[1].legend(frameon=False, fontsize=7.5)
caption(axs[0], f"箱池 N = {BOX_N}；成本遞增設定：第 k 抽成本 = 1 + 0.01(k − 1)。精確計算。(b) 橫軸除以各自平均，使兩者可在同一尺度比較形狀。")
save(fig, "fig4_box_cost.png")

# 圖 2b：各機制的 hazard（上排）與分布（下排）
MECH6 = [("純機率", pm_geo), ("硬保底", pm_hard), ("箱池", pm_box), ("軟保底", pm_soft)]
fig, axs = plt.subplots(2, 4, figsize=(9.5, 4.6), sharex=True)
for i, (nm, pm) in enumerate(MECH6):
    s = E.shape(pm); x = np.arange(len(pm))
    h = hazard_of(pm); mh = (x >= 1) & (x <= 210) & ~np.isnan(h)
    a0 = axs[0, i]
    a0.plot(x[mh], h[mh], color=C[i], lw=1.4)
    a0.set_ylim(-0.03, 1.05); a0.set_title(nm, fontsize=10)
    a1 = axs[1, i]
    m = (x >= 1) & (x <= 210)
    yv = pm[m].copy()
    top = 1.25 * (np.sort(yv)[-2] if nm == "硬保底" else yv.max())
    a1.fill_between(x[m], np.minimum(yv, top), step="mid", color=C[i], alpha=0.35, lw=0)
    a1.step(x[m], np.minimum(yv, top), where="mid", color=C[i], lw=1.1)
    a1.set_ylim(0, top)
    for v, ls_ in [(s["mean"], "-"), (s["median"], "--"), (s["p99"], ":")]:
        if v <= 210:
            a1.axvline(v, color="#555555", lw=0.8, ls=ls_)
    if s["p99"] > 210:
        a1.text(205, top * 0.55, f"p99 = {s['p99']:.0f} →", ha="right", fontsize=6.5, color="#555555")
    if nm == "硬保底":
        a1.text(145, top * 0.9, f"第 {CAP} 抽 {pm[CAP]:.0%}→", ha="right", fontsize=6.5, color="#555555")
    a1.set_xlabel("抽數", fontsize=8.5)
    sk = 0.0 if abs(s['skew']) < 0.005 else s['skew']
    a1.set_title(f"SD {s['sd']:.1f}・偏態 {sk:.2f}", fontsize=8, color="#333333")
    for a_ in (a0, a1):
        a_.tick_params(labelsize=7); a_.set_xlim(0, 212)
axs[0, 0].set_ylabel("hazard h(n)", fontsize=8.5)
axs[1, 0].set_ylabel("機率", fontsize=8.5)
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], color="#555555", lw=0.8, ls=l) for l in ("-", "--", ":")], ["平均", "中位數", "p99"],
           loc="upper center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.03))
fig.tight_layout(rect=(0, 0, 1, 0.97))
fig.text(0.01, -0.005, "精確計算；平均皆為 100 抽。上排：前面都沒拿到時，第 n 抽拿到的機率；下排：所需抽數分布（縱軸刻度各自不同，純機率超過 210 抽的部分約 12% 未畫出）。", fontsize=7, color="#666666", va="top")
save(fig, "fig2b_each_pmf.png")

# 圖 5：CLT
fig, ax = plt.subplots(figsize=(7, 3.8))
zz = np.linspace(-3.5, 3.5, 300)
ax.plot(zz, norm.pdf(zz), color="#333333", lw=1.2, ls=":", label="標準常態")
for i, k in enumerate([1, 2, 4, 7]):
    pk = E.copies(pm_lim, k)
    s = E.shape(pk)
    x = np.arange(len(pk))
    m = pk > 1e-9
    ax.plot((x[m] - s["mean"]) / s["sd"], pk[m] * s["sd"], color=C[i], ls=LS[i], lw=1.6, label=f"{k} 個目標", drawstyle="steps-mid")
ax.set_xlim(-3.5, 3.5)
ax.set_xlabel("標準化抽數 (X − 平均) / 標準差")
ax.set_ylabel("機率密度")
ax.set_title("目標越多，分布越接近常態")
ax.legend(frameon=False, fontsize=8)
caption(ax, "自訂軟保底＋大小保底；精確計算後標準化。1 個目標時為「直接中」與「歪一次」兩團混合。")
save(fig, "fig5_clt.png")

# 圖 5b：原神目標組合的標準化分布與常態
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.plot(zz, norm.pdf(zz), color="#333333", lw=1.2, ls=":", label="標準常態")
GI_CLT = []
for i, lab in enumerate(["0+1", "3+1", "6+1", "6+5"]):
    pk = TGT[("原神", lab)]
    s = E.shape(pk); x = np.arange(len(pk)); m = pk > 1e-9
    GI_CLT.append({"目標": lab, "目標數": {"0+1": 2, "3+1": 5, "6+1": 8, "6+5": 12}[lab], "平均": s["mean"], "CV": s["cv"],
                   "偏態": s["skew"], "超額峰態": s["ex_kurt"], "常態近似最大 CDF 差": E.normal_ks(pk)})
    ax.plot((x[m] - s["mean"]) / s["sd"], pk[m] * s["sd"], color=C[i], ls=LS[i], lw=1.4, label=lab, drawstyle="steps-mid")
ax.set_xlim(-3.5, 3.5)
ax.set_xlabel("標準化抽數 (X − 平均) / 標準差"); ax.set_ylabel("機率密度")
ax.set_title("原神：目標組合越大，總抽數分布越接近常態")
ax.legend(frameon=False, fontsize=8, title="命座＋精煉")
caption(ax, "角色池＋武器池（官方規則、社群估計的機率上升方式），精確計算後標準化。")
save(fig, "fig5b_clt_genshin.png")
fmt_table(pd.DataFrame(GI_CLT), os.path.join(TAB, "D_copies_clt_genshin.csv"))

# 圖 6：目標組合（原神）
fig, ax = plt.subplots(figsize=(7, 3.6))
for i, lab in enumerate(["0+1", "3+1", "6+1", "6+5"]):
    pm = TGT[("原神", lab)]
    x = np.arange(len(pm)); m = pm > 1e-7
    ax.plot(x[m], pm[m], color=C[i], ls=LS[i], lw=1.4, label=lab)
ax.set_xlabel("所需總抽數（角色池＋武器池）"); ax.set_ylabel("機率")
ax.set_title("原神：不同目標組合的總抽數分布")
ax.legend(frameon=False, fontsize=8, title="命座＋精煉")
caption(ax, "角色 0.6%/74/+6%/90＋大小保底；武器 0.7%/63/+7%/80＋指定 37.5% 與定軌（社群估計，待查證）。精確計算。")
save(fig, "fig6_targets.png")

# 圖 7：原神角色池，大小保底 50% vs 含捕獲明光（1 個與 7 個角色）
fig, axs = plt.subplots(1, 2, figsize=(8, 3.5))
for j, k in enumerate((1, 7)):
    ax = axs[j]
    for i, (nm, pm) in enumerate([("大小保底（不歪率 50%）", E.copies(cases["原神"][0], k)),
                                  ("含捕獲明光（完整規則）", E.featured_capture(pm_gi_c, k))]):
        st_ = E.shape(pm); x = np.arange(len(pm)); m = pm > 1e-9
        ax.plot(x[m], pm[m], color=C[i], ls=LS[i], lw=1.4, drawstyle="steps-mid",
                label=f"{nm}：平均 {st_['mean']:.0f}、p99 {st_['p99']:.0f}")
    ax.set_title(f"({'ab'[j]}) {k} 個限定角色" + ("（滿命）" if k == 7 else ""), fontsize=10)
    ax.set_xlabel("所需抽數")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
    ax.legend(frameon=False, fontsize=7, loc="upper left")
axs[0].set_ylabel("機率")
caption(axs[0], "精確計算；捕獲明光：連續歪 0、1、2、3 次時不歪機率 50%、50%、75%、100%（100% 依官方公示，75% 為社群估計），從未連續歪的狀態開始。")
save(fig, "fig7_real_shape.png")

# 圖 8：驗證
fig, axs = plt.subplots(1, 2, figsize=(8, 3.4))
for j, (nm, pm, sims) in enumerate([
    ("軟保底＋大小保底（1 個目標）", pm_lim, S.sim_pool({"kind": "soft", **SOFT}, 1, N_SIM, np.random.default_rng(SEED + 1), 0.5)),
    ("純機率（1 個目標）", pm_geo, S.sim_pool({"kind": "geometric", "p": p_geo}, 1, N_SIM, np.random.default_rng(SEED + 2))),
]):
    x = np.arange(len(pm))
    bins = np.arange(0.5, sims.max() + 1.5, 1)
    axs[j].hist(sims, bins=bins, density=True, color=C[0], alpha=0.35, label="模擬 10 萬次")
    m = pm > 1e-9
    axs[j].plot(x[m], pm[m], color=C[1], lw=1.4, label="精確解")
    axs[j].set_title(nm, fontsize=10)
    axs[j].set_xlabel("所需抽數")
axs[1].set_xlim(0, 500)
axs[0].set_ylabel("機率")
axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("精確解與模擬的比對", fontsize=11)
fig.tight_layout()
save(fig, "fig8_validation.png")


# 圖 1b：分位數函數（達成機率 → 所需抽數）
def quantile_curve(pm, ps):
    x = np.arange(len(pm)); c = np.cumsum(pm)
    return np.array([x[min(np.searchsorted(c, q - 1e-12), len(x) - 1)] for q in ps])

PS = np.linspace(0.001, 0.995, 600)
fig, ax = plt.subplots(figsize=(7, 3.9))
for i, (nm, pm) in enumerate([("純機率", pm_geo), ("硬保底（＝單一目標的點數兌換）", pm_hard), ("箱池", pm_box), ("軟保底", pm_soft)]):
    ax.step(PS, quantile_curve(pm, PS), where="post", color=C[i], ls=LS[i], lw=1.8, label=nm)
for q in (0.5, 0.9, 0.99):
    ax.axvline(q, color="#bbbbbb", lw=0.6, ls=":")
    ax.text(q, 1.0, f"{q:.0%}", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7.5, color="#777777")
ax.axhline(M0, color="#999999", lw=0.8)
ax.text(0.02, M0 + 8, f"共同平均 {M0:.0f} 抽", fontsize=8, color="#555555")
ax.set_xlim(0, 1)
ax.set_ylim(0, 560)
ax.set_xlabel("達成機率（想有多少把握拿到）")
ax.set_ylabel("需要準備的抽數")
ax.set_title("平均相同時，各機制「要有 q 的把握需準備幾抽」", pad=14)
ax.legend(frameon=False, fontsize=8, loc="upper left")
caption(ax, f"分位數函數 Q(q) = min{{n : P(X ≤ n) ≥ q}}，精確計算。純機率在 q 接近 1 時無上限（q = 0.995 時 {int(quantile_curve(pm_geo, [0.995])[0])} 抽）；保底機制在保底點形成天花板。")
save(fig, "fig1b_quantile.png")

# 圖 6b：目標組合的分位數函數（預算規劃，原神）
fig, ax = plt.subplots(figsize=(7, 3.7))
for i, lab in enumerate(["0+1", "3+1", "6+1", "6+5"]):
    ax.plot(PS, quantile_curve(TGT[("原神", lab)], PS), color=C[i], ls=LS[i], lw=1.6, label=lab)
for q in (0.5, 0.9):
    ax.axvline(q, color="#bbbbbb", lw=0.6, ls=":")
ax.set_xlim(0, 1); ax.set_xlabel("達成機率"); ax.set_ylabel("需要準備的總抽數")
ax.legend(frameon=False, fontsize=8, title="命座＋精煉", loc="upper left")
ax.set_title("原神：不同目標組合要有 q 的把握需準備的總抽數")
caption(ax, "角色池＋武器池，精確計算。參數同圖 6；武器定軌規則待查證。")
save(fig, "fig6b_quantile_targets.png")

# 分位數表（預算規劃用）
QT = []
for (game, lab), pm in TGT.items():
    QT.append({"遊戲": game, "目標": lab, **{f"q{int(q*100)}": float(quantile_curve(pm, [q])[0]) for q in (0.5, 0.75, 0.9, 0.99)}})
fmt_table(pd.DataFrame(QT), os.path.join(TAB, "R_targets_quantiles.csv"))

json.dump({"M0": M0, "p_geo": p_geo, "CAP": CAP, "p_hard": p_hard, "p_soft": p_soft, "soft_start": 136, "soft_step": 0.05, "soft_pity": 155,
           "BOX_N": BOX_N, "cost_rate": 0.01,
           "seed": SEED, "n_sim": N_SIM}, open(os.path.join(OUT, "params_used.json"), "w"), indent=2)
print("done", "validation pass:", V.pass_3se.all())
