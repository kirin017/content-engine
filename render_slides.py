"""Dựng carousel TikTok (JPEG 1080x1920) từ JSON Design Spec, nhiều template và theme.

  python render_slides.py --spec specs/series1-bai1.json
  python render_slides.py --md series/series1.md --number 3        # carousel viết sẵn trong kịch bản
  python render_slides.py --spec specs/x.json --theme paper           # đổi theme

Template: hero (có thể thêm "icon": emoji), listicle, quote, before_after, framework, cta,
          chat (ô chat giả: messages = [{"from": "user"|"ai", "text"}, {"sep": "Hỏi lại lần 2"}]), bignum (con số to)
Spec có "layout": "center" thì nội dung được căn giữa theo chiều dọc, không dồn lên trên.
Theme   : neon (Series 1), paper (Series 2), bold (Series 3), terminal (Series 4), sunset, mint

Mỗi slide được dựng bằng Chrome headless. Trước khi xuất, script kiểm tra chữ có tràn
khỏi vùng an toàn (phía dưới bị caption/nút TikTok che) không; slide lỗi sẽ dừng lại.
Ảnh nằm ở <out>/<slug>/01.jpg ..., kèm spec.json và _preview.jpg (ảnh ghép xem nhanh).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I không tự thêm thư mục script
from channel import CFG

W, H = 1080, 1920
SAFE_BOTTOM = 1460  # phần dưới dành cho caption + nút của TikTok
SAFE_RIGHT = W - 96
HANDLE = CFG["handle"]
CHANNEL = CFG["name"]
CREDIT = CFG["credit"]
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
SERIES_THEME = CFG["series_themes"]
REQUIRED = {
    "hero": ["headline"],
    "listicle": ["headline", "body"],
    "quote": ["quote"],
    "before_after": ["headline", "before", "after"],
    "framework": ["headline", "nodes"],
    "cta": ["headline"],
    "chat": ["messages"],
    "bignum": ["number", "headline"],
}

# ---------- theme ----------

FONTS = ("@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;700;800"
         "&family=Lora:ital,wght@0,600;0,700;1,600&family=Roboto+Mono:wght@500;700&display=block');")

THEMES = {
    "neon": """
:root{--fg:#f4f4f8;--muted:#a9abc4;--accent:#fe2c55;--accent2:#25f4ee;--on-accent:#fff;
  --panel:#ffffff10;--line:#ffffff24;--bad:#ff5d73;--good:#3ce0a0;--head:'Be Vietnam Pro'}
body{background:radial-gradient(circle at 85% 8%,#3a1f7a 0,transparent 45%),
  radial-gradient(circle at 10% 90%,#0e4d5c 0,transparent 40%),linear-gradient(160deg,#1a1240,#0d0f1f 60%)}
.bar{background:linear-gradient(90deg,var(--accent),var(--accent2))}
""",
    "paper": """
:root{--fg:#1d1b16;--muted:#6d665a;--accent:#e4572e;--accent2:#1f4e79;--on-accent:#fff;
  --panel:#fffaf0;--line:#e0d5c1;--bad:#c8442b;--good:#2e7d4f;--head:'Lora'}
body{background:#f5efe3;background-image:repeating-linear-gradient(0deg,transparent 0 63px,#00000008 63px 64px)}
.badge{background:transparent;color:var(--accent);border:3px solid var(--accent)}
.hero h1{font-size:112px;font-weight:700}
.panel{box-shadow:0 10px 30px #3b2a1014}
""",
    "bold": """
:root{--fg:#111;--muted:#3d3a2a;--accent:#111;--accent2:#111;--on-accent:#ffd60a;
  --panel:#fff;--line:#111;--bad:#ff4d4d;--good:#00b36b;--head:'Be Vietnam Pro'}
body{background:#ffd60a}
.panel,.node,.btn,.icon{border:5px solid #111 !important;box-shadow:12px 12px 0 #111}
h1 em,h2 em,blockquote em{background:#111;color:#ffd60a;padding:0 14px;font-style:normal;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.dots i{background:#00000033}.dots i.on{background:#111}
.num{color:transparent;-webkit-text-stroke:4px #111;opacity:.14}
""",
    "sunset": """
:root{--fg:#fff;--muted:#ffe3d6;--accent:#fff;--accent2:#ffe066;--on-accent:#d9480f;
  --panel:#ffffff22;--line:#ffffff55;--bad:#ffd6d6;--good:#d3f9d8;--head:'Be Vietnam Pro'}
body{background:linear-gradient(165deg,#ff6b6b 0%,#f06595 45%,#845ef7 100%)}
.panel,.node{backdrop-filter:blur(4px)}
.bad .label{color:#fff}.good .label{color:#fff}
.panel.bad{border-left-color:#ffe066}.panel.good{border-left-color:#63e6be}
.dots i.on{background:#fff}
""",
    "mint": """
:root{--fg:#0b2545;--muted:#4f6d8a;--accent:#0b2545;--accent2:#087f5b;--on-accent:#fff;
  --panel:#ffffff;--line:#b2e8d6;--bad:#e8590c;--good:#0ca678;--head:'Be Vietnam Pro'}
body{background:linear-gradient(180deg,#e6fcf5 0%,#d0ebff 100%)}
body::before{content:'';position:absolute;right:-180px;top:-180px;width:620px;height:620px;border-radius:50%;background:#96f2d7}
body::after{content:'';position:absolute;left:-140px;bottom:-140px;width:460px;height:460px;border-radius:50%;background:#a5d8ff}
.page{z-index:1}
.panel,.node{box-shadow:0 12px 28px #0b25451a}
.dots i{background:#0b254533}.dots i.on{background:#0b2545}
pre{background:#eef7f3 !important;color:#0b2545}
""",
    "terminal": """
:root{--fg:#d8f3e3;--muted:#7fa08d;--accent:#39d98a;--accent2:#ffb020;--on-accent:#06120c;
  --panel:#0f1a15;--line:#1f3a2c;--bad:#ff6b6b;--good:#39d98a;--head:'Be Vietnam Pro'}
body{background:#0a0f0d;background-image:radial-gradient(#1b2b23 1.5px,transparent 1.5px);background-size:36px 36px}
.badge,.kicker,.top,.label{font-family:'Roboto Mono',monospace}
.hero h1::before{content:'> ';color:var(--accent)}
.hero h1::after{content:'';display:inline-block;width:.45em;height:.9em;margin-left:12px;background:var(--accent);vertical-align:-8px}
""",
}

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:'Be Vietnam Pro','Segoe UI',sans-serif;color:var(--fg)}
.page{position:absolute;inset:0;padding:150px 96px 0 96px}
.top{display:flex;justify-content:space-between;align-items:center;font-size:28px;color:var(--muted);font-weight:500}
.dots{display:flex;gap:10px}.dots i{width:14px;height:14px;border-radius:50%;background:var(--line)}
.dots i.on{background:var(--accent2);width:40px;border-radius:8px}
.content{margin-top:110px}
.badge{display:inline-block;padding:14px 30px;border-radius:999px;font-size:32px;font-weight:800;letter-spacing:2px;
  background:var(--accent);color:var(--on-accent);text-transform:uppercase}
h1,h2{font-family:var(--head),'Be Vietnam Pro',serif;font-weight:800;line-height:1.15}
h1{font-size:100px;margin-top:56px}.page.hero h1.short{font-size:128px}
.icon{width:220px;height:220px;border-radius:48px;display:grid;place-items:center;font-size:140px;line-height:1;background:var(--panel);border:3px solid var(--line);margin:-20px 0 56px}
h2{font-size:76px;margin-top:48px}
h1 em,h2 em,blockquote em{font-style:normal;color:var(--accent2)}
.bar{width:140px;height:10px;border-radius:5px;margin:52px 0;background:var(--accent)}
p{font-size:46px;line-height:1.5;font-weight:500}
.sub{color:var(--muted);margin-top:48px}
.swipe,.foot{position:absolute;left:96px;right:96px;top:1370px;font-size:30px;color:var(--muted);font-weight:700}
/* listicle */
.num{position:absolute;right:70px;top:300px;font-size:520px;font-weight:800;line-height:1;color:var(--fg);opacity:.06}
/* quote */
.qmark{font-family:'Lora',serif;font-size:300px;line-height:.8;color:var(--accent);margin-top:60px;height:190px}
blockquote{font-family:var(--head),'Be Vietnam Pro',serif;font-size:66px;line-height:1.35;font-weight:700}
.author{margin-top:56px;font-size:36px;color:var(--muted);font-weight:700}
/* before / after */
.panel{border:3px solid var(--line);background:var(--panel);border-radius:28px;padding:36px 40px;margin-top:40px}
.panel.bad{border-left:14px solid var(--bad)}.panel.good{border-left:14px solid var(--good)}
.label{font-size:32px;font-weight:800;letter-spacing:2px;margin-bottom:16px}
.bad .label{color:var(--bad)}.good .label{color:var(--good)}
.panel p{font-size:40px;line-height:1.45}
pre{margin-top:20px;padding:20px 24px;border-radius:16px;background:#00000040;font:500 30px/1.45 'Roboto Mono',monospace;
  white-space:pre-wrap;color:var(--fg)}
.bold-theme pre{background:#f2f2f2}
.paper-theme pre{background:#efe6d4}
/* framework */
.nodes{margin-top:48px;display:flex;flex-direction:column;align-items:stretch}
.node{display:flex;gap:28px;align-items:center;border:3px solid var(--line);background:var(--panel);border-radius:24px;padding:28px 32px}
.node b{flex:none;width:72px;height:72px;border-radius:50%;display:grid;place-items:center;font-size:36px;
  background:var(--accent);color:var(--on-accent)}
.node span{font-size:40px;line-height:1.35;font-weight:700}
.arrow{text-align:center;font-size:44px;line-height:1;color:var(--accent2);padding:10px 0}
.nodes.compact .node{padding:18px 28px;border-radius:20px}.nodes.compact .node span{font-size:34px}
.nodes.compact .node b{width:58px;height:58px;font-size:30px}.nodes.compact .arrow{font-size:32px;padding:4px 0}
.nodes.compact{margin-top:36px}
/* cta */
.btns{display:flex;gap:24px;margin-top:60px}
.btn{padding:22px 40px;border-radius:20px;font-size:40px;font-weight:800;border:3px solid var(--line);background:var(--panel)}
.btn.main{background:var(--accent2);color:var(--on-accent);border-color:var(--accent2)}
.paper-theme .btn.main,.neon-theme .btn.main{color:#fff}.neon-theme .btn.main{color:#0d0f1f}
.foot{font-size:28px;font-weight:500}
/* layout căn giữa: nội dung nằm giữa thanh trên và dòng chân trang */
.page.center .content{position:absolute;left:96px;right:96px;top:250px;bottom:470px;margin:0;
  display:flex;flex-direction:column;justify-content:safe center}
.page.center .content>.badge{align-self:flex-start}
.page.center .num{top:200px}
.page.center.hero .content,.page.center.cta .content{bottom:590px}  /* chừa chỗ cho dòng chân trang */
.page.center .swipe,.page.center .foot{top:1120px;left:0;right:0}  /* .content là khung chứa nên đổi toạ độ */
/* framework song song (không phải chuỗi bước) */
.nodes.parallel{gap:24px}
/* chat */
.thread{display:flex;flex-direction:column;gap:22px;margin-top:44px}  /* không đặt tên .chat: trùng class của .page */
.msg{max-width:84%;padding:24px 32px;border-radius:32px;font-size:40px;line-height:1.4;font-weight:500}
.msg.user{align-self:flex-end;background:var(--accent);color:var(--on-accent);border-bottom-right-radius:8px}
.msg.ai{align-self:flex-start;background:var(--panel);border:3px solid var(--line);border-bottom-left-radius:8px}
.msg.ai::before{content:'🤖 AI';display:block;font-size:26px;font-weight:800;letter-spacing:1px;color:var(--muted);margin-bottom:6px}
.msg code{font:500 34px/1.4 'Roboto Mono',monospace}
.sep{align-self:center;font-size:28px;font-weight:800;letter-spacing:2px;color:var(--muted);text-transform:uppercase;padding:6px 0}
.note{margin-top:40px;font-size:40px;line-height:1.45;font-weight:700}
.note em{font-style:normal;color:var(--accent2)}
.bold-theme .msg.ai{box-shadow:8px 8px 0 #111;border:4px solid #111}
/* bignum */
.big{font-family:var(--head),'Be Vietnam Pro',serif;font-size:260px;font-weight:800;line-height:1;margin-top:40px;color:var(--accent2);letter-spacing:-6px;white-space:nowrap}
.bold-theme .big{color:#111}
.page.bignum h2{margin-top:24px}
"""


# ---------- template ----------

def rich(text: str) -> str:
    """Escape HTML, rồi đổi *chữ* thành <em>chữ</em> để tô màu nhấn."""
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(text))


def tpl_hero(s: dict) -> str:
    short = " class=\"short\"" if len(s["headline"].replace("*", "").split()) <= 6 else ""
    icon = f'<div class="icon">{html.escape(s["icon"])}</div>' if s.get("icon") else ""
    return (icon + f'<div class="badge">{rich(s.get("kicker", "Lướt để xem"))}</div><h1{short}>{rich(s["headline"])}</h1>'
            + (f'<p class="sub">{rich(s["subtitle"])}</p>' if s.get("subtitle") else "")
            + '<div class="swipe">Lướt sang để xem →</div>')


def tpl_listicle(s: dict) -> str:
    kicker = s.get("kicker") or (f'{s["number"]} / {s["total"]}' if s.get("number") else "")
    return ((f'<div class="num">{html.escape(str(s["number"]))}</div>' if s.get("number") else "")
            + (f'<div class="badge">{rich(kicker)}</div>' if kicker else "")
            + f'<h2>{rich(s["headline"])}</h2><div class="bar"></div><p>{rich(s["body"])}</p>')


def tpl_quote(s: dict) -> str:
    return ((f'<div class="badge">{rich(s["kicker"])}</div>' if s.get("kicker") else "")
            + f'<div class="qmark">“</div><blockquote>{rich(s["quote"])}</blockquote>'
            + (f'<div class="author">{rich(s["author"])}</div>' if s.get("author") else ""))


def _panel(kind: str, side: dict, default_label: str) -> str:
    code = f'<pre>{html.escape(side["code"])}</pre>' if side.get("code") else ""
    return (f'<div class="panel {kind}"><div class="label">{rich(side.get("label", default_label))}</div>'
            f'<p>{rich(side["text"])}</p>{code}</div>')


def tpl_before_after(s: dict) -> str:
    return (f'<h2 style="margin-top:0">{rich(s["headline"])}</h2>'
            + _panel("bad", s["before"], "❌ SAI") + _panel("good", s["after"], "✅ ĐÚNG"))


def tpl_framework(s: dict) -> str:
    start = int(s.get("start", 1))  # để chia một chuỗi dài ra nhiều slide mà vẫn đánh số liên tục
    joiner = "" if s.get("parallel") else '<div class="arrow">↓</div>'  # parallel: các mục ngang hàng, không có mũi tên
    nodes = joiner.join(
        f'<div class="node"><b>{i}</b><span>{rich(n)}</span></div>' for i, n in enumerate(s["nodes"], start))
    compact = (" compact" if len(s["nodes"]) >= 5 else "") + (" parallel" if s.get("parallel") else "")
    return ((f'<div class="badge">{rich(s["kicker"])}</div>' if s.get("kicker") else "")
            + f'<h2>{rich(s["headline"])}</h2><div class="nodes{compact}">{nodes}</div>')


def tpl_cta(s: dict) -> str:
    return ((f'<div class="badge">{rich(s.get("kicker", "Tóm lại"))}</div>')
            + f'<h2>{rich(s["headline"])}</h2><div class="bar"></div>'
            + (f'<p>{rich(s["body"])}</p>' if s.get("body") else "")
            + '<div class="btns"><span class="btn main">🔖 Lưu lại</span><span class="btn">➕ Follow</span></div>'
            + f'<div class="foot">{html.escape(s.get("credit", CREDIT))}</div>')


def _msg(m: dict) -> str:
    if m.get("sep"):
        return f'<div class="sep">{rich(m["sep"])}</div>'
    text = f'<code>{html.escape(m["text"])}</code>' if m.get("code") else rich(m["text"])
    return f'<div class="msg {"user" if m.get("from") == "user" else "ai"}">{text}</div>'


def tpl_chat(s: dict) -> str:
    return ((f'<div class="badge">{rich(s["kicker"])}</div>' if s.get("kicker") else "")
            + (f'<h2>{rich(s["headline"])}</h2>' if s.get("headline") else "")
            + f'<div class="thread">{"".join(_msg(m) for m in s["messages"])}</div>'
            + (f'<p class="note">{rich(s["note"])}</p>' if s.get("note") else ""))


def tpl_bignum(s: dict) -> str:
    return ((f'<div class="badge">{rich(s["kicker"])}</div>' if s.get("kicker") else "")
            + f'<div class="big">{html.escape(str(s["number"]))}</div><h2>{rich(s["headline"])}</h2>'
            + (f'<div class="bar"></div><p>{rich(s["body"])}</p>' if s.get("body") else ""))


TEMPLATES = {"hero": tpl_hero, "listicle": tpl_listicle, "quote": tpl_quote,
             "before_after": tpl_before_after, "framework": tpl_framework, "cta": tpl_cta,
             "chat": tpl_chat, "bignum": tpl_bignum}

# Đánh dấu phần tử vượt vùng an toàn để Python đọc lại qua --dump-dom
QA_JS = f"""<script>
window.addEventListener('load',()=>setTimeout(()=>{{
  const fixed=document.querySelector('.foot,.swipe');
  const limit=fixed?fixed.getBoundingClientRect().top-20:{SAFE_BOTTOM};
  const bad=[...document.querySelectorAll('.content *:not(.num):not(.foot):not(.swipe)')].filter(e=>{{const r=e.getBoundingClientRect();
    return r.height>0 && (r.bottom>limit || r.right>{SAFE_RIGHT}+2);}});
  if(fixed && fixed.getBoundingClientRect().bottom>{SAFE_BOTTOM}) bad.push(fixed);
  document.body.dataset.overflow=bad.length?bad[0].tagName+':'+(bad[0].textContent||'').slice(0,40):'';
}},300));
</script>"""


def slide_html(slide: dict, i: int, total: int, theme: str, layout: str = "") -> str:
    dots = "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(total))
    body = TEMPLATES[slide["template"]](slide)
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>{FONTS}{BASE_CSS}{THEMES[theme]}</style></head>
<body class="{theme}-theme"><div class="page {slide['template']}{' center' if layout == 'center' else ''}">
<div class="top"><span>{html.escape(CHANNEL)} · {HANDLE}</span><div class="dots">{dots}</div></div>
<div class="content">{body}</div></div>{QA_JS}</body></html>"""


# ---------- spec ----------

def validate(spec: dict) -> None:
    errors = []
    if spec.get("theme") not in THEMES:
        errors.append(f"theme '{spec.get('theme')}' không có (chọn: {', '.join(THEMES)})")
    if not 1 <= len(spec.get("slides", [])) <= 35:
        errors.append("cần 1–35 slide")
    slides = spec.get("slides", [])
    if slides and slides[0].get("template") != "hero":
        errors.append("slide đầu phải là hero")
    if len(slides) > 1 and slides[-1].get("template") != "cta":
        errors.append("slide cuối phải là cta")
    for i, s in enumerate(slides, 1):
        t = s.get("template")
        if t not in TEMPLATES:
            errors.append(f"slide {i}: template '{t}' không có (chọn: {', '.join(TEMPLATES)})")
            continue
        errors += [f"slide {i} ({t}): thiếu '{f}'" for f in REQUIRED[t] if not s.get(f)]
        if t == "framework" and not 2 <= len(s.get("nodes", [])) <= 6:
            errors.append(f"slide {i}: framework cần 2–6 node")
        if t == "chat" and not all(isinstance(m, dict) and (m.get("sep") or m.get("text")) for m in s.get("messages", [])):
            errors.append(f"slide {i}: mỗi tin nhắn chat cần 'text' (hoặc 'sep')")
        if t == "before_after":
            errors += [f"slide {i}: '{k}' phải là object có 'text'" for k in ("before", "after")
                       if not isinstance(s.get(k), dict) or not s[k].get("text")]
        words = len(re.sub(r"[*]", "", s.get("headline", "")).split())
        if words > 14:
            print(f"  ⚠ slide {i}: tiêu đề {words} từ (nên ≤ 14)")
        if t == "hero" and words > 8:
            print(f"  ⚠ slide {i}: hook {words} từ (slide bìa nên ≤ 8 từ)")
    for k in ("slug", "caption", "hashtags"):
        if not spec.get(k):
            errors.append(f"thiếu '{k}'")
    if errors:
        raise SystemExit("Spec không hợp lệ:\n  " + "\n  ".join(errors))
    for w in style_warnings(spec):
        print(f"  ✎ {w}")


# Văn phong: các lỗi hay gặp theo agents/STYLE.md (chỉ cảnh báo, người viết phải tự sửa)
BANNED = ["khuếch đại hỗn loạn", "gia cố", "hợp đồng dữ liệu", "ranh giới tool", "Bài này chỉ", "Trượt ngay",
          "Sai!", "Junior vs", "cầu nguyện", "toang", "bị hâm", "Câu chốt ăn điểm", "Trượt hay", "ăn điểm"]


def _texts(slide: dict) -> list[tuple[str, str]]:
    out = [(k, slide[k]) for k in ("kicker", "headline", "subtitle", "body", "quote", "note") if slide.get(k)]
    out += [(f"msg{i}", m.get("text") or m.get("sep", "")) for i, m in enumerate(slide.get("messages", []), 1)
            if isinstance(m, dict) and not m.get("code")]
    for side in ("before", "after"):
        if isinstance(slide.get(side), dict):
            out += [(f"{side}.label", slide[side].get("label", "")), (f"{side}.text", slide[side].get("text", ""))]
    out += [(f"node{i}", n) for i, n in enumerate(slide.get("nodes", []), 1)]
    return out


def style_warnings(spec: dict) -> list[str]:
    warns = []
    fields = [("caption", "caption", spec.get("caption", ""))]
    for i, s in enumerate(spec.get("slides", []), 1):
        fields += [(f"slide {i}", k, v) for k, v in _texts(s)]
        if s.get("headline") and s.get("body") and s["headline"].replace("*", "").strip(" .") in s["body"]:
            warns.append(f"slide {i}: nội dung lặp lại tiêu đề")
        if i > 1 and s.get("headline") and re.search(r"\s(=|≠|>|<|vs\.?)\s|^vs\s", s["headline"].replace("*", "")):
            # hook (slide 1) được dùng "nguyên nhân = cái giá", xem agents/STYLE.md mục 5
            warns.append(f"slide {i}: tiêu đề dùng ký hiệu (=, ≠, >, vs) thay cho chữ")
    for where, key, text in fields:
        low = text.lower()
        for b in BANNED:
            if b.lower() in low:
                warns.append(f"{where} ({key}): cụm cấm \"{b}\"")
        if text.rstrip().endswith("→"):
            warns.append(f"{where} ({key}): kết câu bằng mũi tên lửng")
    if re.search(r"\?\s*[^\s?]+(/[^\s?]+)+\s*$", spec.get("caption", "")):
        warns.append("caption: đuôi đáp án kiểu \"Có/Chưa\", hãy hỏi tự nhiên")
    return warns


def spec_from_md(md: str, number: int, series: str) -> dict:
    """Đổi carousel viết sẵn trong kịch bản thành spec, tự chọn template cho từng slide."""
    m = re.search(rf"^## Bài {number}: (.+?)$(.*?)(?=^## Bài |\Z)", md, re.S | re.M)
    if not m:
        raise SystemExit(f"Không thấy 'Bài {number}'")
    body = m.group(2)
    raw = []
    for sm in re.finditer(r"^\*\*Slide (\d+)(?: \((.+?)\))?\*\*\s*$(.*?)(?=^\*\*Slide |^\*\*Caption|\Z)", body, re.S | re.M):
        field = lambda name, b=sm.group(3): (re.search(rf"\*\*{name}:\*\*\s*(.+)", b) or [None, ""])[1].strip()
        raw.append({"label": (sm.group(2) or "").strip(), "headline": field("Tiêu đề lớn"), "body": field("Nội dung")})
    if not raw:
        raise SystemExit(f"Bài {number} không phải carousel")
    step_re = re.compile(r"^(?:Bước (\d+):|(\d+)\.)\s*")

    def num(r: dict) -> int | None:
        mm = re.search(r"Bước (\d+)", r["label"]) or step_re.match(r["headline"])
        return int(next(g for g in mm.groups() if g)) if mm else None

    total = max((num(r) or 0 for r in raw), default=0)
    slides = []
    for i, r in enumerate(raw):
        headline = step_re.sub("", r["headline"])
        if i == 0:
            slides.append({"template": "hero", "kicker": CFG["md_kicker"], "headline": headline, "subtitle": r["body"]})
        elif i == len(raw) - 1:
            slides.append({"template": "cta", "kicker": f"Bước {num(r)} / {total}" if num(r) else "Tóm lại",
                           "headline": headline, "body": r["body"]})
        elif num(r):
            slides.append({"template": "listicle", "number": num(r), "total": total, "kicker": f"Bước {num(r)} / {total}",
                           "headline": headline, "body": r["body"]})
        else:
            slides.append({"template": "quote", "kicker": headline, "quote": r["body"]})
    caption = (re.search(r"\*\*Caption:\*\*\s*\n?(.+?)(?=\n\n|\n\*\*)", body, re.S) or [None, ""])[1].strip()
    tags = (re.search(r"\*\*Hashtag:\*\*\s*(.+)", body) or [None, ""])[1].strip()
    return {"slug": f"{series}-bai{number}", "theme": SERIES_THEME.get(series, "neon"), "title": m.group(1).strip(),
            "caption": caption, "hashtags": tags, "slides": slides}


# ---------- render ----------

def find_chrome() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise SystemExit("Không tìm thấy Chrome/Edge")


def chrome(args: list[str]) -> subprocess.CompletedProcess:
    base = [find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
            f"--window-size={W},{H}", "--virtual-time-budget=6000"]
    return subprocess.run(base + args, check=True, capture_output=True, timeout=120, text=True, encoding="utf-8")


def render(spec: dict, out_root: Path) -> Path:
    """Dựng vào thư mục tạm. Chỉ khi QA đạt mới thay ảnh trong <out>/<slug>;
    QA không đạt thì ảnh lỗi nằm ở <out>/_failed/<slug> để xem, bản cũ giữ nguyên."""
    validate(spec)
    total = len(spec["slides"])
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "out"
        stage.mkdir()
        for i, slide in enumerate(spec["slides"]):
            page = Path(tmp) / f"s{i}.html"
            page.write_text(slide_html(slide, i, total, spec["theme"], spec.get("layout", "")), encoding="utf-8")
            dom = chrome(["--dump-dom", page.as_uri()]).stdout
            flag = re.search(r'data-overflow="([^"]*)"', dom)
            if flag and flag.group(1):
                problems.append(f"slide {i + 1} ({slide['template']}): tràn vùng an toàn ở {html.unescape(flag.group(1))}")
            png = Path(tmp) / f"s{i}.png"
            chrome([f"--screenshot={png}", page.as_uri()])
            img = Image.open(png).convert("RGB")
            if img.size != (W, H):
                raise SystemExit(f"Slide {i + 1} sai kích thước {img.size}")
            img.save(stage / f"{i + 1:02d}.jpg", "JPEG", quality=90, optimize=True)
            print(f"  {i + 1:02d}.jpg  {slide['template']}")
        (stage / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        contact_sheet(stage)
        out_dir = out_root / ("_failed" if problems else "") / spec["slug"]
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage, out_dir)
    if problems:
        raise SystemExit(f"QA không đạt (ảnh lỗi ở {out_dir}), sửa nội dung rồi dựng lại:\n  " + "\n  ".join(problems))
    failed = out_root / "_failed" / spec["slug"]
    if failed.exists():
        shutil.rmtree(failed)
    return out_dir


def contact_sheet(out_dir: Path, cols: int = 5, thumb_w: int = 216) -> None:
    files = sorted(out_dir.glob("[0-9]*.jpg"))
    th = thumb_w * H // W
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (thumb_w + 12) + 12, rows * (th + 12) + 12), "#888")
    for k, f in enumerate(files):
        im = Image.open(f).resize((thumb_w, th))
        sheet.paste(im, (12 + (k % cols) * (thumb_w + 12), 12 + (k // cols) * (th + 12)))
    sheet.save(out_dir / "_preview.jpg", quality=85)


def main() -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--spec", help="file JSON Design Spec")
    src.add_argument("--md", help="file kịch bản có carousel (dùng với --number)")
    ap.add_argument("--number", type=int)
    ap.add_argument("--theme", choices=list(THEMES))
    ap.add_argument("--out", default="slides")
    args = ap.parse_args()
    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    else:
        if not args.number:
            raise SystemExit("--md cần --number")
        spec = spec_from_md(Path(args.md).read_text(encoding="utf-8"), args.number, Path(args.md).stem.split("_")[0])
    if args.theme:
        spec["theme"] = args.theme
    print(f"Dựng '{spec['slug']}' · theme {spec['theme']} · {len(spec['slides'])} slide")
    out = render(spec, Path(args.out))
    print(f"Xong: {out}  (xem nhanh: {out / '_preview.jpg'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
