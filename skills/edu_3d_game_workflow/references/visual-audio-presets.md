# 視覺與音效預設值（〈鳥〉實際使用，新專案由此微調而非重猜）

## 渲染與後製（`game.html:457`、`:1376`）
- `WebGLRenderer({antialias:true, powerPreference:'high-performance'})`，`setPixelRatio(min(devicePixelRatio,1.6))`
- 陰影 `PCFSoftShadowMap`；色調 `ACESFilmicToneMapping`；曝光由 ENV 的 `exp` 控制（0.8～1.05）
- 相機 `PerspectiveCamera(62°, near .05, far 600)`；霧 `FogExp2`
- 後製鏈：`RenderPass → UnrealBloomPass(strength .32, radius .55, threshold .88) → OutputPass → 自訂 grade`
- grade：暗角（0.68～1）、飽和 ×0.88（`desat` 可再降，冬日用）、色偏 `(1.03,1.0,.95)` 暖調、噪點 ±0.015
- 地面、牆、瓦等材質用 `surface(name, glsl, params)` 程式化 shader + `NOISE`，不用外部貼圖

## 光影預設 `ENV`（共 8 組）（`game.html:639`）
鍵：`hz`地平線色、`zn`天頂色、`sunC/sunI/sunD`、`hemiS/hemiG/hemiI`、`fog/fogD`、`exp`、`stars`、`cloud`、`lamp`（燈籠強度）。

| 名稱 | 用於 | sunI | hemiI | fogD | exp | 特徵 |
|---|---|---|---|---|---|---|
| hutong | 第一幕清晨 | 3 | .55 | .014 | .82 | 暖金陽光、米色霧 |
| dawn | 第二幕黎明 | 2.4 | .7 | .016 | .85 | 粉橘地平線，燈 .25 |
| noon | 時間流逝 | 3.4 | .75 | .008 | .8 | 近乎直射，藍天 |
| night | 杜鵑夜 | .35 | .35 | .025 | 1.0 | 星空 1、燈 2.2 |
| field | 第三幕白晝 | 3.2 | .65 | .006 | .82 | 清透，綠地 |
| winterDawn／winterDusk／winterNight | 第四幕 | 1.3／1.7／.3 | .95／.6／.4 | .025／.025／.03 | .88／.95／1.05 | 灰藍低飽和、雲 .9 |

原則：換場景用 `setEnv(name, 秒數)` 插值（`lerpEnv`），不要硬切；夜與冬夜才開 `stars`。

## 配樂（`game.html:1563` `TRACKS`、`:1819` `BGM_OF`）
- 檔案 `music/<名稱>.mp3`，循環，音量固定 0.2（`MUSIC.vol()`），靜音／鎖環境音／duck 時為 0。
- 全遊戲兩條主旋律（`title` 輕、`title2` 暖亮多鳥聲）+ 三段插曲（`noon`、`night`、`winter`）；不要每關換曲。
- `BGM_OF=[[起始站號,曲名],…]`，取 `id>=起始` 的最後一項。
- 程式合成環境音：`TRACKS` 以五聲音階（D 宮 293.66…）控制音符、間隔、樂器（pluck/bow/flute/pizz/bell/pad/drone）；`SND`、`AUP` 為各場景環境音；夜與冬用較低音階。
- 重點錄音播放前呼叫 `holdAmbience(true)`／`MUSIC.duck(true)`，結束後還原。
- 配樂提示詞寫進 `背景音樂提示詞.md`，每首記錄：用途、情緒、樂器、速度、時長、是否可循環。

## 音效
- 短音效 `SFX.click/correct/gong/flap…`，由 `audio/sfx.js`（`window.BIRD_SFX`，`pack_sfx.py` 產生）與 WebAudio 合成。
- 實錄音檔放 `audio/*.mp3`，用 `SND.clip('檔名', 毫秒)`。
