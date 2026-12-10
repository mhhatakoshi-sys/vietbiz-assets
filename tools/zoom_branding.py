#!/usr/bin/env python3
"""Zoomウェビナーのブランディング（壁紙・バーチャル背景）を確認／アップロードする。
zoom/branding/<name>.json:
  {"inspect": ["88492038090"]}                       → zoom/out/branding_<id>.json に現状を保存
  {"webinar_id": "811...", "wallpaper": "path.jpg", "virtual_background": "path.jpg", "done": false}
"""
import glob, json, mimetypes, os, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zoom_webinar import Zoom, OUT, log

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def multipart(path, field="file"):
    b = "----vb" + uuid.uuid4().hex
    name = os.path.basename(path)
    ctype = mimetypes.guess_type(name)[0] or "image/jpeg"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n").encode() + open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    return body, f"multipart/form-data; boundary={b}"


def main():
    z = Zoom()
    for f in sorted(glob.glob(os.path.join(ROOT, "zoom", "branding", "*.json"))):
        spec = json.load(open(f, encoding="utf-8"))
        if spec.get("done"):
            continue
        res = {}
        for wid in spec.get("inspect", []):
            try:
                br = z.call("GET", f"/webinars/{wid}/branding")
            except Exception as e:
                br = {"error": str(e)}
            json.dump(br, open(os.path.join(OUT, f"branding_{wid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            log("inspected", wid)
        wid = spec.get("webinar_id")
        if wid:
            for key, ep in (("wallpaper", "wallpaper"), ("virtual_background", "virtual_backgrounds")):
                if not spec.get(key):
                    continue
                try:
                    body, ct = multipart(os.path.join(ROOT, spec[key]))
                    r = z.call("POST", f"/webinars/{wid}/branding/{ep}", raw=body, ctype=ct)
                    res[key] = {"ok": True, "resp": r}
                    if key == "virtual_background" and r.get("id"):
                        try:
                            z.call("PATCH", f"/webinars/{wid}/branding/virtual_backgrounds?id={r['id']}&set_default=true")
                            res[key]["default"] = True
                        except Exception as e:
                            res[key]["default_error"] = str(e)
                except Exception as e:
                    res[key] = {"ok": False, "error": str(e)}
            try:
                res["after"] = z.call("GET", f"/webinars/{wid}/branding")
            except Exception as e:
                res["after"] = {"error": str(e)}
            json.dump(res, open(os.path.join(OUT, f"branding_result_{wid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            log("branding", wid, {k: v.get("ok") for k, v in res.items() if isinstance(v, dict) and "ok" in v})
        spec["done"] = True
        json.dump(spec, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
