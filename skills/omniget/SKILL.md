---
name: omniget
description: OmniGet - 基於 Rust + Tauri 2.0 的新世代全能下載管理器。yt-dlp 的現代化 GUI 前端，支援 YouTube、社群媒體、音樂以及線上課程平台（Udemy 等）的高速批次下載與本機多媒體轉檔。當使用者提到「OmniGet」「omniget」「影音下載器」「課程下載」「yt-dlp gui」時載入。
---

# OmniGet (新世代全能下載管理器)

由 OpenSelena 打造的極致輕巧、極速開源下載工具，結合 Rust 的強大底層效能與 Svelte 的現代直覺介面，支援全球超過 1,800 個音視頻網站與主流在線教學平台。

---

## 🚀 下載與安裝方式

專案倉庫：`https://github.com/OpenSelena/omniget`

### 1. 安裝預編譯桌面版 (Windows)
- 前往 GitHub Release 頁面下載最新版 `.msi` 或獨立可執行檔。
- 或透過 Scoop / Winget 快速安裝：
  ```powershell
  winget install OpenSelena.OmniGet
  ```

### 2. 開發者本地編譯
```powershell
# 克隆專案
git clone https://github.com/OpenSelena/omniget.git
cd omniget

# 安裝前端與 Rust Tauri 依賴
npm.cmd install
npm.cmd run tauri build
```

---

## 🎯 核心功能亮點
- **廣泛平台支援**：底層整合最新版 `yt-dlp` 與 `ffmpeg`，自動抓取最高解析度 4K/8K 視頻與高品質音軌。
- **線上課程批次解析**：外掛模組支援 Udemy、Hotmart 等課程章節自動依序下載與目錄整理。
- **極致輕量**：採用 Tauri 2.0 框架，記憶體佔用遠低於傳統 Electron 應用。
