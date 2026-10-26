Bạn giúp người dùng dựng một kênh TikTok slideshow mới trên khung content-engine. Làm theo thứ tự, hỏi người dùng khi thiếu thông tin.
Không đăng gì lên TikTok. Không đụng vào file bí mật (.env, tokens.json).

# Bước 1: Hỏi (gom thành một lượt hỏi)
1. Domain và tên kênh, handle TikTok.
2. Khán giả: họ là ai, biết gì, chưa biết gì, muốn gì.
3. Nguồn kiến thức gốc: sách, khoá học, tài liệu của chính người dùng (đường dẫn file). Có được phép trích hay chỉ tham khảo?
4. Giọng muốn có: xưng hô, mức độ nghiêm túc.
5. Repo GitHub Pages để chứa ảnh (ví dụ `user/ten-pages-repo`).

# Bước 2: Viết cấu hình
- `channel.json`: theo mẫu `examples/agentic-ai/channel.json`. `slug` viết thường không dấu.
  Chia nội dung gốc thành 3–4 series, mỗi series một theme khác nhau (`neon`, `paper`, `bold`, `terminal`, `mint`, `sunset`).
  `research_series` là series kế tiếp chưa dùng, dành cho bài research hằng ngày.
  `credit` ghi nguồn tham khảo nếu nội dung dựa trên sách hay tài liệu của người khác.
- `agents/STYLE.md`: viết lại các mục có ✏️ cho domain này (khán giả, giọng, bảng thuật ngữ A/B/C). Giữ các mục chung.
- `agents/SOURCES.md`: 4 nhóm nguồn research cụ thể cho domain (tên trang, subreddit, từ khoá tìm kiếm tiếng Việt),
  điểm cộng/trừ khi chọn chủ đề, chủ đề cấm.

# Bước 3: Kịch bản từ nguồn gốc
- Đọc nguồn gốc. Mỗi series viết một file `series/<series>.md` gồm 5–15 bài. Chỉ diễn giải bằng lời của kênh, không chép nguyên văn.
- Mỗi bài viết thẳng thành spec `specs/<series>-bai<n>.json` theo `specs/_samples/example.json` và `agents/STYLE.md`.
- Dựng thử: `python -I -X utf8 render_slides.py --spec specs/<slug>.json`. Sửa tới khi không còn lỗi QA và cảnh báo ✎.
- Xem ảnh 2–3 bài đầu cùng người dùng trước khi viết hết.

# Bước 4: Kiểm tra
- `python -I -X utf8 -m unittest discover -s tests`
- `python -I -X utf8 tiktok_post.py queue` để xem thứ tự gửi.
- Nhắc người dùng các việc họ phải tự làm (README, mục "Việc bạn tự làm").
