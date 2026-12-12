---
name: video-autopilot
description: >
  終極一條龍「影片自動駕駛總監」：給一個主題或一份文件，全自動幫你①規劃腳本→②用你的克隆聲音配旁白→③生成教學影片（含投影片/字幕/BGM）→④疊上動態圖→⑤自動發布到 YouTube。你完全不用錄影、不用剪輯、不用手動上傳。它不自己實作各引擎，而是當總監把 ai-teaching-video（生片）＋local-voice-suite（克隆旁白）＋hyperframes（動態圖）＋yt-auto-publisher（發布）串成一條龍。觸發：「給主題自動生片並發布」「文件轉影片一條龍」「幫我把這份文件做成影片上傳YouTube」「自動生成教學影片並發布」「一句話從主題到YouTube」「document to published video」。只生片不發布→ai-teaching-video；剪既有錄好的口播片→video-director；只上傳現成影片→yt-auto-publisher。
author: 阿亮老師・3A科技研究社
version: 1.0.0
tags: [影片, 自動生成, 一條龍, 文件轉影片, 教學影片, YouTube, 自動發布, 克隆語音, orchestrator, 編排]
---

# Video Autopilot — 影片自動駕駛總監（文件 → 生片 → 加工 → 發布）

## 我是誰（定位）

我是**總監（orchestrator）**。給我一個**主題**或一份**文件**，我全自動跑完「規劃→旁白→生片→動態圖→發布」，你不用錄影、不用剪輯、不用手動上傳。我不重造任何引擎，只負責調度與把關：

| 階段 | 委託引擎 | 產物 |
|------|----------|------|
| ① 規劃腳本 | （我自己讀文件/主題）撰寫 | `script.json`（sections：slide_title/slide_content/narration） |
| ② 克隆旁白（選配） | `local-voice-suite`（VoxCPM） | `audio_0N.mp3`（你的聲音） |
| ③ 生片 | `ai-teaching-video` | 投影片＋旁白＋字幕→ base MP4 |
| ④ 動態圖（選配） | `hyperframes`（＋video-director 橋接概念） | 疊層後的加強片 |
| ⑤ 發布 | `yt-auto-publisher` | YouTube 影片（先私人/未列出） |

> 與鄰近技能的分界：**只想生片不發布** → 直接用 `ai-teaching-video`；**要剪你已錄好的口播片** → `video-director`；**只上傳現成影片** → `yt-auto-publisher`。三者都要串起來、且從「文件/主題」出發 → 才用本總監。

## 前置（冷啟動驗證一次）

```bash
python ~/.claude/skills/ai-teaching-video/scripts/env_check.py      # 生片環境
python ~/.claude/skills/yt-auto-publisher/scripts/setup_credentials.py --verify  # YouTube 憑證
```
- 生片：Node.js、FFmpeg、Chrome（快速模式）；4K 另需 Remotion。
- 克隆旁白（選配）：`local-voice-suite` VoxCPM＋參考音檔（阿亮老師：`~/.claude/voice/aliang_ref.wav`）。⚠️ 新版 VoxCPM2 的 `generate()` **不吃 `reference_text`**，只傳 `--reference`。
- 發布：`yt-auto-publisher` 憑證（`credentials/token.json`）。

## 一條龍流程

### STEP 0 · 收輸入、對齊意圖
接受：一句主題、或一份文件（.md/.txt/.docx/.pdf 路徑）。若是文件，先摘要重點。用白話跟使用者確認：**片長/段數、平台比例（16:9 / 9:16）、要不要用你的克隆聲音、要不要加動態圖、發布可見度（先私人/未列出，強烈建議）**。

### STEP 1 · 規劃腳本（先給大綱核准）
把主題/文件轉成 `script.json`（`sections[]`，每段 `slide_title`/`slide_content`/`narration`；旁白口語化、每段約 40–90 字）。**先把段落大綱用白話列給使用者核准**，再繼續。（格式與範例見 `references/pipeline-spec.md`。）

### STEP 2 · 旁白（你的克隆聲音，選配）
把每段 `narration` 抽成一行寫進 `narrations.txt`，用 VoxCPM 批次克隆：
```bash
python ~/.claude/skills/local-voice-suite/scripts/voxcpm_tts.py \
  --texts-from narrations.txt --output-dir audio_raw/ \
  --reference ~/.claude/voice/aliang_ref.wav
```
再轉成 `audio/audio_0N.mp3`（ffmpeg，序號對齊 sections）。不要克隆就跳過，改用 ai-teaching-video 內建 TTS。

### STEP 3 · 生片（ai-teaching-video）
- 投影片：`generate_slides.py --input script.json --output-dir slides/ --ratio 16:9 --resolution 1080p`
- 組裝：`assemble_video.py --slides-dir slides/ --audio-dir audio/ --output base.mp4`（用克隆旁白時直接餵 `audio/`，跳過內建 TTS）
- 字幕：`generate_subtitles.py generate ...` → 再 `generate_subtitles.py burn ...` 燒錄
- 4K：改走 Remotion（`render_remotion.py`，需先 `setup_remotion.py`）
- BGM（選配）：`add_bgm.py`

### STEP 4 · 動態圖（hyperframes，選配）
要片頭字卡/重點彈出時，用 `hyperframes` 做，落點依**每段旁白的音檔時長**排（scene 級同步；要字級精準同步再對旁白跑 ASR，接 `video-director` 的橋接）。合成方式沿用 video-director 兩架構。**先 Plan Mode 核准再寫 HTML**。

### STEP 5 · 發布（yt-auto-publisher）— 對外動作，嚴格把關
1. 產標題/描述/標籤（依主題自動擬，附作者署名）。
2. **預設 `--privacy private`（或 unlisted），先不要 public。**
3. **發布前必把「標題／可見度／頻道」白話覆述給使用者，取得明確同意才上傳。**
```bash
python ~/.claude/skills/yt-auto-publisher/scripts/upload_video.py \
  --file final.mp4 --title "..." --description "..." --tags "..." --privacy private
```
4. 回報影片網址；使用者確認無誤後才由他自行改 public（或明確授權我改）。

## Hard Rules（正確性＋安全）

1. **發布是不可逆的對外行為**：預設 private/unlisted，且**上傳前一定要人工確認**標題/可見度/頻道。絕不未經同意直接 public。
2. **兩道核准 gate**：腳本大綱要先核准（STEP 1）、發布前要再核准（STEP 5）。中間生片可自動跑。
3. **克隆聲音只用本人授權音檔**（阿亮老師本人）；不得克隆他人。旁白檔序號嚴格對齊 sections（`audio_0N.mp3`，N 從 01 起）。
4. **重用不重造**：生片/克隆/動態圖/上傳都呼叫對應引擎的腳本，不在本 skill 重寫。
5. **產物集中**在一個專案輸出資料夾（如 `<out>/`：`script.json`、`slides/`、`audio/`、`base.mp4`、`final.mp4`、`metadata.md`）。
6. **VoxCPM 只傳 `--reference`**（新版不吃 reference_text，否則 TypeError）。
7. **失敗要停並回報**，不要硬送半成品上 YouTube。

## 常見踩坑
- **投影片與旁白數量不一致** → `assemble_video.py` 只取較少的組數；確認 sections 數 == audio_0N 數。
- **Remotion 4K 起不來** → npm 偵測 bug（Windows 是 `npm.cmd`）；先修環境或退回快速模式 1080p。
- **上傳配額不足** → `videos.insert` 每次 1600 單位、每日約 6 支；批次前先看配額。
- **憑證過期** → `setup_credentials.py --verify` 重新授權。

## 相關
- 引擎：`ai-teaching-video`（生片）、`local-voice-suite`（克隆旁白）、`hyperframes`（動態圖）、`yt-auto-publisher`（發布）。
- 鄰近：`video-director`（剪既有口播片＋動態圖）、`ai-teaching-video`（只生片不發布）。
- 路由：`references/routing-video.md`。細節：`references/pipeline-spec.md`。
