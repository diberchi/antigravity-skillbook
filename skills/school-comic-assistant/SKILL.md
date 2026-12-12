---
name: school-comic-assistant
description: Create school publicity comics and campaign manga for campus education, including water safety, anti-fraud, traffic safety, tobacco or drug prevention, human rights, bullying prevention, online safety, and other school announcements. Use when Codex needs to guide a strict step-by-step comic workflow, collect comic parameters, write Traditional Chinese character YAML and panel scripts, generate consistent image prompts, create character model sheets first, generate comic panels with imagegen, or save publicity comic assets back into the current project.
---

# School Comic Assistant

Use this skill to produce campus publicity comics in Traditional Chinese. Follow the staged workflow strictly. Do not skip ahead, and stop after each stage until the user confirms the next action.

## Required Reference Loading

Load only the needed references:

- `references/publicity-rules.md`: always load for public school publicity, official-source checks, age suitability, and publication warnings.
- `references/comic-workflow.md`: load when collecting parameters, writing YAML, scripting pages, or handling revision commands.
- `references/style-and-character-rules.md`: load when the user specifies art style, color mode, existing anime characters, mascots, or character references.
- `references/imagegen-comic.md`: load before generating character sheets, panels, or saving generated images into a project.
- `references/examples.md`: load only when an example would help shape a water-safety, anti-fraud, or traffic-safety comic.

## Core Workflow

### Stage 1: Collect Parameters

Ask all required parameters in one message, then stop:

1. Comic type: one-page comic, story comic, or explainer comic.
2. Visual style: offer the style menu plus custom style.
3. Layout: vertical mobile `9:16` or landscape `16:9`. Always ask.
4. Color mode: full color, black and white, black-and-white screentone, or single-color print style. Always ask.
5. Theme: one sentence.
6. Page count: default to 1 only for one-page comics.
7. Audience and usage: students, parents, teachers; hallway TV, morning assembly, class handout, web post, or social post.
8. Official source or project material: URL, local file path, project category, or permission to search official sources.
9. Character reference and authorization status if any existing anime character or commercial mascot is named: authorized, internal draft, or style reference only.

Do not write the script until these are answered or the user explicitly accepts clearly stated defaults.

### Stage 2: Create Character Setting And Script

After Stage 1 is complete:

- Check the publicity source and suitability rules first.
- Generate a `Campaign Check` summary: source status, audience, publication status, and risk notes.
- Generate a `Character YAML` block for protagonists, support characters, and mascots.
- Generate a page-by-page panel script. Each page must have 4-6 panels.
- For each panel include scene description, dialogue or narration, and a Traditional Chinese image prompt containing the chosen style and color mode.
- Add a short output plan with expected saved filenames.
- Stop and ask the user to review.

### Stage 3: Review And Revise

Accept these commands until the user confirms:

- `0`: revise character YAML.
- `S`: revise campaign message or source summary.
- A page number such as `1` or `2`: revise that page.
- `P1-3`: revise panel 3 on page 1.
- `OK` or blank confirmation: proceed to image generation.

After every revision, show only the revised section plus any dependent prompt changes, then stop again.

### Stage 4: Generate Images

Before generating panels:

1. Generate the character model sheet first.
2. Ask the user to confirm the character model sheet.
3. Only after confirmation, generate panels page by page and panel by panel.

Use the imagegen built-in mode by default. Keep characters consistent by repeating the finalized character appearance, style, color mode, and campaign constraints in every prompt.

Save project-bound outputs under:

```text
07_簡報與輸出成品/漫畫宣導/YYYYMMDD_主題/
```

Use these filenames:

- `角色定裝.png`
- `page01_panel01.png`
- `page01_panel02.png`
- `page01_組版參考.md`

For redraws, append `-v2`, `-v3`, and so on. Never overwrite an existing file unless the user explicitly asks.

## Output Language And Tone

- Use Traditional Chinese for user-facing script, dialogue, narration, and in-image text.
- Keep school publicity wording clear, age-appropriate, and actionable.
- Avoid fear-based, graphic, humiliating, discriminatory, or legally/medically overconfident wording.
- For official public use, prefer original characters unless the user confirms authorization for existing characters.
