# 橋接規格（Bridge Spec）— video-use ⇄ hyperframes

本檔是 video-director 的技術核心：把 **video-use 的字級時間戳** 精準換算到 **輸出時間軸**，再供 hyperframes 對齊。所有時間單位＝秒（float）。

## 1. 兩邊的真實資料格式（已對照原始碼）

### video-use `edl.json`
```json
{
  "sources": {"C0103": "/abs/C0103.MP4", "C0108": "/abs/C0108.MP4"},
  "ranges": [
    {"source": "C0103", "start": 2.42, "end": 6.85, "beat": "HOOK"},
    {"source": "C0108", "start": 14.30, "end": 28.90, "beat": "SOLUTION"}
  ],
  "overlays": [{"file": "edit/animations/slot_1/render.mp4", "start_in_output": 0.0, "duration": 5.0}],
  "subtitles": "edit/master.srt",
  "total_duration_s": 87.4
}
```

### video-use 逐字稿快取 `transcripts/<stem>.json`
`stem` = `Path(sources[id]).stem`。結構：
```json
{"words": [
  {"text": "歡迎", "start": 3.10, "end": 3.42, "type": "word", "speaker_id": "0"},
  {"text": " ",    "start": 3.42, "end": 3.55, "type": "spacing"}
]}
```
只有 `type == "word"` 是真正的字；`spacing` 帶靜音資訊；`audio_event` 是 (laughs) 之類。

## 2. 輸出時間軸換算（核心公式）

精剪後畫面是 `ranges` 依序 concat。定義每個 range 的**累積輸出偏移** `segment_offset`：

```
offset[0] = 0
offset[k] = Σ (ranges[j].end - ranges[j].start)  for j < k
```

對某來源時間 `t`（落在 `ranges[k]` 的 `[start,end]` 內）：

```
output_time = offset[k] + (t - ranges[k].start)
```

字級換算：對每個 `type=='word'` 的字，若它的 `[start,end]` 落在某個 range 內：
```
out_start = offset[k] + (word.start - ranges[k].start)
out_end   = offset[k] + (word.end   - ranges[k].start)
```
跨剪點被切掉的字直接丟棄（不在任何 range 內）。這與 video-use `master.srt` 用的偏移公式一致，字幕才不會在 concat 後錯位。

## 3. 產物

`build_beats.py` 輸出到 `<edit_dir>/bridge/`：

- **`words_output.json`**：精剪後每個字的 `{text, out_start, out_end, source, beat}`，按 `out_start` 排序。→ 卡拉OK字幕逐字高亮的資料源。
- **`beats.json`**：每個 `--triggers` 觸發片語**第一次**在輸出時間軸出現的時間：
  ```json
  {"beats": [{"label": "welcome", "trigger": "歡迎", "at": 0.68, "word_span": [0.68,1.00]},
             {"label": "point",   "trigger": "重點是", "at": 12.4, "word_span": [12.4,13.1]}]}
  ```
  找不到 → `at: null`（換更精確片語，或改手挑 `words_output.json`）。片語比對：正規化去標點空白後做連續字序列比對。

## 4. payoff 對齊（動畫落點）

hyperframes 端每個字卡設定 `reveal_duration`（動畫展開秒數），**起點時間 = `beat.at − reveal_duration`**，讓收尾畫格壓在說到觸發字的瞬間。範例：`at=12.4`、液態玻璃卡展開 0.5s → 動畫在輸出時間軸 `11.9s` 起、`12.4s` 落定。

## 5. 兩種合成架構

### 架構 A（預設・最穩）：video-use 合成透明疊層
1. 每個節拍用 hyperframes 做一支 composition，畫布＝影片尺寸、時長＝節拍窗、**透明背景**輸出帶 alpha 的 clip（ProRes 4444 `.mov` 或 VP9 alpha `.webm`；hyperframes 輸出設定見 `hyperframes-cli`）。
2. 把每支寫回 `edl.json` 的 `overlays`：`{"file": "...", "start_in_output": at - reveal_duration, "duration": win}`。
3. 卡拉OK字幕：由 `words_output.json` 產一份 `master.srt`（或 ASS 逐字），填 `edl.json.subtitles`。
4. `python <video-use>/helpers/render.py edl.json -o final.mp4`（`--preview` 先出 720p）。render.py 自動：per-segment 抽取→concat→overlay PTS 位移→**字幕最後燒**。

> 優點：完全重用 video-use 合成器與其 12 條 Hard Rule；橋接只是往 `overlays`/`subtitles` 塞資料。字幕不會被疊層蓋。

### 架構 B：hyperframes 主控（要 Studio 互動時間軸時選）
1. `npx hyperframes init`，把**精剪底片**當 `<video>` clip（必須 host root 直屬，見 hyperframes-core 合約）。
2. 動態圖與卡拉OK字幕當 clip，用 `beats.json`/`words_output.json` 的時間點排 `data-*` 時序；字幕 track 放最上層 z-index。
3. `npx hyperframes check` → `preview`（Studio 時間軸連結給使用者微調）→ 核准 → `render --quality high`。

> 優點：純 HTML/CSS 動態圖與逐字字幕原生對齊、有互動時間軸。代價：字幕層級要自己顧、底片播放交給框架。

## 6. 驗收檢查點
- 隨機抽 `beats.json` 一筆，`ffprobe`/snapshot 該時間點截圖，確認字卡落定畫格對齊觸發字。
- 抽首2s／尾2s，確認沒有：字幕被疊層蓋（架構 A Rule）、疊層顯示到動畫中段（PTS 未位移）、grade 不一致。
- `ffprobe` 總時長 ≈ `edl.total_duration_s`。
