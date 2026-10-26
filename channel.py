"""Cấu hình của kênh (domain) đang chạy, đọc từ channel.json cạnh file này.

Mọi thứ riêng của một kênh nằm ở channel.json và agents/STYLE.md, agents/SOURCES.md.
Code dùng chung cho mọi domain. Đổi file cấu hình bằng biến môi trường CHANNEL_CONFIG.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_FILE = Path(os.environ.get("CHANNEL_CONFIG", HERE / "channel.json"))

REQUIRED = ["slug", "name", "handle", "series_themes", "queue_order", "research_series", "media_base"]
DEFAULTS = {
    "credit": "",
    "research_themes": ["mint", "sunset", "neon", "paper", "bold", "terminal"],
    "md_kicker": "Bắt đầu",
    "posts_per_day": 5,
}


def load() -> dict:
    if not CONFIG_FILE.exists():
        raise SystemExit(f"Thiếu {CONFIG_FILE}. Chép từ examples/agentic-ai/channel.json rồi sửa.")
    cfg = {**DEFAULTS, **json.loads(CONFIG_FILE.read_text(encoding="utf-8"))}
    missing = [k for k in REQUIRED if not cfg.get(k)]
    if missing:
        raise SystemExit(f"{CONFIG_FILE.name} thiếu: {', '.join(missing)}")
    unknown = [s for s in cfg["queue_order"] if s not in cfg["series_themes"]]
    if unknown:
        raise SystemExit(f"queue_order có series chưa khai báo trong series_themes: {', '.join(unknown)}")
    return cfg


CFG = load()


def secrets_dir() -> Path:
    """Bí mật nằm ngoài thư mục dự án, mỗi kênh một thư mục riêng."""
    default = Path.home() / ".content-engine" / CFG["slug"]
    return Path(os.environ.get("TIKTOK_SECRETS_DIR") or os.path.expanduser(CFG.get("secrets_dir") or default))
