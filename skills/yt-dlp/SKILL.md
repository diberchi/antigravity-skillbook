---
name: yt-dlp
description: 使用 yt-dlp 下載 YouTube 及各大影音平台的影片、高音質音訊（MP3/M4A）與多國語言字幕（SRT/VTT/TXT）。當使用者說「下載影片」「下載 YouTube」「下載 MP3」「抓 YouTube 音樂」「下載字幕」「抓 YouTube 字幕」「yt-dlp」時載入。
---

# yt-dlp 影音與字幕下載技能

透過命令列工具 `yt-dlp` 與 `ffmpeg`，快速下載 YouTube、Facebook、Instagram、Bilibili、Twitter/X、Vimeo 等超過 1,000+ 平台的最高畫質影片、純音訊、字幕與章節資料，並可直接轉換格式供 NotebookLM、Whisper 轉錄或教材製作使用。

---

## 🛠 工具環境與路徑

- **yt-dlp 執行檔**：已安裝於系統環境（支援直接調用 `yt-dlp`）
- **ffmpeg 執行檔**：已安裝於系統環境（提供影音合併、格式轉碼支援）
- **預設下載位置**：目前工作目錄，或使用者的「下載」資料夾（`$HOME\Downloads`）

---

## 📋 常用指令與操作工作流

### 1. 查詢影片可用格式與資訊
檢查影片支援的所有畫質、音質與格式代碼：
```powershell
yt-dlp -F "<影片URL>"
```
僅印出影片標題與基本資訊（不下載）：
```powershell
yt-dlp --get-title --get-duration "<影片URL>"
```

---

### 2. 下載最高畫質影片（自動合併音訊為 MP4）
下載最佳畫質（1080p/2K/4K）並自動整合最佳音軌，輸出為標準相容的 MP4 格式：
```powershell
yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best" --merge-output-format mp4 -o "%(title)s.%(ext)s" "<影片URL>"
```
若需指定最高解析度（例如限制不超過 1080p）：
```powershell
yt-dlp -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" --merge-output-format mp4 -o "%(title)s.%(ext)s" "<影片URL>"
```

---

### 3. 下載純音訊（MP3 / M4A / WAV）
抽取最佳音軌並自動轉碼為高品質 MP3：
```powershell
yt-dlp -x --audio-format mp3 --audio-quality 0 -o "%(title)s.%(ext)s" "<影片URL>"
```
抽取高品質 M4A（速度最快，無需二次編碼）：
```powershell
yt-dlp -x --audio-format m4a -o "%(title)s.%(ext)s" "<影片URL>"
```

---

### 4. 抓取與下載字幕（繁體中文 / 自動生成字幕 / SRT）
列出影片包含的所有字幕與語言代碼：
```powershell
yt-dlp --list-subs "<影片URL>"
```
下載繁體中文字幕（優先人工繁中，無則抓自動生成字幕，轉為 SRT 格式）：
```powershell
yt-dlp --write-sub --write-auto-sub --sub-lang "zh-Hant,zh-TW,zh,en" --convert-subs srt --skip-download -o "%(title)s.%(ext)s" "<影片URL>"
```
下載影片同時內嵌字幕：
```powershell
yt-dlp --write-sub --sub-lang "zh-Hant,zh-TW,zh" --embed-subs --merge-output-format mp4 "<影片URL>"
```

---

### 5. 批次下載播放清單（Playlist）或指定範圍
下載整個播放清單並加上序號檔名：
```powershell
yt-dlp -o "%(playlist_index)s - %(title)s.%(ext)s" "<播放清單URL>"
```
僅下載播放清單中第 1 到第 5 部影片：
```powershell
yt-dlp --playlist-start 1 --playlist-end 5 -o "%(playlist_index)s - %(title)s.%(ext)s" "<播放清單URL>"
```

---

### 6. 年齡限制或會員專區影片（調用瀏覽器 Cookies）
自動讀取本機 Chrome / Edge / Firefox 登入狀態：
```powershell
yt-dlp --cookies-from-browser edge "<影片URL>"
# 或
yt-dlp --cookies-from-browser chrome "<影片URL>"
```

---

## 💡 與其他技能協同應用

1. **搭配 NotebookLM**：
   - 下載字幕（`.srt` / `.vtt`）或轉為純文字 `.txt` 後，使用 `nlm source add <notebook_id> --file <subtitle.txt>` 直接匯入 NotebookLM 進行法規或研習精華分析。
2. **搭配 Claude Video Specs / 影片製作**：
   - 下載參考影片的音訊與片段作為剪輯與腳本參考素材。
3. **搭配 VoxCPM2 聲音克隆**：
   - 使用 `yt-dlp -x --audio-format wav` 擷取乾淨人聲片段，作為語音克隆的參考音來源。
