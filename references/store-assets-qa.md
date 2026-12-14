# Store Assets QA

## Outputs

- `store-assets/screenshots/en/screenshot-1-browser.png` — redacted real screenshot, 1280×800
- `store-assets/screenshots/en/screenshot-2-introduction.png` — palette introduction, 1280×800
- `store-assets/promo/1400x560.png` — large promo
- `store-assets/promo/440x280.png` — small promo

## Introduction image

- Background must be outside the palette and visually distinct from every swatch.
- Use a three-column swatch grid for six colors, or two columns for five.
- Order swatches dark → light unless the user asks otherwise.
- Include title, subtitle, kicker, and a short footer.
- Assert the content fits: `scrollHeight <= clientHeight`.
- If the logo disappears into the dark background, remove it from the header and left-align the title instead.

## Large promo

- Left: logo, display title, two-line copy, kicker.
- Right: the same redacted screenshot used in screenshot 1.
- Embed at 800×500 or another ratio-preserving size that fits with margin.
- No `box-shadow`, no shadow bar, no extra backplate behind the screenshot.
- Keep the group visually centered as one composition.

## Small promo

- Center logo, title, short copy, and kicker as one visible group.
- Check top and bottom whitespace after export; shift up if the group sits low.
- No rounded rectangle behind the logo.
- If the logo has a pale disc that blends with the ground, remove the disc from the logo source and regenerate the official icon.

## Visual QA loop

1. Generate.
2. Open every PNG.
3. Check overflow, overlap, alignment, center of mass, contrast.
4. Fix config or script.
5. Regenerate and inspect again.

Never claim the assets are done after a script exits successfully. Visual inspection is mandatory.
