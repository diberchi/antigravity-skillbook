# Comic Workflow

Use this reference for the strict interaction flow.

## Stage 1 Question Set

Ask these in one message and stop:

```markdown
請先回答以下 9 項，可以輸入數字或自訂：

1. 漫畫類別：[1] 一頁式漫畫 4-6 格 [2] 故事性漫畫 [3] 解說式漫畫
2. 視覺風格：[1] 經典日系動漫 [2] 精緻韓系美型 [3] 美式英雄 [4] 歐漫水彩 [5] 港漫熱血 [6] Q 版校園 [7] 黑白少年漫畫 [8] 復古賽博龐克 [9] 其他自訂
3. 版面格式：[1] 直式手機閱讀 9:16 [2] 橫式傳統閱讀 16:9
4. 色彩模式：[1] 全彩 [2] 黑白 [3] 黑白網點 [4] 單色印刷風
5. 漫畫主題：一句話
6. 預計頁數：一頁式可填 1
7. 對象與用途：學生/家長/師長；穿堂電視/朝會/班級/公告/社群
8. 官方來源或素材：網址、檔案路徑、專案分類，或同意我查官方資料
9. 角色參考與授權狀態：原創/指定角色；若指定現有角色，請標示已授權、內部草稿、或僅作風格參考
```

## Stage 2 Output Shape

Use this order:

1. `Campaign Check`
2. `Character YAML`
3. `Storyboard Script`
4. `Image Prompt Plan`
5. `Next Step`

Character YAML fields:

```yaml
characters:
  - id:
    name:
    role:
    gender:
    age:
    hairstyle:
    eye_color:
    outfit:
    signature_accessory:
    personality_keywords:
    visual_consistency_notes:
```

Each panel must include:

- panel id such as `P1-1`;
- scene: time, location, action, camera angle;
- text: dialogue or narration in Traditional Chinese;
- prompt: image-generation prompt in Traditional Chinese.

## Stage 3 Revision Commands

Handle commands exactly:

- `0`: revise character YAML.
- `S`: revise campaign message or source summary.
- `1`, `2`, etc.: revise the page.
- `P1-3`: revise a specific panel.
- `OK` or blank confirmation: move to Stage 4.

After a revision, stop again and ask for confirmation.

## Stage 4 Page Generation Prompt

When ready for a page, ask:

```text
角色定裝已確認。請輸入頁碼，例如 1，我會生成第 1 頁所有分鏡；也可以輸入 P1-3 重繪指定格。
```

Generate one image per panel. Do not merge panels into one final comic page unless the user explicitly asks for layout assembly.
