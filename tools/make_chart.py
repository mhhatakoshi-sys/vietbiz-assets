#!/usr/bin/env python3
"""VietBiz 記事用の図表（PNG, 1200px幅）を JSON 指定から作る。

種類:
  bar   : 単系列の棒グラフ   {"type":"bar","title":..,"unit":..,"labels":[..],"values":[..],"highlight":3,"note":..}
  flow  : 手順の比較フロー   {"type":"flow","title":..,"rows":[{"name":"従来","steps":["..",".."]},..],"note":..}
  table : 表（年表・比較表） {"type":"table","title":..,"header":[..],"rows":[[..],..],"col_widths":[..],"note":..}
使い方: python3 tools/make_chart.py spec.json out.png
出所の表記（「出所：〇〇を基にONE-VALUE作成」）は note に入れる。
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
NAVY, NAVY_L = (31, 58, 110), (154, 172, 205)
INK, INK2, GRID, BG, RED = (33, 37, 41), (100, 106, 115), (226, 229, 234), (255, 255, 255), (200, 40, 32)
W = 1200


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size, index=0)


CLOSE = "）)」』】、。，．・ー〜％%：:"
OPEN = "（(「『【"


def _units(text):
    import re
    toks = re.findall(r"[A-Za-z0-9.,/%\-&]+|\n|.", text)
    units = []
    for t in toks:
        if units and t in CLOSE and units[-1] != "\n":
            units[-1] += t
        elif units and units[-1] and units[-1][-1] in OPEN and t != "\n":
            units[-1] += t
        else:
            units.append(t)
    return units


def wrap(d, text, font, max_w):
    lines, cur = [], ""
    for u in _units(text):
        if u == "\n":
            lines.append(cur); cur = ""; continue
        if d.textlength(cur + u, font=font) > max_w and cur:
            lines.append(cur); cur = u.lstrip()
        else:
            cur += u
    if cur:
        lines.append(cur)
    return lines


def header(d, title, y=36):
    d.rectangle((48, y + 4, 56, y + 40), fill=NAVY)
    d.text((72, y), title, font=f(34, True), fill=INK)
    return y + 74


def footer(img, d, note, y):
    if note:
        for ln in wrap(d, note, f(20), W - 96):
            d.text((48, y), ln, font=f(20), fill=INK2); y += 30
    return img.crop((0, 0, W, y + 24))


def bar(s):
    H = 790
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    y0 = header(d, s["title"])
    if s.get("unit"):
        d.text((48, y0 - 10), s["unit"], font=f(20), fill=INK2)
    top, base = y0 + 40, H - 150
    vals, labs = s["values"], s["labels"]
    vmax = max(vals) * 1.15
    n = len(vals); left, right = 80, W - 60
    slot = (right - left) / n; bw = min(150, slot * .52)
    d.line((left, base, right, base), fill=(160, 165, 172), width=2)
    hi = s.get("highlight")
    for i, (v, lb) in enumerate(zip(vals, labs)):
        cx = left + slot * (i + .5)
        h = (base - top) * v / vmax
        col = NAVY if (hi is None or i == hi) else NAVY_L
        d.rounded_rectangle((cx - bw / 2, base - h, cx + bw / 2, base), radius=4, fill=col)
        d.rectangle((cx - bw / 2, base - 4, cx + bw / 2, base), fill=col)
        d.text((cx, base - h - 12), f"{v:,}", font=f(30, True), fill=INK, anchor="mb")
        for k, ln in enumerate(lb.split("\n")):
            d.text((cx, base + 16 + k * 28), ln, font=f(21, k == 0), fill=INK if k == 0 else INK2, anchor="ma")
    return footer(img, d, s.get("note"), H - 56)


def flow(s):
    rows = s["rows"]; rh = 170
    H = 140 + rh * len(rows) + 120
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    y = header(d, s["title"]) + 10
    for r in rows:
        d.text((48, y), r["name"], font=f(24, True), fill=NAVY if r.get("accent") else INK)
        steps = r["steps"]; n = len(steps)
        x0, gap = 48, 44
        bw = (W - 96 - gap * (n - 1)) / n
        for i, st in enumerate(steps):
            x = x0 + i * (bw + gap); by = y + 42
            fill = NAVY if (r.get("accent") and i == 0) else (244, 246, 250)
            tc = "white" if (r.get("accent") and i == 0) else INK
            d.rounded_rectangle((x, by, x + bw, by + 96), radius=8, fill=fill, outline=NAVY if r.get("accent") else (200, 205, 214), width=2)
            lines = wrap(d, st, f(22, True), bw - 24)
            ty = by + 48 - len(lines) * 15
            for ln in lines:
                d.text((x + bw / 2, ty), ln, font=f(22, True), fill=tc, anchor="ma"); ty += 30
            if i < n - 1:
                ax = x + bw + 8; ay = by + 48
                d.line((ax, ay, ax + gap - 16, ay), fill=INK2, width=3)
                d.polygon([(ax + gap - 16, ay - 8), (ax + gap - 6, ay), (ax + gap - 16, ay + 8)], fill=INK2)
        if r.get("caption"):
            d.text((48, y + 146), r["caption"], font=f(20), fill=RED if r.get("accent") else INK2)
        y += rh + (20 if r.get("caption") else 0)
    return footer(img, d, s.get("note"), y + 10)


def table(s):
    hdr, rows = s["header"], s["rows"]
    cw = s.get("col_widths") or [1] * len(hdr)
    tot = sum(cw); widths = [(W - 96) * c / tot for c in cw]
    img = Image.new("RGB", (W, 3000), BG); d = ImageDraw.Draw(img)
    y = header(d, s["title"])
    def row(cells, y, head=False, zebra=False):
        fnt = f(22, True) if head else f(21)
        wrapped = [wrap(d, c, fnt, w - 28) for c, w in zip(cells, widths)]
        h = max(len(w) for w in wrapped) * 32 + 24
        d.rectangle((48, y, W - 48, y + h), fill=NAVY if head else ((246, 248, 251) if zebra else BG))
        x = 48
        for k, (ls, w) in enumerate(zip(wrapped, widths)):
            for j, ln in enumerate(ls):
                d.text((x + 14, y + 12 + j * 32), ln, font=f(22, True) if (head or k == 0) else fnt,
                       fill="white" if head else (NAVY if k == 0 else INK))
            x += w
        d.line((48, y + h, W - 48, y + h), fill=GRID, width=1)
        return y + h
    y = row(hdr, y, head=True)
    for i, r in enumerate(rows):
        y = row(r, y, zebra=i % 2 == 1)
    return footer(img, d, s.get("note"), y + 18)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = {"bar": bar, "flow": flow, "table": table}[spec["type"]](spec)
    out.save(sys.argv[2], "PNG", optimize=True)
    print(sys.argv[2])
