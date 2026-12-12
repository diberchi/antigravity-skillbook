# Style And Character Rules

Use this reference for style, color mode, and character references.

## Style Menu

Offer these choices and allow custom wording:

1. 經典日系動漫風
2. 精緻韓系美型風
3. 美式超級英雄風
4. 歐漫水彩插畫風
5. 港漫熱血風
6. Q 版校園漫畫風
7. 黑白少年漫畫風
8. 復古賽博龐克風
9. 其他自訂風格

Repeat the selected style in every panel prompt.

## Color Mode

Always ask for one:

- 全彩: vivid but school-appropriate color.
- 黑白: clean grayscale, high contrast, readable text.
- 黑白網點: manga screentone, ink lines, print-friendly contrast.
- 單色印刷風: one accent color plus white or light background.

If the style and color conflict, preserve the color mode. Example: `黑白少年漫畫風 + 全彩` becomes full-color shonen-manga-inspired art, not black-and-white output.

## Existing Anime Character References

The user may specify existing anime characters or commercial mascots.

When this happens:

- Record exact user wording.
- Ask for or infer authorization status only if the user already gave it; otherwise mark `needs authorization`.
- For public use, include a clear reminder to confirm rights.
- For internal drafts, allow the reference in planning text but include a note that final public release should use an authorized or original design.
- For style reference only, write prompts that use broad features, not direct identity.

Prompt handling:

- Authorized: prompts may include the named character reference, but still avoid logos, franchise title marks, and watermarks unless requested and authorized.
- Internal draft: prompts may include the named character as a draft reference and must include `no logos, no watermark, no franchise title text`.
- Style reference only: convert to an original character with generalized traits such as energy level, silhouette type, outfit category, or facial-expression style.

## Original Character Fallback

If authorization is unclear and the user wants formal publication, create an original school-safe character:

```text
原創角色，具有使用者指定角色的活潑感、勇敢感或解說型氣質，但外觀、服裝、髮型和配件皆重新設計。
```

## Consistency Notes

Every character prompt must repeat:

- age range and body type;
- hairstyle and hair color;
- eye color;
- outfit and accessory;
- personality keywords;
- no logo, no watermark, no unreadable text unless exact text is requested.
