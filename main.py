"""
life-tiles — rendert ein iPhone-Wallpaper (1170x2532) mit einer
Kachel pro Tag der verbleibenden Lebenszeit.

Konfiguration via ENV:
  START_DATE  (YYYY-MM-DD, default 2025-02-26)
  YEARS       (int, default 15)
  COLS        (int, default 50)
  BG          (hex, default #ffffff)
  FG          (hex, default #000000)
"""
from __future__ import annotations

import os
from datetime import date
from io import BytesIO

from flask import Flask, Response
from PIL import Image, ImageDraw

app = Flask(__name__)


def _cfg():
    start = date.fromisoformat(os.environ.get("START_DATE", "2025-02-26"))
    years = int(os.environ.get("YEARS", "15"))
    end = start.replace(year=start.year + years)
    total_days = (end - start).days
    cols = int(os.environ.get("COLS", "50"))
    bg = os.environ.get("BG", "#ffffff")
    fg = os.environ.get("FG", "#000000")
    return start, end, total_days, cols, bg, fg


CANVAS_W, CANVAS_H = 1170, 2532
MARGIN_X, MARGIN_Y = 60, 120


@app.route("/")
def index():
    start, end, total, cols, _, _ = _cfg()
    lived = max(0, (date.today() - start).days)
    remaining = max(0, total - lived)
    return (
        f"<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1,viewport-fit=cover'><title>life-tiles</title><style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:100vw;height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#000}}img{{width:100%;max-width:1170px;height:auto;display:block}}info{{position:fixed;bottom:20px;left:20px;right:20px;background:rgba(0,0,0,0.8);color:#fff;padding:12px;border-radius:8px;font-size:12px;font-family:monospace;line-height:1.4}}</style></head><body>"
        f"<img src='/wallpaper.png' alt='Life Tiles Wallpaper'>"
        f"<info>start: {start.isoformat()} | end: {end.isoformat()}<br>today: {date.today().isoformat()} | lived: {lived}d | remaining: {remaining}d</info>"
        f"</body></html>",
        200,
        {"Content-Type": "text/html; charset=utf-8"},
    )


@app.route("/wallpaper.png")
def wallpaper():
    start, _end, total, cols, bg, fg = _cfg()
    today = date.today()
    lived = max(0, min(total, (today - start).days))

    rows = -(-total // cols)  # ceil

    usable_w = CANVAS_W - 2 * MARGIN_X
    usable_h = CANVAS_H - 2 * MARGIN_Y
    cell = min(usable_w // cols, usable_h // rows)
    tile = max(1, int(cell * 0.72))
    gap = cell - tile

    grid_w = cols * cell - gap
    grid_h = rows * cell - gap
    offset_x = (CANVAS_W - grid_w) // 2
    offset_y = (CANVAS_H - grid_h) // 2

    img = Image.new("RGB", (CANVAS_W, CANVAS_H), bg)
    draw = ImageDraw.Draw(img)

    outline_w = max(1, cell // 14)
    for i in range(total):
        r = i // cols
        c = i % cols
        x0 = offset_x + c * cell
        y0 = offset_y + r * cell
        x1 = x0 + tile
        y1 = y0 + tile
        if i < lived:
            draw.rectangle([x0, y0, x1, y1], fill=fg)
        else:
            draw.rectangle([x0, y0, x1, y1], outline=fg, width=outline_w)

    buf = BytesIO()
    img.save(buf, "PNG", optimize=True)
    buf.seek(0)
    return Response(
        buf.getvalue(),
        mimetype="image/png",
        headers={"Cache-Control": "no-store, max-age=0"},
    )


@app.route("/health")
def health():
    return "ok", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
