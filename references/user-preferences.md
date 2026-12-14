# User Preferences For Chrome Themes

Apply these rules in priority order when they conflict with older habits.

## Highest priority

1. **Solid-color theme from a color card, no background image.** Map the card's colors to flat Chrome surfaces only. Never set `theme.images.theme_ntp_background`; the new tab page stays a flat sampled color.
2. **Store screenshot 1 is a real installed screenshot.** Use deterministic same-color redaction. Do not draw an HTML browser mockup and do not use AI redraw.
3. **Never package unless creating a remote repository or the user explicitly asks.** When creating a remote repo, package one upload zip and give one short English store description in the same turn.
4. **Store description means one short English paragraph for the description field.** Do not provide a separate summary unless asked.
5. **GitHub addresses must be clickable Markdown links.** Never put a bare URL only in a code block.
6. **Category is not an approval gate.** Discuss traffic/discovery, not compliance risk.

## Production preferences

- Version remains `1.0.0` during visual iteration.
- Logo is 128×128 only, under `logo/`.
- Use flat vector logos: solid fills, no gradients, no highlights, no outlines.
- Keep six logo candidates first; wait for a number before exporting the official icon.
- Logo must read on both the dark frame and the light page. If a pale disc creates a halo, remove the disc rather than adding a plate.
- Store intro/promo can be generated with headless browser; first screenshot cannot.
- Promo background must be outside the theme palette and distinct from every swatch.
- Large promo embeds the redacted screenshot with no shadow or backing plate.
- Small promo logo/title/copy must be visually centered as a group; inspect top/bottom whitespace.
- Real screenshot must fill 1280×800 with no color bars; stretch slightly if needed. Do not crop browser frame or window buttons.
- Window controls must be present. Real screenshots preserve them; legacy HTML mockups draw a three-cell caption panel.

## Color derivation rules

- Google mark, shortcut dots, caption panel, and address-bar pill are Chrome-derived. Sample them from the real screenshot.
- Warm pink NTP backgrounds tend to produce coral Google marks; purple-leaning pink tends to produce rose. Still sample, do not guess.
- Manifest `#FFFFFF` for omnibox does not guarantee Chrome renders white. Linen Hour rendered `#EDEDED`.
- Caption panel color has no fixed rule: light themes may darken, dark themes may brighten to lilac, mulberry rendered rose, rose-frond rendered mint. Sample it.

## Copy preferences

- User wants short, direct answers.
- User prefers one paragraph of English store description, typically 2–3 sentences: palette → readability → no wallpaper/scripts/permissions.
- Avoid long marketing copy, bullet lists, and repeated "summary" sections unless explicitly requested.

## Scope preferences

- Do not propose bulk fixing all historical themes. Only fix a theme when the user reports a real mismatch or asks for it.
- If proposing bulk work, state cost (install each theme, capture screenshot, sample colors) and let the user decide.
