# AI 使用揭露紀錄

每次使用 AI 新增一列。欄位依期末指引：工具、模型、日期、用途、費用或 API、主要提示與回應、採納或拒絕理由、錯誤修正。

| 日期 | 工具與模型 | 階段 | 用途 | 費用／API | 主要提示（摘要改寫，原文另存） | 採納／拒絕與理由 | 錯誤修正 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Claude（claude.ai） | Define／Plan | 選題討論、機制分類、報告大綱、參數查詢、SKILL.md 初稿 | Claude Pro 訂閱（月費 NT$630），未使用 API | 詢問以多款抽卡遊戲的機制比較為題是否過於簡單；請 AI 建議納入不同獎池型態對分布的影響，並確立以分布形狀為分析主軸 | 採納：以抽數為成本、8 種機制分 4 類、平均校準後比形狀。人工決定：放棄金額換算 | E01（50/50 摺積索引錯位，見 error_log.md） |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Code／Test | 寫精確計算引擎（gacha_exact.py）、獨立模擬器（gacha_sim.py）、主分析與圖表（run_analysis.py）、R 版本（R/01_exact.R、02_plots.R）、結果摘要（docs/results.md） | Claude Pro 訂閱（月費 NT$630），未使用 API | 請 AI 於雲端工作區實作各機制的精確分布計算、Monte Carlo 模擬驗證與圖表 | 人工決定：機制分類、平均校準基準（軟保底單一五星 62.297 抽）、隨機進度增設高變異版本。待人工檢查：R 程式尚未實際執行 | E02（模擬器硬保底未生效，由精確解與模擬比對抓到）、E03（0+1 定義） |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Review／Code | 移除隨機進度機制：刪除分析、圖表、網站模擬器與報告中的相關內容 | Claude Pro 訂閱（月費 NT$630），未使用 API | 指示：隨機進度機制缺乏公開規則、資料不足，予以移除並同步修改所有產出 | 人工決定：三角洲原型找不到公開規則，資料不足故移除；驗證情境由 13 個減為 11 個，全部通過 | 無 |
| 2026-12-10 | Claude（claude.ai，雲端工作區） | Code／Test／Write | 原神捕獲明光完整模型（featured_capture、sim_capture、R 與網站同步）；報告壓縮至正文 12 頁；簡報 12 張；影片逐字稿與 SRT；個人反思與互評替代說明草稿 | Claude Pro 訂閱（月費 NT$630），未使用 API | 請 AI 完成不需本人提供資料的待辦事項：捕獲明光完整模型、報告頁數壓縮、簡報、影片文字稿與字幕、私人文件草稿 | 人工決定：採官方「連續三次歪後必定觸發」，75% 為社群估計；反思與互評僅為草稿，需本人改寫。待人工檢查：R 未實際執行、字幕需依實際錄音校對 | 無新錯誤 |
| 2026-12-14 | Claude（claude.ai，雲端工作區） | Test／Review | 在全新 R 4.3.3 環境執行 R/01_exact.R、compare_r.py、02_plots.R；修正 UTF-8 語系問題；報告移除 renv 敘述改列套件版本；推上 GitHub 並填入 commit SHA；原神官網祈願概率公示截圖存證 | Claude Pro 訂閱（月費 NT$630），未使用 API | 請 AI 說明 R 驗證、套件版本管理與 GitHub 上傳的做法，並先執行 R 驗證；選擇不使用 renv，改於文件列出套件版本 | 採納：R 與 Python 12 個情境全部一致（平均差 < 3 × 10⁻¹²）。人工決定：不使用 renv、改用網頁連結 GitHub、版本標籤由本人在網頁建立 | E04（R 在非 UTF-8 語系下中文情境名稱變亂碼，見 error_log.md） |
| 2026-12-14 | Claude（claude.ai，雲端工作區） | Review | 整理 repo/docs 重複與過時內容：outline.md 標為規劃階段文件並刪除初步結果；results.md 對齊最終報告圖號；parameters.md 改用「大小保底」並標註已核對官網截圖；費用欄填入方案 | Claude Pro 訂閱（月費 NT$630），未使用 API | 請 AI 檢查 repo/docs 是否有重複或過時內容，修正後直接推送至 GitHub | 人工決定：outline.md 保留作為 Plan 證據，不刪除 | 無 |
| 2026-12-14 | Claude（claude.ai，雲端工作區） | Review | 核對報告參考資料：刪除 3 筆未引用來源，補上 4 筆社群估計參數的出處；揭露表提示欄改為書面摘要；授權清單更新 | Claude Pro 訂閱（月費 NT$630），未使用 API | 請 AI 確認參考資料皆於正文引用，並將揭露表的提示摘要改為書面用語 | 採納：參考資料由 12 筆調整為 13 筆，每筆皆對應正文內容。人工決定：查不到發表日期者標「無日期」，不推測年份 | 無 |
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
