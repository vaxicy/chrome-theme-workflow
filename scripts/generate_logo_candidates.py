#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render flat logo candidates from theme.config.json."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from common import color_tokens, configure_output, font, load_config, save_with_retry

configure_output()
CELL = 512
PREVIEW = 256
SIZE = 128


def replace_tokens(svg, tokens):
    for key, value in tokens.items():
        svg = svg.replace("{%s}" % key, value)
    return svg


def render_candidates(candidates, tokens):
    cells = "".join(
        '<div id="cell%s" style="width:%dpx;height:%dpx">%s</div>'
        % (c["id"], CELL, CELL, replace_tokens(c["svg"], tokens))
        for c in candidates
    )
    html = (
        '<!doctype html><html><head><meta charset="utf-8"><style>'
        'html,body{margin:0;padding:0;background:transparent}'
        '#grid{display:flex;flex-wrap:wrap;width:%dpx}'
        'div[id^=cell]{display:block}'
        '</style></head><body><div id="grid">%s</div></body></html>' % (CELL * 3, cells)
    )
    out = {}
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": CELL * 3, "height": CELL * 2})
        page.set_content(html)
        for c in candidates:
            num = c["id"]
            path = Path("logo/candidates/%s-%s.png" % (num, c["name"]))
            page.locator("#cell" + num).screenshot(path=str(path), omit_background=True)
            img = Image.open(path).convert("RGBA").resize((PREVIEW, PREVIEW), Image.LANCZOS)
            img.save(path)
            bbox = img.split()[3].getbbox()
            assert bbox, "candidate %s rendered empty" % num
            assert bbox[0] > 6 and bbox[1] > 6 and bbox[2] < PREVIEW - 6 and bbox[3] < PREVIEW - 6, \
                "candidate %s touches canvas edge: %s" % (num, bbox)
            out[num] = img
            print("candidate %s %s -> alpha bbox %s" % (num, c["name"], bbox))
        browser.close()
    return out


def contact_sheet(rendered, candidates, bg, txt, sub, path, title):
    cols, rows = 3, 2
    cw, ch = 384, 374
    gap, margin = 28, 40
    W = margin * 2 + cols * cw + (cols - 1) * gap
    H = margin * 2 + 34 + rows * ch + (rows - 1) * gap
    sheet = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(sheet)
    f_title, f_name, f_desc, f_file = font(24, True), font(21, True), font(15), font(14)
    d.text((margin, margin), title, font=f_title, fill=txt)
    y0 = margin + 34
    for i, c in enumerate(candidates):
        r, col = divmod(i, cols)
        x = margin + col * (cw + gap)
        y = y0 + r * (ch + gap)
        big = rendered[c["id"]].resize((220, 220), Image.LANCZOS)
        sheet.paste(big, (x + (cw - 220) // 2, y + 14), big)
        d.text((x + 18, y + 250), "%s · %s" % (c["id"], c["name"]), font=f_name, fill=txt)
        d.text((x + 18, y + 280), c["description"], font=f_desc, fill=sub)
        thumb = rendered[c["id"]].resize((32, 32), Image.LANCZOS)
        sheet.paste(thumb, (x + 18, y + 330), thumb)
        d.text((x + 60, y + 339), "%s.png  256x256" % c["name"], font=f_file, fill=sub)
    save_with_retry(sheet, path)
    print("saved:", path, sheet.size)


def inline_strip(rendered, candidates, path, bg, text_color):
    cell, gap, margin = 108, 22, 30
    W = margin * 2 + len(candidates) * cell + (len(candidates) - 1) * gap
    H = margin * 2 + cell + 30
    strip = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(strip)
    f = font(15, True)
    for i, c in enumerate(candidates):
        x = margin + i * (cell + gap)
        img = rendered[c["id"]].resize((cell, cell), Image.LANCZOS)
        strip.paste(img, (x, margin), img)
        d.text((x + cell // 2 - 8, margin + cell + 8), c["id"], font=f, fill=text_color)
    save_with_retry(strip, path)
    print("saved:", path, strip.size)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    args = parser.parse_args()
    root = Path(args.theme_dir).resolve()
    cfg, _ = load_config(root)
    import os
    os.chdir(root)

    candidates = cfg.get("logo", {}).get("candidates", [])
    if len(candidates) < 6:
        raise SystemExit("Provide at least 6 logo candidates in theme.config.json")

    tokens = color_tokens(cfg)
    colors = cfg.get("manifest", {}).get("theme", {}).get("colors", {})
    page = color_tokens(cfg).get("page") or "#F5F5F5"
    frame = tokens.get("frame", "#000000")
    toolbar = tokens.get("toolbar", "#CCCCCC")
    sub_on_light = tokens.get("ntp_text", frame)
    sub_on_dark = toolbar

    out_dir = Path("logo/candidates")
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered = render_candidates(candidates, tokens)
    contact_sheet(rendered, candidates, page, frame, sub_on_light,
                  out_dir / "contact-light.png", "Flat candidates — light page")
    contact_sheet(rendered, candidates, frame, page, sub_on_dark,
                  out_dir / "contact-dark.png", "Flat candidates — dark frame")
    inline_strip(rendered, candidates, out_dir / "inline-strip.png", page, frame)

    selected = cfg["logo"]["selected"]
    match = next((c for c in candidates if c["id"] == selected), None)
    if not match:
        raise SystemExit("logo.selected %s not found" % selected)
    icon = rendered[selected].resize((SIZE, SIZE), Image.LANCZOS)
    save_with_retry(icon, "logo/logo.png")
    print("official icon from SELECTED=%s (%s): logo/logo.png" % (selected, match["name"]))


if __name__ == "__main__":
    main()
