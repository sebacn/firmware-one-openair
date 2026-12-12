#!/usr/bin/env python3
"""Render docs/assembly.png from the 3D viewer, with real WebGL shading.

Run from the repository root after export_viewer.py:

    python3 hardware/modular/enclosure-indoor/tools/render_3d.py

Needs Playwright with Chromium (pip install playwright; playwright install
chromium), Pillow, and network access for three.js from the CDN. It serves
viewer/ on a local port, drives the page's own controls (view buttons,
sliders, part checkboxes), screenshots the 3D stage six times and tiles the
shots with captions.
"""
from __future__ import annotations

import asyncio
import functools
import http.server
import socketserver
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

ENC = Path(__file__).resolve().parent.parent
VIEWER = ENC / "viewer"
OUT = ENC / "docs" / "assembly.png"

# caption, view button, housing opacity, explode %, parts to hide, mouse drag (dx, dy) after the view, zoom out
SHOTS = [
    ("Closed, front (USB-C opening in the bottom wall)", "3D", 1.0, 0, [], (0, 0), 100),
    ("From below: two rows of vents", "Bottom (USB)", 1.0, 0, [], (0, 90), 0),
    ("See-through", "3D", 0.25, 0, [], (0, 0), 100),
    ("Back case off: modules on the front cover", "Back", 1.0, 0, ["Back case"], (-110, 70), 50),
    ("Exploded, from behind", "Back", 1.0, 100, [], (-150, 60), 250),
    ("Back case: flat back, one keyhole", "Back", 1.0, 0, [], (-70, -50), 100),
]


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(VIEWER))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def shoot(port):
    shots = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader",
                                                "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = await browser.new_page(viewport={"width": 1500, "height": 1000})
        for caption, view, opacity, explode, hide, drag, zoom in SHOTS:
            await page.goto(f"http://127.0.0.1:{port}/index.html")
            await page.wait_for_function("!document.getElementById('load')", timeout=90000)
            await page.evaluate("""([o, e, hide]) => {
                const set = (id, v) => { const el = document.getElementById(id); el.value = v;
                                         el.dispatchEvent(new Event('input')); };
                set('xr', o); set('ex', e);
                for (const l of document.querySelectorAll('#parts label'))
                  if (hide.includes(l.textContent.trim())) l.querySelector('input').click();
            }""", [opacity, explode, hide])
            await page.get_by_role("button", name=view, exact=True).click()
            await page.add_style_tag(content="#views,#tip{display:none!important}")
            stage = page.locator("#stage canvas")
            box = await stage.bounding_box()
            if drag != (0, 0):
                cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
                await page.mouse.move(cx, cy)
                await page.mouse.down()
                await page.mouse.move(cx + drag[0], cy + drag[1], steps=12)
                await page.mouse.up()
            await page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            for _ in range(zoom // 50):
                await page.mouse.wheel(0, 50)
                await page.wait_for_timeout(30)
            await page.wait_for_timeout(1500)
            shots.append((caption, Image.open(__import__("io").BytesIO(await stage.screenshot()))))
        await browser.close()
    return shots


def tile(shots):
    w, h = shots[0][1].size
    cw, ch = w // 2, h // 2
    pad, cap = 16, 40
    sheet = Image.new("RGB", (3 * cw + 4 * pad, 2 * (ch + cap) + 3 * pad + 50), "white")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 18)
        big = ImageFont.truetype("DejaVuSans.ttf", 26)
    except OSError:
        font = big = ImageFont.load_default()
    d.text((pad, 14), "Modular indoor monitor: two-part enclosure from AirGradient's DIY PRO, modules on the front cover",
           fill="black", font=big)
    for i, (caption, im) in enumerate(shots):
        r, c = divmod(i, 3)
        x, y = pad + c * (cw + pad), 50 + pad + r * (ch + cap + pad)
        d.text((x + 4, y + 8), caption, fill="black", font=font)
        sheet.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + cap))
    return sheet


def main():
    httpd = serve()
    try:
        shots = asyncio.run(shoot(httpd.server_address[1]))
    finally:
        httpd.shutdown()
    tile(shots).save(OUT, optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
