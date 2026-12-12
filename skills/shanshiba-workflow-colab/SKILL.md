---
name: shanshiba-workflow-colab
description: 山獅霸 AI 影片工作流（Google Colab / 本機混合版）。免本機高階顯卡，利用 Google AI 方案 Colab 算力跑 MiniMax-H3 做 AI 短片：本機準備、雲端生成、配音與後製成片。當使用者提到「山獅霸」「shanshiba」「minimax-h3 影片」「colab 影片工作流」時載入。
---

# 山獅霸 AI 影片工作流：Google Colab / 本機混合版 (MiniMax-H3)

本技能基於開源專案 [mathruffian-dot/shanshiba-workflow-colab](https://github.com/mathruffian-dot/shanshiba-workflow-colab)，旨在協助創作者免配備本機頂級顯卡（如 RTX 4090/5090），善用 Google AI 方案（Google AI Pro/Ultra 或隨用隨付）贈送的 Google Colab 雲端 G4（RTX PRO 6000 96GB）算力，自動化運行 **MiniMax-H3** 模型產出 24fps 帶有語音與音訊的高品質 AI 短片；亦支援具備 NVIDIA 顯卡環境的「本機 + 雲端雙軌並行 (Hybrid)」混合加速。

本地完整工具庫已部署於：`C:\AI\shanshiba-workflow-colab`

---

## 🎭 核心協作子技能庫

山獅霸工作流原生自帶三個專門的 AI Agent 創作技能，根據任務直接協同載入：

1. **`shanshiba-drama`**：AI 短劇編劇
   - 負責劇本發想、1–3 分鐘 Shorts 結構（0–3 秒抓馬節奏）、入戲條件、角色設定、分鏡排表（每鏡 ≤12 秒）與讀本試映。
2. **`rap-battle`**：AI 饒舌對決創作
   - 專門處理雙人角色饒舌對決，涵蓋 4 節結構（Verse/Hook/Punchline）、雙押/三押規則檢核、DJ 口白與音樂生成。
3. **`blender-previs`**：Blender 3D 鏡頭預演
   - 透過 Blender 白模與空間合約確認鏡頭運動、透視、視線方向與相機參數，產出首幀生成所需的精準提示詞包。

---

## 🎯 核心流水線

```
[本機] 劇本協作與分鏡排表 (shanshiba-drama)
  ➔ [本機] 角色定妝照與首幀生成 (Qwen-Image / Edit 2511)
  ➔ [本機] 語音生成與自動挑音 (BreezyVoice / VoxCPM2 / Ming-3.0)
  ➔ [決策] 執行 colab_plan.py 評估台數，使用者確認後啟動
  ➔ [雲端] 透過 Google Colab 推送運算 (MiniMax-H3 G4 執行個體)
  ➔ [本機] 自動拉回成片、畫質放大 (RTX VSR / FlashVSR) 與音畫剪輯組裝
```

---

## 📋 環境依賴與前置準備

### 1. 本地工具庫
- 代碼庫路徑：`C:\AI\shanshiba-workflow-colab`
- Python 3.12 (建議透過 `uv` 管理)
- Google Colab CLI (`google-colab-cli`)
- FFmpeg (用於影音合成與剪輯)

### 2. Google Colab 授權與 Windows 修補
```powershell
cd C:\AI\shanshiba-workflow-colab

# 1. 安裝 Colab CLI
uv tool install google-colab-cli

# 2. Windows 平台必須執行修補（避免 termios 當機）
python cloud/colab_cli_windows_patch.py

# 3. 進行 Google OAuth 授權與確認剩餘運算單元（終端機手動授權）
colab usage
```

---

## 🚀 常用操作指令

### 1. 硬體環境評估
```powershell
python C:\AI\shanshiba-workflow-colab\setup\detect_hardware.py
```

### 2. 開機前排程評估 (Agent 必做)
在開啟 Colab 前，務必先執行排程評估，向使用者回報預估台數、耗時與費用：
```powershell
python C:\AI\shanshiba-workflow-colab\cloud\colab_plan.py <spec 清單或鏡頭資料夾>
```

### 3. 純雲端跑 H3 (本機跑首幀與配音)
```powershell
# 啟動 G4 機器（純 H3 模式約 3.5 分鐘開機完成，預設啟動 2 個 ComfyUI 實例）
python C:\AI\shanshiba-workflow-colab\cloud\colab_h3.py start --h3-only

# 批次推送鏡頭渲染（完成後自動下載回本機 spec 旁）
python C:\AI\shanshiba-workflow-colab\cloud\colab_h3.py batch S01/spec.json S02/spec.json

# 審片或暫停時保持連線（避免 20 分鐘閒置收回）
python C:\AI\shanshiba-workflow-colab\cloud\colab_h3.py keepalive --minutes 20

# 確定不再使用 H3 時關機
python C:\AI\shanshiba-workflow-colab\cloud\colab_h3.py stop
```

### 4. 本機 + Colab 雙軌混合加速 (Hybrid)
若本機有 NVIDIA 顯卡且有 Google AI 訂閱：
```powershell
$env:H3_BACKEND="both"
python C:\AI\shanshiba-workflow-colab\pipeline\template_local\make_film.py h3 amb
```
本機與雲端共用同一佇列，邊跑邊動態平衡，大幅節省 45% 生成時間。

---

## 💡 AI Agent 協作規範

1. **開機前詢問確認**：執行 `colab_plan.py` 後，必須向使用者明確告知建議台數、預計耗時與預計扣除的運算單元（CCU），獲得使用者明確同意後方可開機。
2. **審片期間不隨意關機**：拍完至人工審片確認之間保持機器開啟，若要重拍直接送同台執行；待使用者明確表示「本批成片確認無誤」或「結束製作」才執行 `stop`。
3. **授權安全提醒**：告知使用者 MiniMax H3 授權地區排除條款及 Colab G4 常分派至美國/歐盟機房之背景資訊。
4. **子技能分工明確**：寫劇本找 `shanshiba-drama`、饒舌對抗找 `rap-battle`、空間構圖找 `blender-previs`。
