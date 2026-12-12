# Pipeline Spec — video-autopilot（文件 → 發布）

本檔補充總監各階段的實作契約。所有引擎腳本路徑以 `~/.claude/skills/<engine>/scripts/` 為準（Codex 走 `~/.codex/`、Antigravity 走 `~/.gemini/`）。

## 1. 文件/主題 → script.json（STEP 1）

`ai-teaching-video` 吃的結構：
```json
{
  "title": "影片標題",
  "author": "阿亮老師・3A科技研究社",
  "sections": [
    {"slide_title": "頁標題", "slide_content": "投影片重點\n可換行\n3~4 點", "narration": "口語旁白，40~90 字，講給觀眾聽"}
  ]
}
```
規則：
- `narration` 是**講稿**（給 TTS/克隆念），要口語、有起承轉合；`slide_content` 是**畫面上的字**，精簡條列。兩者不要一樣。
- 段數 = 影片節奏：短片 5~7 段、完整教學 8~14 段。每段旁白 ≈ 15~30 秒。
- 文件輸入時：先抽關鍵論點→重組成教學節奏（開場鉤子→分段主體→總結行動呼籲），不要照抄整份文件。
- **先把 sections 的標題大綱白話列給使用者核准**再往下。

## 2. 克隆旁白（STEP 2，選配）

把每段 narration 依序寫成 `narrations.txt`（一行一段、不留空行）：
```bash
python ~/.claude/skills/local-voice-suite/scripts/voxcpm_tts.py \
  --texts-from narrations.txt --output-dir audio_raw/ \
  --reference ~/.claude/voice/aliang_ref.wav
# 產 part_001.wav ... → 轉檔對齊序號：
i=1; for f in audio_raw/part_*.wav; do
  ffmpeg -y -i "$f" -codec:a libmp3lame -q:a 2 "$(printf 'audio/audio_%02d.mp3' $i)"; i=$((i+1)); done
```
- ⚠️ 只給 `--reference`，**不要 `--reference-text`**（新版 VoxCPM2 `generate()` 不吃，會 TypeError）。
- 若含空格長句用 PowerShell 直傳 `--text` 會被拆參數 → 一律走 `--texts-from` 檔案模式。
- `audio_0N.mp3` 的 N 從 01 起、數量必須 == sections 數（`assemble_video.py` 依 sorted 配對）。

## 3. 生片（STEP 3）

快速模式（1080p，穩）：
```
generate_slides.py --input script.json --output-dir slides/ --theme cinematic --ratio 16:9 --resolution 1080p
assemble_video.py  --slides-dir slides/ --audio-dir audio/ --output base.mp4
generate_subtitles.py generate --input script.json --audio-dir audio/ --output subs.srt
generate_subtitles.py burn --video base.mp4 --srt subs.srt --output final.mp4 --font-size 28 --margin-v 50
add_bgm.py --input final.mp4 --bgm <bgm.mp3|auto> --output final_bgm.mp4   # 選配
```
專業 4K：`setup_remotion.py`（Windows 注意 npm 是 `npm.cmd`）→ `render_remotion.py --input script.json --audio-dir audio/ --output final.mp4 --resolution 4k`。

## 4. 動態圖（STEP 4，選配）

`hyperframes` 做片頭卡/重點彈出。此流程**沒有 ASR 逐字稿**，落點用「每段旁白音檔的累積時長」算 scene 級時間點：
```
scene_start[k] = Σ dur(audio_0j.mp3), j < k
```
要「說到某字才彈」的字級精準 → 對克隆旁白跑一次 ASR（`local-voice-suite` 的 `vibevoice_asr.py`），再接 `video-director` 的 `build_beats.py` 橋接。合成沿用 video-director 兩架構（A：video-use 疊透明層；B：hyperframes 主控）。

## 5. 發布（STEP 5）— 安全契約

```
metadata.md：標題、描述（含重點時間戳/連結/作者）、標籤
upload_video.py --file final.mp4 --title "..." --description "..." --tags "a,b,c" --privacy private
```
**不可逆對外行為的把關**：
1. 預設 `--privacy private`（或 `unlisted`）；**永不預設 public**。
2. 上傳前把「標題／可見度／目標頻道」白話覆述，取得明確同意。
3. 上傳後回報影片 URL；改 public 由使用者操作或明確授權。
4. 配額：`videos.insert` 1600 單位/次、每日約 6 支；批次前先估。
5. 憑證失效 → `setup_credentials.py --verify` 重新授權。

## 6. 專案輸出結構
```
<out>/
├── script.json
├── narrations.txt
├── audio_raw/part_*.wav
├── audio/audio_0N.mp3
├── slides/slide_0N.png
├── subs.srt
├── base.mp4 / final.mp4 / final_bgm.mp4
└── metadata.md
```
