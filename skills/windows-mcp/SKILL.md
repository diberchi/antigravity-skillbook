---
name: windows-mcp
description: Windows 桌面級 AI Agent 控制協議 (Windows-MCP)。透過 UI Automation API 讓 AI 助理直接操控 Windows 10/11 的視窗、按鈕、檔案總管、滑鼠點擊與鍵盤輸入。當使用者提到「Windows-MCP」「windows mcp」「agent 操控 windows」「自動化桌面操作」時載入。
---

# Windows-MCP (桌面系統級 AI 控制協議)

基於 Model Context Protocol (MCP) 與 Windows UI Automation API 打造的橋接伺服器，讓 AI Agent 具備原生操作 Windows 桌面應用程式的能力。

---

## 🚀 註冊與設定方式

專案倉庫：`https://github.com/CursorTouch/Windows-MCP`

### 在 MCP 配置中加入 (mcp_config.json)：
```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "python",
      "args": ["-m", "windows_mcp.server"]
    }
  }
}
```

### 支援的核心桌面動作：
- `get_active_window`: 獲取當前聚焦視窗資訊與控制項樹
- `find_elements`: 透過名稱、AutomationID 搜尋桌面 UI 元素
- `click_element`: 點擊指定視窗控制項或座標
- `send_keys`: 向目標應用程式輸入文字或快速鍵
- `take_screenshot`: 擷取當前桌面畫面供視覺對照
