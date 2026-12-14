#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Initialize a Chrome theme folder from theme.config.json."""
import argparse
import shutil
from pathlib import Path

from common import configure_output, load_config, write_json, write_text

configure_output()
SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL_ROOT / "assets" / "templates"


def render(text, cfg):
    mapping = {
        "{{NAME}}": cfg.get("name", "Theme"),
        "{{SLUG}}": cfg.get("slug", "theme"),
        "{{DESCRIPTION}}": cfg.get("description", ""),
        "{{STORE_DESCRIPTION}}": cfg.get("store_description", ""),
        "{{GH_SLUG}}": cfg.get("github", {}).get("slug", "vaxicy/theme"),
        "{{OVERVIEW}}": cfg.get("overview", "A calm Chrome theme with a simple, solid-color palette."),
    }
    for key, value in mapping.items():
        text = text.replace(key, str(value))
    return text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    parser.add_argument("--config", help="Path to an existing config outside the theme folder")
    parser.add_argument("--force", action="store_true", help="Overwrite generated files")
    args = parser.parse_args()

    theme_dir = Path(args.theme_dir).resolve()
    theme_dir.mkdir(parents=True, exist_ok=True)

    if args.config:
        config_path = Path(args.config).resolve()
    else:
        config_path = theme_dir / "theme.config.json"

    if not config_path.exists():
        shutil.copy2(TEMPLATES / "theme.config.template.json", theme_dir / "theme.config.json")
        print("Created config template:", theme_dir / "theme.config.json")
        print("Fill it in, then rerun this script.")
        return

    cfg, _ = load_config(theme_dir) if not args.config else (None, None)
    if cfg is None:
        import json
        cfg = json.loads(config_path.read_text(encoding="utf-8"))

    for folder in ("logo", "store-assets/screenshots/en", "store-assets/promo"):
        (theme_dir / folder).mkdir(parents=True, exist_ok=True)

    manifest = {
        "manifest_version": 3,
        "version": cfg.get("version", "1.0.0"),
        "name": cfg.get("name", "Theme"),
        "description": cfg.get("description", ""),
        "icons": {"128": "logo/logo.png"},
        "theme": cfg.get("manifest", {}).get("theme", {}),
    }

    outputs = {
        theme_dir / "manifest.json": json_dumps(manifest),
        theme_dir / "LICENSE": render((TEMPLATES / "LICENSE.template").read_text(encoding="utf-8"), cfg),
        theme_dir / ".gitignore": (TEMPLATES / ".gitignore.template").read_text(encoding="utf-8"),
        theme_dir / "README.md": render((TEMPLATES / "README.template.md").read_text(encoding="utf-8"), cfg),
        theme_dir / "store-assets/store-description.txt": cfg.get("store_description", "") + "\n",
    }

    for path, content in outputs.items():
        if path.exists() and not args.force:
            print("kept:", path.relative_to(theme_dir))
            continue
        write_text(path, content)
        print("wrote:", path.relative_to(theme_dir))


def json_dumps(data):
    import json
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    main()
