# Hướng dẫn văn phong tiếng Việt: kênh @kirin.ver

Mọi bài viết cho kênh (spec slideshow, caption, kịch bản) đều phải theo file này. Agent viết bài đọc file này TRƯỚC khi viết.

## 1. Người đọc là ai
Người Việt mới học hoặc mới chuyển sang làm AI agent: sinh viên IT, lập trình viên muốn đổi hướng. Họ biết code cơ bản
nhưng chưa quen thuật ngữ AI. Họ lướt TikTok nhanh, mỗi slide chỉ dành khoảng 3 giây.

## 2. Giọng và xưng hô
- Xưng **"mình"**, gọi người xem là **"bạn"**. Không dùng "em/anh/ạ", trừ khi đang trích lời một nhân vật.
- Giọng của một người đi trước chỉ đường: thân thiện, **nói thẳng, nói chắc**. Không phán xét **người xem**: người mới là khán giả, không phải trò cười.
  Nhưng được phép nói mạnh về **cách làm**: "học sai thứ tự", "mất 6 tháng", "code báo lỗi ngay". Câu nhạt, an toàn quá thì không ai dừng lại đọc.
  - KHÔNG viết: "Sai!", "Trượt ngay", "Junior vs Senior", "cầu nguyện", "toang", "bị hâm".
  - NÊN viết: "Lỗi rất hay gặp", "Cách nhiều người hay làm", "Cách làm chắc hơn".
- Vui vừa phải, kiểu ví von đời thường (bể cá, hộp cơm, bánh mì). Không dùng tiếng lóng mạng.

## 3. Tiếng Anh: khi nào giữ, khi nào dịch
Quy tắc chung: **chỉ giữ tiếng Anh cho thuật ngữ người xem sẽ gặp lại khi tự học hoặc tự tìm kiếm.** Mọi từ khác thì viết tiếng Việt.
Chia làm 3 nhóm:

**Nhóm A: thuật ngữ phổ biến, giữ nguyên, KHÔNG cần giải thích.** Dân IT Việt vẫn nói các từ này hằng ngày, dịch ra nghe gượng.
AI, agent, prompt, model, token, API, tool, code, bug, debug, log, test, framework, library, database, backend,
frontend, server, deploy, production, demo, project, data, input, output, user, request, retry, timeout, cache,
workflow, pipeline, chatbot, JSON, Python, LangChain, FastAPI, Docker, GitHub, ChatGPT, Claude.

**Nhóm B: thuật ngữ AI chuyên sâu, giữ nguyên, nhưng lần đầu xuất hiện trong bài phải có giải thích ngắn** bằng tiếng Việt
hoặc ví dụ (ví dụ: "context window, tức lượng chữ AI đọc được một lúc").
context window, RAG, embedding, vector database, chunk, re-ranking, checkpoint, ReAct, multi-agent, supervisor agent,
hallucination, prompt injection, function calling / tool calling, MCP, fine-tune, evaluation, guardrail, schema, fallback, backoff.

**Nhóm C: từ tiếng Anh thông thường, dịch sang tiếng Việt.** Các từ này không phải thuật ngữ, để tiếng Anh chỉ làm câu khó đọc.
| Đừng viết | Viết |
|---|---|
| fact | thông tin, dữ kiện |
| pattern | cách làm |
| recall (theo nghĩa thường) | tìm đủ, không bỏ sót |
| latency | độ trễ |
| summary | bản tóm tắt |
| state | trạng thái |
| insight | điều rút ra |

Thêm hai quy tắc:
- **Không dùng danh từ tiếng Anh làm động từ** khi tiếng Việt có sẵn động từ tự nhiên. Sai: "phải retrieval tài liệu". Đúng: "phải tìm lại tài liệu".
  Những động từ nhóm A đã quen miệng như "deploy", "debug", "retry", "test" thì dùng bình thường.
- **Đừng để mật độ tiếng Anh quá dày.** Nếu một câu có từ 4 từ tiếng Anh trở lên, hoặc đọc như ghi chú nội bộ ("Pattern production: hybrid rồi re-rank, recall tăng"),
  thì viết lại để tiếng Việt là khung câu chính.

## 4. Viết như người Việt nói, không dịch từng chữ
Nguồn kiến thức thường là tiếng Anh. Đọc để hiểu ý, rồi viết lại từ đầu bằng tiếng Việt.
| Văn dịch (tránh) | Tiếng Việt tự nhiên |
|---|---|
| khuếch đại hỗn loạn | làm mọi thứ rối hơn |
| gia cố từng lớp | làm chắc dần từng phần |
| hợp đồng dữ liệu | quy định rõ dữ liệu vào và ra |
| ranh giới tool rõ ràng | mỗi tool làm đúng một việc |
| bài toán chọn lọc | chuyện chọn lọc |
| thể hiện tư duy production | cho thấy bạn biết đưa sản phẩm lên production |

## 5. Câu phải trọn vẹn
- Mỗi tiêu đề, mỗi câu đọc riêng vẫn phải hiểu. Không viết kiểu điện tín: "dùng khi nào, và thứ ba".
- Không kết câu bằng mũi tên lửng "→". Không dùng "=", "≠", ">", "vs" thay cho chữ trong tiêu đề các slide giữa, trừ khi đó là code.
  Riêng hook (slide 1) được dùng "=" cho kiểu câu "nguyên nhân = cái giá" (ví dụ "Học sai thứ tự = mất 6 tháng").
- Tiêu đề slide 1 (hook) phải nói rõ **chủ đề là gì**. Người lướt qua chỉ đọc mỗi câu này cũng phải biết bài nói về cái gì.
  - Kém: "'Nhớ ít, nhớ nhiều'? Trượt ngay"
  - Tốt: "Vì sao AI *quên lời bạn dặn*?"
- Tiêu đề và nội dung của cùng một slide không được lặp lại nhau. Subtitle, CTA và caption cũng không lặp nguyên văn nhau.
- Dấu *…* để tô màu 1–3 từ quan trọng nhất, mỗi tiêu đề một chỗ.
- Hook ≤ 8 từ, đếm theo âm tiết tiếng Việt.
- **Hook tốt nhất hiện nay (theo số liệu kênh): nêu cái giá phải trả hoặc lời hứa cụ thể, có con số.**
  - "Học AI Agent sai thứ tự = mất 6 tháng" (7.000 lượt xem, 30 share)
  - "Bạn không cần 10 công cụ để bắt đầu" (9.600 lượt xem)
  - Hook dạng ẩn dụ hoặc câu hỏi mơ hồ ("AI ăn chữ theo lát?") chỉ được khoảng 900 lượt.
- **Hook không mở kiểu sách giáo khoa** ("X là gì?", "X giúp Y thế nào?", "X dùng để làm gì?"). Nên mở bằng một tình huống,
  một nỗi đau, một điều bất ngờ hoặc một hiểu lầm phổ biến, mà vẫn nêu tên chủ đề.
  - Kém: "Re-ranking giúp RAG chính xác hơn thế nào?"
  - Tốt: "Re-ranking: lọc 50 đoạn *còn 5 đoạn trúng*"
  - Kém: "Dense, sparse hay hybrid search?"
  - Tốt: "Vì sao vector search *hay trượt mã lỗi*?"
- Khuôn hook "Thuật ngữ: ẩn dụ" (ví dụ "ReAct: AI phá án như thám tử") dùng tối đa khoảng 1/4 số bài trong một series.

## 6. Tránh rập khuôn
- Không dùng lại một cụm cố định cho mọi bài ("Trượt hay đậu?", "Câu chốt ăn điểm", "Follow để xem phần sau").
  Mỗi bài tự đặt kicker và tiêu đề hợp với nội dung của nó.
- Cùng một kicker hoặc câu mở đầu ("💡 Nếu đi phỏng vấn", "Cách làm chắc hơn", "💥 Chuyện gì xảy ra?") dùng tối đa khoảng 3 lần trong một series.
- Bài mẫu chỉ dùng để học **cấu trúc**, không chép câu chữ.
- Câu mẫu trả lời phỏng vấn dùng thuật ngữ thật ("context phình to"), không mang ẩn dụ của bài vào ("hồ sơ phình to").
- Trước khi viết bài mới, kiểm tra xem chủ đề đã có bài nào trong specs/ chưa. Nếu trùng thì phải chọn góc nhìn khác hẳn.

## 6b. Bài phải có thịt (bắt buộc)
- **Một ví dụ cụ thể làm theo được ngay**: prompt mẫu, ô chat giả (template `chat`), lệnh hoặc dòng code, chỗ bấm trong app.
  Câu kiểu "dành sẵn một ngăn cho lời dặn" là chưa đủ, phải nói rõ làm ở đâu, gõ gì.
- **Một slide cao trào**: con số bất ngờ (template `bignum`), một hiểu lầm bị lật lại, hoặc cảnh "cùng một thứ, chỗ này hay, chỗ kia hỏng".
- **Một ẩn dụ duy nhất** cho cả bài, đi đến cùng. Không chồng bể cá lên hộp cơm.
- Không theo khung cố định. Slide "💡 Nếu đi phỏng vấn" chỉ dùng ở series phỏng vấn.
- Spec mới đặt `"layout": "center"` để nội dung nằm giữa slide. Các mục ngang hàng trong framework thì đặt `"parallel": true`.

## 6c. Điều số liệu kênh đang cho thấy (cập nhật 26/10/2026, mới 9 bài, cần xem lại hằng tuần)
- Chủ đề **lộ trình, nghề nghiệp, cách học** (ai muốn học AI cũng thấy liên quan) hơn hẳn chủ đề kỹ thuật hẹp:
  series lộ trình trung bình khoảng 4.700 lượt xem, các series kỹ thuật vài trăm đến 1.000.
  Chủ đề kỹ thuật vẫn làm, nhưng nên gắn với hệ quả người mới quan tâm (mất thời gian, trượt phỏng vấn, tốn tiền).
- **Dạng danh sách có số bước, 8–10 slide** giữ người xem lâu nhất và được share nhiều nhất (đáng lưu để làm theo).
- Lượt xem cao mà tỉ lệ thích dưới 1% nghĩa là hook kéo được người nhưng nội dung không hợp người xem rộng:
  bớt liệt kê tên công nghệ, thêm giải thích và ví dụ.
- Chủ đề mới, đúng lúc (tin trong tuần) tăng nhanh trong vài giờ đầu.

## 7. Caption
- 2–3 câu tự nhiên, ≤ 300 ký tự, tối đa 2 emoji.
- Câu đầu có **một** từ khoá chính người Việt hay gõ tìm (ví dụ "context window là gì"). Không nhồi nhiều thuật ngữ vào một câu.
- Câu hỏi cuối hỏi cụ thể, trả lời được bằng một từ, một con số hoặc một ví dụ. Không đính kèm đáp án kiểu "Có/Chưa", "A/B",
  và tránh đuôi chung chung như "Kể mình nghe nhé", "Để lại ở phần bình luận nhé".
- Không bắt đầu bằng "Bài này chỉ…" hay "Mình chỉ…" (dễ đọc thành "only"). Đổi luân phiên cách mở: vào thẳng tình huống, đặt câu hỏi,
  "Cùng xem…", "Gợi ý…", "Mình giải thích…".
- 4–5 hashtag viết liền không dấu, có #HocAI.

## 7b. Khẳng định chừng mực và chính tả
- Không dùng "giảm hẳn", "luôn luôn", "không bao giờ", "100%" cho kết quả kỹ thuật, trừ khi có nguồn. Viết "ít hơn", "thường", "hiếm khi".
- Con số ước lượng cho một tình huống ("mất 6 tháng", "lọc 50 đoạn còn 5") được dùng nếu hợp lý với người làm nghề.
  Số liệu nghiên cứu, benchmark, giá, ngày phát hành thì phải có nguồn và đánh dấu cần kiểm chứng.
- Chính tả thống nhất: "tỉ lệ", "xóa", "hóa" (dấu đặt theo kiểu cũ: hóa, xóa, hòa, thủy).
- Nhóm B bổ sung (phải giải thích lần đầu): top-k, trace, cross-encoder, tenant, metadata, overlap, hybrid search, BM25,
  allowlist, sandbox, vector search.

## 8. Tự kiểm tra trước khi nộp
Đọc to từng slide. Nếu một người Việt không làm IT nghe thấy lạ tai, hoặc phải đọc lại hai lần mới hiểu, thì viết lại.
