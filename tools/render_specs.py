#!/usr/bin/env python3
"""specs/*.json を読み、未作成のサムネイルを thumbs/<slug>.png に描画する（GitHub Actions用）。
spec例: {"slug":"vietnam-company-setup-2026","photo_url":"https://images.unsplash.com/...",
         "line1":"ベトナム法人設立の流れ","line2":"2026年版 手続・期間・費用を解説","icon":"law"}"""
import glob, json, os, sys, tempfile, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_thumbnail import build
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in sorted(glob.glob(os.path.join(ROOT, "specs", "*.json"))):
    s = json.load(open(p, encoding="utf-8"))
    out = os.path.join(ROOT, "thumbs", s["slug"] + ".png")
    if os.path.exists(out) and not s.get("force"):
        continue
    src = s.get("photo_path") and os.path.join(ROOT, s["photo_path"])
    if not src:
        src = tempfile.mktemp(suffix=".jpg")
        req = urllib.request.Request(s["photo_url"], headers={"User-Agent": "vietbiz-thumb/1.0"})
        open(src, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    build(src, s["line1"], s["line2"], s.get("icon", "research"), out, focus_y=s.get("focus_y", 0.5))
    print("rendered", out)
