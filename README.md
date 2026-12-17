# 不同獎池機制下取得目標所需成本之分布比較

115-1 程式設計與統計軟體 期末專題（政大統計）

## 快速開始（Windows，4 步）

> 第一次跑請照這裡做；每一步的細節與常見錯誤見下方「執行步驟」。

1. **安裝** Python 3（安裝時勾選「Add python.exe to PATH」）與 R 4.2 以上。
2. **進入資料夾**：在檔案總管打開解壓後的 `gacha-cost-distribution-main` 資料夾（看得到 `README.md` 的那一層），在空白處按右鍵選「在終端機中開啟」。這樣就已經在正確的資料夾，不必另外打 `cd`。
3. **安裝套件**：在終端機依序貼上兩行，按 Enter：
   ```powershell
   python -m pip install -r requirements.txt
   Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); install.packages(c('jsonlite','ggplot2'), lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org')"
   ```
   第一行裝 Python 套件，第二行裝 R 套件。出現「無法辨識 'Rscript'」請看下方「常見問題」。
4. **全部重跑**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File run_all.ps1
   ```
   跑完打開 `output\validation.md`，12 個情境都是 PASS 就成功了。

## 問題
在平均成本相同的條件下，不同獎池機制（純機率、硬保底、點數兌換、箱池、軟保底、成本遞增箱池、大小保底）如何改變取得目標所需抽數的分布形狀，特別是變異與尾端風險？成本一律以抽數計。

## 成員
呂力安（統計三，113304009）｜一人組

## 參數來源與授權
見 `docs/parameters.md`。每個參數標示可信度：A 官方公告、B 社群估計、C 研究假設。未使用任何遊戲美術、角色圖或音樂。

## 執行步驟（全新電腦約 20 分鐘）

### 1. 安裝軟體
- Python 3.10 以上：https://www.python.org/downloads/ （Windows 安裝時勾選「Add python.exe to PATH」）
- R 4.2 以上：https://cran.r-project.org/ （Windows 的 R 4.2 以上預設 UTF-8；Linux/macOS 請用 UTF-8 語系）
- 安裝後確認：`python --version`、`Rscript --version` 都能顯示版本。Windows 若找不到 `Rscript`，把 R 的 `bin` 資料夾（例如 `C:\Program Files\R\R-4.4.1\bin`）加入 PATH

### 2. 下載並進入資料夾
在 GitHub 頁面按「Code」→「Download ZIP」，解壓縮；或用 git：

```bash
git clone https://github.com/li-an-lu0307/gacha-cost-distribution.git
```

之後所有指令都要在 repo 根目錄（看得到 `README.md` 的那一層）執行。`cd` 是「切換資料夾」的指令，後面接資料夾名稱或完整路徑，例如 `cd C:\Users\你的名字\Desktop\gacha-cost-distribution-main`：

```bash
cd gacha-cost-distribution
```

Windows 也可以在檔案總管打開該資料夾，於空白處按右鍵選「在終端機中開啟」。下載 ZIP 時資料夾名稱會是 `gacha-cost-distribution-main`，請 `cd` 到那個資料夾。

### 3. 安裝套件
Python（numpy、pandas、scipy、matplotlib）：

```bash
python -m pip install -r requirements.txt
```

R（jsonlite、ggplot2）：

```bash
Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); install.packages(c('jsonlite','ggplot2'), lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org')"
```

（裝到個人套件資料夾，避免 Windows 的 `C:\Program Files` 沒有寫入權限而失敗。）

驗證時使用的版本：Python 3.13、numpy 2.5、pandas 3.0、scipy 1.18、matplotlib 3.11；R 4.3.3、jsonlite 1.8.8、ggplot2 3.4.4。

### 常見問題（Windows）
- **「無法辨識 'Rscript' 詞彙」**：R 安裝程式不會自動加入 PATH。到「編輯系統環境變數」→「環境變數」→ 使用者變數 `Path` →「新增」R 的 `bin` 資料夾，關掉並重開終端機。只想在目前視窗生效，可執行：
  ```powershell
  $env:Path += ";" + (Get-ChildItem "C:\Program Files\R\*\bin" | Select-Object -Last 1).FullName
  ```
- **「there is no package called 'jsonlite'」**：套件沒裝成功，通常是 `C:\Program Files` 沒有寫入權限。改裝到個人套件資料夾：
  ```powershell
  Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); install.packages(c('jsonlite','ggplot2'), lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org')"
  ```

### 4. 全部重跑
Windows PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File run_all.ps1
```

macOS／Linux：

```bash
bash run_all.sh
```

分步驟執行：
1. `python python/run_analysis.py`：Python 精確解（`gacha_exact.py`）＋Monte Carlo 模擬（`gacha_sim.py`）互相比對，輸出表格、圖與 `output/validation.md`、`output/params_used.json`
2. `Rscript R/01_exact.R`：R 獨立計算同樣情境的精確解 → `output/r/summary_r.csv`
3. `python python/compare_r.py`：比對 R 與 Python → `output/compare_r_python.csv`
4. `Rscript R/02_plots.R`：ggplot2 版圖表 → `output/r/figures/`
5. `python tests/independent_check.py`：重現測試案例的正確答案

### 5. 確認結果
- `output/validation.md`：12 個情境全部 PASS
- `output/compare_r_python.csv`：R 與 Python 12 個情境全部 PASS
- `output/figures/` 的圖與成果網站相同

## 預期輸出
- `output/tables/`：各類比較的形狀指標表（A 上限、B hazard、C 成本、D 多目標、R 真實案例、S 敏感度、validation）
- `output/figures/`：Python 版圖表；`output/r/figures/`：ggplot2 版圖表
- `output/validation.md`：精確解與模擬比對（12 個情境）
- 結果解讀：`docs/results.md`

## 測試
- `python tests/independent_check.py`：重現 `tests/EXPECTED.md` 的正確答案
- 驗證項目：pmf 總和為 1、封閉解對答案、精確解與模擬差 < 3 SE

## 已知問題
- 部分參數為社群估計（角色池第 74 抽起每抽 +6%、武器池第 63 抽起 +7%、捕獲明光連續歪 2 次時 75%），官方未公布，來源見 `docs/parameters.md`
- R 必須在 UTF-8 語系下執行，否則中文情境名稱會變亂碼、`compare_r.py` 比對不到（見 `docs/error_log.md` E04）
- 中文字型預設 Microsoft JhengHei；沒有此字型的電腦，圖中中文可能顯示為方框，數值結果不受影響

## 亂數種子
1151；模擬次數 100000
