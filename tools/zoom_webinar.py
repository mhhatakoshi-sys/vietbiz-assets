#!/usr/bin/env python3
"""Zoomウェビナーを、直近のウェビナー（またはテンプレート）の設定を踏襲して作成する（GitHub Actions用）。

必要な GitHub Secrets（リポジトリの Settings → Secrets and variables → Actions に人が登録する）:
  ZOOM_ACCOUNT_ID / ZOOM_CLIENT_ID / ZOOM_CLIENT_SECRET : Server-to-Server OAuth アプリの値
  ZOOM_HOST_EMAIL : ウェビナーのホストになる Zoom ユーザーのメールアドレス

入力: zoom/specs/<slug>.json
  {"slug": "...", "topic": "ウェビナー名", "start_time": "2027-01-15T15:00:00", "duration": 30,
   "agenda": "説明文（2000字まで）", "copy_from_id": 任意（踏襲元のウェビナーID。省略時は直近のウェビナー）,
   "template_id": 任意, "virtual_background": 任意（リポジトリ内の画像パス）}
出力: zoom/out/<slug>.json  … webinar_id、registration_url と、踏襲できた項目・できなかった項目
       zoom/out/_inventory.json … ホストのテンプレートと予定ウェビナーの一覧（ID・名前・日時のみ）

公開リポジトリで動くため、start_url・パスワード・メールアドレス・登録者情報は一切出力しない。
"""
import base64, glob, json, os, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

API = "https://api.zoom.us/v2"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "zoom", "out")

# 直近のウェビナーから引き継ぐ設定（主催者固有の値やURLは除く）
SETTING_KEYS = [
    "approval_type", "registration_type", "audio", "auto_recording", "host_video", "panelists_video",
    "practice_session", "hd_video", "hd_video_for_attendees", "send_1080p_video_to_attendees",
    "on_demand", "post_webinar_survey", "survey_url", "registrants_restrict_number",
    "allow_multiple_devices", "close_registration", "show_share_button", "attendees_and_panelists_reminder_email_notification",
    "follow_up_attendees_email_notification", "follow_up_absentees_email_notification",
    "registrants_email_notification", "registrants_confirmation_email", "notify_registrants",
    "panelist_authentication", "meeting_authentication", "add_watermark", "add_audio_watermark",
    "question_and_answer", "language", "enable_session_branding", "allow_host_control_participant_mute_state",
    "email_in_attendee_report", "contact_name", "contact_email", "question_and_answer",
    "panelists_invitation_email_notification", "request_permission_to_unmute_participants",
]


def log(*a):
    print(*a, flush=True)


def token():
    acc, cid, sec = (os.environ.get(k, "") for k in ("ZOOM_ACCOUNT_ID", "ZOOM_CLIENT_ID", "ZOOM_CLIENT_SECRET"))
    if not (acc and cid and sec):
        sys.exit("Zoom の Secrets が未登録です（ZOOM_ACCOUNT_ID / ZOOM_CLIENT_ID / ZOOM_CLIENT_SECRET）")
    req = urllib.request.Request(
        "https://zoom.us/oauth/token?" + urllib.parse.urlencode({"grant_type": "account_credentials", "account_id": acc}),
        method="POST", headers={"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode()})
    return json.load(urllib.request.urlopen(req, timeout=30))["access_token"]


class Zoom:
    def __init__(self):
        self.t = token()

    def call(self, method, path, body=None, raw=None, ctype=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        h = {"Authorization": "Bearer " + self.t}
        if data is not None:
            h["Content-Type"] = ctype or "application/json"
        req = urllib.request.Request(API + path, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                txt = r.read().decode() or "{}"
                return json.loads(txt) if txt.strip().startswith(("{", "[")) else {}
        except urllib.error.HTTPError as e:
            msg = ""
            try:
                j = json.loads(e.read().decode())
                msg = f'{j.get("code","")} {j.get("message","")}'
                if j.get("errors"):
                    msg += " " + "; ".join(f'{x.get("field","")}: {x.get("message","")}' for x in j["errors"])[:300]
            except Exception:
                pass
            raise RuntimeError(f"{method} {path.split('?')[0]} -> HTTP {e.code} {msg}")


def pick_source(z, host, spec):
    if spec.get("copy_from_id"):
        return str(spec["copy_from_id"])
    ws = z.call("GET", f"/users/{host}/webinars?type=scheduled&page_size=300").get("webinars", [])
    ws = [w for w in ws if "テスト" not in w.get("topic", "") and "test" not in w.get("topic", "").lower()]
    if not ws:
        return None
    # 一番新しく作られたものを「直近の設定」とみなす
    ws.sort(key=lambda w: w.get("created_at", ""), reverse=True)
    return str(ws[0]["id"])


def inventory(z, host):
    tpl = z.call("GET", f"/users/{host}/webinar_templates").get("templates", [])
    ws = z.call("GET", f"/users/{host}/webinars?type=scheduled&page_size=300").get("webinars", [])
    inv = {"updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "templates": [{"id": t.get("id"), "name": t.get("name")} for t in tpl],
           "scheduled_webinars": [{"id": w.get("id"), "topic": w.get("topic"), "start_time": w.get("start_time"),
                                   "created_at": w.get("created_at")} for w in ws]}
    json.dump(inv, open(os.path.join(OUT, "_inventory.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def copy_questions(z, src_id, wid):
    q = z.call("GET", f"/webinars/{src_id}/registrants/questions")
    std = [{"field_name": x["field_name"], "required": bool(x.get("required"))}
           for x in q.get("questions", []) if x.get("field_name") not in ("first_name", "email")]
    cus = []
    for c in q.get("custom_questions", []):
        item = {"title": c.get("title", "")[:200], "type": c.get("type", "short"), "required": bool(c.get("required"))}
        if item["type"] != "short" and c.get("answers"):
            item["answers"] = [a for a in c["answers"] if a][:50]
        cus.append(item)
    body = {"questions": std, "custom_questions": cus}
    try:
        z.call("PATCH", f"/webinars/{wid}/registrants/questions", body)
    except RuntimeError:
        # 標準質問だけ→カスタムだけ、の順に分けて再試行し、どちらが原因か分かるようにする
        z.call("PATCH", f"/webinars/{wid}/registrants/questions", {"questions": std})
        z.call("PATCH", f"/webinars/{wid}/registrants/questions", {"questions": std, "custom_questions": cus})


def create(z, host, spec):
    res = {"slug": spec["slug"], "copied": [], "not_copied": []}
    src_id = pick_source(z, host, spec)
    src = z.call("GET", f"/webinars/{src_id}") if src_id else {}
    res["copied_from"] = {"id": src_id, "topic": src.get("topic")} if src_id else None
    settings = {k: v for k, v in (src.get("settings") or {}).items() if k in SETTING_KEYS}
    settings.setdefault("approval_type", 0)   # 自動承認（マニュアル：基本は自動）
    settings["registrants_email_notification"] = True
    body = {"topic": spec["topic"], "type": 5, "start_time": spec["start_time"], "timezone": "Asia/Tokyo",
            "duration": int(spec.get("duration", 30)), "agenda": spec.get("agenda", "")[:2000], "settings": settings}
    if spec.get("template_id"):
        body["template_id"] = spec["template_id"]
    w = z.call("POST", f"/users/{host}/webinars", body)
    wid = str(w["id"])
    res["webinar_id"] = wid
    res["copied"].append("基本設定（登録制・承認・通知・録画・Q&A等）")

    if src_id:
        # 登録フォームの質問
        try:
            copy_questions(z, src_id, wid)
            res["copied"].append("登録フォームの質問（標準・カスタム）")
        except Exception as e:
            res["not_copied"].append(f"登録フォームの質問: {e}")
        # アンケート
        try:
            s = z.call("GET", f"/webinars/{src_id}/survey")
            s = {k: v for k, v in s.items() if k in ("custom_survey", "show_in_the_browser", "show_in_the_follow_up_email", "third_party_survey")}
            if s:
                z.call("PATCH", f"/webinars/{wid}/survey", s)
                res["copied"].append("終了後アンケート")
        except Exception as e:
            res["not_copied"].append(f"アンケート: {e}")
        # パネリスト（講演者）
        try:
            ps = z.call("GET", f"/webinars/{src_id}/panelists").get("panelists", [])
            if ps:
                z.call("POST", f"/webinars/{wid}/panelists",
                       {"panelists": [{"name": p.get("name"), "email": p.get("email")} for p in ps]})
                res["copied"].append(f"パネリスト {len(ps)}名（直近と同じ）")
        except Exception as e:
            res["not_copied"].append(f"パネリスト: {e}")

    # バーチャル背景
    bg = spec.get("virtual_background")
    if bg:
        try:
            path = os.path.join(ROOT, bg)
            boundary = "----vietbiz" + wid
            fn = os.path.basename(path)
            payload = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{fn}\"\r\n"
                       f"Content-Type: image/{'png' if fn.endswith('.png') else 'jpeg'}\r\n\r\n").encode() + open(path, "rb").read() + \
                      f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"set_default_for_all_panelists\"\r\n\r\ntrue\r\n--{boundary}--\r\n".encode()
            z.call("POST", f"/webinars/{wid}/branding/virtual_backgrounds", raw=payload,
                   ctype=f"multipart/form-data; boundary={boundary}")
            res["copied"].append("バーチャル背景（全パネリストの既定）")
        except Exception as e:
            res["not_copied"].append(f"バーチャル背景: {e}")

    info = z.call("GET", f"/webinars/{wid}")
    res["registration_url"] = info.get("registration_url") or info.get("join_url")
    res["topic"] = info.get("topic")
    res["start_time"] = info.get("start_time")
    res["not_copied"].append("登録ページのバナー・ロゴ・講演者紹介、ソース追跡リンクはAPI非対応のため手作業（マニュアル設定1・6）")
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    host = os.environ.get("ZOOM_HOST_EMAIL", "")
    if not host:
        sys.exit("ZOOM_HOST_EMAIL が未登録です")
    z = Zoom()
    inventory(z, host)
    for p in sorted(glob.glob(os.path.join(ROOT, "zoom", "specs", "*.json"))):
        spec = json.load(open(p, encoding="utf-8"))
        out = os.path.join(OUT, spec["slug"] + ".json")
        if os.path.exists(out) and not spec.get("force"):
            continue
        try:
            if spec.get("repair_webinar_id"):
                r = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {"slug": spec["slug"]}
                wid = str(spec["repair_webinar_id"]); src = str(spec["copy_from_id"])
                r["not_copied"] = [x for x in r.get("not_copied", []) if not x.startswith("登録フォームの質問")]
                try:
                    copy_questions(z, src, wid)
                    r.setdefault("copied", []).append("登録フォームの質問（標準・カスタム）")
                except Exception as e:
                    r["not_copied"].insert(0, f"登録フォームの質問: {e}")
                spec_done = dict(spec); spec_done.pop("repair_webinar_id"); spec_done.pop("force", None)
                json.dump(spec_done, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            else:
                r = create(z, host, spec)
            log("created", spec["slug"])
        except Exception as e:
            r = {"slug": spec["slug"], "error": str(e)}
            log("failed", spec["slug"], str(e))
        r["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
