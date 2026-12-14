# Chrome 主题工作流

> 看到喜欢的色卡，就把它变成一套 Chrome 主题——纯色，不加背景图。从配色量化到推送仓库，六步走完，其中两处停下来等你确认。

<p align="center">
  <img src="https://img.shields.io/badge/Agent%20Skills-skill-blue.svg" alt="Agent Skills">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Pillow-required-orange.svg" alt="Pillow">
  <img src="https://img.shields.io/badge/Playwright-required-orange.svg" alt="Playwright">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT">
</p>

简体中文 | [English](README.md)

这是一个 **Agent Skill**，专门做一件事：你给一张喜欢的色卡，它把色卡变成 Chrome 主题。配色撞色判断、主题命名、扁平 logo 候选、真实安装截图的确定性脱敏、商店截图与宣传图、README、GitHub 推送，以及唯一的上传 zip，都有现成流程。

一份代码，四个宿主：**WorkBuddy**、**CodeBuddy**、Claude Code 和 Codex 读的是同一份 `SKILL.md` + `scripts/` + `references/`。

---

## 从色卡到主题

| 你提供 | 得到 |
|---|---|
| 一张喜欢的色卡 / 配色图（截图、图片，或直接给色值） | 一套 Chrome 主题：边框、工具栏、新标签页、按钮、链接、强调色都取自这张卡 |
| 两次简单选择：主题名和 logo 候选 | 128×128 扁平 logo、README、GitHub 仓库、真实截图做的商店素材，以及唯一的上传 zip |

> **纯色主题，不带背景图。** 色卡只提供颜色，不生成也不写入新标签页背景图：`theme.images.theme_ntp_background` 保持不设置，新标签页就是采样出来的纯色。商店截图来自真实安装后的主题，不靠凭空画的背景。

---

## 安装

### 一条命令装到本机所有宿主

```bash
git clone https://github.com/vaxicy/chrome-theme-workflow.git
cd chrome-theme-workflow
py -3 install.py
```

`install.py` 会探测本机存在哪些宿主目录，然后全部装上：

```text
skill   : /path/to/chrome-theme-workflow
command : install (link)

  workbuddy  WorkBuddy       link  ~/.workbuddy/skills/chrome-theme-workflow
  codebuddy  CodeBuddy       link  ~/.codebuddy/skills/chrome-theme-workflow
  claude     Claude Code     link  ~/.claude/skills/chrome-theme-workflow
  codex      OpenAI Codex    link  ~/.codex/skills/chrome-theme-workflow
```

默认是 **`link`**（Windows 用目录联接，POSIX 用符号链接），克隆目录始终是唯一源，`git pull` 一次所有宿主同步更新。`--copy` 则复制出独立副本；宿主不支持链接时脚本会自动降级为复制并提示。

只装 WorkBuddy 和 CodeBuddy：

```bash
py -3 install.py --hosts workbuddy,codebuddy
```

| 参数 | 作用 |
|---|---|
| `--hosts workbuddy,codebuddy` | 只装指定宿主，可选 `workbuddy`、`codebuddy`、`claude`、`codex` |
| `--copy` | 用独立副本，不建链接 |
| `--mode link\|copy` | 显式指定方式，默认 `link` |
| `--list` | 只看探测结果，不改动 |
| `--dry-run` | 打印将执行的操作 |
| `--uninstall` | 从指定宿主移除 |
| `--force` | 目标位置已有别的东西时也替换 |

目标位置如果已经是这个 skill，会被替换；如果放的是别的东西，脚本跳过并报告，加 `--force` 才覆盖。装完记得重启宿主，让它重新扫描 skills 目录。

### 各宿主的技能目录

| 宿主 | 用户级 | 项目级 |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/` | `.workbuddy/skills/` |
| CodeBuddy | `~/.codebuddy/skills/` | `.codebuddy/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `$CODEX_HOME/skills/`（默认 `~/.codex/skills/`） | `.codex/skills/` |

⚠️ 文件夹名必须和 `SKILL.md` 里的 `name` 字段一致（`chrome-theme-workflow`）。改了目录名就要同步改 frontmatter。

### 手动安装（Windows，不需要管理员权限）

```powershell
cmd /c mklink /J "%USERPROFILE%\.workbuddy\skills\chrome-theme-workflow" "C:\src\chrome-theme-workflow"
cmd /c mklink /J "%USERPROFILE%\.codebuddy\skills\chrome-theme-workflow" "C:\src\chrome-theme-workflow"
```

macOS / Linux 用 `ln -s <源目录> <目标目录>`。WorkBuddy 和 CodeBuddy 直接从 skills 目录发现技能；Claude Code 和 Codex 还可以用 `adapters/` 里提供的入口语句。

### 运行依赖

```bash
py -3 -m pip install pillow playwright
py -3 -m playwright install chromium
```

- Python 3.10+（本机用 3.14 开发）。Windows 上 `python` 别名失效时，用 `py -3` 更稳。
- `gh` 命令行并已登录 GitHub，用来创建仓库和推送。
- 一个可以加载未打包主题的 Chrome 配置文件，用于拍摄真实截图。

---

## 这个 skill 做什么

流程刻意分阶段，不要合并；其中两处会停下来等你确认。

| 阶段 | 产出 | 是否暂停 |
|---|---|---|
| 1. 配色与命名 | 采样出的色值、对比度计算、10 个名字与 slug、推荐前 3 | ✅ 选名字 |
| 2. 搭建目录与 logo 候选 | `theme.config.json`、manifest/LICENSE/README 草稿、6 个扁平 SVG 候选 | ✅ 选 logo |
| 3. 定稿 logo、索要截图 | 128×128 的 `logo/logo.png`、本地提交、请求真实安装截图 | — |
| 4. 真实截图脱敏 | 实测的遮盖矩形、无上下色带的 1280×800 截图 | — |
| 5. 介绍图与宣传图 | 介绍图 + 1400×560 / 440×280 宣传图，均来自同一张脱敏图 | — |
| 6. README、推送、打包 | 完整 README、GitHub 仓库、唯一上传 zip、一段英文商店说明 | — |

每个主题都由 `<主题目录>/theme.config.json` 驱动：配色、manifest 颜色、截图来源、遮盖矩形、商店文案、GitHub slug 和 zip 路径全写在里面。截图坐标一律实测，不准写死在脚本里。

---

## 硬性规则

- 只做纯色主题，不加新标签页背景图：`theme.images.theme_ntp_background` 保持不设置，新标签页用采样出的纯色。
- 制作期间版本号固定 `1.0.0`，改视觉不升版本。
- 第一张商店截图必须是真实安装截图经确定性脱敏后的结果，不用 HTML 仿浏览器，也不用 AI 重画。
- 窗口控制按钮必须保留；按钮配色和 Google 标识都从真实截图采样。
- logo 只导出 128×128 放到 `logo/`；宣传图里不要淡色圆盘、白边或圆角底板。
- 宣传图背景要避开色卡、和每个色块都区分开；大图直接内嵌脱敏截图，不加阴影和背板。
- 商店说明只给一段简短英文正文，填 Web Store 的说明框，不额外给摘要。
- 创建远程仓库时才打包；平时只改素材不打包。

反复出现的问题（绿色上下色带、窗口按钮面板对不上、浅底浅 logo、遮盖过头留下接缝等）都收在 `references/pitfalls.md`。

---

## 目录结构

```text
chrome-theme-workflow/
├── SKILL.md                       技能定义：触发条件 + 六阶段流程
├── install.py                     一条命令装到本机所有宿主
├── README.md / README.zh-CN.md    本文档
├── LICENSE
├── adapters/
│   ├── AGENTS.md.snippet          Codex 入口语句
│   └── CLAUDE.md.snippet          Claude Code 入口语句
├── assets/templates/              manifest、配置、README、LICENSE、gitignore 模板
├── references/                    偏好、配色命名、logo、截图脱敏、
│                                  商店素材 QA、发布流程、踩坑记录
└── scripts/
    ├── common.py                  配置与图片公共方法
    ├── init_theme.py              按模板生成 manifest 与目录骨架
    ├── generate_logo_candidates.py
    ├── prepare_native_screenshot.py
    ├── generate_store_assets.py
    ├── push_theme.py              git 初始化 / 提交 / 建仓 / 推送
    └── package_upload.py          打出唯一上传 zip
```

## 许可

MIT，见 [LICENSE](LICENSE)。生成的主题沿用各自目录里由 `init_theme.py` 写入的许可文件。
