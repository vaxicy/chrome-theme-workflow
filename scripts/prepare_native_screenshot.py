#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministically redact the real Chrome screenshot using theme.config.json."""
import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw

from common import color_tokens, configure_output, load_config, save_with_retry

configure_output()


def resolve_fill(spec, tokens, im):
    if "fill_pixel" in spec:
        return im.getpixel(tuple(spec["fill_pixel"]))
    fill = spec.get("fill")
    if isinstance(fill, str):
        if fill.startswith("#"):
            return tuple(int(fill[i:i+2], 16) for i in (1, 3, 5))
        if fill in tokens:
            h = tokens[fill]
            return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
    raise ValueError("Unknown fill spec: %r" % spec)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    args = parser.parse_args()
    root = Path(args.theme_dir).resolve()
    cfg, _ = load_config(root)
    os.chdir(root)

    sc = cfg["screenshot"]
    source = Path(sc["source"])
    if not source.is_absolute():
        source = root / source
    if not source.exists():
        raise SystemExit("Screenshot source not found: %s" % source)

    with Image.open(source) as opened:
        im = opened.convert("RGB")
    expected = tuple(sc["size"])
    if im.size != expected:
        raise SystemExit("Screenshot size mismatch: expected %s, got %s" % (expected, im.size))

    d = ImageDraw.Draw(im)
    tokens = color_tokens(cfg)
    for item in sc.get("redactions", []):
        fill = resolve_fill(item, tokens, im)
        if "rect" in item:
            d.rectangle(tuple(item["rect"]), fill=fill)
        elif "line" in item:
            d.line(tuple(item["line"]), fill=fill)
        else:
            raise SystemExit("Redaction needs rect or line: %r" % item)

    avatar = sc.get("avatar_row_fill")
    if avatar:
        sx = int(avatar["source_x"])
        y0, y1 = avatar["y_range"]
        tx0, tx1 = avatar["target_x_range"]
        for y in range(int(y0), int(y1)):
            d.line((tx0, y, tx1, y), fill=im.getpixel((sx, y)))

    out_size = tuple(sc.get("output_size", [1280, 800]))
    fit = sc.get("fit", "stretch")
    if fit != "stretch":
        raise SystemExit("Only fit=stretch is supported; color bars and cropping are forbidden")
    im = im.resize(out_size, Image.Resampling.LANCZOS)

    out = Path("store-assets/screenshots/en/screenshot-1-browser.png")
    save_with_retry(im, out)
    assert Image.open(out).size == out_size
    print("saved:", out, im.size)


if __name__ == "__main__":
    main()
