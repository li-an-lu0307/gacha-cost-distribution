# 參數規格

- `final_100/`：**最終分析使用的參數**。7 種自訂機制皆校準為平均 100 抽，數值與 `output/params_used.json`、報告第二章一致；`G2_genshin_char_capture.json` 為延伸研究的原神角色池（含捕獲明光）。
- 根目錄的 `A1`～`D1`、`G_genshin_char.json`：規劃階段的初始參數（原神量級，尚未校準），保留作為 skill 測試與規劃紀錄。依專案規則，原始規格檔唯讀不修改，參數變更另存新檔。

主分析（`python/run_analysis.py`）直接以校準程序算出參數，不讀取規格檔；規格檔供 `.claude/skills/gacha-distribution` 單獨分析某一機制時使用。
