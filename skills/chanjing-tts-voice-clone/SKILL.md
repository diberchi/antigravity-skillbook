---
name: chanjing-tts-voice-clone
description: 使用蟬鏡 Open API，以使用者有權使用的公開參考音訊建立客製音色，並將文字合成語音。適用於蟬鏡 TTS、聲音克隆、建立 voice_id、輪詢音色或 TTS 任務，以及下載 API 回傳的音訊；需要使用者自己的蟬鏡憑證與網路連線。
---

# 蟬鏡 TTS 與聲音克隆

## 安全原則

- 只處理使用者擁有或已取得明確授權的聲音與參考音訊。
- 不把 `credentials.json`、App ID、Secret Key、Access Token 或下載音訊加入 Skill、工作資料夾或版本控制。
- 憑證預設放在 `~/.chanjing/credentials.json`；可用 `CHANJING_OPENAPI_CREDENTIALS_DIR` 指定其他目錄。
- API 呼叫會把參考音訊網址與文字送往蟬鏡服務。執行前確認使用者接受第三方處理與可能產生的費用。
- 不在回覆、日誌或錯誤摘要中顯示憑證內容。

## 工作流程

從本 Skill 目錄執行命令。Windows 可將 `python3` 改為 `python`。

1. 以公開參考音訊建立客製音色：

   ```bash
   python3 scripts/create_voice.py --name "音色名稱" --url "https://example.com/reference.mp3"
   ```

2. 使用輸出的 `voice_id` 等待音色完成：

   ```bash
   python3 scripts/poll_voice.py --voice-id <voice_id>
   ```

3. 建立 TTS 任務；文字不可超過 4000 字元：

   ```bash
   python3 scripts/create_task.py --audio-man <voice_id> --text "要合成的文字"
   ```

4. 使用輸出的 `task_id` 等待合成完成：

   ```bash
   python3 scripts/poll_task.py --task-id <task_id>
   ```

成功時最後一步會輸出音訊下載網址。下載到使用者指定的位置，並保留原始任務 ID 以便追查。

## 設定與故障排除

- API 基址預設為 `https://open-api.chanjing.cc`；測試或代理環境可設定 `CHANJING_OPENAPI_BASE_URL`。
- 缺少憑證時，腳本會嘗試開啟蟬鏡登入頁。取得憑證後再重新執行原命令。
- 音色狀態 `2` 表示完成；`3`、`4`、`99` 表示失敗或不可用。
- TTS 任務狀態 `9` 表示完成。其他非進行中狀態應回報錯誤，不要無限重試。
- 網路或 API 錯誤時保留原錯誤摘要，但遮蔽任何憑證與私人文字。