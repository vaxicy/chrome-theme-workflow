#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Package one Chrome Web Store upload zip from theme.config.json."""
import argparse
import json
import zipfile
from pathlib import Path

from common import configure_output, load_config

configure_output()


def image_files(theme):
    images = theme.get("images", {})
    out = []
    for value in images.values():
        if isinstance(value, dict):
            out.extend(value.values())
        elif isinstance(value, (list, tuple)):
            out.extend(value)
        else:
            out.append(value)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    parser.add_argument("--output", help="Override upload zip path")
    args = parser.parse_args()
    root = Path(args.theme_dir).resolve()
    cfg, _ = load_config(root)

    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = ["manifest.json", manifest["icons"]["128"]] + image_files(manifest.get("theme", {}))
    files = list(dict.fromkeys(files))
    missing = [f for f in files if not (root / f).exists()]
    if missing:
        raise SystemExit("Missing required files: %s" % missing)

    out = Path(args.output or cfg.get("paths", {}).get("upload_zip", ""))
    if not out.is_absolute():
        out = root.parent / out
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(root / f, f)

    with zipfile.ZipFile(out) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit("Corrupt zip member: %s" % bad)
        names = z.namelist()
    print("zip:", out, out.stat().st_size, "bytes |", len(names), "files")
    for name in names:
        print("  ", name)
    print("version:", manifest.get("version"))


if __name__ == "__main__":
    main()
