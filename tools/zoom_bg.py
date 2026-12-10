"""Zoom用の壁紙・バーチャル背景（1920x1080）をバナーと同じトーンで作る"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import seminar_design as D

W, H = 1920, 1080


def base(spec, strength=1.0):
    img = D.tint(spec, W, H, D.NAVY, int(70 * strength), 0.8, 0.7)
    img.alpha_composite(D.hfade(W, H, D.NAVY, int(235 * strength), int(60 * strength), 0.3, 0.85))
    return img


def wallpaper(spec, out):
    img = base(spec)
    d = ImageDraw.Draw(img)
    D.kicker(d, 80, 60, D.SKY, "VIETBIZ  ONLINE SEMINAR", 26, 5)
    t = "".join(spec["lines"][:spec.get("main_lines", 1)])
    d.text((80, 104), t, font=D.fit(d, t, 1400, 54), fill=D.WHITE)
    _, ymd, dow, _ = D.when(spec)
    d.text((80, H - 92), f"{ymd} {dow}", font=D.lf(36), fill=D.WHITE)
    D.logos(img, W - 80, H - 100, 360, right=True)
    img.convert("RGB").save(out, quality=92)


def virtual_bg(spec, out):
    img = base(spec, 0.9)
    d = ImageDraw.Draw(img)
    D.logos(img, 80, 70, 380)
    D.kicker(d, 80, 170, D.SKY, "ONLINE SEMINAR", 24, 5)
    y = 214
    for t in spec["lines"][:spec.get("main_lines", 1)]:
        f = D.fit(d, t, 640, 48); d.text((80, y), t, font=f, fill=D.WHITE); y += int(f.size * 1.3)
    _, ymd, dow, _ = D.when(spec)
    d.text((80, y + 20), f"{ymd} {dow}", font=D.lf(34), fill=(200, 215, 240))
    img.convert("RGB").save(out, quality=92)
