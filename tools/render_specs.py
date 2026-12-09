#!/usr/bin/env python3
"""specs/*.json を読み、未作成のサムネイルを thumbs/<slug>.png に描画する（GitHub Actions用）。
spec例: {"slug":"vn_xxx_20261210","photo_url":"https://images.unsplash.com/...","focus_y":0.5,
         "line1":"ベトナム法人設立の流れ","line2":"手続・期間・費用を解説","icon":"law",
         "layout":"panel","tag":"REPORT"}
layout: band（下部帯）/ panel（左パネル）/ box（白カード）/ gradient（グラデーション＋左揃え）
  省略時は、slug 末尾の日付順に並べた順番で4種類を自動で割り振る（並んだときに同じ型が続かないように）。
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


paths = sorted(glob.glob(os.path.join(ROOT, "specs", "*.json")), key=order_key)
for i, p in enumerate(paths):
    s = json.load(open(p, encoding="utf-8"))
    out = os.path.join(ROOT, "thumbs", s["slug"] + ".png")
    if os.path.exists(out) and not s.get("force"):
        continue
    layout = s.get("layout") or LAYOUTS[i % len(LAYOUTS)]
    src = s.get("photo_path") and os.path.join(ROOT, s["photo_path"])
    if not src:
        src = tempfile.mktemp(suffix=".jpg")
        req = urllib.request.Request(s["photo_url"], headers={"User-Agent": "vietbiz-thumb/1.0"})
        open(src, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    build(src, s["line1"], s["line2"], s.get("icon", "research"), out,
          focus_y=s.get("focus_y", 0.5), layout=layout, tag=s.get("tag"))
    print("rendered", out, layout)
