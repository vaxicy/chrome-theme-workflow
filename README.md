# Chrome Theme Workflow

> See a color card you like? Turn it into a Chrome theme — solid colors only, no background image. Six staged steps from measured swatches to a pushed repo, with two confirmation points.

<p align="center">
  <img src="https://img.shields.io/badge/Agent%20Skills-skill-blue.svg" alt="Agent Skills">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Pillow-required-orange.svg" alt="Pillow">
  <img src="https://img.shields.io/badge/Playwright-required-orange.svg" alt="Playwright">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT">
</p>

**English** | [简体中文](README.zh-CN.md)

An **Agent Skill** built for one specific job: you show it a color card you like, and it turns that card into a Chrome theme. It handles the whole production line — palette clash check, naming, flat logo candidates, deterministic redaction of a real installed screenshot, Chrome Web Store screenshots and promo tiles, README, GitHub push and the single store upload zip.

One clone, four hosts: **WorkBuddy**, **CodeBuddy**, Claude Code and Codex all read the same `SKILL.md` + `scripts/` + `references/` folder.

---

## From a color card to a theme

| You give | You get |
|---|---|
| A color card / palette image you like (screenshot, PNG, or hex values) | A Chrome theme whose frame, toolbar, NTP page, buttons, links and accent come from that card |
| Two quick decisions: a theme name and a logo candidate | A 128×128 flat logo, README, GitHub repo, real-screenshot store art and one upload zip |

> **Solid-color theme, no background.** The card only supplies colors. No NTP background image is generated or added to the manifest — `theme.images.theme_ntp_background` stays unset and the new tab page is a flat sampled color. Store screenshots come from a real installed theme, never from an invented backdrop.

---

## Install

### One command, every host on the machine

```bash
git clone https://github.com/vaxicy/chrome-theme-workflow.git
cd chrome-theme-workflow
py -3 install.py
```

`install.py` probes the skill directories that exist on this machine and links into all of them:

```text
skill   : /path/to/chrome-theme-workflow
command : install (link)

  workbuddy  WorkBuddy       link  ~/.workbuddy/skills/chrome-theme-workflow
  codebuddy  CodeBuddy       link  ~/.codebuddy/skills/chrome-theme-workflow
  claude     Claude Code     link  ~/.claude/skills/chrome-theme-workflow
  codex      OpenAI Codex    link  ~/.codex/skills/chrome-theme-workflow
```

Default mode is **`link`** (Windows directory junction / POSIX symlink), so the clone stays the single source of truth — one `git pull` updates every host at once. `--copy` writes independent copies instead; if a host cannot hold a link the installer falls back to a copy and says so.

To install only the two main hosts:

```bash
py -3 install.py --hosts workbuddy,codebuddy
```

| Flag | Effect |
|---|---|
| `--hosts workbuddy,codebuddy` | Only these hosts (choices: `workbuddy`, `codebuddy`, `claude`, `codex`) |
| `--copy` | Independent copies rather than links |
| `--mode link\|copy` | Explicit mode; `link` is the default |
| `--list` | Show what was detected, change nothing |
| `--dry-run` | Print the plan without writing |
| `--uninstall` | Remove the skill from the selected hosts |
| `--force` | Replace a destination that holds something else |

A destination that already holds this skill is replaced. A destination that holds something else is left alone and reported — `--force` overrides that. Restart the host afterwards so it rescans its skills folder.

### Host skill directories

| Host | User level | Project level |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/` | `.workbuddy/skills/` |
| CodeBuddy | `~/.codebuddy/skills/` | `.codebuddy/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `$CODEX_HOME/skills/` (default `~/.codex/skills/`) | `.codex/skills/` |

⚠️ Folder name must equal the `name` field in `SKILL.md` (`chrome-theme-workflow`). If you rename the folder, update the frontmatter too.

### Manual install (Windows, no admin rights)

```powershell
cmd /c mklink /J "%USERPROFILE%\.workbuddy\skills\chrome-theme-workflow" "C:\src\chrome-theme-workflow"
cmd /c mklink /J "%USERPROFILE%\.codebuddy\skills\chrome-theme-workflow" "C:\src\chrome-theme-workflow"
```

On macOS / Linux use `ln -s <source> <destination>`. WorkBuddy and CodeBuddy discover the skill from the folder directly; Claude Code and Codex can also use the entry lines in `adapters/`.

### Requirements

```bash
py -3 -m pip install pillow playwright
py -3 -m playwright install chromium
```

- Python 3.10+ (developed on 3.14). On Windows, `py -3` is reliable when the `python` alias is broken.
- `gh` CLI authenticated with GitHub — used for repo creation and push.
- A Chrome profile where the theme can be loaded unpacked, so a real screenshot can be captured.

---

## What the skill does

The workflow is deliberately staged. Do not collapse stages; two of them stop for the user's confirmation.

| Stage | Deliverable | Stops? |
|---|---|---|
| 1. Palette and naming | Sampled hex values, contrast math, 10 names + slugs, top 3 recommended | ✅ choose a name |
| 2. Scaffold and logo candidates | `theme.config.json`, manifest/LICENSE/README draft, 6 flat SVG candidates | ✅ choose a logo |
| 3. Finalize logo and request screenshot | `logo/logo.png` at 128×128, local commit, request for a real installed screenshot | — |
| 4. Real-screenshot redaction | Measured redaction rectangles, 1280×800 screenshot with no letterbox | — |
| 5. Introduction and promo tiles | Intro image + 1400×560 / 440×280 promos from the same redacted screenshot | — |
| 6. README, push, package | Finished README, GitHub repo, one upload zip, one English store description | — |

Every theme is driven by `<theme-dir>/theme.config.json`. Palette, manifest colors, screenshot source, redaction rectangles, store copy, GitHub slug and zip path all live there — never hardcode screenshot coordinates into scripts.

---

## Hard rules

- Solid colors only: no NTP background image. `theme.images.theme_ntp_background` stays unset; the new tab page uses the sampled flat color.
- Version stays `1.0.0` during production; never bump it for visual fixes.
- The first store screenshot is the real installed Chrome screenshot after deterministic redaction — no HTML browser mockup, no AI redraw.
- Window controls must be present; sample their colors and the Google mark from the real screenshot.
- Logo exports at 128×128 only, under `logo/`. No pale disc, no white halo, no rounded plate in promos.
- Promo background must be outside the palette and distinct from every swatch; large promo embeds the redacted screenshot with no shadow or backplate.
- Store description means one short English paragraph for the Web Store description field — no separate summary.
- Creating a remote repository triggers packaging; ordinary asset updates do not.

The recurring defects (green letterbox bars, caption-panel mismatch, pale logo on pale page, over-filled redaction seams, …) are catalogued in `references/pitfalls.md`.

---

## Layout

```text
chrome-theme-workflow/
├── SKILL.md                       skill definition: triggers + mandatory 6 stages
├── install.py                     one-command installer for every host on the machine
├── README.md / README.zh-CN.md    this document
├── LICENSE
├── adapters/
│   ├── AGENTS.md.snippet          Codex entry line
│   └── CLAUDE.md.snippet          Claude Code entry line
├── assets/templates/              manifest, config, README, LICENSE, gitignore templates
├── references/                    preferences, palette/naming, logo, redaction,
│                                  store-assets QA, release workflow, pitfalls
└── scripts/
    ├── common.py                  shared config/image helpers
    ├── init_theme.py              write manifest + folder skeleton from templates
    ├── generate_logo_candidates.py
    ├── prepare_native_screenshot.py
    ├── generate_store_assets.py
    ├── push_theme.py              git init / commit / create remote / push
    └── package_upload.py          build the single upload zip
```

## License

MIT — see [LICENSE](LICENSE). Generated themes keep their own license as written into each theme folder by `init_theme.py`.
