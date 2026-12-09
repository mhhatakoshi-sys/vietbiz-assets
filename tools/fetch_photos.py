#!/usr/bin/env python3
"""Openverse公式API（キー不要）でCC0/パブリックドメインの横長写真候補を集める。
photos/queries.json → photos/cand/<slug>/NN.jpg（長辺1600px）と meta.json"""
import io, json, os, sys, urllib.parse, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = json.load(open(os.path.join(ROOT, "photos", "queries.json"), encoding="utf-8"))
only = set(sys.argv[1:])
UA = {"User-Agent": "vietbiz-assets/1.0 (seminar banner photos)"}
def get(url, t=40):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()
for slug, qs in Q.items():
    if only and slug not in only: continue
    out = os.path.join(ROOT, "photos", "cand", slug); os.makedirs(out, exist_ok=True)
    meta, seen, n = [], set(), 0
    for q in qs:
        api = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
            {"q": q, "license": "cc0,pdm", "aspect_ratio": "wide", "size": "large", "page_size": 6, "mature": "false"})
        try: res = json.loads(get(api))["results"]
        except Exception as e: print("api fail", q, e); continue
        for r in res[:4]:
            if r["id"] in seen or n >= 14: continue
            seen.add(r["id"])
            try:
                im = Image.open(io.BytesIO(get(r["url"], 60))).convert("RGB")
            except Exception as e: print("dl fail", r["url"], e); continue
            if im.width < 1000 or im.width < im.height: continue
            im.thumbnail((1600, 1600)); n += 1
            fn = f"{n:02d}.jpg"; im.save(os.path.join(out, fn), quality=88)
            meta.append({"file": fn, "query": q, "title": r.get("title"), "creator": r.get("creator"),
                         "license": r.get("license"), "source": r.get("foreign_landing_url")})
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), ensure_ascii=False, indent=1)
    print(slug, n)
