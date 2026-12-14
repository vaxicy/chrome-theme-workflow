#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate palette introduction and promo tiles from theme.config.json."""
import argparse
import base64
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from common import configure_output, load_config, save_with_retry

configure_output()


def embedded(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def css_for(bg):
    return """
*{{box-sizing:border-box}}body{{margin:0;font-family:Arial,sans-serif}}
h1{{font-family:Georgia,serif;font-weight:normal}}
.intro{{width:1280px;height:800px;background:__BG__;padding:50px 66px;position:relative}}
.intro>img{{position:absolute;right:66px;top:50px;width:96px;height:96px}}
.intro h1{{font-size:52px;margin:18px 0 10px}}
.intro .sub{{font-size:21px;margin:0}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:28px}}
.tile{{height:160px;border-radius:18px;padding:24px;display:flex;flex-direction:column;justify-content:end}}
.tile b{{font-size:24px}}.tile span{{font-size:14px;margin-top:10px}}
.foot{{font-size:14px;margin-top:22px}}
.small{{width:440px;height:280px;background:__BG__;display:flex;align-items:center;justify-content:center;text-align:center;padding-bottom:22px}}
.small img{{width:88px;height:88px;display:block;margin:0 auto 12px}}
.small h1{{font-size:29px;margin:0 0 14px}}.small p{{font-size:13px;margin:0 0 20px}}
.wide{{width:1400px;height:560px;background:__BG__;display:flex;align-items:center;justify-content:center;gap:46px;padding:34px 46px}}
.copy{{width:390px;flex:none}}
.copy img{{width:100px;height:100px;display:block;margin-bottom:6px}}
.copy h1{{font-size:54px;line-height:1.05;margin:12px 0 20px}}
.copy p{{font-size:19px;line-height:1.5;margin:0 0 24px}}
.preview{{width:800px;flex:none;line-height:0}}
.preview img{{width:800px;height:500px;display:block;object-fit:cover}}
""".replace("__BG__", bg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    args = parser.parse_args()
    root = Path(args.theme_dir).resolve()
    cfg, _ = load_config(root)
    os.chdir(root)

    sa = cfg["store_assets"]
    bg = sa["background"]
    swatches = cfg.get("palette", [])
    swatch_hexes = {s["hex"].lower() for s in swatches}
    if bg.lower() in swatch_hexes:
        raise SystemExit("Promo background equals a palette swatch: %s" % bg)

    logo = embedded("logo/logo.png")
    native = embedded("store-assets/screenshots/en/screenshot-1-browser.png")
    css = css_for(bg)

    tiles = "".join(
        '<div class="tile" style="background:%s;color:%s"><b>%s</b><span>%s · %s</span></div>'
        % (s["hex"], s.get("ink", "#222222"), s["name"], s["hex"], s.get("role", ""))
        for s in swatches
    )
    intro = (
        '<div class="intro"><img src="%s"><div class="kicker">%s</div>'
        '<h1>%s</h1><p class="sub">%s</p><div class="grid">%s</div>'
        '<p class="foot">%s</p></div>'
    ) % (
        logo, sa["intro_kicker"], sa["intro_title"], sa["intro_subtitle"],
        tiles, sa["intro_footer"]
    )
    small = (
        '<div class="small"><div><img src="%s"><h1>%s</h1><p>%s</p>'
        '<div class="kicker">%s</div></div></div>'
    ) % (logo, sa["small"]["title"], sa["small"]["copy"], sa["small"]["kicker"])
    wide = (
        '<div class="wide"><div class="copy"><img src="%s"><h1>%s</h1><p>%s</p>'
        '<div class="kicker">%s</div></div><div class="preview"><img src="%s"></div></div>'
    ) % (logo, sa["wide"]["title"], sa["wide"]["copy"], sa["wide"]["kicker"], native)

    jobs = [
        ("screenshot-2-introduction", 1280, 800, intro,
         "store-assets/screenshots/en/screenshot-2-introduction.png"),
        ("promo-440x280", 440, 280, small, "store-assets/promo/440x280.png"),
        ("promo-1400x560", 1400, 560, wide, "store-assets/promo/1400x560.png"),
    ]

    with sync_playwright() as p:
        try:
            engine = p.chromium.launch(headless=True)
        except Exception:
            engine = p.chromium.launch(
                headless=True,
                executable_path=str(
                    Path.home() / "AppData/Local/ms-playwright/chromium-1248/chrome-win64/chrome.exe"
                ),
            )
        page = engine.new_page(device_scale_factor=1)
        for name, w, h, body, dest in jobs:
            html = '<html lang="en"><meta charset="utf-8"><style>' + css + '</style><body>' + body + '</body></html>'
            ref = Path("store-assets/references") / (name + ".html")
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_text(html, encoding="utf-8")
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(html)
            page.evaluate("document.fonts.ready")
            if name == "screenshot-2-introduction":
                assert page.locator(".intro").evaluate("(el)=>el.scrollHeight<=el.clientHeight"), \
                    "intro content overflows 1280x800"
            shot = Path(dest)
            shot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(shot))
            assert Image.open(shot).size == (w, h)
            print("rendered:", shot)
        engine.close()


if __name__ == "__main__":
    main()
