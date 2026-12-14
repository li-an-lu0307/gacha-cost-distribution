# 全部重跑（Windows PowerShell，於 repo 根目錄執行）
# 需要 R 4.2 以上（預設 UTF-8，中文情境名稱才不會變亂碼）與 R 套件 jsonlite、ggplot2
python python/run_analysis.py
Rscript R/01_exact.R
python python/compare_r.py
Rscript R/02_plots.R
python tests/independent_check.py
