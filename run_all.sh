#!/usr/bin/env bash
set -e
# R 讀取含中文的程式碼需要 UTF-8 語系，否則情境名稱會變成亂碼、compare_r 對不上
export LANG=C.UTF-8 LC_ALL=C.UTF-8
python python/run_analysis.py
Rscript R/01_exact.R
python python/compare_r.py
Rscript R/02_plots.R
python tests/independent_check.py
