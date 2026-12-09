"""セミナーバナー v2（10案）。人物切り抜き＋青系ブランド色＋余白重視。
spec: lines[], main_lines, ymd(YYYY-MM-DD), jp, vn, speaker{id,name,org,role}, bg(任意)
layout: navy / block / photo / split / bigdate / band / arch / stripe / gradient / editorial
"""
import datetime, math, os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "brand", "seminar")
W, H, M = 1080, 720, 64
JP = {"black": "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
      "bold": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
      "med": "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
      "serif": "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"}
LAT = {"bold": "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Bold.ttf",
       "semi": "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-SemiBold.ttf"}
NAVY, BLUE, SKY, PALE, INK, GREY = (10, 30, 72), (0, 74, 173), (86, 170, 240), (238, 243, 250), (22, 28, 40), (96, 106, 124)
WHITE = (255, 255, 255)
GOLD = (214, 176, 98)


def jf(s, k="black"): return ImageFont.truetype(JP[k], s, index=0)
def lf(s, k="bold"): return ImageFont.truetype(LAT[k], s)


def fit(d, t, mw, s, k="black", mn=14):
    while s > mn and d.textlength(t, font=jf(s, k)) > mw: s -= 1
    return jf(s, k)


def track(d, xy, text, font, fill, sp=3, anchor_right=False):
    x, y = xy
    total = sum(d.textlength(c, font=font) for c in text) + sp * (len(text) - 1)
    if anchor_right: x -= total
    for c in text:
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
    return total


def when(spec):
    dt = datetime.date.fromisoformat(spec["ymd"])
    return dt, f"{dt.year}.{dt.month:02d}.{dt.day:02d}", dt.strftime("%a").upper(), "月火水木金土日"[dt.weekday()]


def grad(w, h, c1, c2, ang=0.35):
    g = Image.new("RGB", (w, h)); px = g.load()
    for y in range(h):
        for x in range(w):
            t = min(1, max(0, (x / w) * (1 - ang) + (y / h) * ang))
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return g


def cover(img, w, h, fy=0.5):
    r = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x = (img.width - w) // 2; y = int((img.height - h) * fy)
    return img.crop((x, y, x + w, y + h))


def bgphoto(spec, w=W, h=H):
    if not spec.get("bg"): return None
    return cover(Image.open(os.path.join(ROOT, spec["bg"])).convert("RGB"), w, h, spec.get("focus_y", 0.5))


def tint(spec, w, h, color, alpha, bright=0.75, sat=0.55, fy=None):
    """テーマ写真をブランド色で覆う（文字の可読性確保）。写真が無ければ単色。"""
    ph = bgphoto(spec, w, h) if fy is None else (cover(Image.open(os.path.join(ROOT, spec["bg"])).convert("RGB"), w, h, fy) if spec.get("bg") else None)
    if ph is None:
        return Image.new("RGBA", (w, h), color + (255,))
    ph = ImageEnhance.Brightness(ImageEnhance.Color(ph).enhance(sat)).enhance(bright).convert("RGBA")
    ph.alpha_composite(Image.new("RGBA", (w, h), color + (alpha,)))
    return ph


def hfade(w, h, color, a0, a1, x0=0.0, x1=1.0):
    """左→右で不透明度が変わる色レイヤー"""
    ov = Image.new("RGBA", (w, h), color + (0,))
    al = Image.new("L", (w, 1))
    for x in range(w):
        t = min(1, max(0, (x / w - x0) / max(1e-6, x1 - x0)))
        al.putpixel((x, 0), int(a0 + (a1 - a0) * t))
    ov.putalpha(al.resize((w, h)))
    return ov


def person(img, spec, cx, bottom, height, shadow=0, maxw=None):
    p = Image.open(os.path.join(A, f"speaker_{spec['speaker']['id']}_cut.png")).convert("RGBA")
    r = height / p.height
    if maxw and p.width * r > maxw: r = maxw / p.width
    p = p.resize((int(p.width * r), int(p.height * r)), Image.LANCZOS)
    x, y = int(cx - p.width / 2), int(bottom - p.height)
    if shadow:
        sh = Image.new("RGBA", p.size, (0, 0, 0, 0)); sh.putalpha(p.getchannel("A").point(lambda v: v * shadow // 255))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(sh, (x + 10, y + 8))
    img.alpha_composite(p, (x, y))
    return x, y, p.width, p.height


def logos(img, x, y, w=250, color=WHITE, right=False):
    lg = Image.open(os.path.join(A, "logos_white.png")).convert("RGBA")
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    if color != WHITE:
        s = Image.new("RGBA", lg.size, color + (255,)); s.putalpha(lg.getchannel("A")); lg = s
    if right: x -= lg.width
    img.alpha_composite(lg, (int(x), int(y)))


def title(d, x, y, mw, spec, c_main, c_sub, size=60, k="black", lh=1.28, sub=26):
    ls = spec["lines"]; n = spec.get("main_lines", 1)
    s = min(fit(d, t, mw, size, k).size for t in ls[:n])
    for t in ls[:n]:
        d.text((x, y), t, font=jf(s, k), fill=c_main); y += int(s * lh)
    y += 10
    for t in ls[n:]:
        f = fit(d, t, mw, sub, "bold"); d.text((x, y), t, font=f, fill=c_sub); y += int(f.size * 1.5)
    return y


def times(d, x, y, spec, c, c2, size=24):
    for lab, k in (("日本時間", "jp"), ("ベトナム時間", "vn")):
        d.text((x, y), spec[k].replace("~", "–"), font=lf(size + 4, "semi"), fill=c)
        d.text((x + d.textlength(spec[k].replace("~", "–"), font=lf(size + 4, "semi")) + 12, y + 5), lab, font=jf(size - 6, "med"), fill=c2)
        y += size + 18
    return y


def name_block(d, x, y, spec, c, c2, size=30, right=False, line=None):
    sp = spec["speaker"]
    a = "ra" if right else "la"
    if line:
        d.line((x - 60 if right else x, y, x if right else x + 60, y), fill=line, width=3); y += 16
    d.text((x, y), sp["name"], font=jf(size, "black"), fill=c, anchor=a); y += int(size * 1.35)
    t = f'{sp["org"]}　{sp["role"]}'
    d.text((x, y), t, font=fit(d, t, 320, int(size * 0.55), "med", 10), fill=c2, anchor=a)


def speaker_left(d, x, y, spec, c, c2, accent):
    sp = spec["speaker"]
    y = max(y, 300)
    d.text((x, y), "講演者", font=jf(17, "bold"), fill=accent)
    d.text((x, y + 26), sp["name"], font=jf(30, "black"), fill=c)
    d.text((x, y + 70), f'{sp["org"]}　{sp["role"]}', font=jf(17, "med"), fill=c2)


def kicker(d, x, y, c, text="ONLINE SEMINAR", size=20, sp=4):
    return track(d, (x, y), text, lf(size), c, sp)


def date_line(d, x, y, spec, c, size=40):
    _, ymd, dow, _ = when(spec)
    d.text((x, y), ymd, font=lf(size), fill=c)
    d.text((x + d.textlength(ymd, font=lf(size)) + 12, y + size * 0.32), dow, font=lf(int(size * 0.55), "semi"), fill=c)


# ─────────── 10 layouts ───────────

def navy(spec):
    img = tint(spec, W, H, NAVY, 40, 0.85, 0.7)
    img.alpha_composite(hfade(W, H, NAVY, 240, 30, 0.38, 0.78))
    d = ImageDraw.Draw(img)
    kicker(d, M, M, SKY)
    y = title(d, M, 112, 560, spec, WHITE, (190, 205, 230), 54)
    date_line(d, M, 470, spec, WHITE, 44)
    times(d, M, 530, spec, WHITE, (170, 185, 210))
    logos(img, M, H - M - 18, 230)
    person(img, spec, 850, H, 600, maxw=420)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, y + 26, spec, WHITE, (190, 205, 230), SKY)
    return img


def block(spec):
    img = Image.new("RGBA", (W, H), WHITE + (255,))
    d = ImageDraw.Draw(img)
    img.paste(tint(spec, W - 640, H, BLUE, 70, 0.9, 0.75), (640, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((640, 0, 652, H), fill=SKY)
    kicker(d, M, M, BLUE)
    title(d, M, 112, 540, spec, NAVY, GREY, 50)
    d.line((M, 452, 580, 452), fill=(220, 226, 236), width=2)
    date_line(d, M, 478, spec, NAVY, 42)
    times(d, M, 538, spec, INK, GREY)
    logos(img, M, H - M - 14, 220, NAVY)
    person(img, spec, 860, H, 560, maxw=400)
    d = ImageDraw.Draw(img)
    d.rectangle((680, 600, W - 30, 690), fill=NAVY)
    name_block(d, 704, 612, spec, WHITE, (190, 205, 230), 28)
    return img


def photo(spec):
    bg = bgphoto(spec) or grad(W, H, NAVY, BLUE)
    bg = ImageEnhance.Color(bg).enhance(0.8)
    img = bg.convert("RGBA")
    ov = Image.new("RGBA", (W, H)); px = ov.load()
    for x in range(W):
        a = max(20, int(245 - 225 * max(0, (x - 400)) / 400))
        for y in range(H): px[x, y] = NAVY + (a,)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    kicker(d, M, M, SKY)
    y = title(d, M, 112, 580, spec, WHITE, (205, 215, 235), 54)
    date_line(d, M, 470, spec, WHITE, 44)
    times(d, M, 530, spec, WHITE, (180, 195, 220))
    logos(img, M, H - M - 18, 230)
    person(img, spec, 860, H, 590, shadow=120, maxw=420)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, y + 26, spec, WHITE, (205, 215, 235), SKY)
    return img


def split(spec):
    img = Image.new("RGBA", (W, H), PALE + (255,))
    d = ImageDraw.Draw(img)
    img.paste(tint(spec, W, 300, NAVY, 140, 0.8, 0.7), (0, 0)); d = ImageDraw.Draw(img)
    kicker(d, M, M - 8, SKY)
    title(d, M, 96, 600, spec, WHITE, (190, 205, 230), 46, sub=0) if False else None
    ls = spec["lines"]; n = spec.get("main_lines", 1)
    s = min(fit(d, t, 620, 48).size for t in ls[:n]); y = 104
    for t in ls[:n]: d.text((M, y), t, font=jf(s), fill=WHITE); y += int(s * 1.28)
    y = 322
    for t in ls[n:]:
        f = fit(d, t, 600, 26, "bold"); d.text((M, y), t, font=f, fill=NAVY); y += 40
    date_line(d, M, 488, spec, NAVY, 42)
    times(d, M, 548, spec, INK, GREY)
    logos(img, M, H - M - 14, 220, NAVY)
    person(img, spec, 860, H, 640, shadow=90, maxw=440)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, 366, spec, NAVY, GREY, BLUE)
    return img


def bigdate(spec):
    img = Image.new("RGBA", (W, H), WHITE + (255,))
    d = ImageDraw.Draw(img)
    dt, ymd, dow, jdow = when(spec)
    kicker(d, M, M, BLUE)
    title(d, M, 112, 600, spec, NAVY, GREY, 50)
    big = f"{dt.month}.{dt.day}"
    d.text((M - 4, 400), big, font=lf(120), fill=BLUE)
    bx = M + d.textlength(big, font=lf(120)) + 18
    d.text((bx, 432), str(dt.year), font=lf(26, "semi"), fill=GREY)
    d.text((bx, 466), f"{dow}（{jdow}）", font=jf(26, "bold"), fill=NAVY)
    times(d, M, 556, spec, INK, GREY)
    logos(img, M, H - M - 14, 220, NAVY)
    cm = Image.new("L", (380, 380), 0); ImageDraw.Draw(cm).ellipse((0, 0, 379, 379), fill=255)
    img.paste(tint(spec, 380, 380, BLUE, 50, 0.95, 0.8), (700, 170), cm); d = ImageDraw.Draw(img)
    person(img, spec, 880, H, 600, maxw=400)
    d = ImageDraw.Draw(img)
    d.rectangle((640, 610, 1000, 690), fill=NAVY)
    name_block(d, 662, 620, spec, WHITE, (190, 205, 230), 26)
    return img


def band(spec):
    img = tint(spec, W, H, PALE, 120, 1.05, 0.6)
    img.alpha_composite(hfade(W, H, PALE, 245, 40, 0.4, 0.78))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 470, W, H), fill=NAVY)
    kicker(d, M, M, BLUE)
    y = title(d, M, 112, 620, spec, NAVY, GREY, 52)
    date_line(d, M, 500, spec, WHITE, 42)
    times(d, M, 560, spec, WHITE, (170, 185, 210))
    logos(img, 470, H - M - 14, 200)
    person(img, spec, 880, H, 640, shadow=110, maxw=420)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, y + 26, spec, NAVY, GREY, BLUE)
    return img


def arch(spec):
    img = Image.new("RGBA", (W, H), (246, 244, 239) + (255,))
    d = ImageDraw.Draw(img)
    x0, x1 = 670, 1030
    am = Image.new("L", (x1 - x0, H - 80), 0); ad = ImageDraw.Draw(am)
    ad.rectangle((0, 180, x1 - x0, H - 80), fill=255); ad.ellipse((0, 0, x1 - x0, 360), fill=255)
    img.paste(tint(spec, x1 - x0, H - 80, BLUE, 60, 0.9, 0.8), (x0, 80), am); d = ImageDraw.Draw(img)
    kicker(d, M, M, BLUE)
    title(d, M, 112, 560, spec, NAVY, GREY, 50, k="serif", lh=1.35)
    date_line(d, M, 476, spec, NAVY, 42)
    times(d, M, 536, spec, INK, GREY)
    logos(img, M, H - M - 14, 220, NAVY)
    person(img, spec, (x0 + x1) // 2, H, 600, maxw=380)
    d = ImageDraw.Draw(img)
    d.rectangle((x0 - 30, 610, x1 - 60, 690), fill=WHITE)
    name_block(d, x0 - 10, 620, spec, NAVY, GREY, 26)
    return img


def stripe(spec):
    img = Image.new("RGBA", (W, H), NAVY + (255,))
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    for i in range(-H, W, 26): od.line((i, H, i + H, 0), fill=(255, 255, 255, 14), width=2)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    pm = Image.new("L", (W, H), 0); ImageDraw.Draw(pm).polygon([(600, 0), (W, 0), (W, H), (420, H)], fill=255)
    img.paste(tint(spec, W, H, BLUE, 50, 0.9, 0.8), (0, 0), pm); d = ImageDraw.Draw(img)
    d.line((600, 0, 420, H), fill=GOLD, width=4)
    kicker(d, M, M, GOLD)
    y = title(d, M, 112, 470, spec, WHITE, (200, 212, 235), 50)
    date_line(d, M, 470, spec, WHITE, 42)
    times(d, M, 530, spec, WHITE, (170, 185, 210))
    logos(img, M, H - M - 18, 220)
    person(img, spec, 850, H, 610, shadow=120, maxw=420)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, y + 26, spec, WHITE, (200, 212, 235), GOLD)
    return img


def gradient(spec):
    img = tint(spec, W, H, (0, 70, 170), 50, 0.85, 0.7)
    img.alpha_composite(hfade(W, H, (0, 56, 150), 235, 40, 0.38, 0.8))
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    od.ellipse((620, 60, 1180, 620), outline=(255, 255, 255, 50), width=2)
    od.ellipse((700, 140, 1100, 540), outline=(255, 255, 255, 35), width=2)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    kicker(d, M, M, WHITE)
    y = title(d, M, 112, 580, spec, WHITE, (225, 236, 250), 54)
    date_line(d, M, 470, spec, WHITE, 44)
    times(d, M, 530, spec, WHITE, (215, 228, 248))
    logos(img, M, H - M - 18, 230)
    person(img, spec, 870, H, 600, shadow=110, maxw=420)
    d = ImageDraw.Draw(img)
    speaker_left(d, M, y + 26, spec, WHITE, (225, 236, 250), WHITE)
    return img


def editorial(spec):
    img = Image.new("RGBA", (W, H), WHITE + (255,))
    d = ImageDraw.Draw(img)
    d.line((M, M + 34, W - M, M + 34), fill=NAVY, width=2)
    kicker(d, M, M, NAVY, "VIETBIZ  ONLINE SEMINAR", 18, 3)
    _, ymd, dow, _ = when(spec)
    track(d, (W - M, M), f"{ymd}  {dow}", lf(18), NAVY, 3, anchor_right=True)
    title(d, M, 136, 560, spec, INK, GREY, 52, k="serif", lh=1.38)
    d.line((M, 470, 600, 470), fill=(210, 214, 222), width=1)
    d.text((M, 492), "開催日時", font=jf(18, "bold"), fill=BLUE)
    date_line(d, M, 520, spec, INK, 38)
    times(d, M, 576, spec, INK, GREY, 22)
    img.paste(tint(spec, 360, 560, BLUE, 40, 1.0, 0.8), (W - M - 360, 124))
    person(img, spec, W - M - 180, 684, 540, maxw=350)
    d = ImageDraw.Draw(img)
    d.rectangle((W - M - 360, 612, W - M, 684), fill=NAVY)
    name_block(d, W - M - 340, 620, spec, WHITE, (190, 205, 230), 24)
    logos(img, M, H - 46, 180, NAVY)
    return img


LAYOUTS = {f.__name__: f for f in (navy, block, photo, split, bigdate, band, arch, stripe, gradient, editorial)}


def build(spec, out):
    img = LAYOUTS[spec.get("layout", "navy")](spec)
    img.convert("RGB").save(out, "JPEG", quality=93)
    return out
