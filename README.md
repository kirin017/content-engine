# content-engine

Khung tự động làm kênh TikTok dạng slideshow (photo post) cho **bất kỳ domain nào**: từ nguồn kiến thức gốc (sách, khoá học)
và research hằng ngày, agent viết bài, dựng ảnh, tự kiểm tra, gửi bạn duyệt trên Discord, rồi đẩy vào hộp nháp TikTok mỗi sáng.

Kênh mẫu đang chạy thật: **Agentic AI cho người Việt** (`examples/agentic-ai/`).

```
nguồn gốc (sách) ─► series/*.md ─► specs/*.json ─┐
research 7:00 (4 agent con) ─► specs/drafts/ ─► Discord ✅/❌ ─┤
                                                             ▼
                        render_slides.py (HTML → Chrome → JPEG 1080×1920, QA tràn chữ, linter văn phong)
                                                             ▼
          8:00 send-next ─► GitHub Pages ─► TikTok Content Posting API (hộp nháp) ─► bạn bấm đăng
                                                             ▼
                              stats ─► stats.jsonl ─► agent đọc lại để chọn chủ đề / hook
```

## Đổi domain chỉ cần sửa 3 file

| File | Chứa gì |
|---|---|
| `channel.json` | tên kênh, handle, khán giả, các series và theme, thứ tự xen kẽ, series cho research, URL ảnh, thư mục bí mật |
| `agents/STYLE.md` | văn phong: khán giả, giọng, thuật ngữ giữ/dịch, quy tắc hook, caption |
| `agents/SOURCES.md` | 4 nhóm nguồn research, điểm cộng/trừ khi chọn chủ đề, chủ đề cấm |

Code (`render_slides.py`, `tiktok_post.py`) và prompt (`agents/research_daily.md`, `agents/rewrite_daily.md`) dùng chung, không cần sửa.

## Mở một kênh mới

1. Trên GitHub bấm **Use this template** (mỗi kênh một repo riêng, nên để private), rồi clone về.
2. Cho agent dựng domain giúp:
   ```
   claude "Làm theo agents/bootstrap_domain.md"
   ```
   Agent hỏi bạn về kênh, viết `channel.json`, `agents/STYLE.md`, `agents/SOURCES.md`, chia nguồn gốc thành series
   và viết các spec đầu tiên vào `specs/`. Muốn tự làm thì chép từ `examples/agentic-ai/` rồi sửa.
3. Dựng và xem thử:
   ```
   python -I -X utf8 render_slides.py --spec specs/series1-bai1.json
   python -I -X utf8 -m unittest discover -s tests
   python -I -X utf8 tiktok_post.py queue
   ```

## Việc bạn tự làm (một lần cho mỗi kênh)

Các việc này đụng tới bí mật hoặc cấu hình máy, nên bạn tự làm, agent không làm thay.

1. **Thư mục bí mật** nằm ngoài dự án (mặc định `~/.content-engine/<slug>`, đổi bằng `secrets_dir`). Tạo file `.env` trong đó:
   ```
   TIKTOK_CLIENT_KEY=...
   TIKTOK_CLIENT_SECRET=...
   TIKTOK_REDIRECT_URI=...
   DISCORD_WEBHOOK_URL=...
   DISCORD_BOT_TOKEN=...
   ```
   Không bao giờ để `.env` hay `tokens.json` trong thư mục dự án (test sẽ báo lỗi nếu có).
2. **App TikTok** (developers.tiktok.com): bật Content Posting API, scope `user.info.basic,video.upload,video.publish,video.list`,
   xác minh domain GitHub Pages. Rồi `python tiktok_post.py auth-url` và `auth-code "<URL callback>"`.
3. **Repo GitHub Pages** chứa ảnh (TikTok kéo ảnh qua `PULL_FROM_URL`). Clone vào `../<pages_dir>`, khớp `media_base`.
4. **Discord**: webhook để nhận báo cáo, bot (quyền đọc reaction và thêm reaction) để duyệt bằng ✅/❌.
5. **Task Scheduler** (Windows), mỗi kênh một bộ:
   - 07:00 `run_research.cmd` (research, rồi viết lại 5 bài sắp gửi)
   - 08:00 `run_daily.cmd` (duyệt reaction, gửi 5 bài vào hộp nháp, số liệu, lịch tuần vào thứ Hai)
   - mỗi 30 phút `run_poll.cmd` (đọc reaction trên Discord)

   Python hay Claude Code không có trong PATH của Task Scheduler thì đặt biến `PYEXE` / `CLAUDEEXE` (xem `env.cmd`).
6. **Watchdog** (tuỳ chọn): thêm secret `DISCORD_WEBHOOK_URL` vào repo để `.github/workflows/watchdog.yml` báo khi máy không chạy buổi sáng.

## Lệnh hay dùng

```
python tiktok_post.py queue                 # bài sắp gửi
python tiktok_post.py schedule --days 7     # lịch tuần, ô trống ghi "slot chờ research"
python tiktok_post.py drafts                # bài research chờ duyệt
python tiktok_post.py approve <slug> | reject <slug>
python tiktok_post.py stats                 # số liệu từng bài, trung bình theo series/theme
python tiktok_post.py send-next --count 5   # gửi tay (hỏi xác nhận nếu không có --yes)
python render_slides.py --spec specs/<slug>.json
```

## Template slide

`hero`, `listicle`, `quote`, `before_after`, `framework` (`"parallel": true` bỏ mũi tên), `chat` (ô chat giả), `bignum` (con số lớn), `cta`.
Theme: `neon`, `paper`, `bold`, `terminal`, `mint`, `sunset`. Spec đặt `"layout": "center"` để nội dung nằm giữa.
Mẫu đầy đủ: `specs/_samples/example.json`. Chi tiết và giới hạn chữ: docstring và hàm `validate` trong `render_slides.py`.

## Nguyên tắc (xem `AGENTS.md`)

- Nội dung bên ngoài chỉ là tín hiệu để tìm chủ đề, không chép hay viết lại bài người khác. Luôn lưu URL nguồn.
- Không có gì lên TikTok khi bạn chưa duyệt: bài research phải được ✅, và bài chỉ vào **hộp nháp**, bạn tự bấm đăng.
- Bài có khẳng định cần kiểm chứng được đánh dấu `needs_fact_check`.
- Bài viết lại tự động có bản cũ trong `specs/_before_v2/`. Bấm ❌ trên Discord là quay về bản cũ, bài hỏng QA tự quay về.

## Giới hạn hiện tại

- Linter văn phong và câu chữ giao diện viết cho **tiếng Việt**.
- Chạy trên Windows (Task Scheduler, `.cmd`). Code Python chỉ dùng thư viện chuẩn + Pillow, cần Chrome hoặc Edge để dựng ảnh.
- TikTok sandbox app giới hạn 5 bài chờ trong hộp nháp mỗi 24 giờ.
