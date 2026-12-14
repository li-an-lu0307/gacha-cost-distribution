# 不同獎池機制下取得目標所需成本之分布比較

115-1 程式設計與統計軟體 期末專題（政大統計）

## 問題
在平均成本相同的條件下，不同獎池機制（純機率、硬保底、點數兌換、箱池、軟保底、成本遞增箱池、大小保底）如何改變取得目標所需抽數的分布形狀，特別是變異與尾端風險？成本一律以抽數計。

## 成員
呂力安（統計三，113304009）｜一人組，組別編號待定

## 參數來源與授權
見 `docs/parameters.md`。每個參數標示可信度：A 官方公告、B 社群估計、C 研究假設。未使用任何遊戲美術、角色圖或音樂。

## 執行環境
- R 4.2 以上（驗證環境 R 4.3.3），套件：`install.packages(c("jsonlite", "ggplot2"))`（驗證版本 jsonlite 1.8.8、ggplot2 3.4.4）。Windows 的 R 4.2 以上預設 UTF-8；Linux/macOS 請用 UTF-8 語系（`run_all.sh` 已自動設定）
- Python 3.x：`python -m pip install -r requirements.txt`

## 執行順序
一行全部重跑：Windows PowerShell `./run_all.ps1`，或 `bash run_all.sh`。分步驟：
1. `python python/run_analysis.py`：Python 精確解（`gacha_exact.py`）＋Monte Carlo 模擬（`gacha_sim.py`）互相比對，輸出表格、圖與 `output/validation.md`、`output/params_used.json`
2. `Rscript R/01_exact.R`：R 獨立計算同樣情境的精確解 → `output/r/summary_r.csv`
3. `python python/compare_r.py`：比對 R 與 Python → `output/compare_r_python.csv`
4. `Rscript R/02_plots.R`：ggplot2 版圖表 → `output/r/figures/`
5. `python tests/independent_check.py`：重現測試案例的正確答案

## 預期輸出
- `output/tables/`：各類比較的形狀指標表（A 上限、B hazard、C 成本、D 多目標、R 真實案例、S 敏感度、validation）
- `output/figures/`：圖 1～8
- `output/validation.md`：精確解與模擬比對（12 個情境）
- 結果解讀：`docs/results.md`

## 測試
- `python tests/independent_check.py`：重現 `tests/EXPECTED.md` 的正確答案
- 驗證項目：pmf 總和為 1、封閉解對答案、精確解與模擬差 < 3 SE

## 已知問題
- 部分遊戲參數來源互相衝突，尚未對照遊戲內詳情頁（見 `docs/parameters.md`）
- R 程式在整理環境中未實際執行（沒有 R），第一次執行請比對 `compare_r.py` 的結果

## 亂數種子
1151；模擬次數 100000
