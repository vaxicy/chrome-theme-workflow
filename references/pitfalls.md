# Known Pitfalls

Read this before final QA.

## Palette and manifest

- A palette with no dark ink must get one outside the palette; otherwise text is unreadable.
- Don't assign two surfaces under 1.6:1 contrast to adjacent large areas.
- `#FFFFFF` in manifest does not mean Chrome paints a white omnibox. Linen Hour rendered `#EDEDED`.
- Dark toolbar, light page, and dark frame can have different ink colors. Keep roles explicit.

## Logo

- Cream/pale logos vanish on cream pages.
- Dark wine/navy logos vanish on dark promo backgrounds.
- Pale discs around logos create a "white edge" when the ground is similar; remove the disc at source, do not add a rounded plate.
- 03-like grid marks can accidentally look like plus signs; use two horizontal + two vertical bars for weave.
- Folded-disc marks can look like pie charts; draw a single folded corner instead.

## Real screenshots

- Coordinates must be recalibrated for every screenshot.
- Over-filling a rectangle creates a protruding step at the tab strip edge; preserve the 1 px antialiased row.
- Redaction that stops 5 px too early leaves an extension icon visible.
- Bookmark coverage that starts too far right leaves a favicon/lock at the left.
- Avatar row-by-row fill must sample a clean neighbor; solid fill may create a patch.
- Do not crop the browser frame to make 1280×800; stretch instead.

## Store assets

- Promo shadow behind the screenshot creates a protruding dark block; remove `box-shadow`.
- Intro background too close to a swatch makes a card look missing.
- Small promo group sitting too low needs a small upward shift.
- Large promo logo can disappear on a dark ground; remove it and enlarge the title if needed.
- AI pills shift shortcut positions by 10%+; use the real screenshot layout.
- Window caption panel must be present. Real screenshots preserve it; HTML mockups must draw a three-cell panel.

## Workflow

- Do not package on ordinary asset updates unless asked.
- Do not give a separate "summary" when asked for store description unless the user asks.
- Do not say a category will be rejected; category is discovery, not approval.
- Do not bulk-fix historical themes without explicit user approval.
