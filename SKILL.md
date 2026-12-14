---
name: chrome-theme-workflow
description: "Turn a favorite color card into a solid-color Chrome theme with no background image: sample the colors, check clashes, name the theme, generate a flat logo, redact a real installed screenshot into store art, write the README/store description, push to GitHub and build one upload zip. Use when the user shows a palette card they like and wants a Chrome theme made from it. 中文：把喜欢的色卡转成纯色 Chrome 主题（无背景图）：配色采样与撞色判断、命名、logo、实机截图脱敏、商店素材、README、推送与打包。"
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
compatibility: Agent Skills spec; works in WorkBuddy and CodeBuddy (install with install.py), plus Claude Code and Codex through the bundled entry adapters.
---

# Chrome Theme Workflow

## Overview

This skill encodes a repeatable production line for Chrome themes. Its main input is a color card the user likes: sample its colors into a **solid-color theme with no background image**, then produce a finished theme folder, real-screenshot-based store assets, a pushed GitHub repository, and a single store upload zip.

The workflow is deliberately staged. Do not collapse stages unless the user explicitly asks. Each stage has a visible deliverable and, at two points, requires user confirmation.

## When To Use

Trigger this skill when the user:

- Shows a color card or palette image they like and wants it turned into a Chrome theme.
- Asks whether the colors clash, asks for theme naming ideas, or asks to tune the flat surface colors of an existing solid-color theme.
- Provides an installed-theme screenshot so store assets can be produced.
- Asks to optimize a theme README, push to GitHub, package a 1.0.0 zip, or provide an English store description.
- Reports a Chrome theme asset defect: pale logo, missing window buttons, white edge around a logo, green letterbox bars, promo shadow, wrong Google color, or unresolved screenshot layout.

Do not use it for browser extensions, web apps, or general marketing images; use `store-asset-generator` for those.

## Prerequisites

- Python 3.10+. On Windows use `py -3`; on macOS/Linux use `python3`.
- `Pillow` for deterministic image work and `playwright` plus a local Chromium for logo/intro/promo rendering.
- `gh` CLI authenticated with GitHub for repository creation and push.
- A working Chrome profile where the theme can be loaded unpacked and a real screenshot captured.

Install Python dependencies with:

```bash
py -3 -m pip install pillow playwright
py -3 -m playwright install chromium
```

Install the skill into WorkBuddy and CodeBuddy (directory junction by default; restart the host afterwards to rescan skills):

```bash
py -3 install.py --hosts workbuddy,codebuddy
```

## Core Inputs

Every theme is driven by `<theme-dir>/theme.config.json`. Use `assets/templates/theme.config.template.json` as the starting point. Keep all theme-specific values in this file: palette, manifest colors, screenshot source path, redaction rectangles, store copy, GitHub slug, and upload-zip path.

Never hardcode screenshot coordinates into scripts. Sample every new screenshot and write the measured values into the config.

## Mandatory Stage Sequence

### 1. Palette and naming

When given a palette image:

1. Sample exact hex values from the image with Pillow; do not rely on visual estimates.
2. Compute relative luminance and pairwise contrast ratios.
3. Decide clash status. A single hue ramp or muted analogous palette is safe; one cool accent in a warm ramp is safe if small; two saturated opposing hues are not.
4. Identify no-text colors and derive a deep ink outside the palette when needed. Text on light surfaces should reach at least 4.5:1; 5:1+ is preferred.
5. Assign surface roles: frame, toolbar, NTP page, buttons, secondary buttons, links, accent.
6. List 10 theme names and folder slugs. Avoid every existing directory under `Chrome-themes/`. Recommend top 3.
7. Stop and wait for the user to choose a name.

Read `references/palette-and-naming.md`.

### 2. Scaffold and logo candidates

After a name is chosen:

1. Create `<theme-dir>/` and `theme.config.json`.
2. Run `scripts/init_theme.py <theme-dir>` to write `manifest.json`, `LICENSE`, `.gitignore`, `store-assets/store-description.txt`, and a README draft from templates.
3. Populate `logo.candidates` with 6 flat SVG candidates in the config.
4. Run `scripts/generate_logo_candidates.py <theme-dir>`.
5. Open `contact-light.png` and `contact-dark.png` and inspect readability on both surfaces.
6. Fix candidates that disappear, touch the canvas edge, look like a plus/chart/placeholder, or carry a pale disc that creates a visible halo.
7. Deliver candidate paths and recommend 2–3. Stop and wait for the user to choose a number.

Read `references/logo-candidates.md`.

### 3. Finalize logo and ask for a real screenshot

After a logo number is chosen:

1. Set `logo.selected` in the config.
2. Re-run `scripts/generate_logo_candidates.py <theme-dir>` to export `logo/logo.png` at 128×128.
3. Ensure `LICENSE` and `store-assets/store-description.txt` exist.
4. Commit locally with `scripts/push_theme.py <theme-dir> --commit-only` or an equivalent git commit.
5. Ask the user to load the unpacked theme in Chrome and provide a real screenshot from tab strip through shortcuts, including the window control buttons.

Do not generate store screenshots or promo tiles before receiving this screenshot.

### 4. Deterministic real-screenshot redaction

After the screenshot arrives:

1. Read the actual image dimensions.
2. Inspect zoomed crops of the tab strip, toolbar, bookmark bar, and profile avatar.
3. Measure exact redaction rectangles. Never reuse coordinates from another image.
4. Write `screenshot.source`, `screenshot.size`, `screenshot.redactions`, and `screenshot.avatar_row_fill` into the config.
5. Run `scripts/prepare_native_screenshot.py <theme-dir>`.
6. Visually inspect the output. Verify no personal bookmarks, extensions, avatars, or second-tab content remain; verify the real caption panel and browser frame are intact.
7. Stretch the source to 1280×800 with no letterbox bars and no cropping of the window controls.

Read `references/screenshot-redaction.md`.

### 5. Introduction and promo tiles

1. Fill `store_assets` in the config with a background outside the palette, title, copy, kicker, and swatches.
2. Run `scripts/generate_store_assets.py <theme-dir>`.
3. Inspect both promo tiles and the introduction image.
4. Enforce: no shadow/backplate behind the embedded screenshot; centered visual mass; no overflow; intro background distinct from every swatch.
5. If the logo has a pale disc that blends into the promo ground, remove the disc at the source rather than adding a rounded plate.

Read `references/store-assets-qa.md`.

### 6. README, push, package, and store copy

1. Complete `README.md` using the standard section order: centered logo, badges, large promo preview, Overview, Design Concept, Features, Screenshots, Installation, Store listing copy, Project structure, Regenerating assets, License.
2. Run `scripts/push_theme.py <theme-dir>` to init/commit/create/push the GitHub repo and print a clickable Markdown link.
3. Creating a remote repository triggers packaging. Run `scripts/package_upload.py <theme-dir>` and report the zip path.
4. Give one short English store description paragraph directly. Do not give a summary or bullet list unless the user asks.
5. State the GitHub address as a clickable Markdown link, never a bare code-block URL.

Read `references/release-workflow.md`.

## Hard Rules

- Solid colors only: the card's colors fill the frame, toolbar, NTP page, buttons, links and accent. No NTP background image — leave `theme.images.theme_ntp_background` unset; the new tab page stays a flat sampled color.
- Version stays `1.0.0` during production; never increment for visual fixes.
- Logo is exported only at 128×128 and stored under `logo/`.
- First store screenshot must be the real installed Chrome screenshot after deterministic redaction; no HTML browser mockup and no AI redraw.
- Window controls must be present. With real screenshots they are preserved from the source; with legacy HTML mockups they must be drawn as a three-cell caption panel.
- Google mark, shortcut dots, address-bar pill, and caption-panel colors must be sampled from the real screenshot when they affect store art. Never guess.
- Promo background must be outside the palette and visually distinct from every swatch.
- Large promo embeds the same redacted screenshot with no shadow, no shadow bar, and no backing plate.
- Small promo has no rounded plate and no logo halo. Fix logo source instead of adding a plate.
- Store description means one short English paragraph for the Web Store description field. The user does not want a separate summary unless explicitly asked.
- Category is a discovery choice, not an approval gate. Do not claim a category will be rejected.
- When only updating assets without creating a new remote, do not package unless explicitly asked.

## Known Pitfalls

Read `references/pitfalls.md` before final QA. It contains the recurring defects: pale logo on pale page, dark logo on dark promo, green letterbox bars, caption panel mismatch, AI pill layout shifts, address-bar color not equal to manifest, and screenshot seams from over-filled rectangles.

## Resource Map

- `references/user-preferences.md` — consolidated user preferences and priority order.
- `references/palette-and-naming.md` — color math, role assignment, naming.
- `references/logo-candidates.md` — candidate generation and visual QA.
- `references/screenshot-redaction.md` — real screenshot calibration and redaction.
- `references/store-assets-qa.md` — intro/promo layout rules.
- `references/release-workflow.md` — README, git, package, store copy.
- `references/pitfalls.md` — recurring failure modes.
- `scripts/` — config-driven helpers for each deterministic step.
- `assets/templates/` — manifest, config, README, LICENSE, and gitignore templates.
- `adapters/` — Codex and Claude Code entry snippets; WorkBuddy and CodeBuddy read `SKILL.md` directly from their skills folders.
- `install.py` — links this one clone into WorkBuddy, CodeBuddy, Claude Code and Codex.
