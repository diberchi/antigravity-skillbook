---
name: gem-to-agent-kit
description: 將 Google Gemini Gems 升級為 Antigravity / Coding Agent 專業工作流。當使用者說「升級我的 Gem」「轉換 Gem 為 Agent」「解析 Gemini Gems」「gem-to-agent-kit」時載入。
---

# Gem → Agent 升級導引包（gem-to-agent-kit）

## 用途
把你在 **Google Gemini 的 Gem**，升級成可讀檔、可跑程式、可生圖、可批次的 **Antigravity Agent 工作流**。

## 觸發情境
使用者說：
- 「請依 AGENTS.md 幫我升級我的 Gem」
- 「把我的 Gem 轉成 Agent」
- 「升級 Gemini Gems」
- 「啟動 gem-to-agent-kit」

## 核心流程（11 步）
0. 讀取 `rubric.md`（評估大腦）與 `AGENTS.md`。
1. **環境偵測**：執行 `python scripts/detect_env.py` 取得環境狀態。
2. **Google Drive 檢查**：確認是否已連接 Google Drive 桌面版同步。
3. **定位 Gem 資料夾**：執行 `python scripts/find_gem_folder.py` 定位 `Gemini Gems` 資料夾。
4. **解析 Gem 內容**：執行 `python scripts/parse_gem.py` 唯讀讀取 instructions 與知識庫。
5. **分類與價值評估**：依據 `rubric.md` 評估升級潛力與合併建議（10 變 1）。
6. **相依套件檢查**：對照 `deps_matrix.md` 確認缺少的工具。
7. **建立 Agent 專案**：使用 `templates/` 建立標準專案骨架（`ANTIGRAVITY.md`、`README.md`、`scripts/` 等）。
8. **煙霧測試**：產出後跑一次確認各環節可動。
9. **生圖適配**：套用 Antigravity 內建生圖 adapter。
10. **升級為全域 Skill**：詢問使用者後註冊為全域技能。
11. **記錄狀態**：寫入 `migration_state.json`。

## 🚨 隱私與安全規範
- 嚴格遵守本機唯讀原則，絕不上傳私密 Gem 或學生資料至 Git / 公開 Repo。
- 每個重要動作（安裝套件、讀取個人資料、寫檔）均先告知並徵得使用者確認。
