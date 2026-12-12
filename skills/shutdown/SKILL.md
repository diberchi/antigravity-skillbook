---
name: shutdown
description: 收工同步助手。當使用者說「收工」、「先到這裡」、「換電腦繼續」、「同步進度」或要結束專案工作時使用。更新 HANDOFF.md，安全提交並推送 GitHub，驗證成功後釋放 project-continuity 提醒鎖。
---

# 收工同步

1. 確認本次有實質進度；沒有變更時只回報狀態。
2. 整份重寫 HANDOFF.md：目前狀態、本次成果、下一步最多三項、驗證、注意事項、時間與電腦名。
3. 僅在長期規則或路線圖改變時更新 AGENTS.md。
4. 執行 ~/.codex/skills/project-continuity/scripts/continuity.mjs 的 stop，附專案路徑與繁體中文提交訊息；找不到時改用 ~/.agents/skills/。
5. 若回傳 unreviewed 或 unsafe，只詢問列出的檔案；不得提交憑證、大型媒體、未知二進位檔。
6. push 與遠端雜湊一致才算收工完成。失敗時保留提醒鎖並清楚回報。