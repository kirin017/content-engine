"""Đăng video lên TikTok qua Content Posting API chính thức.

Lệnh:
  python tiktok_post.py auth-url                 # in link đăng nhập TikTok
  python tiktok_post.py auth-code "<URL callback>"  # đổi mã lấy token
  python tiktok_post.py whoami                   # kiểm tra tài khoản đang kết nối
  python tiktok_post.py creator-info             # quyền riêng tư được phép, giới hạn thời lượng
  python tiktok_post.py draft video.mp4          # gửi vào hộp nháp TikTok (inbox)
  python tiktok_post.py post video.mp4 --caption "..." --privacy SELF_ONLY [--yes]
  python tiktok_post.py slideshow slides/series1-bai1 [--direct --privacy SELF_ONLY]
  python tiktok_post.py status <publish_id>
  python tiktok_post.py queue                    # xem các bài sắp gửi (queue.txt)
  python tiktok_post.py send-next --count 5 --yes   # đẩy ảnh lên Pages + gửi 5 bài tiếp theo vào hộp nháp
  python tiktok_post.py stats                    # số liệu từng bài + trung bình theo theme/series
  python tiktok_post.py discord-test             # thử webhook Discord (DISCORD_WEBHOOK_URL trong .env)

Bài từ agent research (run_research.cmd) nằm ở specs/drafts/ cho tới khi được duyệt:
  python tiktok_post.py drafts | approve <slug> [--end] | reject <slug> | discord-drafts [slug...]

send-next và stats tự gửi báo cáo vào Discord nếu .env có DISCORD_WEBHOOK_URL.

Chỉ dùng thư viện chuẩn của Python. Token lưu ở tokens.json cạnh file này, mọi lần
đăng được ghi vào posts_log.jsonl.
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I không tự thêm thư mục script
from channel import CFG, secrets_dir

HERE = Path(__file__).resolve().parent
# Bí mật (client secret, token TikTok, webhook/bot Discord) nằm ngoài thư mục dự án,
# để không bị OneDrive đồng bộ hay lỡ commit lên git. Đổi chỗ bằng secrets_dir trong channel.json
# hoặc biến môi trường TIKTOK_SECRETS_DIR.
SECRETS_DIR = secrets_dir()
ENV_FILE = SECRETS_DIR / ".env"
TOKEN_FILE = SECRETS_DIR / "tokens.json"
STATE_FILE = SECRETS_DIR / ".oauth_state"
LOG_FILE = HERE / "posts_log.jsonl"

AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com"
SCOPES = "user.info.basic,video.upload,video.publish,video.list"

MB = 1024 * 1024
MIN_CHUNK = 5 * MB
MAX_SINGLE = 64 * MB
CHUNK = 10 * MB
CONTENT_TYPES = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}
FINAL_STATUSES = {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"}


class TikTokError(Exception):
    pass


# ---------- config & token ----------

def load_env() -> dict[str, str]:
    if not ENV_FILE.exists():
        raise TikTokError(f"Không tìm thấy {ENV_FILE}")
    env: dict[str, str] = {}
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REDIRECT_URI"):
        if not env.get(k):
            raise TikTokError(f"Thiếu {k} trong .env")
    return env


def save_tokens(data: dict) -> None:
    now = int(time.time())
    data["access_expires_at"] = now + int(data.get("expires_in", 0))
    data["refresh_expires_at"] = now + int(data.get("refresh_expires_in", 0))
    TOKEN_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def access_token() -> str:
    if not TOKEN_FILE.exists():
        raise TikTokError("Chưa đăng nhập. Chạy: python tiktok_post.py auth-url")
    tok = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
    if time.time() < tok["access_expires_at"] - 300:
        return tok["access_token"]
    if time.time() >= tok["refresh_expires_at"]:
        raise TikTokError("Refresh token đã hết hạn. Đăng nhập lại bằng auth-url.")
    env = load_env()
    data = token_request({
        "client_key": env["TIKTOK_CLIENT_KEY"],
        "client_secret": env["TIKTOK_CLIENT_SECRET"],
        "grant_type": "refresh_token",
        "refresh_token": tok["refresh_token"],
    })
    save_tokens(data)
    return data["access_token"]


# ---------- HTTP ----------

def _send(req: urllib.request.Request) -> dict:
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            err = json.loads(body).get("error", {})
        except json.JSONDecodeError:
            err = {"message": body[:300]}
        raise TikTokError(f"HTTP {e.code} {err.get('code', '')}: {err.get('message', body[:300])}") from None
    return json.loads(body) if body else {}


def token_request(form: dict) -> dict:
    req = urllib.request.Request(
        f"{API}/v2/oauth/token/",
        data=urllib.parse.urlencode(form).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    data = _send(req)
    if "access_token" not in data:
        raise TikTokError(f"Không lấy được token: {data.get('error_description') or data}")
    return data


def api(method: str, path: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        f"{API}{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": f"Bearer {access_token()}",
            "Content-Type": "application/json; charset=UTF-8",
        },
    )
    res = _send(req)
    err = res.get("error", {})
    if err.get("code") not in (None, "ok"):
        raise TikTokError(f"{err.get('code')}: {err.get('message')} (log_id {err.get('log_id')})")
    return res.get("data", {})


# ---------- upload ----------

def chunk_plan(size: int) -> tuple[int, int]:
    """Trả về (chunk_size, total_chunk_count) theo Media Transfer Guide."""
    if size <= MAX_SINGLE:
        return size, 1
    total = size // CHUNK  # chunk cuối nhận phần dư (< 10MB, dưới mức tối đa 128MB)
    return CHUNK, total


def upload_file(upload_url: str, path: Path, chunk_size: int, total: int) -> None:
    size = path.stat().st_size
    ctype = CONTENT_TYPES[path.suffix.lower()]
    with path.open("rb") as f:
        for i in range(total):
            start = i * chunk_size
            end = size - 1 if i == total - 1 else start + chunk_size - 1
            f.seek(start)
            data = f.read(end - start + 1)
            req = urllib.request.Request(upload_url, data=data, method="PUT", headers={
                "Content-Type": ctype,
                "Content-Length": str(len(data)),
                "Content-Range": f"bytes {start}-{end}/{size}",
            })
            _send(req)
            print(f"  đã upload phần {i + 1}/{total}")


def video_source(path: Path) -> dict:
    if not path.exists():
        raise TikTokError(f"Không thấy file {path}")
    if path.suffix.lower() not in CONTENT_TYPES:
        raise TikTokError("Chỉ hỗ trợ .mp4, .mov, .webm")
    size = path.stat().st_size
    chunk_size, total = chunk_plan(size)
    return {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk_size, "total_chunk_count": total}


def wait_status(publish_id: str, timeout_s: int = 300) -> dict:
    deadline = time.time() + timeout_s
    while True:
        data = api("POST", "/v2/post/publish/status/fetch/", {"publish_id": publish_id})
        status = data.get("status")
        print(f"  trạng thái: {status}")
        if status in FINAL_STATUSES or time.time() > deadline:
            return data
        time.sleep(5)


def log(entry: dict) -> None:
    entry["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------- commands ----------

def cmd_auth_url(_: argparse.Namespace) -> None:
    env = load_env()
    state = secrets.token_urlsafe(16)
    STATE_FILE.write_text(state, encoding="utf-8")
    url = AUTH_URL + "?" + urllib.parse.urlencode({
        "client_key": env["TIKTOK_CLIENT_KEY"],
        "scope": SCOPES,
        "response_type": "code",
        "redirect_uri": env["TIKTOK_REDIRECT_URI"],
        "state": state,
    })
    print("Mở link này, đăng nhập TikTok và bấm Cho phép:\n")
    print(url)
    print('\nSau đó copy URL trang callback và chạy:\n  python tiktok_post.py auth-code "<URL>"')
    webbrowser.open(url)


def cmd_auth_code(args: argparse.Namespace) -> None:
    env = load_env()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(args.callback_url).query)
    if "error" in q:
        raise TikTokError(f"TikTok trả lỗi: {q['error'][0]} {q.get('error_description', [''])[0]}")
    code, state = q.get("code", [None])[0], q.get("state", [None])[0]
    if not code:
        raise TikTokError("URL không có code")
    expected = STATE_FILE.read_text(encoding="utf-8") if STATE_FILE.exists() else None
    if state != expected:
        raise TikTokError("state không khớp. Chạy lại auth-url rồi dùng URL callback mới nhất.")
    data = token_request({
        "client_key": env["TIKTOK_CLIENT_KEY"],
        "client_secret": env["TIKTOK_CLIENT_SECRET"],
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": env["TIKTOK_REDIRECT_URI"],
    })
    save_tokens(data)
    STATE_FILE.unlink(missing_ok=True)
    print(f"Đã lưu token. Scope được cấp: {data.get('scope')}")


def cmd_whoami(_: argparse.Namespace) -> None:
    data = api("GET", "/v2/user/info/?fields=open_id,display_name,avatar_url")
    print(json.dumps(data.get("user", data), indent=2, ensure_ascii=False))


def cmd_creator_info(_: argparse.Namespace) -> dict:
    data = api("POST", "/v2/post/publish/creator_info/query/", {})
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return data


def cmd_draft(args: argparse.Namespace) -> None:
    path = Path(args.video)
    source = video_source(path)
    data = api("POST", "/v2/post/publish/inbox/video/init/", {"source_info": source})
    upload_file(data["upload_url"], path, source["chunk_size"], source["total_chunk_count"])
    result = wait_status(data["publish_id"])
    log({"mode": "draft", "file": str(path), "publish_id": data["publish_id"], "result": result})
    if result.get("status") == "SEND_TO_USER_INBOX":
        print("Xong: video đã vào hộp thư TikTok. Mở app để thêm caption và đăng.")


def cmd_post(args: argparse.Namespace) -> None:
    path = Path(args.video)
    source = video_source(path)
    info = api("POST", "/v2/post/publish/creator_info/query/", {})
    allowed = info.get("privacy_level_options", [])
    if args.privacy not in allowed:
        raise TikTokError(f"Privacy {args.privacy} không được phép. Được phép: {allowed}")

    print(f"Tài khoản : {info.get('creator_nickname')} (@{info.get('creator_username')})")
    print(f"File      : {path} ({path.stat().st_size / MB:.1f} MB)")
    print(f"Caption   : {args.caption}")
    print(f"Privacy   : {args.privacy}")
    print(f"AI label  : {args.ai}")
    if not args.yes and input("Đăng video này? Gõ 'yes' để xác nhận: ").strip().lower() != "yes":
        print("Đã huỷ, chưa đăng gì.")
        return

    post_info = {
        "title": args.caption,
        "privacy_level": args.privacy,
        "disable_comment": args.no_comment or bool(info.get("comment_disabled")),
        "disable_duet": args.no_duet or bool(info.get("duet_disabled")),
        "disable_stitch": args.no_stitch or bool(info.get("stitch_disabled")),
        "is_aigc": args.ai,
    }
    data = api("POST", "/v2/post/publish/video/init/", {"post_info": post_info, "source_info": source})
    upload_file(data["upload_url"], path, source["chunk_size"], source["total_chunk_count"])
    result = wait_status(data["publish_id"])
    log({"mode": "direct", "file": str(path), "post_info": post_info, "publish_id": data["publish_id"], "result": result})


def _url_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            return r.status == 200
    except urllib.error.URLError:
        return False


def cmd_slideshow(args: argparse.Namespace) -> None:
    folder = Path(args.folder)
    spec = json.loads((folder / "spec.json").read_text(encoding="utf-8"))
    images = sorted(p.name for p in folder.glob("[0-9]*.jpg"))
    if not 1 <= len(images) <= 35:
        raise TikTokError(f"Cần 1–35 ảnh JPEG, đang có {len(images)}")
    base = load_env().get("TIKTOK_MEDIA_BASE", CFG["media_base"])
    urls = [f"{base.rstrip('/')}/{folder.name}/{name}" for name in images]
    missing = [u for u in urls if not _url_ok(u)]
    if missing:
        raise TikTokError(f"Ảnh chưa lên mạng (đã push lên GitHub Pages chưa?): {missing[0]}")

    title = spec["slides"][0]["headline"].replace("*", "")[:90]
    description = f"{spec['caption']}\n\n{spec['hashtags']}".strip()[:4000]
    mode = "DIRECT_POST" if args.direct else "MEDIA_UPLOAD"
    post_info: dict = {"title": title, "description": description}
    if args.direct:
        info = api("POST", "/v2/post/publish/creator_info/query/", {})
        if args.privacy not in info.get("privacy_level_options", []):
            raise TikTokError(f"Privacy {args.privacy} không được phép: {info.get('privacy_level_options')}")
        post_info.update({"privacy_level": args.privacy, "disable_comment": False, "auto_add_music": True})

    print(f"Chế độ    : {'Đăng thẳng (' + args.privacy + ')' if args.direct else 'Gửi vào hộp nháp TikTok'}")
    print(f"Số ảnh    : {len(urls)} (ảnh bìa: {images[0]})")
    print(f"Tiêu đề   : {title}")
    print(f"Mô tả     :\n{description}\n")
    if not args.yes and input("Gửi slideshow này? Gõ 'yes' để xác nhận: ").strip().lower() != "yes":
        print("Đã huỷ, chưa gửi gì.")
        return

    data = api("POST", "/v2/post/publish/content/init/", {
        "media_type": "PHOTO",
        "post_mode": mode,
        "post_info": post_info,
        "source_info": {"source": "PULL_FROM_URL", "photo_cover_index": 0, "photo_images": urls},
    })
    result = wait_status(data["publish_id"])
    log({"mode": f"photo_{mode.lower()}", "folder": str(folder), "post_info": post_info,
         "publish_id": data["publish_id"], "result": result})
    if result.get("status") == "SEND_TO_USER_INBOX":
        print("Xong: slideshow đã vào hộp thư TikTok. Mở app, chọn nhạc rồi đăng.")
    return result.get("status")


def cmd_status(args: argparse.Namespace) -> None:
    print(json.dumps(api("POST", "/v2/post/publish/status/fetch/", {"publish_id": args.publish_id}), indent=2))


# ---------- hàng đợi gửi hằng ngày ----------

QUEUE_FILE = HERE / "queue.txt"
SPECS_DIR = HERE / "specs"
SLIDES_DIR = HERE / "slides"


def pages_dir() -> Path:
    return Path(load_env().get("TIKTOK_PAGES_DIR", str(HERE.parent / CFG.get("pages_dir", "pages"))))


def sent_slugs() -> set[str]:
    """Các bài đã vào hộp thư (hoặc đã đăng) theo posts_log.jsonl."""
    done = set()
    if LOG_FILE.exists():
        for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            if e.get("result", {}).get("status") in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE") and e.get("folder"):
                done.add(Path(e["folder"]).name)
    return done


def build_queue() -> list[str]:
    """Xen kẽ các series theo queue_order trong channel.json để feed không dồn một chủ đề."""
    by_series: dict[str, list[str]] = {}
    for f in SPECS_DIR.glob("*.json"):
        series, num = f.stem.split("-bai")
        by_series.setdefault(series, []).append((int(num), f.stem))
    lanes = [[slug for _, slug in sorted(by_series.get(s, []))] for s in CFG["queue_order"]]
    order = []
    while any(lanes):
        for lane in lanes:
            if lane:
                order.append(lane.pop(0))
    return order


def read_queue() -> list[str]:
    if not QUEUE_FILE.exists():
        QUEUE_FILE.write_text("\n".join(build_queue()) + "\n", encoding="utf-8")
    return [l.strip() for l in QUEUE_FILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=pages_dir(), capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise TikTokError(f"git {' '.join(args)} lỗi: {r.stderr.strip()[:300]}")
    return r.stdout


def publish_images(slugs: list[str]) -> None:
    """Chép ảnh mới nhất lên repo GitHub Pages, push, rồi chờ tới khi ảnh truy cập được."""
    base = load_env().get("TIKTOK_MEDIA_BASE", CFG["media_base"])
    for slug in slugs:  # ảnh phải được dựng SAU lần sửa spec gần nhất, nếu không là ảnh chữ cũ
        spec_time = (SPECS_DIR / f"{slug}.json").stat().st_mtime
        imgs = list((SLIDES_DIR / slug).glob("[0-9]*.jpg"))
        if not imgs or min(i.stat().st_mtime for i in imgs) < spec_time:
            raise TikTokError(f"Ảnh của {slug} cũ hơn spec. Dựng lại: python render_slides.py --spec specs/{slug}.json")
    for slug in slugs:
        dst = pages_dir() / "slides" / slug
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        for img in sorted((SLIDES_DIR / slug).glob("[0-9]*.jpg")):
            shutil.copy2(img, dst / img.name)
    git("add", "slides")
    if git("status", "--porcelain", "slides").strip():
        git("commit", "-q", "-m", f"Update slideshow images: {', '.join(slugs)}")
        git("push", "-q")
        print("  đã push ảnh lên GitHub Pages, chờ cập nhật…")
        time.sleep(45)  # Pages cần thời gian build; HEAD 200 có thể vẫn là ảnh cũ trong lúc build
    for slug in slugs:
        last = sorted((SLIDES_DIR / slug).glob("[0-9]*.jpg"))[-1].name
        url = f"{base.rstrip('/')}/{slug}/{last}"
        for _ in range(40):
            if _url_ok(url):
                break
            time.sleep(8)
        else:
            raise TikTokError(f"Ảnh chưa lên mạng sau khi push: {url}")


def cmd_queue(_: argparse.Namespace) -> None:
    done = sent_slugs()
    queue = read_queue()
    left = [s for s in queue if s not in done]
    print(f"Hàng đợi: {len(queue)} bài, đã gửi {len(queue) - len(left)}, còn {len(left)}")
    for i, slug in enumerate(left[:10], 1):
        spec = json.loads((SPECS_DIR / f"{slug}.json").read_text(encoding="utf-8"))
        print(f"  {i:2}. {slug:15} {spec['slides'][0]['headline'].replace('*', '')}")


SEND_HOUR = 8  # run_daily.cmd chạy lúc 8:00
WEEKDAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]


def plan_schedule(left: list[str], start: date, days: int, per_day: int = 5) -> list[tuple[date, list[str | None]]]:
    """Chia hàng đợi thành từng ngày theo đúng thứ tự send-next. None = slot trống, chờ bài research được duyệt."""
    plan = []
    for d in range(days):
        chunk = left[d * per_day:(d + 1) * per_day]
        plan.append((start + timedelta(days=d), chunk + [None] * (per_day - len(chunk))))
    return plan


def cmd_schedule(args: argparse.Namespace) -> None:
    if args.if_monday and date.today().weekday() != 0:
        return
    today = date.today()
    sent_today = LOG_FILE.exists() and f'"ts": "{today:%Y-%m-%d}' in LOG_FILE.read_text(encoding="utf-8")
    start = today + timedelta(days=1 if sent_today or datetime.now().hour >= SEND_HOUR + 2 else 0)
    done = sent_slugs()
    left = [s for s in read_queue() if s not in done]
    plan = plan_schedule(left, start, args.days, args.count)
    lines, slots = [], 0
    for day, items in plan:
        lines.append(f"**{WEEKDAYS[day.weekday()]} {day:%d/%m}**")
        for item in items:
            if item is None:
                slots += 1
                lines.append("  🔎 slot chờ research")
            else:
                lines.append(f"  • {_hook(item)}  `{item}`")
    pending = sorted(f.stem for f in DRAFTS_DIR.glob("*.json"))
    notes = [f"Còn {len(left)} bài trong hàng đợi, {slots} slot chờ research trong {args.days} ngày tới."]
    if pending:
        notes.append(f"Đang chờ duyệt trên Discord: {', '.join(pending)}. Duyệt ✅ thì bài được chèn lên đầu, các bài khác lùi một chỗ.")
    notes.append(f"Mỗi ngày {args.count} bài vào hộp nháp lúc {SEND_HOUR}:00. Hộp nháp còn bài cũ chưa xử lý thì lịch lùi theo.")
    text = "\n".join(lines) + "\n\n" + "\n".join(notes)
    print(text)
    if args.discord:
        discord_send(f"🗓️ Lịch gửi bài {plan[0][0]:%d/%m} – {plan[-1][0]:%d/%m}", text, color=0x7048E8)


def _hook(slug: str) -> str:
    return json.loads((SPECS_DIR / f"{slug}.json").read_text(encoding="utf-8"))["slides"][0]["headline"].replace("*", "")


def cmd_send_next(args: argparse.Namespace) -> None:
    done = sent_slugs()
    batch = [s for s in read_queue() if s not in done][: args.count]
    if not batch:
        print("Hàng đợi trống, không còn bài nào để gửi.")
        discord_send("📭 Hàng đợi TikTok đã hết bài. Cần dựng thêm nội dung mới.", color=0xF59F00)
        return
    print(f"Gửi {len(batch)} bài vào hộp nháp: {', '.join(batch)}")
    sent, note, color = [], "", 0x2F9E44
    try:
        publish_images(batch)
        for k, slug in enumerate(batch):
            if k:
                time.sleep(12)  # giới hạn 6 request/phút cho mỗi token
            print(f"\n=== {slug}")
            ns = argparse.Namespace(folder=str(SLIDES_DIR / slug), direct=False, privacy="SELF_ONLY", yes=args.yes)
            try:
                status = cmd_slideshow(ns)
            except TikTokError as e:
                if "too_many_pending_share" in str(e):
                    note, color = "⚠️ Hộp nháp đã đủ 5 bài chờ. Đăng bớt trong app, mai gửi tiếp.", 0xF59F00
                    print(note)
                    break
                raise
            if status != "SEND_TO_USER_INBOX":
                raise TikTokError(f"{slug} kết thúc với trạng thái {status}, dừng hàng đợi")
            sent.append(slug)
    except Exception as e:
        note, color = f"❌ Lỗi: {e}", 0xE03131
        raise
    finally:
        left = len([s for s in read_queue() if s not in sent_slugs()])
        lines = [f"✅ **{s}** · {_hook(s)}" for s in sent] or ["Chưa gửi được bài nào."]
        discord_send(f"📤 **Gửi bản nháp TikTok** · {time.strftime('%d/%m %H:%M')}",
                     "\n".join(lines) + (f"\n\n{note}" if note else "")
                     + "\n\n👉 Mở TikTok → Hộp thư → chọn nhạc → đăng.",
                     color=color, footer=f"Còn {left} bài trong hàng đợi")


# ---------- số liệu hiệu quả ----------

STATS_FILE = HERE / "stats.jsonl"
VIDEO_FIELDS = "id,create_time,title,video_description,share_url,view_count,like_count,comment_count,share_count"


def _norm(text: str) -> str:
    return " ".join("".join(c.lower() for c in text if c.isalnum() or c.isspace()).split())


def known_posts() -> list[dict]:
    """Mọi bài từng dựng: spec trong specs/ và spec.json cũ trong slides/."""
    posts = {}
    for f in list(SLIDES_DIR.glob("*/spec.json")) + list(SPECS_DIR.glob("*.json")):
        spec = json.loads(f.read_text(encoding="utf-8"))
        slug = spec.get("slug") or f.parent.name
        posts[slug] = {"slug": slug, "theme": spec.get("theme", "neon"), "caption": spec.get("caption", ""),
                       "hook": spec["slides"][0].get("headline", "").replace("*", ""),
                       "templates": [s.get("template", "") for s in spec["slides"]]}
    return list(posts.values())


def match_post(video: dict, posts: list[dict]) -> dict | None:
    text = _norm(f"{video.get('video_description', '')} {video.get('title', '')}")
    best, score = None, 0.0
    for p in posts:
        cap = _norm(p["caption"])[:80]
        if not cap:
            continue
        s = difflib.SequenceMatcher(None, cap, text[: len(cap) + 20]).ratio()
        if cap[:40] in text:
            s = max(s, 0.95)
        if s > score:
            best, score = p, s
    return best if score >= 0.6 else None


def cmd_stats(args: argparse.Namespace) -> None:
    videos, cursor = [], None
    for _ in range(10):
        body = {"max_count": 20, **({"cursor": cursor} if cursor else {})}
        try:
            data = api("POST", f"/v2/video/list/?fields={VIDEO_FIELDS}", body)
        except TikTokError as e:
            if args.daily and "scope_not_authorized" in str(e):
                print("Bỏ qua stats: chưa cấp scope video.list.")
                return
            raise
        videos += data.get("videos", [])
        if not data.get("has_more"):
            break
        cursor = data.get("cursor")
    posts = known_posts()
    now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    rows = []
    with STATS_FILE.open("a", encoding="utf-8") as f:
        for v in videos:
            p = match_post(v, posts)
            row = {"ts": now, "video_id": v["id"], "slug": p["slug"] if p else None,
                   "theme": p["theme"] if p else None, "hook": p["hook"] if p else v.get("title", ""),
                   "views": v.get("view_count", 0), "likes": v.get("like_count", 0),
                   "comments": v.get("comment_count", 0), "shares": v.get("share_count", 0),
                   "create_time": v.get("create_time"), "url": v.get("share_url")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            rows.append(row)
    if not rows:
        print("Không có bài công khai nào (Display API chỉ trả bài công khai).")
        return

    def er(r: dict) -> float:
        return (r["likes"] + r["comments"] + r["shares"]) / r["views"] * 100 if r["views"] else 0.0

    print(f"{len(rows)} bài · đã lưu vào {STATS_FILE.name}\n")
    print(f"{'Bài':16} {'Xem':>7} {'Thích':>6} {'BL':>4} {'Share':>5} {'Tương tác':>9}  Hook")
    for r in sorted(rows, key=lambda r: r["views"], reverse=True):
        print(f"{(r['slug'] or '?'):16} {r['views']:>7} {r['likes']:>6} {r['comments']:>4} {r['shares']:>5} "
              f"{er(r):>8.1f}%  {r['hook'][:40]}")
    summaries: list[str] = []
    for key, label in (("theme", "theme"), ("series", "series")):
        groups: dict[str, list[dict]] = {}
        for r in rows:
            if r["slug"]:
                k = r["theme"] if key == "theme" else r["slug"].split("-")[0]
                groups.setdefault(k, []).append(r)
        if groups:
            print(f"\nTrung bình theo {label}:")
            for k, rs in sorted(groups.items(), key=lambda kv: -sum(r["views"] for r in kv[1]) / len(kv[1])):
                avg_v = sum(r["views"] for r in rs) / len(rs)
                avg_er = sum(er(r) for r in rs) / len(rs)
                print(f"  {k:10} {len(rs):>3} bài · xem TB {avg_v:>8.0f} · tương tác TB {avg_er:.1f}%")
                summaries.append(f"`{k:9}` {len(rs)} bài · xem TB **{avg_v:,.0f}** · tương tác **{avg_er:.1f}%**")
    unmatched = [r for r in rows if not r["slug"]]
    if unmatched:
        print(f"\n{len(unmatched)} bài không khớp được với spec nào (caption đã sửa tay trong app?).")

    top = sorted(rows, key=lambda r: r["views"], reverse=True)[:10]
    total_v = sum(r["views"] for r in rows)
    table = "\n".join(f"{r['views']:>7,} 👁 {r['likes']:>5,} ❤ {r['comments']:>4,} 💬 {er(r):>5.1f}%  {r['hook'][:28]}"
                      for r in top)
    discord_send(f"📊 **Số liệu TikTok** · {time.strftime('%d/%m %H:%M')}",
                 f"**{len(rows)} bài · tổng {total_v:,} lượt xem**\n\nTop bài:\n```\n{table}\n```\n"
                 + "\n".join(summaries),
                 color=0x1C7ED6, footer="Tương tác = (thích + bình luận + chia sẻ) / lượt xem")


# ---------- Discord ----------

def discord_send(title: str, body: str = "", color: int = 0x5865F2, footer: str = "") -> None:
    """Gửi báo cáo vào kênh Discord qua webhook (DISCORD_WEBHOOK_URL trong .env). Không có URL thì bỏ qua."""
    try:
        url = load_env().get("DISCORD_WEBHOOK_URL")
    except TikTokError:
        return
    if not url:
        return
    embed = {"title": title[:256], "description": body[:4000], "color": color}
    if footer:
        embed["footer"] = {"text": footer[:2048]}
    req = urllib.request.Request(url, data=json.dumps({"embeds": [embed]}).encode(), method="POST", headers={
        "Content-Type": "application/json",
        "User-Agent": "DiscordBot (https://github.com/kirin017/content-engine, 1.0)",  # Discord chặn UA mặc định của urllib
    })
    try:
        urllib.request.urlopen(req, timeout=20).close()
    except urllib.error.URLError as e:  # báo cáo hỏng không được làm hỏng việc gửi bài
        print(f"(Không gửi được Discord: {e})", file=sys.stderr)


def discord_upload(embed: dict, image: Path) -> dict | None:
    """Gửi embed kèm 1 ảnh (multipart) qua webhook. Trả về message (có id, channel_id) để theo dõi reaction."""
    url = load_env().get("DISCORD_WEBHOOK_URL")
    if not url:
        return None
    url += ("&" if "?" in url else "?") + "wait=true"
    boundary = secrets.token_hex(16)
    embed = {**embed, "image": {"url": f"attachment://{image.name}"}}
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="payload_json"\r\n'
        f'Content-Type: application/json\r\n\r\n{json.dumps({"embeds": [embed]})}\r\n'.encode(),
        f'--{boundary}\r\nContent-Disposition: form-data; name="files[0]"; filename="{image.name}"\r\n'
        f'Content-Type: image/jpeg\r\n\r\n'.encode() + image.read_bytes() + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    req = urllib.request.Request(url, data=b"".join(parts), method="POST", headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "User-Agent": "DiscordBot (https://github.com/kirin017/content-engine, 1.0)",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.URLError as e:
        print(f"(Không gửi được Discord: {e})", file=sys.stderr)
        return None


# ---------- duyệt bằng reaction trên Discord (cần bot) ----------

DISCORD_API = "https://discord.com/api/v10"
APPROVE, REJECT = "✅", "❌"
DRAFT_MSGS = HERE / "research" / "discord_drafts.json"


def bot_request(method: str, path: str) -> dict | list | None:
    token = load_env().get("DISCORD_BOT_TOKEN")
    if not token:
        raise TikTokError("Chưa có DISCORD_BOT_TOKEN trong .env")
    req = urllib.request.Request(f"{DISCORD_API}{path}", method=method, headers={
        "Authorization": f"Bot {token}", "Content-Length": "0",
        "User-Agent": "DiscordBot (https://github.com/kirin017/content-engine, 1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raise TikTokError(f"Discord bot HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:200]}") from None
    return json.loads(body) if body else None


def load_draft_msgs() -> dict:
    return json.loads(DRAFT_MSGS.read_text(encoding="utf-8")) if DRAFT_MSGS.exists() else {}


def track_draft_msg(slug: str, msg: dict | None) -> None:
    """Ghi lại message preview của bài nháp và gắn sẵn ✅ ❌ để bấm cho nhanh."""
    if not msg or not msg.get("id"):
        return
    msgs = load_draft_msgs()
    msgs[slug] = {"channel_id": msg["channel_id"], "message_id": msg["id"]}
    DRAFT_MSGS.parent.mkdir(exist_ok=True)
    DRAFT_MSGS.write_text(json.dumps(msgs, indent=2), encoding="utf-8")
    if load_env().get("DISCORD_BOT_TOKEN"):
        for emoji in (APPROVE, REJECT):
            try:
                bot_request("PUT", f"/channels/{msg['channel_id']}/messages/{msg['id']}/reactions/"
                                   f"{urllib.parse.quote(emoji)}/@me")
            except TikTokError as e:
                print(f"(Không gắn được reaction: {e})", file=sys.stderr)
            time.sleep(0.6)


def cmd_discord_poll(_: argparse.Namespace) -> None:
    """Đọc reaction trên các preview: ai bấm ✅ thì duyệt, ❌ thì bỏ (không tính reaction của bot)."""
    if not load_env().get("DISCORD_BOT_TOKEN"):
        print("Chưa cấu hình DISCORD_BOT_TOKEN, bỏ qua duyệt bằng reaction.")
        return
    msgs = load_draft_msgs()
    for slug, m in list(msgs.items()):
        if not (DRAFTS_DIR / f"{slug}.json").exists():
            msgs.pop(slug)  # đã duyệt/bỏ bằng lệnh tay
            continue
        try:
            msg = bot_request("GET", f"/channels/{m['channel_id']}/messages/{m['message_id']}")
        except TikTokError as e:
            if "404" in str(e):
                msgs.pop(slug)
                continue
            raise
        votes = {r["emoji"]["name"]: r["count"] - (1 if r.get("me") else 0) for r in msg.get("reactions", [])}
        if votes.get(REJECT, 0) > 0:
            cmd_reject(argparse.Namespace(slug=slug))
            discord_send(f"🗑️ Đã bỏ {slug}", "Agent research sẽ tránh hướng này về sau.", color=0x868E96)
            msgs.pop(slug)
        elif votes.get(APPROVE, 0) > 0:
            cmd_approve(argparse.Namespace(slug=slug, end=False))
            msgs.pop(slug)
        time.sleep(0.5)
    DRAFT_MSGS.parent.mkdir(exist_ok=True)
    DRAFT_MSGS.write_text(json.dumps(msgs, indent=2), encoding="utf-8")
    print(f"Còn {len(msgs)} bài nháp chờ reaction.")
    poll_rewrites()


# ---------- bài nháp từ agent research ----------

DRAFTS_DIR = SPECS_DIR / "drafts"
REJECTED_DIR = SPECS_DIR / "rejected"
RESEARCH_SERIES = CFG["research_series"]
RESEARCH_THEMES = CFG["research_themes"]


def cmd_next_slug(_: argparse.Namespace) -> None:
    """In slug và theme cho bài research tiếp theo, để agent không phải tự đếm."""
    nums = [int(f.stem.split("-bai")[1]) for d in (SPECS_DIR, DRAFTS_DIR, REJECTED_DIR)
            for f in d.glob(f"{RESEARCH_SERIES}-bai*.json")]
    n = max(nums, default=0) + 1
    print(json.dumps({"slug": f"{RESEARCH_SERIES}-bai{n}", "theme": RESEARCH_THEMES[n % len(RESEARCH_THEMES)]}))


def cmd_drafts(_: argparse.Namespace) -> None:
    files = sorted(DRAFTS_DIR.glob("*.json"))
    if not files:
        print("Không có bài nháp nào chờ duyệt.")
    for f in files:
        spec = json.loads(f.read_text(encoding="utf-8"))
        r = spec.get("research", {})
        flag = " ⚠ cần kiểm chứng" if r.get("needs_fact_check") else ""
        print(f"{f.stem:15} {spec['slides'][0]['headline'].replace('*', '')}{flag}")
        for src in r.get("sources", [])[:3]:
            print(f"{'':15} ↳ {src}")


def cmd_discord_drafts(args: argparse.Namespace) -> None:
    files = sorted(DRAFTS_DIR.glob("*.json")) if not args.slugs else [DRAFTS_DIR / f"{s}.json" for s in args.slugs]
    for f in files:
        spec = json.loads(f.read_text(encoding="utf-8"))
        r = spec.get("research", {})
        preview = SLIDES_DIR / f.stem / "_preview.jpg"
        lines = [r.get("summary", ""), ""]
        if r.get("why"):
            lines += [f"**Vì sao chọn:** {r['why']}", ""]
        if r.get("needs_fact_check"):
            lines += ["⚠️ **Có khẳng định cần kiểm chứng:**"] + [f"• {c}" for c in r.get("claims", [])] + [""]
        lines += ["**Nguồn:**"] + [f"• {s}" for s in r.get("sources", [])[:5]]
        lines += ["", "Bấm ✅ để duyệt (vào hàng đợi) · ❌ để bỏ"]
        embed = {"title": f"🆕 Bài nháp mới · {spec['slides'][0]['headline'].replace('*', '')}"[:256],
                 "description": "\n".join(lines)[:4000], "color": 0xF08C00 if r.get("needs_fact_check") else 0x7048E8,
                 "footer": {"text": f"{f.stem} · theme {spec.get('theme')} · {len(spec['slides'])} slide"}}
        if preview.exists():
            track_draft_msg(f.stem, discord_upload(embed, preview))
        else:
            discord_send(embed["title"], embed["description"], embed["color"], embed["footer"]["text"])
        print(f"Đã gửi {f.stem} lên Discord.")


def cmd_approve(args: argparse.Namespace) -> None:
    src = DRAFTS_DIR / f"{args.slug}.json"
    if not src.exists():
        raise TikTokError(f"Không có bài nháp {args.slug}")
    if not (SLIDES_DIR / args.slug / "01.jpg").exists():
        raise TikTokError(f"{args.slug} chưa được dựng ảnh")
    shutil.move(str(src), SPECS_DIR / src.name)
    queue = read_queue()
    if args.slug not in queue:
        done = sent_slugs()
        # bài research mang tính thời sự: chen lên đầu phần chưa gửi (dùng --end để xếp cuối)
        pos = len(queue) if args.end else next((i for i, s in enumerate(queue) if s not in done), len(queue))
        queue.insert(pos, args.slug)
        QUEUE_FILE.write_text("\n".join(queue) + "\n", encoding="utf-8")
    print(f"Đã duyệt {args.slug}, vị trí trong hàng đợi: {queue.index(args.slug) + 1}")
    discord_send(f"✅ Đã duyệt {args.slug}", _hook(args.slug), color=0x2F9E44)


def cmd_reject(args: argparse.Namespace) -> None:
    src = DRAFTS_DIR / f"{args.slug}.json"
    if not src.exists():
        raise TikTokError(f"Không có bài nháp {args.slug}")
    REJECTED_DIR.mkdir(exist_ok=True)
    shutil.move(str(src), REJECTED_DIR / src.name)  # giữ lại để agent research không đề xuất lại chủ đề này
    print(f"Đã bỏ {args.slug}")


# ---------- viết lại bài sách theo cách mới (agents/rewrite_daily.md) ----------

V1 = "_before_v2"  # bản cũ nằm ở specs/_before_v2 và slides/_before_v2 (tính lúc gọi, để test đổi được thư mục)
REWRITE_TODAY = HERE / "research" / "rewrite_today.json"
REWRITE_MSGS = HERE / "research" / "discord_rewrites.json"


def is_v2(slug: str) -> bool:
    return json.loads((SPECS_DIR / f"{slug}.json").read_text(encoding="utf-8")).get("layout") == "center"


def rewrite_targets(left: list[str], count: int, skip: int = 5) -> list[str]:
    """Bài chưa viết lại trong 2 đợt gửi tới. Bỏ qua đợt sắp gửi (skip) nếu đã viết lại, để kịp xem trước 1 ngày."""
    window = left[:skip + count]
    todo = [s for s in window if not is_v2(s)]
    return todo[:count]


def cmd_rewrite_begin(args: argparse.Namespace) -> None:
    """Chọn bài cần viết lại, sao lưu spec + ảnh cũ, ghi danh sách cho agent."""
    done = sent_slugs()
    left = [s for s in read_queue() if s not in done]
    slugs = rewrite_targets(left, args.count)
    for slug in slugs:
        (SPECS_DIR / V1).mkdir(exist_ok=True)
        if not (SPECS_DIR / V1 / f"{slug}.json").exists():  # chỉ sao lưu bản gốc, không ghi đè bằng bản dở
            shutil.copy2(SPECS_DIR / f"{slug}.json", SPECS_DIR / V1 / f"{slug}.json")
            if (SLIDES_DIR / slug).exists():
                shutil.copytree(SLIDES_DIR / slug, SLIDES_DIR / V1 / slug, dirs_exist_ok=True)
    REWRITE_TODAY.parent.mkdir(exist_ok=True)
    REWRITE_TODAY.write_text(json.dumps(slugs), encoding="utf-8")
    print(json.dumps(slugs))


def restore_v1(slug: str) -> None:
    """Quay về bản cũ: copy2 giữ nguyên mtime nên ảnh cũ vẫn 'mới hơn spec' với kiểm tra trong publish_images."""
    shutil.copy2(SPECS_DIR / V1 / f"{slug}.json", SPECS_DIR / f"{slug}.json")
    if (SLIDES_DIR / V1 / slug).exists():
        if (SLIDES_DIR / slug).exists():
            shutil.rmtree(SLIDES_DIR / slug)
        shutil.copytree(SLIDES_DIR / V1 / slug, SLIDES_DIR / slug)


def rewrite_ok(slug: str) -> bool:
    spec = SPECS_DIR / f"{slug}.json"
    imgs = list((SLIDES_DIR / slug).glob("[0-9]*.jpg"))
    return is_v2(slug) and bool(imgs) and min(i.stat().st_mtime for i in imgs) >= spec.stat().st_mtime


def cmd_rewrite_finish(_: argparse.Namespace) -> None:
    """Kiểm tra bài agent đã viết lại; bài nào hỏng thì trả về bản cũ để việc gửi 8:00 không bị chặn. Gửi preview lên Discord."""
    slugs = json.loads(REWRITE_TODAY.read_text(encoding="utf-8")) if REWRITE_TODAY.exists() else []
    msgs = json.loads(REWRITE_MSGS.read_text(encoding="utf-8")) if REWRITE_MSGS.exists() else {}
    for slug in slugs:
        if not rewrite_ok(slug):
            restore_v1(slug)
            print(f"{slug}: viết lại không đạt, đã trả về bản cũ")
            discord_send(f"↩️ {slug}: giữ bản cũ", "Bản viết lại không qua kiểm tra (chưa dựng ảnh hoặc QA lỗi).", color=0x868E96)
            continue
        spec = json.loads((SPECS_DIR / f"{slug}.json").read_text(encoding="utf-8"))
        embed = {"title": f"✏️ Viết lại · {spec['slides'][0]['headline'].replace('*', '')}"[:256],
                 "description": f"Bài sách đã viết lại theo cách mới, sẽ vào hộp nháp trong 1–2 ngày tới.\n\n"
                                f"**Caption:** {spec.get('caption', '')}\n\nBấm ❌ để quay về bản cũ. Không bấm gì là giữ bản mới.",
                 "color": 0x1C7ED6, "footer": {"text": f"{slug} · {len(spec['slides'])} slide"}}
        msg = discord_upload(embed, SLIDES_DIR / slug / "_preview.jpg")
        if msg and msg.get("id"):
            msgs[slug] = {"channel_id": msg["channel_id"], "message_id": msg["id"]}
            if load_env().get("DISCORD_BOT_TOKEN"):
                try:
                    bot_request("PUT", f"/channels/{msg['channel_id']}/messages/{msg['id']}/reactions/{urllib.parse.quote(REJECT)}/@me")
                except TikTokError as e:
                    print(f"(Không gắn được reaction: {e})", file=sys.stderr)
        print(f"{slug}: đã viết lại, đã gửi preview")
        time.sleep(1)
    REWRITE_MSGS.write_text(json.dumps(msgs, indent=2), encoding="utf-8")


def poll_rewrites() -> None:
    """❌ trên preview bài viết lại thì trả về bản cũ (chỉ khi bài chưa được gửi)."""
    if not REWRITE_MSGS.exists():
        return
    msgs = json.loads(REWRITE_MSGS.read_text(encoding="utf-8"))
    done = sent_slugs()
    for slug, m in list(msgs.items()):
        if slug in done:
            msgs.pop(slug)
            continue
        try:
            msg = bot_request("GET", f"/channels/{m['channel_id']}/messages/{m['message_id']}")
        except TikTokError as e:
            if "404" in str(e):
                msgs.pop(slug)
                continue
            raise
        votes = {r["emoji"]["name"]: r["count"] - (1 if r.get("me") else 0) for r in msg.get("reactions", [])}
        if votes.get(REJECT, 0) > 0:
            restore_v1(slug)
            discord_send(f"↩️ {slug}: đã quay về bản cũ", _hook(slug), color=0x868E96)
            msgs.pop(slug)
        time.sleep(0.5)
    REWRITE_MSGS.write_text(json.dumps(msgs, indent=2), encoding="utf-8")


HEARTBEAT_FILE = HERE / "status" / "heartbeat.json"


def cmd_heartbeat(args: argparse.Namespace) -> None:
    """Ghi thời điểm tác vụ chạy; GitHub Actions (watchdog.yml) đọc file này để báo khi máy nhà im lặng."""
    beat = json.loads(HEARTBEAT_FILE.read_text(encoding="utf-8")) if HEARTBEAT_FILE.exists() else {}
    beat[args.job] = time.strftime("%Y-%m-%dT%H:%M:%S")
    HEARTBEAT_FILE.parent.mkdir(exist_ok=True)
    HEARTBEAT_FILE.write_text(json.dumps(beat, indent=2) + "\n", encoding="utf-8")


def cmd_discord_msg(args: argparse.Namespace) -> None:
    discord_send(args.title, args.body, color=0xE03131 if args.error else 0x5865F2)


def cmd_discord_test(_: argparse.Namespace) -> None:
    if not load_env().get("DISCORD_WEBHOOK_URL"):
        raise TikTokError("Chưa có DISCORD_WEBHOOK_URL trong .env")
    left = len([s for s in read_queue() if s not in sent_slugs()])
    discord_send("✅ Kết nối Discord thành công",
                 f"Báo cáo gửi bài và số liệu TikTok của {CFG['handle']} sẽ hiện ở đây.\nHàng đợi còn **{left}** bài.",
                 color=0x2F9E44)
    print("Đã gửi tin nhắn thử vào Discord.")


def main() -> int:
    p = argparse.ArgumentParser(description="Đăng video TikTok qua Content Posting API")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth-url").set_defaults(fn=cmd_auth_url)
    s = sub.add_parser("auth-code"); s.add_argument("callback_url"); s.set_defaults(fn=cmd_auth_code)
    sub.add_parser("whoami").set_defaults(fn=cmd_whoami)
    sub.add_parser("creator-info").set_defaults(fn=cmd_creator_info)
    s = sub.add_parser("draft"); s.add_argument("video"); s.set_defaults(fn=cmd_draft)
    s = sub.add_parser("post")
    s.add_argument("video")
    s.add_argument("--caption", required=True)
    s.add_argument("--privacy", default="SELF_ONLY",
                   help="PUBLIC_TO_EVERYONE | MUTUAL_FOLLOW_FRIENDS | FOLLOWER_OF_CREATOR | SELF_ONLY")
    s.add_argument("--ai", action="store_true", help="gắn nhãn nội dung do AI tạo")
    s.add_argument("--no-comment", action="store_true")
    s.add_argument("--no-duet", action="store_true")
    s.add_argument("--no-stitch", action="store_true")
    s.add_argument("--yes", action="store_true", help="bỏ qua bước hỏi xác nhận")
    s.set_defaults(fn=cmd_post)
    s = sub.add_parser("slideshow", help="đăng thư mục ảnh do render_slides.py tạo")
    s.add_argument("folder")
    s.add_argument("--direct", action="store_true", help="đăng thẳng thay vì gửi vào hộp nháp")
    s.add_argument("--privacy", default="SELF_ONLY")
    s.add_argument("--yes", action="store_true")
    s.set_defaults(fn=cmd_slideshow)
    s = sub.add_parser("status"); s.add_argument("publish_id"); s.set_defaults(fn=cmd_status)
    sub.add_parser("queue", help="xem các bài sắp gửi").set_defaults(fn=cmd_queue)
    s = sub.add_parser("schedule", help="lịch gửi theo ngày; slot trống là chỗ chờ bài research")
    s.add_argument("--days", type=int, default=7)
    s.add_argument("--count", type=int, default=5)
    s.add_argument("--discord", action="store_true")
    s.add_argument("--if-monday", action="store_true", help="chỉ chạy vào thứ Hai (dùng trong run_daily.cmd)")
    s.set_defaults(fn=cmd_schedule)
    s = sub.add_parser("send-next", help="đẩy ảnh lên Pages và gửi N bài tiếp theo vào hộp nháp")
    s.add_argument("--count", type=int, default=5)
    s.add_argument("--yes", action="store_true")
    s.set_defaults(fn=cmd_send_next)
    s = sub.add_parser("stats", help="kéo số liệu xem/thích/bình luận/chia sẻ (cần scope video.list)")
    s.add_argument("--daily", action="store_true", help="dùng trong tác vụ hằng ngày: chưa có scope thì bỏ qua")
    s.set_defaults(fn=cmd_stats)
    sub.add_parser("discord-test", help="gửi tin nhắn thử vào Discord").set_defaults(fn=cmd_discord_test)
    s = sub.add_parser("discord-msg"); s.add_argument("title"); s.add_argument("body", nargs="?", default="")
    s.add_argument("--error", action="store_true"); s.set_defaults(fn=cmd_discord_msg)
    sub.add_parser("next-slug", help="slug + theme cho bài research tiếp theo").set_defaults(fn=cmd_next_slug)
    sub.add_parser("drafts", help="liệt kê bài nháp chờ duyệt").set_defaults(fn=cmd_drafts)
    s = sub.add_parser("discord-drafts", help="gửi bài nháp (kèm ảnh preview) lên Discord")
    s.add_argument("slugs", nargs="*"); s.set_defaults(fn=cmd_discord_drafts)
    s = sub.add_parser("approve", help="duyệt bài nháp, đưa vào hàng đợi")
    s.add_argument("slug"); s.add_argument("--end", action="store_true", help="xếp cuối hàng đợi")
    s.set_defaults(fn=cmd_approve)
    s = sub.add_parser("rewrite-begin", help="chọn và sao lưu bài sách sắp gửi cần viết lại")
    s.add_argument("--count", type=int, default=5); s.set_defaults(fn=cmd_rewrite_begin)
    sub.add_parser("rewrite-finish", help="kiểm tra bài viết lại, hỏng thì trả bản cũ, gửi preview lên Discord").set_defaults(fn=cmd_rewrite_finish)
    s = sub.add_parser("reject", help="bỏ bài nháp"); s.add_argument("slug"); s.set_defaults(fn=cmd_reject)
    s = sub.add_parser("heartbeat", help="ghi nhịp tim cho watchdog trên GitHub")
    s.add_argument("job", choices=["daily", "research"]); s.set_defaults(fn=cmd_heartbeat)
    sub.add_parser("discord-poll", help="duyệt/bỏ bài nháp theo reaction ✅/❌ trên Discord").set_defaults(fn=cmd_discord_poll)

    args = p.parse_args()
    try:
        args.fn(args)
    except TikTokError as e:
        print(f"Lỗi: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
