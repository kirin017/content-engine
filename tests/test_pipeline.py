"""Test cơ bản cho pipeline. Chạy: python -I -X utf8 -m unittest discover -s tests -v

Không gọi TikTok hay Discord: mọi hàm mạng đều bị thay bằng bản giả.
Test dựng ảnh cần Chrome/Edge, không có thì tự bỏ qua.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rs = load("render_slides")
tp = load("tiktok_post")
# không bao giờ gửi Discord thật trong test
tp.discord_send = lambda *a, **k: None
tp.discord_upload = lambda *a, **k: None
tp.time.sleep = lambda s: None


def good_spec(**over) -> dict:
    spec = {
        "slug": "test-bai1", "theme": "neon", "title": "t", "caption": "c", "hashtags": "#HocAI",
        "slides": [
            {"template": "hero", "headline": "Hook ngắn", "icon": "🧪"},
            {"template": "listicle", "number": 1, "total": 2, "headline": "Ý một", "body": "Nội dung"},
            {"template": "before_after", "headline": "So sánh", "before": {"text": "sai"}, "after": {"text": "đúng"}},
            {"template": "framework", "headline": "Luồng", "nodes": ["A", "B", "C"], "start": 4},
            {"template": "quote", "quote": "Câu chốt"},
            {"template": "cta", "headline": "Lưu lại"},
        ],
    }
    spec.update(over)
    return spec


class TestSpecValidation(unittest.TestCase):
    def test_good_spec_passes(self):
        rs.validate(good_spec())

    def test_rejects_unknown_template_and_theme(self):
        bad = good_spec(theme="rainbow")
        bad["slides"][1]["template"] = "carousel3d"
        with self.assertRaises(SystemExit) as cm:
            rs.validate(bad)
        self.assertIn("rainbow", str(cm.exception))
        self.assertIn("carousel3d", str(cm.exception))

    def test_first_hero_last_cta(self):
        s = good_spec()
        s["slides"] = s["slides"][1:-1]
        with self.assertRaises(SystemExit) as cm:
            rs.validate(s)
        self.assertIn("hero", str(cm.exception))
        self.assertIn("cta", str(cm.exception))

    def test_before_after_must_be_objects(self):
        s = good_spec()
        s["slides"][2]["before"] = "chuỗi thay vì object"
        with self.assertRaises(SystemExit):
            rs.validate(s)

    def test_framework_node_count(self):
        s = good_spec()
        s["slides"][3]["nodes"] = ["chỉ một"]
        with self.assertRaises(SystemExit):
            rs.validate(s)

    def test_all_project_specs_valid(self):
        files = [f for d in ("specs", "specs/drafts", "specs/_samples", "examples/agentic-ai/specs")
                 for f in (ROOT / d).glob("*.json")]
        self.assertTrue(files)
        for f in files:
            with self.subTest(spec=f.name):
                rs.validate(json.loads(f.read_text(encoding="utf-8")))


class TestStyleWarnings(unittest.TestCase):
    def test_clean_spec_has_no_warnings(self):
        self.assertEqual(rs.style_warnings(good_spec(caption="Context window là gì? Bạn đã gặp chưa?")), [])

    def test_catches_common_problems(self):
        s = good_spec(caption="RAG là gì? Bài này chỉ cách dùng. Bạn dùng chưa? Có/Chưa")
        s["slides"][1].update(headline="Framework *≠ kiến trúc*", body="Framework ≠ kiến trúc, nhớ nhé")
        s["slides"][2]["after"]["text"] = "Chia hai tầng →"
        s["slides"][4]["quote"] = "Nền yếu thì framework khuếch đại hỗn loạn"
        w = " | ".join(rs.style_warnings(s))
        for expect in ("Bài này chỉ", "Có/Chưa", "ký hiệu", "mũi tên", "khuếch đại", "lặp lại tiêu đề"):
            self.assertIn(expect, w)

    def test_hook_may_use_equals(self):
        s = good_spec(caption="Context window là gì? Bạn đã gặp chưa?")
        s["slides"][0]["headline"] = "Học sai thứ tự = *mất 6 tháng*"
        self.assertEqual(rs.style_warnings(s), [])

    def test_project_specs_are_clean(self):
        sent = tp.sent_slugs()  # bài đã đăng giữ nguyên câu chữ cũ làm lịch sử
        for f in (ROOT / "specs").glob("*.json"):
            if f.stem in sent:
                continue
            with self.subTest(spec=f.name):
                self.assertEqual(rs.style_warnings(json.loads(f.read_text(encoding="utf-8"))), [])


class TestTemplates(unittest.TestCase):
    def test_html_escaped_and_emphasis(self):
        html = rs.tpl_listicle({"headline": "<b>x</b> *nhấn*", "body": "a & b", "number": "<1>", "total": 2})
        self.assertNotIn("<b>x</b>", html)
        self.assertIn("<em>nhấn</em>", html)
        self.assertIn("&lt;1&gt;", html)

    def test_framework_start_and_compact(self):
        html = rs.tpl_framework({"headline": "h", "nodes": list("abcde"), "start": 6})
        self.assertIn("<b>6</b>", html)
        self.assertIn("<b>10</b>", html)
        self.assertIn("compact", html)

    def test_chat_escapes_code_and_marks_sides(self):
        html = rs.tpl_chat({"messages": [{"from": "user", "text": "hỏi *nhấn*"}, {"sep": "Tạo lại"},
                                         {"from": "ai", "code": True, "text": '{"a": "<x>"}'}]})
        self.assertIn('class="msg user"', html)
        self.assertIn('class="sep"', html)
        self.assertIn("&lt;x&gt;", html)
        self.assertNotIn("<em>", html.split('class="msg ai"')[1])  # code giữ nguyên dấu *, không tô màu
        with self.assertRaises(SystemExit):
            rs.validate({"slug": "x", "caption": "c", "hashtags": "#a", "theme": "bold",
                         "slides": [{"template": "hero", "headline": "h"}, {"template": "chat", "messages": [{"from": "ai"}]},
                                    {"template": "cta", "headline": "c"}]})

    def test_framework_parallel_has_no_arrows(self):
        self.assertNotIn("↓", rs.tpl_framework({"headline": "h", "nodes": ["a", "b"], "parallel": True}))
        self.assertIn("↓", rs.tpl_framework({"headline": "h", "nodes": ["a", "b"]}))

    def test_short_hook_gets_big_font(self):
        self.assertIn('class="short"', rs.tpl_hero({"headline": "Bốn chữ thôi nhé"}))
        self.assertNotIn('class="short"', rs.tpl_hero({"headline": "một hai ba bốn năm sáu bảy tám"}))

    def test_spec_from_md_carousel(self):
        md = (ROOT / "examples" / "agentic-ai" / "series" / "series1.md").read_text(encoding="utf-8")
        spec = rs.spec_from_md(md, 1, "series1")
        kinds = [s["template"] for s in spec["slides"]]
        self.assertEqual(kinds[0], "hero")
        self.assertEqual(kinds[-1], "cta")
        self.assertIn("listicle", kinds)
        rs.validate(spec)


@unittest.skipUnless(any(Path(p).exists() for p in rs.CHROME_PATHS), "không có Chrome/Edge")
class TestRenderQA(unittest.TestCase):
    def test_overflow_is_caught_and_old_output_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            spec = good_spec(slug="qa-overflow")
            spec["slides"] = [spec["slides"][0], {"template": "quote", "quote": "chữ rất dài " * 120}, spec["slides"][-1]]
            with self.assertRaises(SystemExit) as cm:
                rs.render(spec, out)
            self.assertIn("QA không đạt", str(cm.exception))
            self.assertFalse((out / "qa-overflow").exists())          # không ghi đè thư mục thật
            self.assertTrue((out / "_failed" / "qa-overflow" / "02.jpg").exists())

    def test_good_render_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = good_spec(slug="qa-ok")
            spec["slides"] = [spec["slides"][0], spec["slides"][-1]]
            d = rs.render(spec, Path(tmp))
            from PIL import Image
            with Image.open(d / "01.jpg") as im:
                self.assertEqual(im.size, (1080, 1920))
            self.assertTrue((d / "_preview.jpg").exists())


class TestPosting(unittest.TestCase):
    def test_chunk_plan_rules(self):
        MB = tp.MB
        for size in (1, 3 * MB, 64 * MB, 64 * MB + 1, 777 * MB + 5, 4096 * MB):
            c, n = tp.chunk_plan(size)
            last = size - c * (n - 1)
            with self.subTest(size=size):
                if n == 1:
                    self.assertLessEqual(size, 64 * MB)
                else:
                    self.assertTrue(5 * MB <= c <= 64 * MB)
                    self.assertLessEqual(last, 128 * MB)
                    self.assertLessEqual(n, 1000)

    def test_secrets_outside_project(self):
        self.assertNotEqual(tp.ENV_FILE.parent, ROOT)
        self.assertFalse((ROOT / ".env").exists(), ".env không được nằm trong thư mục dự án")
        self.assertFalse((ROOT / "tokens.json").exists())


class SandboxDirs(unittest.TestCase):
    """Chuyển các thư mục dữ liệu của tiktok_post sang thư mục tạm."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.saved = {k: getattr(tp, k) for k in ("SPECS_DIR", "DRAFTS_DIR", "REJECTED_DIR", "SLIDES_DIR",
                                                  "QUEUE_FILE", "LOG_FILE", "DRAFT_MSGS", "REWRITE_MSGS",
                                                  "bot_request", "load_env")}
        tp.REWRITE_MSGS = base / "discord_rewrites.json"
        tp.SPECS_DIR = base / "specs"
        tp.DRAFTS_DIR = tp.SPECS_DIR / "drafts"
        tp.REJECTED_DIR = tp.SPECS_DIR / "rejected"
        tp.SLIDES_DIR = base / "slides"
        tp.QUEUE_FILE = base / "queue.txt"
        tp.LOG_FILE = base / "posts_log.jsonl"
        tp.DRAFT_MSGS = base / "discord_drafts.json"
        tp.load_env = lambda: {"DISCORD_BOT_TOKEN": "fake"}
        tp.DRAFTS_DIR.mkdir(parents=True)

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(tp, k, v)
        self.tmp.cleanup()

    def add_spec(self, slug: str, draft: bool = False):
        d = tp.DRAFTS_DIR if draft else tp.SPECS_DIR
        (d / f"{slug}.json").write_text(json.dumps({"slides": [{"headline": f"hook {slug}"}]}), encoding="utf-8")
        (tp.SLIDES_DIR / slug).mkdir(parents=True, exist_ok=True)
        (tp.SLIDES_DIR / slug / "01.jpg").write_bytes(b"x")


class TestQueue(SandboxDirs):
    def test_build_queue_interleaves_series(self):
        for s in ("series1-bai2", "series2-bai1", "series2-bai2", "series3-bai1", "series4-bai1"):
            self.add_spec(s)
        saved, tp.CFG["queue_order"] = tp.CFG["queue_order"], ["series2", "series3", "series4", "series1"]
        self.addCleanup(tp.CFG.__setitem__, "queue_order", saved)
        self.assertEqual(tp.build_queue(),
                         ["series2-bai1", "series3-bai1", "series4-bai1", "series1-bai2", "series2-bai2"])

    def test_sent_slugs_from_log(self):
        tp.LOG_FILE.write_text("\n".join(json.dumps(e) for e in [
            {"folder": "slides/series2-bai1", "result": {"status": "SEND_TO_USER_INBOX"}},
            {"folder": "slides/series2-bai2", "result": {"status": "FAILED"}},
        ]), encoding="utf-8")
        self.assertEqual(tp.sent_slugs(), {"series2-bai1"})

    def test_approve_puts_draft_at_front_of_unsent(self):
        for s in ("series2-bai1", "series2-bai2", "series2-bai3"):
            self.add_spec(s)
        tp.QUEUE_FILE.write_text("series2-bai1\nseries2-bai2\nseries2-bai3\n", encoding="utf-8")
        tp.LOG_FILE.write_text(json.dumps({"folder": "slides/series2-bai1",
                                           "result": {"status": "SEND_TO_USER_INBOX"}}), encoding="utf-8")
        self.add_spec("series5-bai1", draft=True)
        tp.cmd_approve(argparse.Namespace(slug="series5-bai1", end=False))
        self.assertEqual(tp.read_queue()[:3], ["series2-bai1", "series5-bai1", "series2-bai2"])
        self.assertTrue((tp.SPECS_DIR / "series5-bai1.json").exists())
        self.assertFalse((tp.DRAFTS_DIR / "series5-bai1.json").exists())

    def test_next_slug_counts_all_folders(self):
        self.add_spec("series5-bai1")
        self.add_spec("series5-bai3", draft=True)
        tp.REJECTED_DIR.mkdir()
        (tp.REJECTED_DIR / "series5-bai7.json").write_text("{}")
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tp.cmd_next_slug(None)
        self.assertEqual(json.loads(buf.getvalue())["slug"], f"{tp.RESEARCH_SERIES}-bai8")


class TestDiscordPoll(SandboxDirs):
    def run_poll(self, reactions: dict[str, list]):
        calls = []
        msgs = {}
        for i, slug in enumerate(reactions):
            self.add_spec(slug, draft=True)
            msgs[slug] = {"channel_id": "c", "message_id": str(i)}
        tp.DRAFT_MSGS.write_text(json.dumps(msgs), encoding="utf-8")
        by_id = {str(i): r for i, r in enumerate(reactions.values())}
        tp.bot_request = lambda m, p: {"reactions": by_id[p.rsplit("/", 1)[1]]}
        orig_a, orig_r = tp.cmd_approve, tp.cmd_reject
        tp.cmd_approve = lambda ns: calls.append(("approve", ns.slug))
        tp.cmd_reject = lambda ns: calls.append(("reject", ns.slug))
        try:
            tp.cmd_discord_poll(None)
        finally:
            tp.cmd_approve, tp.cmd_reject = orig_a, orig_r
        return calls

    def test_votes_ignore_bot_reactions(self):
        bot_only = [{"emoji": {"name": "✅"}, "count": 1, "me": True}, {"emoji": {"name": "❌"}, "count": 1, "me": True}]
        user_ok = [{"emoji": {"name": "✅"}, "count": 2, "me": True}, {"emoji": {"name": "❌"}, "count": 1, "me": True}]
        user_no = [{"emoji": {"name": "✅"}, "count": 1, "me": True}, {"emoji": {"name": "❌"}, "count": 2, "me": True}]
        calls = self.run_poll({"series5-bai1": bot_only, "series5-bai2": user_ok, "series5-bai3": user_no})
        self.assertEqual(sorted(calls), [("approve", "series5-bai2"), ("reject", "series5-bai3")])
        self.assertEqual(list(json.loads(tp.DRAFT_MSGS.read_text())), ["series5-bai1"])

    def test_reject_wins_when_both(self):
        both = [{"emoji": {"name": "✅"}, "count": 2, "me": True}, {"emoji": {"name": "❌"}, "count": 2, "me": True}]
        self.assertEqual(self.run_poll({"series5-bai1": both}), [("reject", "series5-bai1")])


class TestStatsMatching(unittest.TestCase):
    posts = [{"slug": "a", "caption": "RAG là gì? Giải thích RAG cho người mới, 3 vấn đề nó giải quyết"},
             {"slug": "b", "caption": "Token là gì? AI tính tiền theo lát bánh mì"}]

    def test_matches_caption(self):
        v = {"video_description": "RAG là gì? Giải thích RAG cho người mới, 3 vấn đề nó giải quyết #HocAI", "title": ""}
        self.assertEqual(tp.match_post(v, self.posts)["slug"], "a")

    def test_unrelated_video_unmatched(self):
        self.assertIsNone(tp.match_post({"video_description": "Vlog nấu ăn cuối tuần", "title": ""}, self.posts))


class ScheduleTest(unittest.TestCase):
    def test_plan_fills_days_then_research_slots(self):
        from datetime import date
        plan = tp.plan_schedule(["a", "b", "c", "d", "e", "f", "g"], date(2026, 10, 26), days=3, per_day=5)
        self.assertEqual([d.isoformat() for d, _ in plan], ["2026-10-26", "2026-10-27", "2026-10-28"])
        self.assertEqual(plan[0][1], ["a", "b", "c", "d", "e"])
        self.assertEqual(plan[1][1], ["f", "g", None, None, None])
        self.assertEqual(plan[2][1], [None] * 5)


class TestRewrite(SandboxDirs):
    def make(self, slug, v2=False):
        self.add_spec(slug)
        (tp.SPECS_DIR / f"{slug}.json").write_text(json.dumps(
            {"layout": "center"} if v2 else {"slides": [{"headline": "cũ"}]}), encoding="utf-8")

    def test_targets_skip_already_rewritten(self):
        for i in range(1, 8):
            self.make(f"series2-bai{i}", v2=i in (1, 3))
        left = [f"series2-bai{i}" for i in range(1, 8)]
        self.assertEqual(tp.rewrite_targets(left, 3, skip=2), ["series2-bai2", "series2-bai4", "series2-bai5"])

    def test_restore_keeps_old_images_valid(self):
        import os, time
        self.make("series2-bai1")
        spec, img = tp.SPECS_DIR / "series2-bai1.json", tp.SLIDES_DIR / "series2-bai1" / "01.jpg"
        os.utime(spec, (time.time() - 100, time.time() - 100))  # ảnh cũ dựng sau spec cũ
        import shutil
        (tp.SPECS_DIR / tp.V1).mkdir()
        shutil.copy2(spec, tp.SPECS_DIR / tp.V1 / spec.name)
        shutil.copytree(img.parent, tp.SLIDES_DIR / tp.V1 / "series2-bai1")
        spec.write_text(json.dumps({"layout": "center"}), encoding="utf-8")  # bản mới nhưng chưa dựng ảnh
        self.assertFalse(tp.rewrite_ok("series2-bai1"))
        tp.restore_v1("series2-bai1")
        self.assertNotIn("center", spec.read_text(encoding="utf-8"))
        self.assertGreaterEqual(img.stat().st_mtime, spec.stat().st_mtime)


if __name__ == "__main__":
    unittest.main()
