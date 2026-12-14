# R/01_exact.R
# 用 R 獨立計算精確分布與形狀指標（不讀 Python 的結果，只讀共同參數）。
# 輸出 output/r/summary_r.csv，之後由 python/04_compare_r.py 與 Python 版比對。
# 執行（repo 根目錄）：Rscript R/01_exact.R
# 注意：整理環境沒有 R，本檔尚未實際執行；第一次跑若出錯，錯誤與修正請記入 docs/error_log.md。

library(jsonlite)

params <- fromJSON("output/params_used.json")   # 由 python/run_analysis.py 產生
dir.create("output/r", showWarnings = FALSE, recursive = TRUE)

# ---- pmf 約定：向量 pm 的第 i 個元素是「第 i-1 抽」的機率（pm[1] = 0 抽 = 0）
#      R 的索引從 1 開始，所以「抽數 = 索引 − 1」。摺積後這個約定仍成立。

pmf_from_hazard <- function(h, n_max = NULL, tail_tol = 1e-12) {
  pm <- 0
  surv <- 1
  n <- 0
  repeat {
    n <- n + 1
    q <- h(n)
    pm <- c(pm, surv * q)
    surv <- surv * (1 - q)
    if (surv < tail_tol || (!is.null(n_max) && n >= n_max)) break
  }
  pm
}

h_const <- function(p) function(n) p
h_hard  <- function(p, pity) function(n) if (n >= pity) 1 else p
h_soft  <- function(p, pity, start, step) function(n) {
  if (n >= pity) return(1)
  min(1, p + max(0, n - start + 1) * step)
}
h_piece <- function(p, pity, steps) function(n) {
  if (n >= pity) return(1)
  q <- p
  for (s in steps) if (n >= s[1]) q <- q + (min(n, s[2]) - s[1] + 1) * s[3]
  min(1, q)
}

conv <- function(a, b) {
  # 一般摺積：結果第 k 個元素（抽數 k-1）= sum a[i] b[j]，(i-1)+(j-1) = k-1
  out <- numeric(length(a) + length(b) - 1)
  for (i in seq_along(a)) if (a[i] != 0) {
    idx <- i:(i + length(b) - 1)
    out[idx] <- out[idx] + a[i] * b
  }
  out
}

featured <- function(pm, rate) {
  if (rate >= 1) return(pm)
  two <- conv(pm, pm)
  one <- c(pm, numeric(length(two) - length(pm)))
  rate * one + (1 - rate) * two
}

# 原神「捕獲明光」：連續歪 c 次時的不歪機率 win[c+1]；c 跨角色延續，用（抽數 × c）狀態遞推
featured_capture <- function(pm, k, win = c(0.5, 0.5, 0.75, 1.0)) {
  one <- pm; two <- conv(pm, pm)
  addv <- function(a, b) { L <- max(length(a), length(b)); c(a, numeric(L - length(a))) + c(b, numeric(L - length(b))) }
  state <- list(`0` = 1)
  for (i in seq_len(k)) {
    new <- list()
    for (cs in names(state)) {
      cc <- as.integer(cs); w <- win[min(cc, length(win) - 1) + 1]
      d <- state[[cs]]
      hit <- w * conv(d, one); key0 <- "0"
      new[[key0]] <- if (is.null(new[[key0]])) hit else addv(new[[key0]], hit)
      if (w < 1) {
        miss <- (1 - w) * conv(d, two); key1 <- as.character(min(cc + 1, length(win) - 1))
        new[[key1]] <- if (is.null(new[[key1]])) miss else addv(new[[key1]], miss)
      }
    }
    state <- new
  }
  Reduce(addv, state)
}

copies <- function(pm, k) {
  out <- 1
  for (i in seq_len(k)) out <- conv(out, pm)
  out
}

spark_copies <- function(p, K, k) {
  n <- 0:(k * K)
  need <- pmax(k - n %/% K, 0)
  cdf <- ifelse(need <= 0, 1, pbinom(need - 1, n, p, lower.tail = FALSE))
  cdf[1] <- 0
  diff(c(0, cdf))
}

shape <- function(pm, values = seq_along(pm) - 1) {
  m  <- sum(values * pm)
  v  <- sum((values - m)^2 * pm)
  sd <- sqrt(v)
  o  <- order(values)
  cdf <- cumsum(pm[o])
  q <- function(a) values[o][min(which(cdf >= a - 1e-12))]
  data.frame(pmf_sum = sum(pm), mean = m, sd = sd, cv = sd / m,
             skew = sum((values - m)^3 * pm) / sd^3,
             ex_kurt = sum((values - m)^4 * pm) / v^2 - 3,
             median = q(0.5), p90 = q(0.9), p99 = q(0.99),
             tail_2x_mean = sum(pm[values > 2 * m]))
}

# ---- 情境（與 python/run_analysis.py 相同設定）
# 主分析：自訂機制，平均皆為 100 抽
pm_soft <- pmf_from_hazard(h_soft(params$p_soft, params$soft_pity, params$soft_start, params$soft_step), params$soft_pity)
pm_geo  <- pmf_from_hazard(h_const(params$p_geo))
pm_hard <- pmf_from_hazard(h_hard(params$p_hard, params$CAP), params$CAP)
pm_box  <- c(0, rep(1 / params$BOX_N, params$BOX_N))
pm_lim  <- featured(pm_soft, 0.5)
# 延伸研究：原神完整規則
pm_gi_c <- pmf_from_hazard(h_soft(0.006, 90, 74, 0.06), 90)
pm_gi_w <- pmf_from_hazard(h_soft(0.007, 80, 63, 0.07), 80)

scen <- list(
  "A 純機率"           = pm_geo,
  "A 硬保底"           = pm_hard,
  "A 點數兌換 k=1"     = spark_copies(params$p_hard, params$CAP, 1),
  "A 箱池"             = pm_box,
  "B 軟保底"           = pm_soft,
  "D 大小保底 k=1"     = pm_lim,
  "D 大小保底 k=7"     = copies(pm_lim, 7),
  "D 點數兌換 k=5"     = spark_copies(params$p_hard, params$CAP, 5),
  "D 硬保底 k=5"       = copies(pm_hard, 5),
  "R 原神 0+1"         = conv(featured_capture(pm_gi_c, 1), featured(pm_gi_w, 0.375)),
  "R 原神 6+5"         = conv(featured_capture(pm_gi_c, 7), copies(featured(pm_gi_w, 0.375), 5)),
  "R 原神 7 個角色（捕獲明光）" = featured_capture(pm_gi_c, 7)
)

res <- do.call(rbind, lapply(names(scen), function(nm) cbind(scenario = nm, shape(scen[[nm]]))))
write.csv(res, "output/r/summary_r.csv", row.names = FALSE, fileEncoding = "UTF-8")

# 存 pmf 給 ggplot2 畫圖用
saveRDS(list(geo = pm_geo, hard = pm_hard, box = pm_box, soft = pm_soft, lim = pm_lim), "output/r/pmfs.rds")

print(res[, c("scenario", "mean", "sd", "median", "p90", "p99")], digits = 6)
cat("檢查：大小保底平均 / 單一出貨平均 =", shape(pm_lim)$mean / shape(pm_soft)$mean, "（應為 1.5）\n")
