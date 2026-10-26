# Hướng dẫn văn phong

> File mẫu cho domain mới. Các mục đánh dấu ✏️ phải viết lại cho kênh của bạn (chạy `agents/bootstrap_domain.md`
> để agent viết giúp). Các mục còn lại là quy tắc chung đã kiểm chứng trên kênh mẫu, giữ nguyên được.
> Bản đầy đủ đang chạy thật: `examples/agentic-ai/STYLE.md`.

Mọi bài viết cho kênh (spec slideshow, caption, kịch bản) đều phải theo file này. Agent viết bài đọc file này TRƯỚC khi viết.

## 1. Người đọc là ai ✏️
Mô tả khán giả: họ là ai, đã biết gì, chưa biết gì, đang muốn gì. Họ lướt TikTok nhanh, mỗi slide chỉ dành khoảng 3 giây.

## 2. Giọng và xưng hô ✏️
- Xưng **"mình"**, gọi người xem là **"bạn"** (đổi nếu kênh cần giọng khác).
- Giọng của một người đi trước chỉ đường: thân thiện, **nói thẳng, nói chắc**. Không phán xét **người xem**.
  Được phép nói mạnh về **cách làm** ("làm sai thứ tự", "mất 6 tháng"). Câu nhạt, an toàn quá thì không ai dừng lại đọc.
- Vui vừa phải, kiểu ví von đời thường. Không dùng tiếng lóng mạng.

## 3. Thuật ngữ: khi nào giữ tiếng Anh, khi nào dịch ✏️
Quy tắc chung: **chỉ giữ tiếng Anh cho thuật ngữ người xem sẽ gặp lại khi tự học hoặc tự tìm kiếm.** Mọi từ khác thì viết tiếng Việt.
- **Nhóm A, giữ nguyên, không cần giải thích:** (liệt kê thuật ngữ quen thuộc của ngành)
- **Nhóm B, giữ nguyên nhưng giải thích ngắn lần đầu:** (liệt kê thuật ngữ chuyên sâu)
- **Nhóm C, từ thông thường phải dịch:** (bảng "đừng viết / viết")
- Đừng để mật độ tiếng Anh quá dày: câu có từ 4 từ tiếng Anh trở lên thì viết lại.

## 4. Viết như người Việt nói, không dịch từng chữ
Nguồn kiến thức thường là tiếng Anh. Đọc để hiểu ý, rồi viết lại từ đầu bằng tiếng Việt. Tránh văn dịch
("khuếch đại hỗn loạn" → "làm mọi thứ rối hơn").

## 5. Câu phải trọn vẹn
- Mỗi tiêu đề, mỗi câu đọc riêng vẫn phải hiểu. Không viết kiểu điện tín.
- Không kết câu bằng mũi tên lửng "→". Không dùng "=", "≠", ">", "vs" thay cho chữ trong tiêu đề các slide giữa.
  Riêng hook (slide 1) được dùng "=" cho kiểu câu "nguyên nhân = cái giá".
- Hook (slide 1) phải nói rõ **chủ đề là gì**. Người lướt qua chỉ đọc mỗi câu này cũng phải biết bài nói về cái gì.
- Tiêu đề và nội dung của cùng một slide không lặp nhau. Subtitle, CTA và caption cũng không lặp nguyên văn nhau.
- Dấu *…* để tô màu 1–3 từ quan trọng nhất, mỗi tiêu đề một chỗ.
- Hook ≤ 8 từ. **Hook tốt nhất: nêu cái giá phải trả hoặc lời hứa cụ thể, có con số.**
  Hook dạng ẩn dụ hoặc câu hỏi mơ hồ thường kém hẳn.
- Hook không mở kiểu sách giáo khoa ("X là gì?"). Mở bằng tình huống, nỗi đau, điều bất ngờ hoặc hiểu lầm phổ biến, vẫn nêu tên chủ đề.

## 6. Tránh rập khuôn
- Không dùng lại một cụm cố định cho mọi bài. Mỗi bài tự đặt kicker và tiêu đề hợp với nội dung.
- Cùng một kicker hoặc câu mở đầu dùng tối đa khoảng 3 lần trong một series.
- Bài mẫu chỉ dùng để học **cấu trúc**, không chép câu chữ.
- Trước khi viết bài mới, kiểm tra xem chủ đề đã có bài nào trong specs/ chưa. Nếu trùng thì phải chọn góc nhìn khác hẳn.

## 6b. Bài phải có thịt (bắt buộc)
- **Một ví dụ cụ thể làm theo được ngay**: ô chat giả (template `chat`), lệnh, công thức, chỗ bấm trong app, câu nói mẫu.
- **Một slide cao trào**: con số bất ngờ (template `bignum`), một hiểu lầm bị lật lại, hoặc cảnh "cùng một thứ, chỗ này hay, chỗ kia hỏng".
- **Một ẩn dụ duy nhất** cho cả bài, đi đến cùng.
- Spec mới đặt `"layout": "center"`. Các mục ngang hàng trong framework thì đặt `"parallel": true`.

## 6c. Điều số liệu kênh đang cho thấy ✏️
Cập nhật mỗi tuần từ `python tiktok_post.py stats`: dạng bài, chủ đề, hook nào đang thắng. Kênh mới thì ghi theo kinh nghiệm kênh mẫu:
- Chủ đề rộng (ai trong khán giả cũng thấy liên quan) hơn hẳn chủ đề hẹp.
- Dạng danh sách có số bước, 8–10 slide, được lưu và share nhiều nhất.
- Lượt xem cao mà tỉ lệ thích dưới 1%: hook kéo được người nhưng nội dung không hợp người xem rộng.

## 7. Caption
- 2–3 câu tự nhiên, ≤ 300 ký tự, tối đa 2 emoji.
- Câu đầu có **một** từ khoá chính khán giả hay gõ tìm.
- Câu hỏi cuối hỏi cụ thể, trả lời được bằng một từ, một con số hoặc một ví dụ. Không kèm đáp án kiểu "Có/Chưa".
- Không bắt đầu bằng "Bài này chỉ…" hay "Mình chỉ…". Đổi luân phiên cách mở.
- 4–5 hashtag viết liền không dấu, có `base_hashtag` trong channel.json.

## 7b. Khẳng định chừng mực
- Không dùng "luôn luôn", "không bao giờ", "100%" cho kết quả, trừ khi có nguồn. Viết "thường", "hiếm khi".
- Con số ước lượng cho một tình huống được dùng nếu hợp lý với người trong nghề.
  Số liệu nghiên cứu, giá, ngày phát hành thì phải có nguồn và đánh dấu cần kiểm chứng.
- Chính tả thống nhất: "tỉ lệ", "xóa", "hóa".

## 8. Tự kiểm tra trước khi nộp
Đọc to từng slide. Nếu một người ngoài ngành nghe thấy lạ tai, hoặc phải đọc lại hai lần mới hiểu, thì viết lại.
