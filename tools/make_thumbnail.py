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


LAYOUTS = ["magazine", "diagonal", "panel", "box", "gradient", "band", "topstrip", "bignum"]
NAVY = (24, 46, 92)
RED = (218, 37, 29)
YELLOW = (255, 221, 0)


def _star(d, cx, cy, r, fill=YELLOW):
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*.40
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d.polygon(pts, fill=fill)


def _wrap(d, text, f, max_w, max_lines=2):
    """日本語を幅で折り返す（句読点・閉じ括弧を行頭に置かない）。収まらなければ None。"""
    import re as _re
    toks = _re.findall(r"[A-Za-z0-9.,/%\-&]+|.", text)
    units = []
    for t in toks:
        if units and t in "）)」』】、。・ー〜％%：:":
            units[-1] += t
        else:
            units.append(t)
    lines, cur = [], ""
    for u in units:
        if d.textlength(cur + u, font=f) > max_w and cur:
            lines.append(cur); cur = u
        else:
            cur += u
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        return None
    if len(lines) == 2 and len(lines[1]) <= 2:  # 1〜2文字だけ次行に落ちるのを避ける
        return None
    return lines


def _fit_wrap(d, text, max_w, start, min_size, max_lines=2, single_min=None):
    """改行位置は「\\n」で明示できる。明示がなければ、まず1行で収まる大きさ（single_min以上）を探し、
    収まらない時だけ折り返す（語の途中での改行を減らすため）。"""
    if "\n" in text:
        lines = text.split("\n")[:max_lines]
        s = start
        while s > min_size and max(d.textlength(l, font=font(s)) for l in lines) > max_w:
            s -= 2
        return font(s), lines
    s = start
    while s >= (single_min or start):
        if d.textlength(text, font=font(s)) <= max_w:
            return font(s), [text]
        s -= 2
    s = start
    while s >= min_size:
        f = font(s)
        lines = _wrap(d, text, f, max_w, max_lines)
        if lines:
            return f, lines
        s -= 2
    f = font(min_size)
    return f, _wrap(d, text, f, max_w, 3) or [text]


def _logo(img, logo, x_right=None, y=None, width=None):
    logo = logo or os.path.join(ROOT, "brand", "logo_vietbiz.png")
    if not os.path.exists(logo):
        logo = os.path.join(ROOT, "brand", "logo_vietbiz_from_ref.png")
    lg = Image.open(logo).convert("RGBA")
    lw = width or int(W*.235)
    lg = lg.resize((lw, int(lg.height*lw/lg.width)), Image.LANCZOS)
    xr = W - int(W*.03) if x_right is None else x_right
    img.alpha_composite(lg, (xr - lw, int(H*.07) if y is None else y))


SHADOW = dict(stroke_width=2, stroke_fill=(0, 0, 0, 120))


def _layout_band(img, line1, line2, kind):
    """型A：下部の半透明帯＋中央揃え（従来の型）。"""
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
    x1 = (W - (isz + 24 + w1))/2
    icon(d, kind, x1, y1 + (f1.size - isz)//2 + 6, isz, w=max(4, isz//16))
    d.text((x1 + isz + 24, y1), line1, font=f1, fill="white", **SHADOW)
    d.text((W/2, y2), line2, font=f2, fill="white", anchor="ma", **SHADOW)
    _logo(img, None)
    return img


def _layout_panel(img, line1, line2, kind):
    """型B：左に紺の縦パネル、右に写真。大きめの文字を左揃えで折り返す。"""
    pw = int(W*.50)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle((0, 0, pw, H), fill=NAVY + (238,))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    # 国旗モチーフ：パネル右端の赤い縦帯＋星
    d.rectangle((pw, 0, pw + 14, H), fill=RED)
    px, max_w = 64, pw - 64 - 48
    isz = 84
    f1, l1 = _fit_wrap(d, line1, max_w, 80, 48, single_min=52)
    f2, l2 = _fit_wrap(d, line2, max_w, 44, 30, single_min=34)
    lh1, lh2 = int(f1.size*1.28), int(f2.size*1.42)
    block = isz + 34 + 6 + 40 + lh1*len(l1) + 22 + lh2*len(l2)
    y = (H - block)//2
    icon(d, kind, px, y, isz, w=5)
    y += isz + 34
    d.rectangle((px, y, px + 64, y + 6), fill=YELLOW)
    y += 6 + 40
    for ln in l1:
        d.text((px, y), ln, font=f1, fill="white"); y += lh1
    y += 22
    for ln in l2:
        d.text((px, y), ln, font=f2, fill=(222, 228, 240)); y += lh2
    _logo(img, None, x_right=W - 36, y=40, width=int(W*.20))
    return img


def _layout_box(img, line1, line2, kind):
    """型C：写真の下寄りに白いカード、紺の文字。上辺に赤のアクセント線。"""
    bw, bh = int(W*.80), int(H*.30)
    bx, by = (W - bw)//2, int(H*.60)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((bx + 6, by + 10, bx + bw + 6, by + bh + 10), 18, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, sh)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((bx, by, bx + bw, by + bh), 18, fill=(255, 255, 255, 242))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.rectangle((bx + 18, by, bx + bw - 18, by + 8), fill=RED)
    # 国旗モチーフ：カード左上に赤い丸＋黄色の星
    _star_r = 30
    d.ellipse((bx - 30, by - 30, bx + 30, by + 30), fill=RED)
    _star(d, bx, by, 18)
    inner = bw - 120
    f1 = fit_font(d, line1, inner - 110, 62)
    f2 = fit_font(d, line2, inner, 46, min_size=30)
    s2 = min(f2.size, int(f1.size*.78))
    f2 = font(s2)
    gap = int(f1.size*.38)
    th = f1.size + gap + f2.size
    y1 = by + (bh - th)//2 + 2
    w1 = d.textlength(line1, font=f1)
    isz = int(f1.size*1.2)
    x1 = (W - (isz + 20 + w1))/2
    icon(d, kind, x1, y1 + (f1.size - isz)//2 + 6, isz, c=NAVY, w=max(4, isz//16))
    d.text((x1 + isz + 20, y1), line1, font=f1, fill=NAVY)
    d.text((W/2, y1 + f1.size + gap), line2, font=f2, fill=(70, 78, 92), anchor="ma")
    _logo(img, None)
    return img


def _layout_gradient(img, line1, line2, kind, tag=None):
    """型D：下から暗くなるグラデーション＋左揃えの大きな文字＋赤いタグ。"""
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, (y/H - .30)/.70)
        grad.putpixel((0, y), int(235*(t**1.3)))
    grad = grad.resize((W, H))
    dark = Image.new("RGBA", (W, H), (10, 14, 24, 255))
    dark.putalpha(grad)
    img = Image.alpha_composite(img, dark)
    d = ImageDraw.Draw(img)
    px, max_w = 64, W - 64 - 220
    tag = tag or ("NEWS" if kind == "news" else "REPORT")
    tf = font(26)
    tw = d.textlength(tag, font=tf)
    f1, l1 = _fit_wrap(d, line1, max_w, 74, 50, max_lines=1)
    f2 = fit_font(d, line2, max_w, 44, min_size=30)
    y2 = H - 70 - f2.size
    y1 = y2 - 22 - f1.size
    ty = y1 - 30 - 44
    d.rectangle((px, ty, px + tw + 72, ty + 44), fill=RED)
    _star(d, px + 24, ty + 22, 13)
    d.text((px + 44, ty + 22), tag, font=tf, fill="white", anchor="lm")
    d.text((px, y1), l1[0] if l1 else line1, font=f1, fill="white", **SHADOW)
    d.text((px, y2), line2, font=f2, fill=(230, 233, 240), **SHADOW)
    isz = 92
    icon(d, kind, W - 64 - isz, H - 70 - isz, isz, w=5)
    _logo(img, None)
    return img


BLACK_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SERIF_FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
PAPER = (246, 243, 236)
THEMES = {  # 背景色・アクセント色（カテゴリや日によって変える）
    "navy": ((22, 42, 78), (232, 182, 60)),
    "teal": ((14, 84, 88), (244, 196, 72)),
    "green": ((28, 92, 62), (246, 206, 90)),
    "wine": ((112, 28, 40), (246, 206, 90)),
    "charcoal": ((36, 38, 44), (224, 64, 52)),
}


def fblack(size):
    return ImageFont.truetype(BLACK_FONT, size, index=0)


def fserif(size):
    return ImageFont.truetype(SERIF_FONT, size, index=0)


def _wrap_font(d, text, mk, max_w, start, min_size, max_lines):
    if "\n" in text:  # 改行位置の指定があればそれに従う
        lines = [l for l in text.split("\n") if l][:max_lines]
        for size in range(start, min_size - 1, -2):
            f = mk(size)
            if all(d.textlength(l, font=f) <= max_w for l in lines):
                return f, lines
        return mk(min_size), lines
    for size in range(start, min_size - 1, -2):
        f = mk(size)
        lines = _wrap(d, text, f, max_w, max_lines)
        if lines and all(d.textlength(l, font=f) <= max_w for l in lines):
            return f, lines
    f = mk(min_size)
    return f, _wrap(d, text, f, max_w, max_lines) or [text]


def _pill(d, x, y, text, bg, fg="white", size=24):
    f = font(size)
    w = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + w + 36, y + size + 18), radius=(size + 18)//2, fill=bg)
    d.text((x + 18, y + (size + 18)//2), text, font=f, fill=fg, anchor="lm")
    return x + w + 36


def _layout_magazine(photo_img, line1, line2, kind, tag=None, theme="navy"):
    """型E：紙色の地＋右に額装した写真＋左に濃紺の極太見出し（雑誌の扉風）。ロゴは左下。"""
    base, acc = THEMES.get(theme, THEMES["navy"])
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    pw, ph = int(W*.46), int(H*.74)
    px, py = W - pw - 70, (H - ph)//2
    d = ImageDraw.Draw(img)
    d.rectangle((px + 22, py + 22, px + pw + 22, py + ph + 22), fill=acc)  # ずらした色面
    ph_img = cover(photo_img, pw, ph).convert("RGBA")
    img.alpha_composite(ph_img, (px, py))
    d = ImageDraw.Draw(img)
    lx, max_w = 70, px - 70 - 56
    y = 120
    _pill(d, lx, y, tag or ("NEWS" if kind == "news" else "VIETNAM BUSINESS"), base)
    y += 84
    f1, l1 = _wrap_font(d, line1, fblack, max_w, 76, 46, 3)
    for ln in l1:
        d.text((lx, y), ln, font=f1, fill=base); y += int(f1.size*1.22)
    y += 34
    d.rectangle((lx, y, lx + 90, y + 7), fill=RED); y += 38
    f2, l2 = _wrap_font(d, line2, font, max_w, 36, 26, 2)
    for ln in l2:
        d.text((lx, y), ln, font=f2, fill=(84, 88, 98)); y += int(f2.size*1.45)
    _logo(img, None, x_right=70 + int(W*.17), y=H - 40 - 60, width=int(W*.17))
    return img


def _layout_bignum(photo_img, line1, line2, kind, big=None, theme="teal"):
    """型F：単色の地に大きな数字・キーワード（spec の big）＋円形の写真。ロゴは左上。"""
    base, acc = THEMES.get(theme, THEMES["teal"])
    img = Image.new("RGBA", (W, H), base + (255,))
    d = ImageDraw.Draw(img)
    # 円形写真（右側中央）
    r = 230
    cx, cy = W - 70 - r, H//2 + 40
    circ = cover(photo_img, 2*r, 2*r).convert("RGBA")
    m = Image.new("L", (2*r, 2*r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2*r - 1, 2*r - 1), fill=255)
    d.ellipse((cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12), fill=acc)
    img.paste(circ, (cx - r, cy - r), m)
    d = ImageDraw.Draw(img)
    max_w = cx - r - 12 - 64 - 50
    big = big or line1[:4]
    fb = fserif(220)
    while d.textlength(big, font=fb) > max_w and fb.size > 90:
        fb = fserif(fb.size - 8)
    f1, l1 = _wrap_font(d, line1, fblack, max_w, 54, 36, 2)
    f2, l2 = _wrap_font(d, line2, font, max_w, 32, 24, 2)
    block = int(fb.size*1.05) + 56 + len(l1)*int(f1.size*1.25) + 14 + len(l2)*int(f2.size*1.45)
    y = max(140, (H - block)//2 + 30)
    d.text((64, y - int(fb.size*0.12)), big, font=fb, fill=acc)
    y += int(fb.size*1.18) + 26
    d.rectangle((68, y, 68 + 80, y + 7), fill=acc); y += 36
    for ln in l1:
        d.text((68, y), ln, font=f1, fill="white"); y += int(f1.size*1.25)
    y += 14
    for ln in l2:
        d.text((68, y), ln, font=f2, fill=(214, 226, 228)); y += int(f2.size*1.45)
    _logo(img, None, x_right=64 + int(W*.17), y=44, width=int(W*.17))
    return img


def _layout_topstrip(photo_img, line1, line2, kind, tag=None, focus_y=0.5):
    """型G：写真の上部に白い帯、濃紺の見出しを上に置く（新聞の見出し風）。ロゴは右下。"""
    img = cover(photo_img, W, H, focus_y).convert("RGBA")
    sh = int(H*.40)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle((0, 0, W, sh), fill=(255, 255, 255, 246))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.rectangle((0, sh, W, sh + 10), fill=RED)
    lx, max_w = 64, W - 128
    line1, line2 = line1.replace("\n", ""), line2.replace("\n", "")
    tagtxt = tag or ("BREAKING" if kind == "news" else "REPORT")
    _pill(d, lx, 40, tagtxt, RED)
    f1, l1 = _wrap_font(d, line1, fblack, max_w, 70, 46, 1)
    d.text((lx, 104), l1[0], font=f1, fill=NAVY)
    f2 = fit_font(d, line2, max_w, 40, min_size=28)
    d.text((lx, 104 + f1.size + 22), line2, font=f2, fill=(70, 78, 92))
    _logo(img, None, x_right=W - 40, y=H - 40 - 64, width=int(W*.19))
    return img


def _layout_diagonal(photo_img, line1, line2, kind, theme="green", focus_y=0.5):
    """型H：左に写真、右に斜めに切った色面＋白の見出し。ロゴは左下。"""
    base, acc = THEMES.get(theme, THEMES["green"])
    img = cover(photo_img, W, H, focus_y).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    x0 = int(W*.40)
    od.polygon([(x0 + 140, 0), (W, 0), (W, H), (x0 - 40, H)], fill=base + (247,))
    od.polygon([(x0 + 110, 0), (x0 + 140, 0), (x0 - 40, H), (x0 - 70, H)], fill=acc + (255,))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    lx = x0 + 130
    max_w = W - lx - 60
    f1, l1 = _wrap_font(d, line1, fblack, max_w, 70, 44, 3)
    f2, l2 = _wrap_font(d, line2, font, max_w, 36, 26, 2)
    block = len(l1)*int(f1.size*1.24) + 30 + len(l2)*int(f2.size*1.45)
    y = (H - block)//2
    for ln in l1:
        d.text((lx, y), ln, font=f1, fill="white"); y += int(f1.size*1.24)
    y += 26
    d.rectangle((lx, y, lx + 80, y + 7), fill=acc); y += 38
    for ln in l2:
        d.text((lx, y), ln, font=f2, fill=(228, 236, 230)); y += int(f2.size*1.45)
    _logo(img, None, x_right=40 + int(W*.18), y=H - 40 - 64, width=int(W*.18))
    return img


def build(photo, line1, line2, kind, out, logo=None, focus_y=0.5, layout="band", tag=None, big=None, theme=None):
    """focus_y: 写真の縦の切り出し位置（0=上端, 1=下端）。
    layout: band / panel / box / gradient（写真全面系）、magazine / bignum / topstrip / diagonal（構成を変えた型）"""
    if layout not in ("panel", "magazine", "bignum", "diagonal", "topstrip"):
        line1, line2 = line1.replace("\n", ""), line2.replace("\n", "")
    src = Image.open(photo).convert("RGB")
    img = cover(src, W, H, focus_y).convert("RGBA")
    if layout == "panel":
        img = _layout_panel(img, line1, line2, kind)
    elif layout == "box":
        img = _layout_box(img, line1, line2, kind)
    elif layout == "gradient":
        img = _layout_gradient(img, line1, line2, kind, tag)
    elif layout == "magazine":
        img = _layout_magazine(src, line1, line2, kind, tag, theme or "navy")
    elif layout == "bignum":
        img = _layout_bignum(src, line1, line2, kind, big, theme or "teal")
    elif layout == "topstrip":
        img = _layout_topstrip(src, line1, line2, kind, tag, focus_y)
    elif layout == "diagonal":
        img = _layout_diagonal(src, line1, line2, kind, theme or "green", focus_y)
    else:
        img = _layout_band(img, line1, line2, kind)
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
    ap.add_argument("--layout", default="band", choices=LAYOUTS)
    ap.add_argument("--focus-y", type=float, default=0.5)
    a = ap.parse_args()
    print(build(a.photo, a.line1, a.line2, a.icon, a.out, a.logo, a.focus_y, a.layout))
