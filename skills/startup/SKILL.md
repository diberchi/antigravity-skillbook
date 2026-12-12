---
name: startup
description: 開工接續助手。當使用者說「開工」、「開始工作」、「上次做到哪」、「繼續」、「接續工作」或在另一台電腦開啟專案時使用。透過 project-continuity 檢查 Google Drive 穩定性、Git、提醒鎖、AGENTS.md 與 HANDOFF.md，安全恢復上次進度。
---

# 開工接續

1. 從目前資料夾向上定位 Git 專案。
2. 執行 ~/.codex/skills/project-continuity/scripts/continuity.mjs 的 start；找不到時改用 ~/.agents/skills/。
3. 若工作區正在變動、未提交或分支分歧，停止並用繁體中文說明，不自行合併或丟棄。
4. 提醒鎖屬於資訊提示；另一台電腦留下鎖時，只要工作區穩定且乾淨便自動接管並報告原電腦。
5. 摘要 AGENTS.md、HANDOFF.md、Git 狀態與最多三個下一步，再等待使用者指定工作方向。