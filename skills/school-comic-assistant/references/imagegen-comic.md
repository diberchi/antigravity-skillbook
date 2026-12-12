# Imagegen Comic Workflow

Use this reference before generating images.

## Mode

Use the built-in image generation path by default. If the imagegen skill is available, follow its built-in mode and project-bound save-path policy.

Do not use CLI fallback unless the user explicitly asks for CLI/API mode or a requirement cannot be met with the built-in path.

## Character Model Sheet First

Before any panel generation, generate one character model sheet:

- front-facing full body;
- 3 expression busts;
- signature accessory;
- plain background;
- chosen visual style and color mode;
- no speech bubbles, no watermark, no logo.

Ask the user to confirm the model sheet before panels.

## Panel Prompt Structure

Use this structure for each panel:

```text
Use case: illustration-story
Asset type: school publicity comic panel
Primary request: <panel scene>
Subject: <final character appearance>
Style/medium: <chosen style>, <chosen color mode>, campus publicity comic
Composition/framing: <camera angle and panel framing>
Text (verbatim): "<Traditional Chinese dialogue or caption>"
Constraints: character appearance consistent with the confirmed model sheet; age-appropriate school publicity; clear readable composition; no logo; no watermark; no franchise title text
Avoid: gore, fear-based imagery, mockery, unsafe instructions, tiny unreadable text
```

If text accuracy is critical, generate a version with minimal or no embedded text and keep final wording in the layout reference markdown.

## Save Location

For this publicity project, save final assets under:

```text
07_簡報與輸出成品/漫畫宣導/YYYYMMDD_主題/
```

If the current project is different, create the closest project-local output folder and report it.

Required files:

- `角色定裝.png`
- `page01_panel01.png`
- `page01_panel02.png`
- one panel image per scripted panel
- `page01_組版參考.md` with panel order, dialogue, and prompt notes

For redraws:

- `page01_panel01-v2.png`
- `page01_panel01-v3.png`

Never overwrite existing files unless the user explicitly asks.

## Page Completion

After finishing a page, report:

- saved file paths;
- prompts used or a concise prompt set summary;
- any text-rendering issues;
- next options: next page, redraw a panel, or stop.
