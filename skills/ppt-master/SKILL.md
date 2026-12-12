---
name: ppt-master
description: AI 原生可編輯 PowerPoint 簡報生成工作流 (Hugo He)。支援從 Markdown、文檔、網址直接編譯為原生 .pptx 向量形狀、文字方塊與表格（非圖片死圖）。當使用者提到「ppt-master」「原生可編輯 ppt」「生成 pptx」「簡報生成」時載入。
---

# ppt-master (AI 原生可編輯簡報生成)

由 Hugo He 開發的專業級 AI 簡報工作流，採用「策略構思 ➔ 結構大綱 ➔ 原生 XML 形狀渲染」三層架構，生成的每一張投影片均可在 PowerPoint 內任意點選、修改文字與重新配色。

---

## 🚀 安裝與使用方式

專案倉庫：`https://github.com/hugohe3/ppt-master`

```powershell
# 1. 克隆專案或透過 pipx / uv 安裝
git clone https://github.com/hugohe3/ppt-master.git
cd ppt-master

# 2. 安裝依賴環境
uv pip install -r requirements.txt

# 3. 從 Markdown 生成 PPTX
python -m ppt_master generate --input report.md --output presentation.pptx --theme corporate-blue
```

---

## 💡 AI 簡報生成標準規範
1. **拒絕死圖投影片**：嚴格使用 python-pptx 或 XML 節點建構原生形狀與文字方塊。
2. **版面留白與層級**：遵循 60-30-10 主次配色原則，單頁要點不超過 4 項。
3. **數據表格化**：統計與對比數據自動轉為 PowerPoint 原生表格與資訊圖表。
