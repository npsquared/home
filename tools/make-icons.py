#!/usr/bin/env python3
"""Draws the favicon set for an npsquared.online site as pixel art.

Usage: python3 tools/make-icons.py home|games OUTDIR

Each icon is a little handheld: a dark shell with a pixel-cut rounded
outline and a screen inside. The small sizes (16, 32, 48 and the SVG) are
crisp pixels; the large PNGs draw the screen as a dot-matrix LCD.
In the art, "." is an unlit dot and every other letter is a colour from pal.
Needs Pillow.
"""
import sys

DESIGNS = {
    # npsquared.online: "NP" with a red superscript 2, on the portfolio's olive LCD.
    "home": dict(
        name="npsquared", short="np²",
        shell="#2d3226", lcd="#b8c2a4", off=(31, 38, 23, 23),
        lcd0=1, lcd1=15, dot=1,  # screen spans pixels 1..14; 1 pixel per dot
        pal={"X": "#1f2617", "R": "#e0162b"},
        art=[
            "..............",
            "..............",
            ".........RRR..",
            "...........R..",
            ".........RRR..",
            ".X..X.XX.R....",
            ".XX.X.X.XRRR..",
            ".XX.X.X.X.....",
            ".X.XX.XX......",
            ".X.XX.X.......",
            ".X..X.X.......",
            ".X..X.X.......",
            "..............",
            "..............",
        ],
    ),
    # games.npsquared.online: a purple T falling onto a coloured stack.
    "games": dict(
        name="Games 9999", short="Games",
        shell="#2f3236", lcd="#121416", off=(255, 255, 255, 14),
        lcd0=2, lcd1=14, dot=2,  # 2x2-pixel bricks
        pal={"T": "#c04dff", "Y": "#ffd23f", "C": "#29c7ff", "R": "#ff3b4f"},
        art=[
            "......",
            ".TTT..",
            "..T...",
            "......",
            "Y..CCR",
            "YY.CRR",
        ],
    ),
}
from pathlib import Path
from PIL import Image, ImageDraw
SIZE=16
CUT={(0,0),(1,0),(0,1)}
def cut(x,y): return (min(x,SIZE-1-x),min(y,SIZE-1-y)) in CUT
def rgb(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def cells(d):
    for r,row in enumerate(d["art"]):
        for c,v in enumerate(row): yield r,c,v
def grid_origin(d):
    n=len(d["art"])*d["dot"]; return d["lcd0"]+((d["lcd1"]-d["lcd0"])-n)//2
def small(d, scale):
    im=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0)); o=grid_origin(d); dot=d["dot"]
    for y in range(SIZE):
        for x in range(SIZE):
            if not cut(x,y): im.putpixel((x,y),rgb(d["shell"])+(255,))
    for y in range(d["lcd0"],d["lcd1"]):
        for x in range(d["lcd0"],d["lcd1"]): im.putpixel((x,y),rgb(d["lcd"])+(255,))
    for r,c,v in cells(d):
        if v!=".":
            for a in range(dot):
                for b in range(dot): im.putpixel((o+c*dot+a,o+r*dot+b),rgb(d["pal"][v])+(255,))
    return im.resize((SIZE*scale,)*2,Image.NEAREST)
def svg(d):
    L0,L1=d["lcd0"],d["lcd1"]; o=grid_origin(d); dot=d["dot"]
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" shape-rendering="crispEdges">',
         f'<path fill="{d["shell"]}" d="M2 0h12v1h1v1h1v12h-1v1h-1v1H2v-1H1v-1H0V2h1V1h1z"/>',
         f'<rect fill="{d["lcd"]}" x="{L0}" y="{L0}" width="{L1-L0}" height="{L1-L0}"/>']
    for key,col in d["pal"].items():
        path=""
        for r,row in enumerate(d["art"]):
            c=0
            while c<len(row):
                if row[c]==key:
                    s=c
                    while c<len(row) and row[c]==key: c+=1
                    w=(c-s)*dot; path+=f"M{o+s*dot} {o+r*dot}h{w}v{dot}h-{w}z"
                else: c+=1
        if path: out.append(f'<path fill="{col}" d="{path}"/>')
    out.append("</svg>"); return "\n".join(out)+"\n"
def big(d,size,full_bleed=False):
    ss=4; S=size*ss
    im=Image.new("RGBA",(S,S),(0,0,0,0)); dr=ImageDraw.Draw(im)
    if full_bleed:
        dr.rectangle([0,0,S,S],fill=d["shell"]); x0=S*0.14; x1=S-x0
    else:
        dr.rounded_rectangle([0,0,S-1,S-1],radius=S*0.19,fill=d["shell"]); x0=S*d["lcd0"]/SIZE; x1=S*d["lcd1"]/SIZE
    dr.rounded_rectangle([x0,x0,x1,x1],radius=S*0.03,fill=d["lcd"])
    px=(x1-x0)*0.92/(d["lcd1"]-d["lcd0"]); m=x0+(x1-x0)*0.04+(grid_origin(d)-d["lcd0"])*px
    cell=px*d["dot"]; gap=cell*0.12
    ghost=Image.new("RGBA",(S,S),(0,0,0,0)); gd=ImageDraw.Draw(ghost)
    for r,c,v in cells(d):
        box=[m+c*cell+gap/2,m+r*cell+gap/2,m+(c+1)*cell-gap/2,m+(r+1)*cell-gap/2]
        if v!=".": dr.rectangle(box,fill=d["pal"][v])
        else: gd.rectangle(box,fill=d["off"])
    im=Image.alpha_composite(im,ghost); return im.resize((size,size),Image.LANCZOS)
def render_all(d,outdir):
    o=Path(outdir); o.mkdir(parents=True,exist_ok=True)
    (o/"favicon.svg").write_text(svg(d))
    small(d,3).save(o/"favicon.ico",sizes=[(16,16),(32,32),(48,48)],append_images=[small(d,1),small(d,2)])
    big(d,180,True).save(o/"apple-touch-icon.png",optimize=True)
    big(d,192).save(o/"icon-192.png",optimize=True); big(d,512).save(o/"icon-512.png",optimize=True)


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


if __name__ == "__main__":
    which, outdir = sys.argv[1], sys.argv[2]
    d = DESIGNS[which]
    render_all(d, outdir)
    (Path(outdir) / "site.webmanifest").write_text(manifest(d))
