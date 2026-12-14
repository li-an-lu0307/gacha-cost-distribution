"""比對 R 與 Python 的精確解（兩種語言獨立實作，作為交叉驗證）。
執行（repo 根目錄，先跑 python/run_analysis.py 與 Rscript R/01_exact.R）：
    python python/compare_r.py
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
py = pd.read_csv(os.path.join(ROOT, "output", "tables", "validation.csv"))
r = pd.read_csv(os.path.join(ROOT, "output", "r", "summary_r.csv"))
m = py.merge(r, on="scenario", how="outer", indicator=True)
if (m["_merge"] == "both").sum() == 0:
    raise SystemExit("R 與 Python 的情境名稱完全對不上：多半是 R 在非 UTF-8 語系下執行，中文名稱被破壞。"
                     "請先設定 UTF-8 語系（Linux/macOS：export LANG=C.UTF-8；Windows 請用 R 4.2 以上）再重跑 R/01_exact.R。")
rows = []
for _, x in m.iterrows():
    if x["_merge"] != "both":
        rows.append((x["scenario"], "缺少一邊", "", ""))
        continue
    d_mean = abs(x["exact_mean"] - x["mean"])
    same_q = (x["exact_median"] == x["median"]) and (x["exact_p90"] == x["p90"]) and (x["exact_p99"] == x["p99"])
    ok = d_mean < 1e-6 and same_q
    rows.append((x["scenario"], f"{d_mean:.2e}", "一致" if same_q else "不一致", "PASS" if ok else "FAIL"))
out = pd.DataFrame(rows, columns=["情境", "平均差", "分位數", "結果"])
print(out.to_string(index=False))
out.to_csv(os.path.join(ROOT, "output", "compare_r_python.csv"), index=False, encoding="utf-8-sig")
