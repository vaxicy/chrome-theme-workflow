#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared helpers for chrome-theme-workflow scripts."""
import json
import os
import sys
import time
from pathlib import Path

from PIL import ImageFont


def configure_output():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def load_config(theme_dir):
    path = Path(theme_dir).resolve() / "theme.config.json"
    if not path.exists():
        raise FileNotFoundError("Missing theme.config.json in %s" % theme_dir)
    return json.loads(path.read_text(encoding="utf-8")), path


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def color_to_hex(value):
    if isinstance(value, str):
        return value if value.startswith("#") else "#" + value
    if isinstance(value, (list, tuple)) and len(value) == 3:
        return "#%02X%02X%02X" % tuple(int(v) for v in value)
    raise ValueError("Unsupported color value: %r" % (value,))


def color_tokens(config):
    tokens = {}
    for key, value in config.get("manifest", {}).get("theme", {}).get("colors", {}).items():
        try:
            tokens[key] = color_to_hex(value)
        except ValueError:
            pass
    tokens.update(config.get("logo", {}).get("tokens", {}))
    return tokens


def font(size, bold=False):
    names = ("segoeuib.ttf", "seguisb.ttf") if bold else ("segoeui.ttf", "segoeuisl.ttf")
    for name in names:
        path = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def save_with_retry(image, path, attempts=5):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(attempts):
        try:
            image.save(path)
            return
        except OSError:
            time.sleep(0.35 * (attempt + 1))
    raise OSError("could not save %s after %d attempts" % (path, attempts))
