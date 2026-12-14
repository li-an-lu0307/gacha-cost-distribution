# R/02_plots.R：用 ggplot2 畫報告圖（累積機率圖、hazard 圖、常態近似圖）
# 執行（repo 根目錄，先跑 01_exact.R）：Rscript R/02_plots.R
# 注意：整理環境沒有 R，本檔尚未實際執行。

library(ggplot2)

pm <- readRDS("output/r/pmfs.rds")
dir.create("output/r/figures", showWarnings = FALSE, recursive = TRUE)
font <- "Microsoft JhengHei"
cols <- c("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac")

# ---- 累積機率（對應 Python 圖 1）
cdf_df <- function(p, name, n_max = 500) {
  n <- 0:n_max
  cdf <- cumsum(c(p, numeric(max(0, n_max + 1 - length(p)))))[n + 1]
  data.frame(n = n, cdf = pmin(cdf, 1), 機制 = name)
}
d1 <- rbind(cdf_df(pm$geo, "純機率"), cdf_df(pm$hard, "硬保底"),
            cdf_df(pm$box, "箱池"), cdf_df(pm$soft, "軟保底"))
d1$機制 <- factor(d1$機制, levels = c("純機率", "硬保底", "箱池", "軟保底"))
p1 <- ggplot(d1, aes(n, cdf, color = 機制, linetype = 機制)) +
  geom_step(linewidth = 0.9) +
  geom_hline(yintercept = 0.99, linetype = "dotted", color = "grey60") +
  scale_color_manual(values = cols) +
  labs(title = "平均相同時，四種上限形式的累積機率", x = "抽數 n", y = "n 抽內取得目標的機率",
       caption = "精確計算；所有自訂機制平均皆校準為 100 抽") +
  theme_bw(base_size = 12) + theme(text = element_text(family = font), legend.position = "bottom")
ggsave("output/r/figures/r_fig1_cdf.png", p1, width = 7, height = 4.5, dpi = 200)

# ---- hazard（對應 Python 圖 2）
haz <- function(p, name, n_max = 200) {
  surv <- 1 - cumsum(p)
  prev <- c(1, head(surv, -1))
  h <- ifelse(prev > 1e-12, p / prev, NA)
  n <- seq_along(p) - 1
  keep <- n >= 1 & n <= n_max & !is.na(h)
  data.frame(n = n[keep], h = h[keep], 機制 = name)
}
d2 <- rbind(haz(pm$geo, "純機率"), haz(pm$hard, "硬保底"), haz(pm$box, "箱池"), haz(pm$soft, "軟保底"))
d2$機制 <- factor(d2$機制, levels = c("純機率", "硬保底", "箱池", "軟保底"))
p2 <- ggplot(d2, aes(n, h, color = 機制, linetype = 機制)) +
  geom_line(linewidth = 0.8) +
  scale_color_manual(values = cols) +
  labs(title = "各機制的條件出貨機率 h(n)", x = "第 n 抽", y = "h(n)") +
  theme_bw(base_size = 12) + theme(text = element_text(family = font), legend.position = "bottom")
ggsave("output/r/figures/r_fig2_hazard.png", p2, width = 7, height = 4.5, dpi = 200)

# ---- 常態近似（對應 Python 圖 5）
conv <- function(a, b) {
  out <- numeric(length(a) + length(b) - 1)
  for (i in seq_along(a)) if (a[i] != 0) {
    idx <- i:(i + length(b) - 1)
    out[idx] <- out[idx] + a[i] * b
  }
  out
}
std_df <- function(p, k) {
  out <- 1
  for (i in seq_len(k)) out <- conv(out, p)
  x <- seq_along(out) - 1
  m <- sum(x * out); s <- sqrt(sum((x - m)^2 * out))
  keep <- out > 1e-9
  data.frame(z = (x[keep] - m) / s, dens = out[keep] * s, 目標 = paste(k, "個目標"))
}
d5 <- rbind(std_df(pm$lim, 1), std_df(pm$lim, 2), std_df(pm$lim, 4), std_df(pm$lim, 7))
d5$目標 <- factor(d5$目標, levels = paste(c(1, 2, 4, 7), "個目標"))
p5 <- ggplot(d5, aes(z, dens, color = 目標)) +
  geom_step(linewidth = 0.7) +
  stat_function(fun = dnorm, color = "black", linetype = "dotted", inherit.aes = FALSE) +
  coord_cartesian(xlim = c(-3.5, 3.5)) +
  scale_color_manual(values = cols) +
  labs(title = "目標越多，分布越接近常態", x = "標準化抽數 (X − 平均) / 標準差", y = "機率密度") +
  theme_bw(base_size = 12) + theme(text = element_text(family = font), legend.position = "bottom")
ggsave("output/r/figures/r_fig5_clt.png", p5, width = 7, height = 4.5, dpi = 200)

cat("圖已輸出到 output/r/figures/\n")
