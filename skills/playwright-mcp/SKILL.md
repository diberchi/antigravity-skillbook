---
name: playwright-mcp
description: 微軟官方 Playwright MCP 協議伺服器。讓 AI Agent 透過無障礙輔助樹直接操控真實瀏覽器，支援跨網頁導航、表單輸入、非侵入式爬蟲與 E2E 測試。當使用者提到「Playwright MCP」「瀏覽器 MCP」「agent 操控瀏覽器」「playwright-mcp」時載入。
---

# Microsoft Playwright MCP (瀏覽器自動化協議)

由微軟官方發布的 Model Context Protocol 伺服器，將 Playwright 瀏覽器自動化能力封裝為標準 MCP 工具，供 Claude Desktop、Cursor、Antigravity 等 AI Agent 即插即用。

---

## 🚀 註冊與設定方式

專案倉庫：`https://github.com/microsoft/playwright-mcp`

### 在 MCP 配置中加入 (mcp_config.json)：
```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx.cmd",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

### 常用核心工具：
- `navigate`: 開啟指定網址
- `click`: 點擊頁面指定元素
- `fill`: 填寫文字欄位
- `snapshot`: 擷取當前頁面無障礙結構樹（Accessibility Tree）
- `evaluate`: 執行自訂 JavaScript
