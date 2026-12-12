---
name: video-director
description: >
  一條龍「AI 剪片總監」：把口播/教學/podcast 原始片，自動精剪掉贅字停頓重講後，再疊上與『說到某個字的時間點』精準同步的 HTML/CSS 動態圖（液態玻璃字卡、卡拉OK字幕、彈出覆蓋層），最後預覽+輸出成片。它不自己實作剪輯或動畫，而是當總監把 video-use（精剪+字級時間軸）與 hyperframes（動態圖+Studio 預覽/輸出）串起來，橋接兩者的時間軸。觸發：「精剪又加字卡一次到位」「剪掉廢話再加卡拉OK字幕」「像那支 Claude Code 當總監剪片的教學」「video-use 加 hyperframes 一條龍」「口播片精剪+動態字幕彈出」「edit video with motion graphics synced to speech」。純精剪無動畫→video-use；純動態圖無精剪→hyperframes；橫轉直上字幕→talking-head-short-video。
author: 阿亮老師・3A科技研究社
version: 1.0.0
tags: [影片, 剪輯, 精剪, 動態圖, motion-graphics, 卡拉OK字幕, video-use, hyperframes, 編排, orchestrator]
---

# Video Director — AI 剪片總監（精剪 × 動態圖 一條龍）

## 我是誰（定位）

我是**總監（orchestrator）**，不是引擎。剪輯與動態圖各有專責、已存在、已驗證的引擎，我只負責**把它們串成一條龍、並橋接兩者最難的接點：時間軸**。

- **精剪引擎 → `video-use`**：逐字稿轉錄、去贅字/停頓/重講/假開始、多 take 選最佳、色彩分級、燒字幕、合成疊層。產物是 `edit/edl.json`（剪輯決策）＋字級逐字稿＋輸出時間軸。
- **動態圖引擎 → `hyperframes`**（家族 8 支，入口 `hyperframes`）：用 HTML/CSS 宣告式做動態圖，Studio 瀏覽器預覽＋互動時間軸，`npx hyperframes render` 輸出。
- **我（video-director）** 的唯一不可取代價值＝**橋接**：把 video-use 的**字級時間戳**換算成**輸出時間軸**上的節拍點（`beats.json`），讓 hyperframes 的字卡/字幕**精準落在說到那個字的瞬間**；再把成品交回其中一個引擎合成、預覽、輸出。

> 這正是「Claude Code 當總監」那套工作流缺的一塊：兩個引擎系統裡本來就有，但沒有人把「精剪的時間軸」餵給「動態圖」。這支就是那座橋。

**絕不重造**：任何轉錄、剪點、ffmpeg 合成、hyperframes 合約細節，一律讀對應引擎的 SKILL.md，別在這裡重寫。我只寫「怎麼把兩邊接起來」。

## 前置（只在冷啟動驗證，別每次重跑）

1. `video-use` 已安裝、`ELEVENLABS_API_KEY` 可轉錄（否則讀 `video-use/install.md`）。
2. Node.js ≥ 22 + FFmpeg（hyperframes 需要）。冷啟動時 `npx hyperframes --version` 驗一下。
3. 專案資料夾：原始片放使用者指定處；所有產物一律寫 `<videos_dir>/edit/`（沿用 video-use 慣例，別寫進任何 skill 目錄）。

## 五步總監流程

對應使用者熟悉的那套教學（步驟 1~5），但把「AI 各自為政」升級成「總監統一調度＋時間軸橋接」。

### STEP 1 · 看素材、對齊意圖（先看後問，別用固定問卷）
把原始片交給 video-use 的開場流程：轉錄 → `pack_transcripts.py` 出 phrase 級逐字稿。**我讀逐字稿**，用白話跟使用者確認：影片型別、目標長度/比例、精剪力度、**要哪些動態圖節拍**（哪句話出什麼字卡）、字幕風格、品牌配色字體。問題由素材決定，不要背清單。

### STEP 2 · 精剪（全權委託 video-use）
依確認的策略產 `edl.json`（去贅字/停頓/重講、選 take）。**先讓使用者用白話核准剪輯計畫再動手**（video-use Hard Rule）。此步結束時我手上有：`edit/edl.json`、`transcripts/*.json`（字級）、精剪後的乾淨底片。

### STEP 3 · 橋接時間軸（本 skill 的核心，見 `references/bridge-spec.md`）
跑本 skill 的橋接腳本，把字級時間戳換算到**輸出時間軸**：

```bash
python ~/.claude/skills/video-director/scripts/build_beats.py \
  <edit_dir>/edl.json \
  --triggers "歡迎" "重點是" "結論" \
  -o <edit_dir>/bridge/
```

產出：
- `bridge/words_output.json` — 精剪後**每個字**在輸出時間軸的 `start/end/text`（給卡拉OK字幕逐字高亮用）。
- `bridge/beats.json` — 每個觸發語第一次出現的輸出時間點 `at`（給字卡/彈出覆蓋層對齊用）。

**payoff 對齊鐵則**：字卡的「落定畫格」要壓在說到觸發字的瞬間，所以動畫**起點 = `at − reveal_duration`**（提前 reveal 秒數開始，動畫收尾正好卡在那個字）。這條規則沿用 video-use，橋接腳本已把 `at` 算好，reveal 提前量在 hyperframes 端設。

### STEP 4 · 生動態圖（委託 hyperframes，先 Plan Mode 再寫 HTML）
把 `beats.json` / `words_output.json` 當時間表交給 hyperframes。**先進 Plan Mode**：列出每個動態圖節拍、對應輸出時間點、視覺規格（液態玻璃卡、卡拉OK字幕、彈出層），使用者核准後才寫 composition HTML。多個動態圖 → **平行 sub-agent 各做一個**（video-use Hard Rule 10；每個 sub-agent 一個檔、輸出絕對路徑、prompt 自足）。

兩種合成架構，開工前選一種（詳見 `references/bridge-spec.md`）：
- **架構 A（預設・最穩）**：hyperframes 把每個節拍渲染成**透明疊層 clip**，寫回 `edl.json` 的 `overlays: [{file, start_in_output, duration}]`，由 **video-use `render.py` 合成**（自動 PTS 對齊、字幕最後燒）。最大化重用、最少踩坑。
- **架構 B（hyperframes 主控）**：把精剪底片當 `<video>` clip 匯入 hyperframes composition，動態圖與卡拉OK字幕當 clip 疊上，用 **hyperframes 自己預覽/輸出**。享有 Studio 互動時間軸（對應教學步驟 5），但要自己管字幕層級。

### STEP 5 · 預覽 → 核准 → 輸出
- 架構 A：`render.py --preview`（720p 快版）給使用者看；核准後出全質。
- 架構 B：`npx hyperframes check` 過後 `npx hyperframes preview` 給 Studio 時間軸連結；核准後 `npx hyperframes render --quality high --output final.mp4`。
- **自我驗收**（沿用 video-use）：抽首2s／尾2s／2~3中點，檢查字卡對齊、字幕沒被疊層蓋掉、grade 一致、`ffprobe` 對時長。不滿意不交件。

## Hard Rules（跨引擎正確性，違反＝無聲壞片）

繼承兩引擎的硬規則，加上橋接特有：

1. **時間軸座標統一用「輸出時間軸」**（精剪後、concat 後）。任何字卡/字幕時間點都經 `build_beats.py` 換算，別直接用原始片時間戳——剪過就對不上。
2. **架構 A：字幕永遠最後燒**（在所有 overlay 之後）。hyperframes 疊層是 `overlays`，master.srt 是 `subtitles`，交給 render.py 自動排序，別自己把字幕燒進底片。
3. **payoff 對齊**：字卡起點 = `beats.at − reveal_duration`。少了這個提前量，動畫看起來會「慢半拍、與旁白脫節」。
4. **精剪決策要先白話核准**才動 `edl.json`；動態圖要先 Plan Mode 核准才寫 HTML。兩道 gate 都不可跳。
5. **平行 sub-agent 做多個動態圖**，一個 agent 一個檔、prompt 自足、輸出絕對路徑，不互相覆蓋。
6. **重用不重造**：需要轉錄/剪點/ffmpeg/hyperframes 合約時，讀該引擎 SKILL.md，不在本 skill 內另寫一份。
7. **產物全部寫 `<edit_dir>/`**，橋接產物集中在 `<edit_dir>/bridge/`。

## 常見踩坑

- **字卡慢半拍** → 忘了 payoff 提前量（Rule 3），或用了原始片時間戳沒換算（Rule 1）。
- **字幕被字卡蓋住** → 架構 A 沒讓 render.py 最後燒字幕；架構 B 沒把字幕 track 放最上層 z-index。
- **卡拉OK逐字高亮抖動/對不上** → 用了 phrase 級而非字級（type=='word'）時間戳；`words_output.json` 才是字級。
- **hyperframes 底片播放黑畫面** → 架構 B 的 `<video>` 必須是 host root 直屬子節點（hyperframes-core 合約），別包進 sub-comp template。
- **重轉錄浪費時間/額度** → 逐字稿依來源快取，來源沒改就別重轉（video-use 規則）。
- **觸發語找不到節拍** → `beats.json` 該筆 `at` 為 null；換更精確的觸發片語，或改用 `words_output.json` 手挑時間點。

## 相關

- 引擎：`video-use`（精剪合成）、`hyperframes` 家族（動態圖/Studio/輸出）。
- 鄰近：`talking-head-short-video`（橫轉直上字幕，單引擎即可，不需本總監）。
- 路由：影片叢集見 `references/routing-video.md`。
- 橋接技術細節：`references/bridge-spec.md`。
