#!/usr/bin/env python3
"""VietBiz セミナーページ用バナー（1080×720、3:2）を、過去バナー（12/24回）の型で作る。

型：暗くした背景写真＋青い有機的な帯（左上にタイトル、下部に日時・講演者）
    ＋円形の講演者写真＋右下に OneValue / VietBiz ロゴ。
素材（brand/seminar/）は過去バナーから切り出したもの：
  blue_shapes_mask.png（青い帯の形）、speaker_<id>_circle.png（講演者）、logos_white.png（ロゴ）

使い方:
  python3 tools/make_seminar_banner.py spec.json out.jpg
spec例:
  {"bg": "ref/68.jpg", "title": "ベトナムの介護市場はまだ早いのか？",
   "sub": ["― 在宅支援・デイサービス・見守りで", "今から始める市場開拓"],
   "date": "1月15日(金)", "jp": "15:00~15:30", "vn": "13:00~13:30",
   "speaker": {"id": "saito", "name": "齊藤 大将", "org": "ONE-VALUE(株)", "role": "ベトナム専門コンサルタント"}}
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "brand", "seminar")
W, H = 1080, 720
BLUE = (0, 74, 173)
BLACK_F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
BOLD_F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def f(size, black=True):
    return ImageFont.truetype(BLACK_F if black else BOLD_F, size, index=0)


def fit(d, text, max_w, size, black=True, min_size=26):
    while size > min_size and d.textlength(text, font=f(size, black)) > max_w:
        size -= 1
    return f(size, black)


def cover(img):
    r = max(W / img.width, H / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def calendar(d, x, y, s=30):
    d.rectangle((x, y + 4, x + s, y + s), outline="white", width=3)
    d.line((x, y + 11, x + s, y + 11), fill="white", width=3)
    for i in range(1, 4):
        d.line((x + i * s / 4, y + 11, x + i * s / 4, y + s), fill="white", width=1)
        d.line((x, y + 11 + i * (s - 11) / 4, x + s, y + 11 + i * (s - 11) / 4), fill="white", width=1)
    for xx in (x + 7, x + s - 7):
        d.line((xx, y, xx, y + 7), fill="white", width=3)


def clock(d, x, y, s=30):
    d.ellipse((x, y, x + s, y + s), outline="white", width=3)
    c = (x + s / 2, y + s / 2)
    d.line((c[0], c[1], c[0], y + 6), fill="white", width=3)
    d.line((c[0], c[1], x + s - 8, c[1]), fill="white", width=3)


def flag(img, x, y, kind, w=34, h=23):
    d = ImageDraw.Draw(img)
    if kind == "jp":
        d.rectangle((x, y, x + w, y + h), fill="white")
        r = h * 0.3
        d.ellipse((x + w / 2 - r, y + h / 2 - r, x + w / 2 + r, y + h / 2 + r), fill=(188, 0, 45))
    else:
        d.rectangle((x, y, x + w, y + h), fill=(218, 37, 29))
        cx, cy, r = x + w / 2, y + h / 2, h * 0.36
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.4
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=(255, 221, 0))


def build(spec, out):
    lay = spec.get("layout", "classic")
    if lay != "classic":
        import seminar_layouts as SL
        img = SL.LAYOUTS[lay](spec, SL.THEMES[spec.get("theme", "navy")])
        img.convert("RGB").save(out, "JPEG", quality=92)
        return out
    bg = cover(Image.open(os.path.join(ROOT, spec["bg"])).convert("RGB"))
    bg = ImageEnhance.Color(bg).enhance(0.85)
    bg = ImageEnhance.Brightness(bg).enhance(0.62)
    img = bg.convert("RGBA")
    mask = Image.open(os.path.join(A, "blue_shapes_mask.png")).convert("L").resize((W, H))
    img.paste(Image.new("RGBA", (W, H), BLUE + (255,)), (0, 0), mask)
    d = ImageDraw.Draw(img)

    # タイトル（左上）と副題（右寄せ）
    ft = fit(d, spec["title"], W - 60, 54)
    d.text((30, 52), spec["title"], font=ft, fill="white")
    y = 52 + ft.size + 30
    for line in spec.get("sub", []):
        fs = fit(d, line, W - 80, 42)
        d.text((W - 36, y), line, font=fs, fill="white", anchor="ra")
        y += fs.size + 16

    # 開催日時（左下）
    d.text((155, 392), "開催日時", font=f(30), fill="white")
    fd = f(36)
    calendar(d, 104, 448)
    d.text((146, 438), spec["date"], font=fd, fill="white")
    clock(d, 104, 507); flag(img, 120, 530, "jp")
    d.text((160, 498), spec["jp"], font=fd, fill="white")
    clock(d, 104, 566); flag(img, 120, 589, "vn")
    d.text((160, 557), spec["vn"], font=fd, fill="white")

    # 講演者（円形写真＋右側の文字）
    sp = spec["speaker"]
    ph = Image.open(os.path.join(A, f"speaker_{sp['id']}_circle.png")).convert("RGBA")
    cx, cy, r = 561, 505, 157
    ring = 8
    d.ellipse((cx - r - ring, cy - r - ring, cx + r + ring, cy + r + ring), fill="white")
    ph = ph.resize((2 * r, 2 * r), Image.LANCZOS)
    img.alpha_composite(ph, (cx - r, cy - r))
    d = ImageDraw.Draw(img)
    x0 = 745
    d.text((x0, 424), "講演者", font=f(24), fill="white")
    d.text((x0, 452), sp["name"], font=fit(d, sp["name"], W - x0 - 20, 44), fill="white")
    d.text((x0, 513), sp["org"], font=fit(d, sp["org"], W - x0 - 20, 28), fill="white")
    d.text((x0, 552), sp["role"], font=fit(d, sp["role"], W - x0 - 20, 24), fill="white")

    lg = Image.open(os.path.join(A, "logos_white.png")).convert("RGBA")
    img.alpha_composite(lg, (805, 660))
    img.convert("RGB").save(out, "JPEG", quality=92)
    return out


if __name__ == "__main__":
    print(build(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]))
