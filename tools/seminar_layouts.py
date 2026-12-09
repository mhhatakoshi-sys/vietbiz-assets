"""セミナーバナーの追加レイアウト（10型）。make_seminar_banner.py から呼ぶ。
layout名: classic(12/24型) / portrait(1/13型) / gradient / split / card / phototop /
          bigdate / diagonal / frame / magazine
"""
import math, os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "brand", "seminar")
W, H = 1080, 720
F = {"black": "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
     "bold": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
     "serif": "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"}
THEMES = {
    "navy": ((0, 52, 120), (0, 92, 190), (232, 178, 54)),
    "teal": ((0, 84, 96), (0, 128, 140), (240, 190, 70)),
    "wine": ((120, 18, 38), (176, 32, 52), (236, 190, 90)),
    "green": ((16, 86, 56), (30, 130, 84), (240, 200, 80)),
    "red": ((150, 20, 24), (196, 36, 36), (245, 205, 120)),
}
WHITE, INK = (255, 255, 255), (28, 34, 48)


def font(size, kind="black"):
    return ImageFont.truetype(F[kind], size, index=0)


def fit(d, text, max_w, size, kind="black", min_size=12):
    while size > min_size and d.textlength(text, font=font(size, kind)) > max_w:
        size -= 1
    return font(size, kind)


def cover(img, w=W, h=H, fy=0.5):
    r = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = int((img.height - h) * fy)
    return img.crop((x, y, x + w, y + h))


def photo(spec, w=W, h=H, dark=0.6):
    if not spec.get("bg"):
        return None
    im = Image.open(os.path.join(ROOT, spec["bg"])).convert("RGB")
    im = cover(im, w, h, spec.get("focus_y", 0.5))
    return ImageEnhance.Brightness(im).enhance(dark)


def gradient(w, h, c1, c2, diag=True):
    g = Image.new("RGB", (w, h))
    px = g.load()
    for y in range(h):
        for x in range(0, w):
            t = (x / w * 0.6 + y / h * 0.4) if diag else y / h
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return g


def flag(d, x, y, kind, w=34, h=23):
    if kind == "jp":
        d.rectangle((x, y, x + w, y + h), fill="white", outline=(210, 210, 210))
        r = h * 0.3
        d.ellipse((x + w / 2 - r, y + h / 2 - r, x + w / 2 + r, y + h / 2 + r), fill=(188, 0, 45))
    else:
        d.rectangle((x, y, x + w, y + h), fill=(218, 37, 29))
        cx, cy, r = x + w / 2, y + h / 2, h * 0.36
        pts = [(cx + (r if i % 2 == 0 else r * 0.4) * math.cos(-math.pi / 2 + i * math.pi / 5),
                cy + (r if i % 2 == 0 else r * 0.4) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=(255, 221, 0))


def times(d, x, y, spec, color, size=32, gap=12):
    """日本／ベトナム時間を国旗付きで2行。戻り値=下端y"""
    fz = font(size, "bold")
    for k in ("jp", "vn"):
        flag(d, x, y + size * 0.25, k, int(size * 1.05), int(size * 0.72))
        d.text((x + size * 1.35, y), spec[k] + ("（日本）" if k == "jp" else "（ベトナム）") if spec.get("tz_label") else spec[k],
               font=fz, fill=color)
        y += size + gap
    return y


def lines_of(spec):
    return spec.get("lines") or [spec["title"]] + spec.get("sub", [])


def title_block(d, x, y, max_w, spec, color, size=56, sub_color=None, kind="black", lh=1.25):
    ls = lines_of(spec)
    main = spec.get("main_lines", 1)
    for i, t in enumerate(ls):
        s = size if i < main else int(size * 0.62)
        fz = fit(d, t, max_w, s, kind if i < main else "bold")
        d.text((x, y), t, font=fz, fill=color if i < main else (sub_color or color))
        y += int(fz.size * lh) + (10 if i == main - 1 else 0)
    return y


def pill(d, x, y, text, bg, fg, size=24, pad=16, anchor_right=False):
    fz = font(size, "bold")
    tw = d.textlength(text, font=fz)
    if anchor_right:
        x -= tw + pad * 2
    d.rounded_rectangle((x, y, x + tw + pad * 2, y + size + pad), radius=(size + pad) // 2, fill=bg)
    d.text((x + pad, y + pad / 2 - 2), text, font=fz, fill=fg)
    return x + tw + pad * 2


def speaker_img(spec, shape="circle"):
    sid = spec["speaker"]["id"]
    p = os.path.join(A, f"speaker_{sid}_{shape}.png")
    if not os.path.exists(p):
        p = os.path.join(A, f"speaker_{sid}_circle.png")
    return Image.open(p).convert("RGBA")


def circle(img, spec, cx, cy, r, ring=8, ring_color=WHITE):
    d = ImageDraw.Draw(img)
    if ring:
        d.ellipse((cx - r - ring, cy - r - ring, cx + r + ring, cy + r + ring), fill=ring_color)
    ph = speaker_img(spec).resize((2 * r, 2 * r), Image.LANCZOS)
    img.alpha_composite(ph, (cx - r, cy - r))


def rect_photo(img, spec, box):
    x0, y0, x1, y1 = box
    ph = speaker_img(spec, "rect")
    if ph.width == ph.height:  # 円形素材しかない場合は円で置く
        r = min(x1 - x0, y1 - y0) // 2 - 10
        circle(img, spec, (x0 + x1) // 2, (y0 + y1) // 2, r)
        return
    ph = cover(ph.convert("RGB"), x1 - x0, y1 - y0, 0.2)
    img.paste(ph, (x0, y0))


def speaker_text(d, x, y, spec, color, max_w, name=40, sub=24, label=True, center=False):
    sp = spec["speaker"]
    a = "ma" if center else "la"
    if label:
        d.text((x, y), "講演者", font=font(int(sub * 0.9), "bold"), fill=color, anchor=a); y += int(sub * 1.35)
    fz = fit(d, sp["name"], max_w, name)
    d.text((x, y), sp["name"], font=fz, fill=color, anchor=a); y += int(fz.size * 1.3)
    for t in (sp["org"], sp["role"]):
        fz = fit(d, t, max_w, sub, "bold")
        d.text((x, y), t, font=fz, fill=color, anchor=a); y += int(fz.size * 1.4)
    return y


def logos(img, x, y, color=WHITE, w=None):
    lg = Image.open(os.path.join(A, "logos_white.png")).convert("RGBA")
    if w:
        lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    if color != WHITE:
        solid = Image.new("RGBA", lg.size, color + (255,))
        solid.putalpha(lg.getchannel("A"))
        lg = solid
    img.alpha_composite(lg, (int(x), int(y)))
    return lg.size


def label_text(spec):
    return spec.get("label", "無料オンラインセミナー")


# ───────────── 10 layouts ─────────────

def L_portrait(spec, T):
    """1/13型：濃色背景＋右に人物写真パネル＋斜めの日付帯"""
    c1, c2, ac = T
    bg = photo(spec, dark=0.35)
    img = (Image.blend(bg, gradient(W, H, c1, c2), 0.72) if bg else gradient(W, H, c1, c2)).convert("RGBA")
    d = ImageDraw.Draw(img)
    logos(img, 36, 30, w=380)
    pill(d, 40, 150, label_text(spec), (15, 15, 20), WHITE, 26)
    title_block(d, 40, 215, 690, spec, WHITE, 50, (235, 235, 240))
    # 人物パネル
    px0, py0, px1, py1 = 768, 118, 1048, 500
    d.rectangle((px0 - 4, py0 - 4, px1 + 4, py1 + 150), outline=ac, width=3)
    rect_photo(img, spec, (px0, py0, px1, py1))
    d = ImageDraw.Draw(img)
    speaker_text(d, (px0 + px1) // 2, py1 + 14, spec, WHITE, 270, 36, 20, label=False, center=True)
    # 斜め日付帯
    d.polygon([(0, 470), (720, 470), (680, 640), (0, 640)], fill=(255, 255, 255, 235))
    d.polygon([(0, 470), (330, 470), (290, 640), (0, 640)], fill=c2)
    md = spec.get("md", spec["date"])
    d.text((150, 555), md, font=fit(d, md, 250, 96), fill=WHITE, anchor="mm")
    d.text((350, 488), spec.get("dow", ""), font=font(30, "bold"), fill=INK)
    times(d, 405, 490, spec, INK, 34, 18)
    pill(d, 670, 595, "参加無料・オンライン", c1, WHITE, 20, 12, anchor_right=True)
    return img


def L_gradient(spec, T):
    """写真なし：濃紺グラデ＋同心円装飾＋金リングの講演者"""
    c1, c2, ac = T
    img = gradient(W, H, c1, c2).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    for r in range(120, 900, 70):
        od.ellipse((900 - r, 560 - r, 900 + r, 560 + r), outline=(255, 255, 255, 22), width=2)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    pill(d, 50, 48, label_text(spec), ac, c1, 24)
    y = title_block(d, 50, 112, W - 100, spec, WHITE, 58, (220, 230, 245))
    d.rectangle((50, y + 6, 170, y + 12), fill=ac)
    d.text((50, 470), spec["date"], font=font(46), fill=WHITE)
    times(d, 50, 540, spec, WHITE, 32, 14)
    circle(img, spec, 860, 470, 120, 7, ac)
    d = ImageDraw.Draw(img)
    speaker_text(d, 860, 605, spec, WHITE, 400, 30, 18, label=False, center=True)
    logos(img, 50, 655, w=300)
    return img


def L_split(spec, T):
    """左：白地にタイトル／右：テーマ色に講演者"""
    c1, c2, ac = T
    img = Image.new("RGBA", (W, H), WHITE)
    bg = photo(spec, 420, H, 0.45)
    if bg:
        img.paste(Image.blend(bg, Image.new("RGB", bg.size, c1), 0.55), (660, 0))
    else:
        img.paste(gradient(420, H, c1, c2, False), (660, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 14, H), fill=c2)
    d.text((50, 50), label_text(spec), font=font(24, "bold"), fill=c2)
    title_block(d, 50, 100, 580, spec, c1, 50, INK)
    d.line((50, 455, 610, 455), fill=(210, 214, 222), width=2)
    d.text((50, 478), spec["date"], font=font(42), fill=c1)
    times(d, 50, 545, spec, INK, 30, 12)
    logos(img, 50, 655, c1, 280)
    circle(img, spec, 870, 270, 140, 8, WHITE)
    d = ImageDraw.Draw(img)
    speaker_text(d, 870, 440, spec, WHITE, 380, 36, 22, center=True)
    return img


def L_card(spec, T):
    """写真全面（ぼかし）＋中央の白カード"""
    c1, c2, ac = T
    bg = photo(spec, dark=0.7)
    base = bg.filter(ImageFilter.GaussianBlur(4)) if bg else gradient(W, H, c2, c1)
    img = base.convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 60, W - 60, 470), radius=22, fill=(255, 255, 255, 245))
    pill(d, 100, 92, label_text(spec), c2, WHITE, 22)
    title_block(d, 100, 150, W - 200, spec, c1, 54, INK)
    d.rounded_rectangle((60, 500, 640, 680), radius=22, fill=c1 + (235,))
    d.text((95, 520), spec["date"], font=font(40), fill=WHITE)
    times(d, 95, 580, spec, WHITE, 30, 10)
    circle(img, spec, 760, 590, 85, 6, WHITE)
    d = ImageDraw.Draw(img)
    speaker_text(d, 865, 520, spec, WHITE, 190, 30, 17, label=True)
    logos(img, W - 300, 20, w=240) if False else None
    return img


def L_phototop(spec, T):
    """上：写真＋ラベル／下：白地に情報"""
    c1, c2, ac = T
    img = Image.new("RGBA", (W, H), WHITE)
    bg = photo(spec, W, 330, 0.8)
    img.paste(bg if bg else gradient(W, 330, c1, c2), (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 330, W, 340), fill=ac)
    pill(d, 40, 36, label_text(spec), c1, WHITE, 24)
    logos(img, W - 330, 36, w=290)
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    ls = lines_of(spec); mn = spec.get("main_lines", 1)
    top = 330 - 26 - 64 * mn
    od.rectangle((0, top, W, 330), fill=c1 + (210,))
    img.alpha_composite(ov); d = ImageDraw.Draw(img)
    for i in range(mn):
        d.text((40, top + 14 + 64 * i), ls[i], font=fit(d, ls[i], W - 80, 52), fill=WHITE)
    y = 365
    for t in ls[mn:]:
        fz = fit(d, t, 650, 32, "bold"); d.text((40, y), t, font=fz, fill=INK); y += 46
    d.text((40, 500), spec["date"], font=font(40), fill=c1)
    times(d, 40, 565, spec, INK, 30, 12)
    circle(img, spec, 860, 500, 105, 6, c2)
    d = ImageDraw.Draw(img)
    speaker_text(d, 860, 618, spec, INK, 400, 26, 16, label=False, center=True)
    return img


def L_bigdate(spec, T):
    """白地＋巨大な日付数字（カレンダー感）"""
    c1, c2, ac = T
    img = Image.new("RGBA", (W, H), (246, 247, 250))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 330, H), fill=c1)
    md = spec.get("md", "")
    d.text((165, 70), spec.get("year", "2027"), font=font(30, "bold"), fill=(200, 210, 230), anchor="ma")
    d.text((165, 230), md, font=fit(d, md, 290, 120), fill=WHITE, anchor="mm")
    d.text((165, 320), spec.get("dow", ""), font=font(36, "bold"), fill=ac, anchor="ma")
    times(d, 40, 420, spec, WHITE, 28, 14)
    logos(img, 30, 650, w=270)
    d.text((380, 50), label_text(spec), font=font(24, "bold"), fill=c2)
    title_block(d, 380, 100, 650, spec, INK, 48, (80, 88, 104))
    circle(img, spec, 470, 560, 90, 0)
    d = ImageDraw.Draw(img)
    d.ellipse((380, 470, 560, 650), outline=c2, width=5)
    speaker_text(d, 590, 495, spec, INK, 450, 34, 20)
    return img


def L_diagonal(spec, T):
    """右に写真、左にテーマ色の斜めパネル"""
    c1, c2, ac = T
    bg = photo(spec, dark=0.85)
    img = (bg if bg else gradient(W, H, c2, c1)).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    od.polygon([(0, 0), (720, 0), (560, H), (0, H)], fill=c1 + (245,))
    od.polygon([(720, 0), (740, 0), (580, H), (560, H)], fill=ac + (255,))
    img.alpha_composite(ov); d = ImageDraw.Draw(img)
    d.text((44, 44), label_text(spec), font=font(24, "bold"), fill=ac)
    title_block(d, 44, 96, 560, spec, WHITE, 48, (225, 232, 245))
    d.text((44, 470), spec["date"], font=font(40), fill=WHITE)
    times(d, 44, 532, spec, WHITE, 30, 12)
    logos(img, 44, 660, w=260)
    circle(img, spec, 880, 470, 115, 7, WHITE)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((740, 600, 1040, 700), radius=14, fill=(255, 255, 255, 240))
    speaker_text(d, 890, 610, spec, INK, 280, 28, 16, label=False, center=True)
    return img


def L_frame(spec, T):
    """写真全面＋太枠＋下部の情報バー"""
    c1, c2, ac = T
    bg = photo(spec, dark=0.5)
    img = (bg if bg else gradient(W, H, c1, c2)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W - 1, H - 1), outline=c1, width=22)
    d.rectangle((22, 22, W - 23, H - 23), outline=ac, width=3)
    d.text((W // 2, 62), label_text(spec), font=font(26, "bold"), fill=ac, anchor="ma")
    ls = lines_of(spec)
    y = 120
    for i, t in enumerate(ls):
        big = i < spec.get("main_lines", 1)
        fz = fit(d, t, W - 140, 56 if big else 34, "black" if big else "bold")
        d.text((W // 2, y), t, font=fz, fill=WHITE, anchor="ma"); y += int(fz.size * 1.35)
    d.rectangle((22, 470, W - 22, H - 22), fill=c1)
    d.text((60, 495), spec["date"], font=font(40), fill=WHITE)
    times(d, 60, 560, spec, WHITE, 30, 12)
    circle(img, spec, 600, 585, 90, 5, ac)
    d = ImageDraw.Draw(img)
    speaker_text(d, 710, 500, spec, WHITE, 330, 32, 18)
    return img


def L_magazine(spec, T):
    """白地・明朝体の大見出し＋縦長の人物写真"""
    c1, c2, ac = T
    img = Image.new("RGBA", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 16), fill=c1)
    d.text((50, 50), label_text(spec), font=font(22, "bold"), fill=c2)
    d.line((50, 88, 640, 88), fill=c1, width=2)
    title_block(d, 50, 110, 620, spec, INK, 50, (90, 96, 110), kind="serif", lh=1.35)
    d.rectangle((50, 470, 640, 680), fill=(244, 246, 250))
    d.rectangle((50, 470, 58, 680), fill=c2)
    d.text((84, 490), spec["date"], font=font(40), fill=c1)
    times(d, 84, 556, spec, INK, 30, 14)
    rect_photo(img, spec, (720, 50, 1030, 470))
    d = ImageDraw.Draw(img)
    speaker_text(d, 875, 490, spec, INK, 320, 32, 18, label=False, center=True)
    logos(img, 740, 650, c1, 280)
    return img


LAYOUTS = {"portrait": L_portrait, "gradient": L_gradient, "split": L_split, "card": L_card,
           "phototop": L_phototop, "bigdate": L_bigdate, "diagonal": L_diagonal,
           "frame": L_frame, "magazine": L_magazine}
