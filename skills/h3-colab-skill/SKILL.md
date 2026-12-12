---
name: h3-colab-skill
description: H3 多模態生成 Skill（Google Colab GPU）。免本機顯卡，利用 Colab GPU 跑 MiniMax H3 進行圖片生成/編輯（最多8張圖對位）、角色+場景+聲音生成會說話的影片、影片延伸續演、語音合成 (TTS)。當使用者提到「H3 多模態」「h3-colab」「minimax h3 影片」「colab 生圖生影片」「角色說話影片」時載入。
---

# H3 多模態生成 Skill (Google Colab GPU)

本技能基於開源專案 [dseditor/h3-colab-skill](https://github.com/dseditor/h3-colab-skill)，讓 AI 代理（Antigravity、Claude、Codex 等）接管繁瑣流程，本機完全不需要高階顯示卡，直接利用使用者的 **Google Colab GPU** 運行 **MiniMax H3** 進行多模態內容創作。

---

## 🎯 核心生成能力

1. 🖼️ **圖片生成與編輯**：
   - 文生圖 (Text-to-Image)
   - 拿最多 **8 張參考圖** 混合編輯：換表情、換衣服、更換畫風、把特定角色融入新背景。
2. 🎬 **角色說話影片 (Ref2VA)**：
   - 輸入「角色照 + 場景圖 + 參考聲音」，生成嘴型對齊、動作自然的會說話影片。
   - 支援頭尾格過渡、純文字轉影片。
3. 🎞️ **影片延伸 (Video Extend)**：
   - 接續上一段結尾畫面繼續往下演，自動平滑拼接原片。
4. 🎙️ **聲音與配音 (TTS & Voice Clone)**：
   - 依照文字描述設計聲音特質（年齡、性別、語調）。
   - 支援 Zero-Shot 音色參考：拿一段音訊當音色範本說出全新台詞。

---

## 📋 環境依賴與前置準備

### 1. 必備工具
- **Python 3.12**
- **Google Colab CLI** (`google-colab-cli`)
- **FFmpeg**

### 2. Colab 帳號認證（只需做一次）
在 PowerShell 中執行：
```powershell
# 1. 安裝環境與 Colab CLI
uv python install 3.12
uv tool install --python 3.12 google-colab-cli

# 2. 進行 Google OAuth 授權與用量檢查
colab --auth=oauth2 usage
```

---

## 🚀 本地專案克隆與腳本位置

專案倉庫：`https://github.com/dseditor/h3-colab-skill`

```powershell
# 克隆至本地
git clone https://github.com/dseditor/h3-colab-skill.git
cd h3-colab-skill

# 查看 Agent 安裝指引
type INSTALL_FOR_AGENTS.md
```

---

## 💡 AI 代理執行準則
1. **職責切分**：AI 負責理解使用者需求、生成精準提示詞、整理素材清單；所有重型模型推理一律推送到 Colab GPU 執行。
2. **素材下載路徑**：生成之圖片、音訊與 MP4 影片，自動儲存至當前專案的 `output/h3/` 目錄中，並以時間戳標記。
3. **運算安全**：任務結束後提醒使用者檢查 Colab Session 狀態，避免運算額度額外空轉。
