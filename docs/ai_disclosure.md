# AI 使用揭露紀錄

每次使用 AI 新增一列。欄位依期末指引：工具、模型、日期、用途、費用或 API、主要提示與回應、採納或拒絕理由、錯誤修正。

| 日期 | 工具與模型 | 階段 | 用途 | 費用／API | 主要提示（摘要，原文另存） | 採納／拒絕與理由 | 錯誤修正 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Claude（claude.ai） | Define／Plan | 選題討論、機制分類、報告大綱、參數查詢、SKILL.md 初稿 | Claude Pro 訂閱（月費 NT$630），未使用 API | 「各抽卡二遊的機制分析會不會太簡單」「各種獎池型態對分布的影響」「以分布形狀為主」 | 採納：以抽數為成本、8 種機制分 4 類、平均校準後比形狀。人工決定：放棄金額換算 | E01（50/50 摺積索引錯位，見 error_log.md） |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Code／Test | 寫精確計算引擎（gacha_exact.py）、獨立模擬器（gacha_sim.py）、主分析與圖表（run_analysis.py）、R 版本（R/01_exact.R、02_plots.R）、結果摘要（docs/results.md） | Claude Pro 訂閱（月費 NT$630），未使用 API | 「在這做就好了」：完成 8 種機制的分布計算、模擬驗證、圖表 | 人工決定：機制分類、平均校準基準（軟保底單一五星 62.297 抽）、隨機進度增設高變異版本。待人工檢查：R 程式尚未實際執行 | E02（模擬器硬保底未生效，由精確解與模擬比對抓到）、E03（0+1 定義） |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Review／Code | 移除隨機進度機制：刪除分析、圖表、網站模擬器與報告中的相關內容 | Claude Pro 訂閱（月費 NT$630），未使用 API | 「隨機進度資料不足 先移除吧」 | 人工決定：三角洲原型找不到公開規則，資料不足故移除；驗證情境由 13 個減為 11 個，全部通過 | 無 |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Code／Test／Write | 原神捕獲明光完整模型（featured_capture、sim_capture、R 與網站同步）；報告壓縮至正文 12 頁；簡報 12 張；影片逐字稿與 SRT；個人反思與互評替代說明草稿 | Claude Pro 訂閱（月費 NT$630），未使用 API | 「2 3你能做得先做」 | 人工決定：採官方「連續三次歪後必定觸發」，75% 為社群估計；反思與互評僅為草稿，需本人改寫。待人工檢查：R 未實際執行、字幕需依實際錄音校對 | 無新錯誤 |
| 2026-12-14 | Claude（claude.ai，雲端工作區） | Test／Review | 在全新 R 4.3.3 環境執行 R/01_exact.R、compare_r.py、02_plots.R；修正 UTF-8 語系問題；報告移除 renv 敘述改列套件版本；推上 GitHub 並填入 commit SHA；原神官網祈願概率公示截圖存證 | Claude Pro 訂閱（月費 NT$630），未使用 API | 「細說123怎做 先做1」「2. A」 | 採納：R 與 Python 12 個情境全部一致（平均差 < 3 × 10⁻¹²）。人工決定：不使用 renv、改用網頁連結 GitHub、版本標籤由本人在網頁建立 | E04（R 在非 UTF-8 語系下中文情境名稱變亂碼，見 error_log.md） |
| 2026-12-14 | Claude（claude.ai，雲端工作區） | Review | 整理 repo/docs 重複與過時內容：outline.md 標為規劃階段文件並刪除初步結果；results.md 對齊最終報告圖號；parameters.md 改用「大小保底」並標註已核對官網截圖；費用欄填入方案 | Claude Pro 訂閱（月費 NT$630），未使用 API | 「repo的docs有重複內容?」「不能先改在推上去嗎」 | 人工決定：outline.md 保留作為 Plan 證據，不刪除 | 無 |
| | | | | | | | |

## 六階段證據對照
| 階段 | 證據（檔案、截圖、commit） |
| --- | --- |
| Define | docs/parameters.md；原神官網祈願概率公示截圖（submission/G00/docs/evidence/） |
| Plan | docs/outline.md |
| Review | |
| Code | python/gacha_exact.py、python/gacha_sim.py、python/run_analysis.py、R/01_exact.R |
| Test | output/validation.md（12 情境全通過）、output/compare_r_python.csv（R 與 Python 12 情境一致）、tests/independent_check.py、docs/error_log.md E02、E04 |
| Reflect | |
