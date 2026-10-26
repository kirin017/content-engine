Bạn viết lại các bài slideshow sắp gửi theo cấu trúc mới (layout center, có ví dụ cụ thể, có slide cao trào).
Đọc `channel.json` để biết kênh. Thư mục làm việc hiện tại là thư mục dự án. Bạn KHÔNG đăng gì lên TikTok và KHÔNG sửa queue.txt.

# Danh sách bài
Đọc `research/rewrite_today.json` (mảng slug). Bỏ qua slug nào mà `specs/<slug>.json` đã có `"layout": "center"`.
Danh sách rỗng thì dừng ngay.

# Đọc trước (một lần)
- `agents/STYLE.md`, đọc kỹ phần hook, phần "bài phải có thịt" và phần số liệu kênh.
- `specs/_samples/example.json`: mẫu cấu trúc mới (ô chat giả, slide cao trào, một ẩn dụ, layout center).
- Docstring và hàm `validate` trong `render_slides.py`: các template và giới hạn.

# Với từng bài (làm lần lượt, mỗi lần một bài)
1. Đọc `specs/<slug>.json`. Đây là bản cũ, cũng là nguồn kiến thức đã được duyệt.
   Giữ nguyên **chủ đề và các ý chuyên môn** của bài. Chỉ viết lại cách kể: hook, ví dụ, nhịp, câu chữ.
   Không thêm khẳng định mới mà bạn không chắc chắn. Không thêm số liệu nghiên cứu, giá hay ngày phát hành.
2. Ghi đè `specs/<slug>.json` với:
   - Giữ `slug`, `theme`. Thêm `"layout": "center"`.
   - 6–10 slide. Slide 1 là hero có icon. Slide cuối là cta. Bài dạng danh sách có số bước nên dài 8–10 slide.
   - Hook ≤ 8 từ, nêu cái giá phải trả hoặc lời hứa cụ thể, nên có con số. Hook phải nói rõ chủ đề.
   - Bắt buộc: ít nhất một ví dụ cụ thể làm theo được (slide `chat` hoặc code), một slide cao trào (`bignum`, một hiểu lầm bị lật lại,
     hoặc cảnh "chỗ này hay, chỗ kia hỏng"), và chỉ một ẩn dụ cho cả bài.
   - Trộn ít nhất 3 template khác nhau ở giữa. Framework có các mục ngang hàng thì đặt `"parallel": true`.
   - Giới hạn chữ: tiêu đề ≤ 10 từ; body listicle ≤ 150 ký tự; text trong before_after ≤ 120 ký tự; framework 2–5 node, mỗi node ≤ 40 ký tự;
     quote ≤ 140 ký tự; chat 3–5 tin nhắn, mỗi tin ≤ 60 ký tự; bignum number ≤ 5 ký tự.
   - Viết lại `caption` theo phần caption của STYLE. Giữ `hashtags` nếu vẫn hợp.
   - Bài cũ có `credit` ở slide cta thì giữ nguyên.
3. Chạy `python -I -X utf8 render_slides.py --spec specs/<slug>.json`.
   Gặp "QA không đạt", cảnh báo "hook ... từ" hoặc dòng ✎ thì sửa rồi dựng lại, tối đa 4 lần.
4. Mở 2–3 ảnh trong `slides/<slug>/` (slide 1, slide ví dụ, slide cuối) để tự xem: chữ có dễ đọc, có slide nào thưa hay chật quá không.
5. Tự chấm 0–10 theo STYLE (đọc to từng slide). Dưới 8 thì sửa một lần.

Nếu một bài vẫn lỗi QA sau 4 lần thì để nguyên file như hiện tại. Bước kiểm tra sau sẽ tự trả bài đó về bản cũ.

# Kết thúc
Viết một đoạn tóm tắt ngắn: mỗi bài có hook mới gì, ví dụ cụ thể là gì, điểm tự chấm.
