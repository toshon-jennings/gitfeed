#!/usr/bin/env python3
"""Render the gitfeed GitHub social preview (1280x640 PNG).

Editable source for docs/og-image.png. Re-run after changing copy or colors:
    python3 docs/og-image/render.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"

# Palette taken from gitfeed's Übersicht widget and docs/logo-*.svg.
BG = "#23262a"
STRIP = "#1b1e22"
BORDER = "#3b3f44"
INK = "#e9e6df"
DIM = "#8d9298"
RED = "#e0675a"

MONO = "/System/Library/Fonts/SFNSMono.ttf"


def font(size, weight="Regular"):
    f = ImageFont.truetype(MONO, size)
    f.set_variation_by_name(weight)
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


def draw_logo(d, ox, oy, s=10):
    """The gitfeed mark: commits in from the left, ending in an open red ring."""
    line_w = 2 * s
    cy = oy + (12 - 5) * s
    x0 = ox
    x1 = ox + 15.7 * s
    d.rounded_rectangle((x0, cy - line_w / 2, x1, cy + line_w / 2),
                        radius=line_w / 2, fill=INK)
    for cx in (ox + 4.5 * s, ox + 11.5 * s):
        r = 2.4 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
    cx = ox + 18.5 * s
    r = 2.8 * s
    d.ellipse((cx - r - line_w / 2, cy - r - line_w / 2,
               cx + r + line_w / 2, cy + r + line_w / 2),
              outline=RED, width=line_w)
    return cx + r + line_w / 2


def draw_strip(canvas, x, y, w, h, items, size=26):
    """A clipped slice of the desktop ticker (docs/desktop-ticker.png)."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((0, 0, w - 1, h - 1), radius=14,
                         fill=STRIP, outline=BORDER, width=2)
    f_name = font(size, "Bold")
    f_body = font(size, "Regular")
    cy = h // 2
    pad = 22
    cur = 0
    for name, age, st in items:
        if cur >= w:
            break
        tx = cur + pad
        ld.text((tx, cy), name, font=f_name, fill=INK, anchor="lm")
        tx += ld.textlength(name, font=f_name) + 10
        if age:
            ld.text((tx, cy), age, font=f_body, fill=DIM, anchor="lm")
            tx += ld.textlength(age, font=f_body) + 10
        if st:
            ld.text((tx, cy), st, font=f_body, fill=RED, anchor="lm")
            tx += ld.textlength(st, font=f_body)
        cell_end = tx + pad
        ld.line((cell_end, 20, cell_end, h - 20), fill=BORDER, width=2)
        cur = cell_end

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=255)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (w, h), 0), mask))
    canvas.paste(layer, (x, y), layer)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- header: mark + wordmark + platform note --------------------------
    mark_right = draw_logo(d, 64, 68, s=10)
    cy = 68 + 7 * 10

    word = font(112, "Heavy")
    d.text((mark_right + 34, cy), "gitfeed", font=word, fill=INK, anchor="lm")

    # ---- copy -------------------------------------------------------------
    tag = font(38, "Bold")
    d.text((68, 238), "Your GitHub repos, in the Mac menu bar.",
           font=tag, fill=INK)

    sub = font(24, "Regular")
    d.text((68, 298),
           "What you touched most recently — and what you left uncommitted.",
           font=sub, fill=DIM)

    # ---- the ticker -------------------------------------------------------
    items = [
        ("trail-log", "6m", "~3 ?1"),
        ("tide-tables", "36m", "+2 ~1 \u21911"),
        ("weather-cli", "3h", ""),
        ("recipe-box", "20h", "\u21912"),
        ("pixel-garden", "2d", ""),
        ("dotfiles", "5d", "~1"),
    ]
    draw_strip(img, 48, 366, 1184, 108, items, size=26)

    # ---- footer legend ----------------------------------------------------
    legend_font = font(22, "Regular")
    lx, ly = 68, 532
    for text, color in (
        ("Pending work is drawn in ", DIM),
        ("red", RED),
        (".", DIM),
    ):
        d.text((lx, ly), text, font=legend_font, fill=color)
        lx += d.textlength(text, font=legend_font)

    url_font = font(20, "Regular")
    url = "github.com/toshon-jennings/gitfeed"
    d.text((W - 64, 534), url, font=url_font, fill="#6f747a", anchor="ra")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
