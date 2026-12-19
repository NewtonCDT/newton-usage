"""Antialiased, high-resolution graphics for the Newton Usage desktop widget."""
import math
import os
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

WIDTH, HEIGHT = 336, 104

@lru_cache(maxsize=64)
def font(size, bold):
    if os.name == "nt":
        name = "segoeuib.ttf" if bold else "segoeui.ttf"
        paths = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / name]
    else:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        paths = [Path("/usr/share/fonts/truetype/dejavu") / name,
                 Path("/usr/share/fonts/TTF") / name]
    for path in paths:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)

def render(scale, readings, status, status_color, failed=False):
    out_w, out_h = round(WIDTH*scale), round(HEIGHT*scale)
    k = 4*scale
    w, h = out_w*4, out_h*4
    im = Image.new("RGB", (w,h))
    draw = ImageDraw.Draw(im)
    def q(v): return round(v*k)
    def xy(*vals): return tuple(q(v) for v in vals)
    def text(x,y,content,size,color,bold=False,anchor="lm"):
        f=font(max(1,q(size)),bold)
        draw.text(xy(x,y), content, font=f, fill=color, anchor=anchor)
    def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
    # Matte graphite gradient, very restrained gold/teal tonal shift.
    for iy in range(h):
        t=iy/max(1,h-1)
        draw.line((0,iy,w,iy), fill=mix((31,37,41),(16,22,25),t))
    draw.rounded_rectangle(xy(.7,.7,WIDTH-1.5,HEIGHT-1.5),radius=q(13),outline="#53615f",width=q(1))
    draw.rounded_rectangle(xy(2,2,WIDTH-3,HEIGHT-3),radius=q(12),outline="#293634",width=q(.65))
    draw.line(xy(168,15,168,76),fill="#3c4948",width=q(.8))
    # Each reading: label, percent, compact reset and accent.
    for i, (label, pct, reset, base) in enumerate(readings):
        ox=12+i*168
        cx,cy,r=ox+34,42,28.5
        stroke=5.3
        ring_box=xy(cx-r,cy-r,cx+r,cy+r)
        draw.arc(ring_box,0,360,fill="#3a4647",width=q(stroke))
        color="#92a0a2" if failed or pct is None else "#f16964" if pct<=20 else "#f0a767" if pct<=35 else base
        if pct is not None and pct>0:
            end=-90+360*pct/100
            draw.arc(ring_box,-90,end,fill=color,width=q(stroke))
            if pct<100:
                # Pillow arc stroke is inset: cap radius uses its centerline.
                rr=r-stroke/2
                for angle in (-90,end):
                    px=cx+rr*math.cos(math.radians(angle))
                    py=cy+rr*math.sin(math.radians(angle))
                    z=stroke/2
                    draw.ellipse(xy(px-z,py-z,px+z,py+z),fill=color)
        p="—" if pct is None else f"{pct:g}%"
        text(cx,cy,p,18 if len(p)<=3 else 15,"#f3f3ee" if not failed else "#a8b1b1",True,"mm")
        tx=ox+73
        text(tx,25,label,12,"#edf0ed",True)
        text(tx,42,"Reinicia en",10,"#a4b1b3")
        text(tx,59,reset,12,color,True)
    draw.line(xy(12,82,WIDTH-12,82), fill="#313d3c",width=q(.8))
    text(13,92,status,9,status_color)
    text(WIDTH-13,92,"NEWTON USAGE",8,"#90a4a2",True,"rm")
    # Render first at 4x resolution, then resample. The exterior remains a
    # pure transparent binary mask for Windows' chroma-key window surface.
    im=im.resize((out_w,out_h),Image.Resampling.LANCZOS).convert("RGBA")
    mask=Image.new("L",(w,h),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=q(13),fill=255)
    mask=mask.resize((out_w,out_h),Image.Resampling.LANCZOS).point(lambda p: 255 if p>=128 else 0)
    im.putalpha(mask)
    return im

