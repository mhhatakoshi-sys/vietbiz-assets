#!/usr/bin/env python3
"""specs/*.json を読み、未作成のサムネイルを thumbs/<slug>.png に描画する（GitHub Actions用）。
spec例: {"slug":"vn_xxx_20261210","photo_url":"https://images.unsplash.com/...","focus_y":0.5,
         "line1":"ベトナム法人設立の流れ","line2":"手続・期間・費用を解説","icon":"law",
         "layout":"panel","tag":"REPORT"}
layout: magazine（紙色＋額装写真）/ diagonal（斜めの色面）/ bignum（大きな数字、big 指定時）/ topstrip（上部の白帯・ニュース向け）
        / panel / box / gradient / band。省略時は同じ日付の記事で型が重ならないよう自動で割り振る。
big: bignum 型で大きく出す数字・キーワード（例 "393"）。theme: navy/green/teal/wine/charcoal（省略時は自動）。
panel では line1・line2 に「\n」を入れて改行位置を指定できる。
tag は gradient の赤いタグの文字（省略時は icon が news なら NEWS、それ以外は REPORT）。"""
import glob, json, os, re, sys, tempfile, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_thumbnail import build, LAYOUTS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def order_key(p):
    slug = os.path.splitext(os.path.basename(p))[0]
    m = re.search(r"(\d{8})$", slug)
    return (m.group(1) if m else "00000000", slug)


ARTICLE_ROTATION = ["magazine", "diagonal", "panel", "box", "gradient", "band"]
NEWS_ROTATION = ["topstrip", "gradient"]
THEME_ROTATION = ["navy", "green", "teal", "wine", "charcoal"]

paths = sorted(glob.glob(os.path.join(ROOT, "specs", "*.json")), key=order_key)
used_by_day = {}
for i, p in enumerate(paths):
    s = json.load(open(p, encoding="utf-8"))
    day = order_key(p)[0]
    used = used_by_day.setdefault(day, [])
    layout = s.get("layout")
    if not layout:
        rot = NEWS_ROTATION if s.get("icon") == "news" else (["bignum"] + ARTICLE_ROTATION if s.get("big") else ARTICLE_ROTATION)
        start = (int(day[-2:]) if day.isdigit() else i) % len(rot)
        cand = rot[start:] + rot[:start]
        layout = next((c for c in cand if c not in used), cand[0])
    used.append(layout)
    out = os.path.join(ROOT, "thumbs", s["slug"] + ".png")
    if os.path.exists(out) and not s.get("force"):
        continue
    src = s.get("photo_path") and os.path.join(ROOT, s["photo_path"])
    if not src:
        src = tempfile.mktemp(suffix=".jpg")
        req = urllib.request.Request(s["photo_url"], headers={"User-Agent": "vietbiz-thumb/1.0"})
        open(src, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    theme = s.get("theme") or THEME_ROTATION[(len(used) + int(day[-1]) if day.isdigit() else i) % len(THEME_ROTATION)]
    build(src, s["line1"], s["line2"], s.get("icon", "research"), out,
          focus_y=s.get("focus_y", 0.5), layout=layout, tag=s.get("tag"), big=s.get("big"), theme=theme)
    print("rendered", out, layout, theme)
