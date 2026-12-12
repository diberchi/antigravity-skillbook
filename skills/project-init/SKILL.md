---
name: project-init
description: 專案初始化助手。當使用者說「初始化專案」、「開新專案」、「建立專案藍圖」或要讓專案能跨電腦接續時使用。建立 AGENTS.md、HANDOFF.md、Google Drive 安全 Git 設定與私人 GitHub 遠端，並接入 project-continuity。
---

# 專案初始化

1. 掃描現況；已有 AGENTS.md、HANDOFF.md、.git 或遠端時先保留並採增量更新，不覆蓋。
2. 建立 AGENTS.md 與 HANDOFF.md，使用 templates 內容並填入實際資訊。
3. Google Drive 專案使用 .git-data 保存 Git metadata，且 .git 必須是可攜式 gitdir: .git-data。轉換前先驗證實際 gitdir 正是專案根目錄內的 .git-data。
4. .gitignore 至少排除 .git-data/、.codex-session-lock.json、虛擬環境、node_modules、Office 暫存、秘密、Office/PDF、圖片、音訊與影片大型成果。
5. 只納入文字、腳本、提示詞、字幕與查核紀錄。未知或包含個資的檔案先詢問。
6. GitHub 預設建立 personal account 下的 private repo，絕不建立 public。統一推送 main 並驗證 HEAD 等於 origin/main。
7. 完成後執行 project-continuity status，回報各層驗證結果。