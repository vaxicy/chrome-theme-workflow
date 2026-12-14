# Logo Candidates

## Generation

Produce six flat candidates. Every mark uses solid fills only: no gradients, highlights, outlines, shadows, or texture.

Common families:

- object: book, folio, leaf, berry, arch, flower
- abstraction: stacked bands, grid, monogram, folded paper
- theme-specific: don't copy a nearby theme's core composition

SVG cells are rendered by Playwright at 512×512 with `omit_background=True`, then reduced to 256×256 PNGs. Compose:

- `contact-light.png` on the NTP page color
- `contact-dark.png` on the frame color
- `inline-strip.png` for quick scanning

## Readability checks

Inspect every candidate on both backgrounds:

- Does any color disappear into the ground?
- Is there a pale disc around the mark that leaves a halo?
- Does it touch the canvas edge? The alpha bbox must stay at least 6 px from all edges.
- At 32×32, is the silhouette still distinct?
- Does the mark accidentally look like a plus sign, pie chart, or generic placeholder?

Fixes:

- Dark shape disappearing on dark ground → add a pale/khaki base disc or swap to a pale fill.
- Pale shape disappearing on pale page → use the mid or dark tone.
- Pale disc halo → remove the disc, enlarge the main shapes, or use a clearly contrasting disc with enough luminance difference.
- Edge touch → reduce coordinates or SVG scale.
- Too many details → remove small elements and enlarge the main silhouette.

## Export

- `logo.selected` in `theme.config.json` chooses the official candidate.
- Export exactly 128×128 to `logo/logo.png`.
- Keep candidates in `logo/candidates/` during selection; clean them only after release if the user asks or the project convention requires it.

Present all six candidate paths, then recommend 2–3 with one-line reasons. Stop and wait for the user's number.
