# 不同獎池機制下取得目標所需成本之分布比較

115-1 程式設計與統計軟體 期末專題（政大統計）｜呂力安（統計三，113304009），一人組

## 問題

在平均成本相同的條件下，不同獎池機制（純機率、硬保底、點數兌換、箱池、軟保底、成本遞增箱池、大小保底）如何改變取得目標所需抽數的分布形狀，特別是變異與尾端風險？成本一律以抽數計，所有機制的平均都校準為 100 抽。延伸研究以原神官方規則（含捕獲明光）示範。

## 執行方式（Windows）

全新電腦約 20 分鐘。

1. **安裝軟體**
   - Python 3.10 以上：https://www.python.org/downloads/ （安裝時勾選「Add python.exe to PATH」）
   - R 4.2 以上：https://cran.r-project.org/
2. **下載並開啟資料夾**
   - 在本頁按「Code」→「Download ZIP」，解壓縮後得到 `gacha-cost-distribution-main` 資料夾。
   - 在檔案總管打開這個資料夾（看得到 `README.md` 的那一層），在空白處按右鍵選「在終端機中開啟」。之後的指令都在這個視窗輸入。
3. **安裝套件**：依序貼上兩行
   ```powershell
   python -m pip install -r requirements.txt
   Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); install.packages(c('jsonlite','ggplot2'), lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org')"
   ```
4. **全部重跑**
   ```powershell
   powershell -ExecutionPolicy Bypass -File run_all.ps1
   ```
5. **確認結果**：打開 `output\validation.md` 與 `output\compare_r_python.csv`，12 個情境都是 PASS 就成功了。

macOS／Linux：步驟相同，第 2 步改用 `cd` 進入資料夾，第 4 步改用 `bash run_all.sh`。

### 常見問題

| 錯誤訊息 | 原因與解法 |
| --- | --- |
| 無法辨識 'Rscript' 詞彙 | R 沒有加入 PATH。到「編輯系統環境變數」→「環境變數」→ 使用者變數 `Path` →「新增」R 的 `bin` 資料夾（例如 `C:\Program Files\R\R-4.6.2\bin`），關掉並重開終端機 |
| there is no package called 'jsonlite' | R 套件沒裝成功，重新執行第 3 步的第二行 |
| 找不到 requirements.txt | 終端機不在 repo 資料夾，重做第 2 步 |

## 執行環境

驗證時使用的版本：Python 3.13（numpy 2.5、pandas 3.0、scipy 1.18、matplotlib 3.11）；R 4.3.3（jsonlite 1.8.8、ggplot2 3.4.4）。亂數種子 1151，模擬次數 100,000。

## 程式結構與執行順序

`run_all` 依序執行以下五步：

| 步驟 | 指令 | 內容 | 輸出 |
| --- | --- | --- | --- |
| 1 | `python python/run_analysis.py` | Python 精確解（`gacha_exact.py`）與 Monte Carlo 模擬（`gacha_sim.py`）互相比對 | `output/tables/`、`output/figures/`、`output/validation.md` |
| 2 | `Rscript R/01_exact.R` | R 獨立計算同樣情境的精確解 | `output/r/summary_r.csv` |
| 3 | `python python/compare_r.py` | 比對 R 與 Python | `output/compare_r_python.csv` |
| 4 | `Rscript R/02_plots.R` | ggplot2 版圖表 | `output/r/figures/` |
| 5 | `python tests/independent_check.py` | 重現測試案例的正確答案 | 終端機輸出 |

其他資料夾：`specs/` 各機制的參數規格（JSON）、`tests/` 測試案例與正確答案、`docs/` 參數來源、結果摘要、錯誤紀錄與 AI 使用揭露、`.claude/skills/` 計算分布用的 AI skill。

## 預期輸出

- `output/validation.md`：精確解與模擬比對，12 個情境皆 PASS
- `output/compare_r_python.csv`：R 與 Python 比對，12 個情境皆 PASS
- `output/tables/`：各類比較的形狀指標表；結果解讀見 `docs/results.md`
- `output/figures/`：Python 版圖表；`output/r/figures/`：ggplot2 版圖表

## 測試

- 精確解與模擬平均差小於 3 個標準誤、pmf 總和為 1、封閉解對答案（幾何分布平均 1/p、箱池 (N+1)/2、大小保底 = 單一出貨 × 1.5）
- `tests/independent_check.py` 重現 `tests/EXPECTED.md` 的正確答案
- 外部重跑：2026-12-17 由外部同學照本 README 在全新資料夾重跑，結果一致

## 資料來源與授權

參數來源見 `docs/parameters.md`，每個參數標示可信度：A 官方公告、B 社群估計、C 研究假設。原神規則依官方《祈願概率公示》。未使用任何遊戲美術、角色圖或音樂。

## 已知問題

- 部分參數為社群估計（角色池第 74 抽起每抽 +6%、武器池第 63 抽起 +7%、捕獲明光連續歪 2 次時 75%），官方未公布
- R 必須在 UTF-8 語系下執行，否則中文情境名稱會變亂碼、比對失敗（見 `docs/error_log.md` E04）；Windows 的 R 4.2 以上預設即為 UTF-8
- 圖表中文字型預設 Microsoft JhengHei；沒有此字型的電腦，圖中中文可能顯示為方框，數值結果不受影響
