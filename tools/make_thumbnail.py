#!/usr/bin/env python3
"""VietBiz アイキャッチ画像ジェネレーター（既存サムネイルの型を踏襲）

型: 実写の背景写真 ＋ 下部の半透明ダーク帯 ＋ 白太字2行 ＋ 左に線画アイコン
    ＋ 帯右上にベトナム国旗の三角 ＋ 右上にVietBizロゴ（白地）

使い方:
  python3 tools/make_thumbnail.py --photo photos/hcmc_skyline_dusk.jpg \
      --line1 "ベトナム企業調査の新定番" --line2 "見えないリスクを可視化する信用調査" \
      --icon research --out out/slug.png

アイコン: research / law / chart / factory / globe / people / money / news
"""
import argparse, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1200, 800
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"  # index 0 = JP Bold
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def cover(img, w, h, focus_y=0.5):
    r = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = int((img.height - h) * focus_y)
    return img.crop((x, y, x + w, y + h))


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def fit_font(draw, text, max_w, start, min_size=34):
    s = start
    while s > min_size:
        f = font(s)
        if draw.textlength(text, font=f) <= max_w:
            return f
        s -= 2
    return font(min_size)


def icon(draw, kind, x, y, s, c=(255, 255, 255), w=5):
    """線画アイコン（白・細線）。x,yは左上、sは一辺。"""
    L = lambda pts: draw.line(pts, fill=c, width=w, joint="curve")
    R = lambda box: draw.rounded_rectangle(box, radius=int(s * .06), outline=c, width=w)
    E = lambda box: draw.ellipse(box, outline=c, width=w)
    if kind == "research":  # クリップボード＋虫眼鏡
        R((x + s*.08, y + s*.12, x + s*.70, y + s*.98))
        R((x + s*.24, y + s*.02, x + s*.54, y + s*.18))
        for i, yy in enumerate((.36, .54, .72)):
            L([(x + s*.18, y + s*yy), (x + s*.24, y + s*(yy+.05)), (x + s*.32, y + s*(yy-.05))])
            L([(x + s*.38, y + s*yy), (x + s*.52, y + s*yy)])
        E((x + s*.48, y + s*.48, x + s*.82, y + s*.82))
        L([(x + s*.78, y + s*.78), (x + s*.98, y + s*.98)])
    elif kind == "law":  # 天秤
        L([(x + s*.5, y + s*.08), (x + s*.5, y + s*.88)])
        L([(x + s*.28, y + s*.90), (x + s*.72, y + s*.90)])
        L([(x + s*.10, y + s*.22), (x + s*.90, y + s*.22)])
        for cx in (.20, .80):
            L([(x + s*cx, y + s*.22), (x + s*(cx-.13), y + s*.55)])
            L([(x + s*cx, y + s*.22), (x + s*(cx+.13), y + s*.55)])
            draw.arc((x + s*(cx-.15), y + s*.42, x + s*(cx+.15), y + s*.68), 0, 180, fill=c, width=w)
    elif kind == "chart":  # 棒グラフ＋上昇線
        L([(x + s*.06, y + s*.06), (x + s*.06, y + s*.94), (x + s*.96, y + s*.94)])
        for i, hh in enumerate((.30, .48, .40, .66)):
            bx = x + s*(.18 + i*.19)
            draw.rectangle((bx, y + s*(.94-hh), bx + s*.11, y + s*.94), outline=c, width=w)
        L([(x + s*.18, y + s*.50), (x + s*.40, y + s*.36), (x + s*.60, y + s*.42), (x + s*.90, y + s*.12)])
        L([(x + s*.76, y + s*.12), (x + s*.90, y + s*.12), (x + s*.90, y + s*.26)])
    elif kind == "factory":
        L([(x + s*.04, y + s*.94), (x + s*.96, y + s*.94)])
        L([(x + s*.06, y + s*.94), (x + s*.06, y + s*.50), (x + s*.30, y + s*.64), (x + s*.30, y + s*.50),
           (x + s*.54, y + s*.64), (x + s*.54, y + s*.50), (x + s*.78, y + s*.64), (x + s*.78, y + s*.94)])
        draw.rectangle((x + s*.80, y + s*.14, x + s*.94, y + s*.94), outline=c, width=w)
        for wx in (.14, .38, .60):
            draw.rectangle((x + s*wx, y + s*.74, x + s*(wx+.10), y + s*.84), outline=c, width=max(2, w-2))
    elif kind == "globe":
        E((x + s*.06, y + s*.06, x + s*.94, y + s*.94))
        E((x + s*.30, y + s*.06, x + s*.70, y + s*.94))
        L([(x + s*.06, y + s*.5), (x + s*.94, y + s*.5)])
        draw.arc((x + s*.10, y - s*.10, x + s*.90, y + s*.36), 30, 150, fill=c, width=w)
        draw.arc((x + s*.10, y + s*.64, x + s*.90, y + s*1.10), 210, 330, fill=c, width=w)
    elif kind == "people":
        for cx, sc in ((.32, 1.0), (.70, .85)):
            r = s*.13*sc
            E((x + s*cx - r, y + s*.18, x + s*cx + r, y + s*.18 + 2*r))
            draw.arc((x + s*cx - s*.26*sc, y + s*.52, x + s*cx + s*.26*sc, y + s*1.2), 180, 360, fill=c, width=w)
        L([(x + s*.04, y + s*.88), (x + s*.96, y + s*.88)])
    elif kind == "money":
        E((x + s*.06, y + s*.06, x + s*.94, y + s*.94))
        f = font(int(s*.52))
        draw.text((x + s*.5, y + s*.5), "₫", font=f, fill=c, anchor="mm")
    else:  # news: 新聞
        R((x + s*.06, y + s*.10, x + s*.94, y + s*.92))
        draw.rectangle((x + s*.18, y + s*.24, x + s*.46, y + s*.50), outline=c, width=w)
        for yy in (.28, .40, .62, .74):
            L([(x + s*(.54 if yy < .5 else .18), y + s*yy), (x + s*.82, y + s*yy)])


def vn_flag_corner(img, band_top, band_h):
    """帯の右上に赤い三角（ベトナム国旗風）＋黄色の星。"""
    d = ImageDraw.Draw(img)
    size = int(band_h * .78)
    x1, y0 = W, band_top
    d.polygon([(x1 - size*1.15, y0), (x1, y0), (x1, y0 + size)], fill=(218, 37, 29))
    cx, cy, r = x1 - size*.30, y0 + size*.28, size*.12
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*.40
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d.polygon(pts, fill=(255, 221, 0))


def build(photo, line1, line2, kind, out, logo=None, focus_y=0.5):
    """focus_y: 写真の縦の切り出し位置（0=上端, 1=下端）。主役が帯に隠れる時は小さくする。"""
    bg = cover(Image.open(photo).convert("RGB"), W, H, focus_y)
    img = bg.convert("RGBA")
    band_top, band_h = int(H*.625), int(H*.25)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle((0, band_top, W, band_top + band_h), fill=(18, 18, 24, 190))
    img = Image.alpha_composite(img, ov)
    vn_flag_corner(img, band_top, band_h)
    d = ImageDraw.Draw(img)

    max_w = W*.86
    f1 = fit_font(d, line1, max_w - 120, 64)
    f2 = fit_font(d, line2, max_w, 64)
    s = min(f1.size, f2.size)
    f1, f2 = font(min(f1.size, s + 2)), font(s)
    gap = int(s*.30)
    y1 = band_top + (band_h - (f1.size + f2.size + gap))//2 - 4
    y2 = y1 + f1.size + gap
    w1 = d.textlength(line1, font=f1)
    isz = int(f1.size*1.35)
    total1 = isz + 24 + w1
    x1 = (W - total1)/2
    shadow = dict(stroke_width=2, stroke_fill=(0, 0, 0, 120))
    icon(d, kind, x1, y1 + (f1.size - isz)//2 + 6, isz, w=max(4, isz//16))
    d.text((x1 + isz + 24, y1), line1, font=f1, fill="white", **shadow)
    d.text((W/2, y2), line2, font=f2, fill="white", anchor="ma", **shadow)

    logo = logo or os.path.join(ROOT, "brand", "logo_vietbiz.png")
    if not os.path.exists(logo):
        logo = os.path.join(ROOT, "brand", "logo_vietbiz_from_ref.png")
    lg = Image.open(logo).convert("RGBA")
    lw = int(W*.235)
    lg = lg.resize((lw, int(lg.height*lw/lg.width)), Image.LANCZOS)
    img.alpha_composite(lg, (W - lw - int(W*.03), int(H*.07)))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.convert("RGB").save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", required=True)
    ap.add_argument("--line1", required=True)
    ap.add_argument("--line2", required=True)
    ap.add_argument("--icon", default="research")
    ap.add_argument("--out", required=True)
    ap.add_argument("--logo")
    a = ap.parse_args()
    print(build(a.photo, a.line1, a.line2, a.icon, a.out, a.logo))
