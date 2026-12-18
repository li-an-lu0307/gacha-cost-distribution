# AI 使用揭露紀錄

工具：Claude Opus 5.5（claude.ai，含雲端工作區）；費用：Claude Pro 訂閱，月費 NT$630，未使用 API。提示為摘要，原文保留於對話紀錄。

| 日期 | 階段 | 用途 | 主要提示 | 採納與人工決定 | 錯誤 |
| --- | --- | --- | --- | --- | --- |
| 12/10 | Define／Plan | 選題、機制分類、大綱 | 評估題目難度，確立以分布形狀為主軸 | 以抽數為成本、不換算金額 | E01 |
| 12/10 | Code／Test | 精確解、模擬器、圖表、R 版本 | 實作計算與模擬驗證 | 機制分類、校準基準由本人決定 | E02、E03 |
| 12/10 | Review | 移除隨機進度機制 | 因無公開規則而移除 | 本人決定移除 | — |
| 12/10 | Code／Write | 捕獲明光模型、簡報、影片稿、報告精簡 | 完成可獨立進行的待辦 | 採官方規則；反思僅為草稿，由本人改寫 | — |
| 12/14 | Test | R 驗證、GitHub 上傳、官網截圖存證 | 執行 R 並比對 Python | 12 情境一致；不使用 renv | E04 |
| 12/14 | Review | 整理文件、核對參考資料 | 檢查重複內容與引用 | 刪 3 筆未引用、補 4 筆來源 | — |
| 12/17 | Test／Review | README 改版、Vibe Coding 紀錄、最終版參數規格 | 依外部重跑回饋改寫安裝步驟 | 外部同學回饋由本人確認後採納 | — |
| 12/18 | Write／Review | 簡報圖修正、影片合成與字幕 | 修正第 6 頁橫軸；本人錄音後由 AI 合成影片並以語音辨識（faster-whisper）產生字幕 | 講解為本人錄音；字幕經本人校對；口誤以字幕標註更正 | E05 |

## 六階段證據
| 階段 | 證據 |
| --- | --- |
| Define | docs/parameters.md、官網截圖（docs/evidence/） |
| Plan | docs/outline.md |
| Review | docs/error_log.md |
| Code | python/、R/、docs/vibe_coding.md（修改前後差異） |
| Test | output/validation.md、output/compare_r_python.csv |
| Reflect | 個人反思（私密繳交） |
