#!/usr/bin/env python3
"""Draws the favicon set for an npsquared.online site as pixel art.

Usage: python3 tools/make-icons.py home .   (from the repo root)
       python3 tools/make-icons.py games OUTDIR (the games site keeps a copy)

Each icon is a little handheld: a dark shell with a pixel-cut rounded
outline and an LCD screen inside. The small sizes (16, 32, 48 and the SVG)
are crisp pixels; the large PNGs draw the screen as a dot-matrix LCD.
Needs Pillow.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

DESIGNS = {
    # npsquared.online: the red np² heart on the portfolio's olive LCD.
    "home": dict(
        name="npsquared", short="np²",
        shell="#2d3226", lcd="#b8c2a4", ink="#e0162b", off=(31, 38, 23, 23),
        grid=12, dot=1,  # LCD dots across, pixels per dot
        art=[
            "............",
            "............",
            "..XX....XX..",
            ".XXXX..XXXX.",
            ".XXXXXXXXXX.",
            ".XXXXXXXXXX.",
            "..XXXXXXXX..",
            "...XXXXXX...",
            "....XXXX....",
            ".....XX.....",
            "............",
            "............",
        ],
    ),
    # games.npsquared.online: a falling brick over a stack, Games 9999 LCD.
    "games": dict(
        name="Games 9999", short="Games",
        shell="#2f3236", lcd="#a3b493", ink="#1f231c", off=(31, 35, 28, 23),
        grid=5, dot=2,  # 2x2-pixel bricks, with a 1-pixel LCD border
        art=[
            ".XXX.",
            "..X..",
            ".....",
            "X..XX",
            "XX.XX",
        ],
    ),
}

SIZE = 16          # pixel grid of the small icon
LCD0, LCD1 = 2, 14 # LCD screen spans pixels 2..13
CUT = {(0, 0), (1, 0), (0, 1)}  # one corner's cut pixels (mirrored to all four)


def cut(x, y):
    return (min(x, SIZE - 1 - x), min(y, SIZE - 1 - y)) in CUT


def margin(d):
    return ((LCD1 - LCD0) - d["grid"] * d["dot"]) // 2


def pixels(d):
    """16x16 grid of colours (None = transparent)."""
    dot, m = d["dot"], margin(d)
    g = [[None if cut(x, y) else d["shell"] for x in range(SIZE)] for y in range(SIZE)]
    for y in range(LCD0, LCD1):
        for x in range(LCD0, LCD1):
            r, c = (y - LCD0 - m) // dot, (x - LCD0 - m) // dot
            inside = 0 <= y - LCD0 - m < d["grid"] * dot and 0 <= x - LCD0 - m < d["grid"] * dot
            on = inside and d["art"][r][c] == "X"
            g[y][x] = d["ink"] if on else d["lcd"]
    return g


def small_png(d, scale):
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for y, row in enumerate(pixels(d)):
        for x, c in enumerate(row):
            if c:
                im.putpixel((x, y), Image.new("RGB", (1, 1), c).getpixel((0, 0)) + (255,))
    return im.resize((SIZE * scale, SIZE * scale), Image.NEAREST)


def svg(d):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" shape-rendering="crispEdges">']
    out.append(f'<path fill="{d["shell"]}" d="M2 0h12v1h1v1h1v12h-1v1h-1v1H2v-1H1v-1H0V2h1V1h1z"/>')
    out.append(f'<rect fill="{d["lcd"]}" x="{LCD0}" y="{LCD0}" width="{LCD1 - LCD0}" height="{LCD1 - LCD0}"/>')
    dot, o = d["dot"], LCD0 + margin(d)
    rects = []
    for r, row in enumerate(d["art"]):
        c = 0
        while c < len(row):
            if row[c] == "X":
                start = c
                while c < len(row) and row[c] == "X":
                    c += 1
                rects.append(f"M{o + start * dot} {o + r * dot}h{(c - start) * dot}v{dot}h-{(c - start) * dot}z")
            else:
                c += 1
    out.append(f'<path fill="{d["ink"]}" d="{"".join(rects)}"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def big_png(d, size, full_bleed=False):
    """Dot-matrix LCD version, drawn 4x and scaled down for smooth edges."""
    ss = 4
    S = size * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    if full_bleed:  # iOS rounds the corners itself and shows black for transparency
        dr.rectangle([0, 0, S, S], fill=d["shell"])
        pad = S * 0.14
    else:
        dr.rounded_rectangle([0, 0, S - 1, S - 1], radius=S * 0.19, fill=d["shell"])
        pad = S * LCD0 / SIZE
    x0, x1 = pad, S - pad
    dr.rounded_rectangle([x0, x0, x1, x1], radius=S * 0.03, fill=d["lcd"])
    n = d["grid"]
    inner = (x1 - x0) * 0.92
    px = inner / (LCD1 - LCD0)  # one small-icon pixel
    m = x0 + ((x1 - x0) - inner) / 2 + margin(d) * px
    cell = px * d["dot"]
    gap = cell * 0.12
    ghost = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ghost)
    for r, row in enumerate(d["art"]):
        for c, v in enumerate(row):
            box = [m + c * cell + gap / 2, m + r * cell + gap / 2,
                   m + (c + 1) * cell - gap / 2, m + (r + 1) * cell - gap / 2]
            if v == "X":
                dr.rectangle(box, fill=d["ink"])
            else:
                gd.rectangle(box, fill=d["off"])
    im = Image.alpha_composite(im, ghost)
    return im.resize((size, size), Image.LANCZOS)


def manifest(d):
    return (
        '{\n'
        f'  "name": "{d["name"]}",\n'
        f'  "short_name": "{d["short"]}",\n'
        '  "icons": [\n'
        '    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },\n'
        '    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" }\n'
        '  ],\n'
        '  "start_url": "/",\n'
        '  "display": "browser",\n'
        f'  "theme_color": "{d["shell"]}",\n'
        f'  "background_color": "{d["shell"]}"\n'
        '}\n'
    )


def main():
    which, outdir = sys.argv[1], Path(sys.argv[2])
    d = DESIGNS[which]
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "favicon.svg").write_text(svg(d))
    # Pillow builds the ICO from the largest image and uses the others as-is.
    small_png(d, 3).save(outdir / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
                         append_images=[small_png(d, 1), small_png(d, 2)])
    big_png(d, 180, full_bleed=True).save(outdir / "apple-touch-icon.png", optimize=True)
    big_png(d, 192).save(outdir / "icon-192.png", optimize=True)
    big_png(d, 512).save(outdir / "icon-512.png", optimize=True)
    (outdir / "site.webmanifest").write_text(manifest(d))


if __name__ == "__main__":
    main()
