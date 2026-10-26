Nguồn kiến thức tham khảo: Lamhot Siagian, Complete Roadmap to Become an Agentic AI Engineer (2026).

# Series 1: Lộ trình Agentic AI 2026

Kênh: "Agentic AI cho người Việt, mỗi ngày 60 giây"
Số bài: 8 (4 carousel, 3 video, 1 infographic)

---

## Bài 1: Muốn làm AI Agent Engineer năm 2026? Học đúng 9 bước theo thứ tự này

**Định dạng:** Carousel 10 slide

**Slide 1 (Hook)**
- **Tiêu đề lớn:** Học AI Agent sai thứ tự = mất 6 tháng
- **Nội dung:** Đừng bắt đầu từ framework hot nhất. Nền trước, framework sau, production cuối cùng. Đây là 9 bước theo đúng thứ tự. Lướt hết nhé.
- **Gợi ý hình ảnh/icon:** Cầu thang 9 bậc, một bạn trẻ đứng ở bậc đầu, số "9" thật to.

**Slide 2 (Bước 1)**
- **Tiêu đề lớn:** Bước 1: Python cho chắc
- **Nội dung:** Type hints, gọi API, async, cách tổ chức project, viết test. Agent chỉ là code Python. Nền yếu thì agent cũng yếu.
- **Gợi ý hình ảnh/icon:** Logo Python, khung code ngắn có `async def`.

**Slide 3 (Bước 2)**
- **Tiêu đề lớn:** Bước 2: Hiểu LLM hoạt động thế nào
- **Nội dung:** Token là gì, ngân sách context ra sao, viết prompt thế nào, tool calling chạy ra sao. Hiểu cái này rồi mới biết agent "nghĩ" gì.
- **Gợi ý hình ảnh/icon:** Bộ não chia thành các ô token nhỏ, thanh "context" đang đầy dần.

**Slide 4 (Bước 3)**
- **Tiêu đề lớn:** Bước 3: Chọn framework, bắt đầu đơn giản
- **Nội dung:** LangChain/LangGraph, CrewAI hay AutoGen đều được. Khởi đầu gọn nhẹ, khi agent ổn định mới "lên đời" sang graph và workflow rõ ràng.
- **Gợi ý hình ảnh/icon:** Ba logo framework xếp ngang, mũi tên đi từ "đơn giản" sang "graph".

**Slide 5 (Bước 4)**
- **Tiêu đề lớn:** Bước 4: Khái niệm nâng cao
- **Nội dung:** Ghép các bước thành pipeline, retry khi lỗi, fallback khi tool hỏng, verify trước khi trả lời. Đây là chỗ demo khác hẳn hệ thống thật.
- **Gợi ý hình ảnh/icon:** Sơ đồ khối có mũi tên vòng lại (retry) và nhánh rẽ (fallback).

**Slide 6 (Bước 5)**
- **Tiêu đề lớn:** Bước 5: Memory, cho agent trí nhớ
- **Nội dung:** Tóm tắt hội thoại, truy xuất bằng vector, và checkpoint để lưu trạng thái. Agent nhớ đúng thứ cần nhớ, không nhồi hết vào prompt.
- **Gợi ý hình ảnh/icon:** Ổ cứng + biểu tượng "save", vài mảnh ghi chú nhỏ.

**Slide 7 (Bước 6)**
- **Tiêu đề lớn:** Bước 6: Tool phải an toàn
- **Nội dung:** Mỗi tool có schema rõ ràng, có "cổng an toàn" trước hành động nguy hiểm, và có log để soi lại. Tool là tay chân của agent.
- **Gợi ý hình ảnh/icon:** Cờ lê + ổ khóa + kính lúp.

**Slide 8 (Bước 7)**
- **Tiêu đề lớn:** Bước 7: RAG cho chuẩn
- **Nội dung:** Chia chunk hợp lý, hybrid retrieval, re-ranking, và đo đạc chất lượng. Lấy sai tài liệu thì agent trả lời sai, dù model xịn cỡ nào.
- **Gợi ý hình ảnh/icon:** Chồng tài liệu, phễu lọc, vài trang được đánh dấu tick.

**Slide 9 (Bước 8)**
- **Tiêu đề lớn:** Bước 8: Agent và multi-agent
- **Nội dung:** ReAct, mô hình supervisor điều phối, giao thức giao tiếp giữa các agent, và luật an toàn. Nhiều agent chỉ đáng khi bạn kiểm soát được chúng.
- **Gợi ý hình ảnh/icon:** Một "quản lý" ở giữa nối dây tới 3 agent nhỏ.

**Slide 10 (Bước 9 + CTA)**
- **Tiêu đề lớn:** Bước 9: Làm project thật. Lưu lại để ôn!
- **Nội dung:** FastAPI + UI + Docker + cloud + CI/CD + evaluation. Có sản phẩm chạy được mới có cái để kể. Lưu lại để ôn, follow để học tiếp từng bước.
- **Gợi ý hình ảnh/icon:** Tên lửa cất cánh, nút "Lưu" và "Follow" nổi bật góc dưới.

**Caption:**
9 bước, đúng thứ tự, không nhảy cóc. Nền Python và LLM trước, framework sau, production sau cùng. Bạn đang ở bước mấy? Comment số bước nhé 👇

**Hashtag:** #AgenticAI #AIEngineer #LoTrinhAI #HocAI #AIchoNguoiViet

---

## Bài 2: Sai lầm số 1: nhảy vào LangChain trước khi biết Python

**Định dạng:** Video nói, 45 giây

**Hook (0–3s)**
- Lời thoại: "Học LangChain trước Python? Đó là cách nhanh nhất để bỏ cuộc."
- Text overlay: **SAI LẦM SỐ 1** ❌
- B-roll: Cận mặt người nói, cắt nhanh sang màn hình đầy lỗi đỏ.

**0:03–0:12**
- Lời thoại: "Rất nhiều bạn mở tutorial, copy code demo, chạy được, thấy mình giỏi. Rồi đổi một dòng là sập hết. Không biết sửa từ đâu."
- Text overlay: "Copy demo ≠ biết làm"
- B-roll: Tay Ctrl+C / Ctrl+V, rồi terminal báo Traceback dài.

**0:12–0:25**
- Lời thoại: "Vì framework chỉ là công cụ, không phải kiến trúc. Kiến trúc là bạn quản lý state thế nào, tool giới hạn ra sao, dữ liệu đi theo schema gì, luật an toàn là gì. Mấy cái đó framework không nghĩ hộ bạn."
- Text overlay: "Framework = công cụ / Kiến trúc = do BẠN thiết kế"
- B-roll: Hộp đồ nghề (framework) đặt cạnh bản vẽ nhà (kiến trúc).

**0:25–0:37**
- Lời thoại: "Bỏ qua nền tảng như schema, xử lý lỗi, đánh giá, thì framework chỉ khuếch đại sự hỗn loạn. Nên học Python cho chắc: type, gọi API, async, cấu trúc project, viết test."
- Text overlay: "Python trước: type • API • async • project • test"
- B-roll: Checklist hiện từng dòng, tick xanh.

**0:37–0:45 (CTA)**
- Lời thoại: "Phỏng vấn mà nói được câu 'Em bắt đầu nhỏ, rồi gia cố từng lớp' là điểm cộng lớn. Follow để xem bước tiếp theo."
- Text overlay: **"Bắt đầu nhỏ, gia cố từng lớp"** + nút Follow
- B-roll: Xếp từng viên gạch lên nhau thành tường.

**Caption:**
Framework không cứu được nền yếu. Học Python cho chắc rồi hẵng đụng LangChain. Bạn từng copy demo rồi "toang" chưa? 😅

**Hashtag:** #LangChain #Python #AgenticAI #AIEngineer #HocLapTrinh

---

## Bài 3: 4 bước học mà interviewer muốn nghe: đọc, viết lại, làm project, ghi lại lỗi

**Định dạng:** Carousel 7 slide

**Slide 1 (Hook)**
- **Tiêu đề lớn:** Học kiểu này, phỏng vấn tự có chuyện kể
- **Nội dung:** Đọc tài liệu thôi là chưa đủ. Có 4 bước luyện tập mà interviewer rất thích nghe. Bước 4 là thứ ít ai làm nhất.
- **Gợi ý hình ảnh/icon:** Số "4" lớn, biểu tượng micro phỏng vấn.

**Slide 2 (Bước 1)**
- **Tiêu đề lớn:** 1. Đọc câu hỏi theo từng chủ đề
- **Nội dung:** Mỗi chủ đề (Python, LLM, RAG, Memory...) đọc kỹ các câu hỏi phỏng vấn hay gặp. Biết người ta sẽ hỏi gì trước khi học sâu.
- **Gợi ý hình ảnh/icon:** Cuốn sách mở, các tab chủ đề màu khác nhau.

**Slide 3 (Bước 2)**
- **Tiêu đề lớn:** 2. Viết lại bằng lời của bạn
- **Nội dung:** Không học thuộc câu trả lời mẫu. Tự viết lại theo cách bạn hiểu. Viết không ra nghĩa là chưa hiểu, quay lại đọc tiếp.
- **Gợi ý hình ảnh/icon:** Cây bút + sổ tay, dấu gạch bỏ chữ "học thuộc".

**Slide 4 (Bước 3)**
- **Tiêu đề lớn:** 3. Mỗi chủ đề ít nhất 1 project nhỏ
- **Nội dung:** Học RAG thì build một app hỏi đáp tài liệu nhỏ. Học tool thì viết một tool có schema. Nhỏ thôi, nhưng chạy được thật.
- **Gợi ý hình ảnh/icon:** Lưới các ô project nhỏ, mỗi ô một icon.

**Slide 5 (Bước 4)**
- **Tiêu đề lớn:** 4. Ghi lại lỗi và cách sửa
- **Nội dung:** Lỗi gì, vì sao, sửa thế nào, học được gì. Đây chính là thứ interviewer muốn nghe, không phải định nghĩa trong sách.
- **Gợi ý hình ảnh/icon:** Sổ "Bug Diary", con bọ bị khoanh đỏ, mũi tên tới dấu tick.

**Slide 6 (Vì sao)**
- **Tiêu đề lớn:** Vì sao bước 4 ăn điểm?
- **Nội dung:** Ai cũng nói được "RAG là gì". Ít ai kể được "Em từng gặp lỗi này, em sửa thế này". Câu chuyện thật chứng minh bạn đã làm thật.
- **Gợi ý hình ảnh/icon:** Hai bong bóng thoại: một nhạt (định nghĩa), một nổi bật (câu chuyện lỗi).

**Slide 7 (CTA)**
- **Tiêu đề lớn:** Lưu lại để ôn
- **Nội dung:** Đọc → Viết lại → Làm project → Ghi lỗi. Lặp lại cho mỗi chủ đề. Follow để học tiếp cách kể lỗi trong phỏng vấn.
- **Gợi ý hình ảnh/icon:** Vòng tròn 4 bước nối nhau, nút Lưu + Follow.

**Caption:**
Interviewer không chấm bạn thuộc bao nhiêu định nghĩa. Họ muốn nghe bạn đã làm gì và đã sửa lỗi gì. Bắt đầu cuốn "nhật ký lỗi" từ hôm nay nhé 📒

**Hashtag:** #PhongVanAI #AIEngineer #AgenticAI #HocAI #ChuyenNganhIT

---

## Bài 4: Mang 2–3 project nhỏ đi phỏng vấn còn hơn 1 project to dở dang

**Định dạng:** Video nói, khoảng 50 giây

**Hook (0–3s)**
- Lời thoại: "Project to mà dở dang? Đi phỏng vấn gần như không có giá trị."
- Text overlay: **1 project to dở dang < 2–3 project nhỏ xong**
- B-roll: Công trình xây dở bỏ hoang, cắt sang ba ngôi nhà nhỏ hoàn chỉnh.

**0:03–0:13**
- Lời thoại: "Nhiều bạn ôm một ý tưởng siêu to: hệ thống multi-agent làm đủ thứ. Ba tháng sau vẫn chưa chạy được. Lên phỏng vấn chỉ kể được ý tưởng."
- Text overlay: "Ý tưởng không phải portfolio"
- B-roll: Bảng trắng đầy sơ đồ rối, lịch lật qua 3 tháng.

**0:13–0:30**
- Lời thoại: "Lời khuyên là mang 2 đến 3 project cụ thể, nhỏ cũng được. Nhưng cộng lại phải thể hiện được bốn thứ: agent biết dùng tool, có RAG, có evaluation để đo chất lượng, và có tư duy production."
- Text overlay: "✔ Tool use ✔ RAG ✔ Evaluation ✔ Production thinking"
- B-roll: Màn hình GitHub với 3 repo gọn gàng, từng badge hiện lên.

**0:30–0:42**
- Lời thoại: "Ví dụ: một agent gọi API thời tiết có schema chặt. Một app hỏi đáp tài liệu có trích nguồn. Và bọc một cái bằng FastAPI, Docker, kèm bộ test nhỏ. Vậy là đủ để nói chuyện nghiêm túc."
- Text overlay: "Project 1: Tool • Project 2: RAG • Project 3: API + Docker + Eval"
- B-roll: Ba thẻ project lật lần lượt.

**0:42–0:50 (CTA)**
- Lời thoại: "Và chuẩn bị sẵn một lỗi bạn từng debug trong các project đó. Video sau mình chỉ cách kể. Follow nhé."
- Text overlay: **"Xong > To"** + Follow để xem cách kể lỗi
- B-roll: Dấu tick lớn đóng dấu lên màn hình.

**Caption:**
Nhỏ mà xong vẫn hơn to mà dở. 2–3 project chứng minh tool use, RAG, evaluation và production thinking là đủ để vào vòng nói chuyện thật. Bạn đang làm project gì? 👇

**Hashtag:** #PortfolioAI #AIEngineer #AgenticAI #PhongVanIT #HocAI

---

## Bài 5: Câu hỏi khó nhất: "Kể một lỗi bạn từng debug". Trả lời thế này

**Định dạng:** Video có kịch bản, khoảng 60 giây

**Hook (0–3s)**
- Lời thoại: "'Kể một lỗi bạn từng debug.' Câu này loại rất nhiều ứng viên."
- Text overlay: **CÂU HỎI KHÓ NHẤT** 😰
- B-roll: Cảnh phỏng vấn, interviewer nhướng mày, ứng viên im lặng.

**0:03–0:12**
- Lời thoại: "Lỗi hay gặp với agent thường rơi vào ba loại: retrieval lấy tài liệu nhiễu, tool bị timeout, hoặc model trả output không parse được theo schema. Chọn một cái bạn thật sự gặp."
- Text overlay: "Retrieval noise • Tool timeout • Lỗi parse schema"
- B-roll: Ba thẻ lỗi bay vào màn hình.

**0:12–0:20**
- Lời thoại: "Kể theo STAR: Bối cảnh, Nhiệm vụ, Hành động, Kết quả. Phần Hành động phải dài nhất và cụ thể nhất."
- Text overlay: "S – Situation • T – Task • A – Action • R – Result"
- B-roll: Chữ STAR hiện từng chữ cái, chữ A to nhất.

**0:20–0:52 (Câu trả lời mẫu, đọc như đang phỏng vấn)**
- Lời thoại:
  - **S:** "Em làm một chatbot hỏi đáp tài liệu nội bộ dùng RAG. Người dùng phản ánh có câu trả lời lạc đề, có lúc bịa nguồn."
  - **T:** "Em cần tìm nguyên nhân và làm câu trả lời bám đúng tài liệu."
  - **A:** "Em bật trace, xem lại prompt, các chunk lấy về và output. Thấy lỗi nằm ở retrieval: top-k để quá cao, nhiều chunk không liên quan lọt vào context. Em giảm top-k, thêm re-ranking, lọc theo metadata nguồn. Em thêm điều kiện: không có bằng chứng phù hợp thì agent nói không biết hoặc hỏi lại. Và bắt model trích ID của chunk để kiểm tra nguồn."
  - **R:** "Em chạy lại trên bộ 50 câu hỏi chuẩn: câu trả lời lạc đề giảm từ khoảng 30% xuống dưới 10%, không còn trích nguồn sai. Bài học: lỗi RAG phải soi từ retrieval trước, đừng vội đổ cho prompt."
- Text overlay (chạy theo lời): "Trace → tìm lỗi ở retrieval → giảm top-k + re-rank + lọc metadata → 'không có bằng chứng thì không trả lời' → bắt trích nguồn → đo lại bằng golden set"
- B-roll: Màn hình trace log, danh sách chunk bị gạch bỏ, biểu đồ cột trước/sau: 30% → dưới 10% (ghi chú nhỏ "số liệu minh hoạ").

**0:52–1:00 (CTA)**
- Lời thoại: "Gặp tool timeout thì kể: phân loại lỗi, retry có backoff, giới hạn số lần retry. Gặp lỗi parse schema thì kể: validate, cho model sửa, không hợp lệ thì không thực thi. Lưu lại để luyện nhé."
- Text overlay: **"Lưu lại để luyện trả lời"** + Follow
- B-roll: Người nói giơ ngón cái, nút Lưu nhấp nháy.

**Câu trả lời mẫu dạng chữ (đính kèm để người xem tham khảo, ví dụ retrieval noise):**

> **S (Bối cảnh):** Em xây chatbot hỏi đáp tài liệu nội bộ bằng RAG. Một số câu trả lời bị lạc đề và có lúc dẫn nguồn không đúng.
>
> **T (Nhiệm vụ):** Tìm nguyên nhân gốc và làm cho câu trả lời bám sát tài liệu.
>
> **A (Hành động):** Em dùng trace để xem prompt, các chunk được truy xuất và output của từng lần chạy, rồi cố định temperature để tái hiện lỗi. Em khoanh vùng: lỗi nằm ở retrieval chứ không phải prompt, vì top-k quá cao làm nhiều đoạn không liên quan lọt vào context. Em giảm top-k, thêm bước re-ranking, lọc theo metadata (nguồn, ngày). Em thêm điều kiện "không có bằng chứng liên quan thì từ chối trả lời hoặc hỏi lại", và yêu cầu model trích ID chunk để tự động kiểm tra nguồn.
>
> **R (Kết quả):** Chạy lại trên golden set 50 câu hỏi, tỷ lệ câu trả lời lạc đề giảm từ khoảng 30% xuống dưới 10%, và không còn trích dẫn nguồn sai. Độ trễ tăng khoảng 300ms do thêm bước re-ranking, đổi lại hoàn toàn đáng. (Số liệu minh hoạ.) Bài học: khi RAG trả lời sai, kiểm tra retrieval trước rồi mới sửa prompt.

**Biến thể ngắn cho 2 loại lỗi còn lại:**
- **Tool timeout:** Phân biệt lỗi tạm thời (timeout) với lỗi không nên retry (tham số sai). Đặt timeout cho mỗi lần gọi, retry với exponential backoff, giới hạn số lần retry, thiết kế tool idempotent để retry không tạo hành động trùng. Hết lượt retry thì fallback hoặc báo người dùng một cách lịch sự. Log mọi lần thử.
- **Lỗi parse schema:** Validate output bằng Pydantic. Parse lỗi thì chuyển sang bước repair để model sửa lại. Vẫn không hợp lệ thì "fail-closed": không thực thi hành động nào.

**Caption:**
Câu hỏi "kể một lỗi bạn từng debug" không đáng sợ nếu bạn có một câu chuyện thật và kể theo STAR. Số liệu trong video là ví dụ minh hoạ: khi đi phỏng vấn, hãy dùng con số từ project của chính bạn. Lưu lại để luyện 💪

**Hashtag:** #PhongVanAI #STAR #RAG #AgenticAI #AIEngineer

---

## Bài 6: Stack tối thiểu để bắt đầu: Python + FastAPI + 1 agent + vài tool

**Định dạng:** Carousel 8 slide

**Slide 1 (Hook)**
- **Tiêu đề lớn:** Bạn không cần 10 công cụ để bắt đầu
- **Nội dung:** Prototype agent đầu tiên chỉ cần vài thứ thôi. Càng ít bộ phận chuyển động, càng dễ hiểu và dễ sửa.
- **Gợi ý hình ảnh/icon:** Một đống logo công cụ bị gạch, bên cạnh hộp nhỏ gọn gàng.

**Slide 2**
- **Tiêu đề lớn:** 1. Python + FastAPI
- **Nội dung:** Viết agent bằng Python, đặt nó sau một API bằng FastAPI. Có endpoint là gọi được từ bất cứ đâu.
- **Gợi ý hình ảnh/icon:** Logo Python nối mũi tên tới logo FastAPI.

**Slide 3**
- **Tiêu đề lớn:** 2. Một vòng lặp agent duy nhất
- **Nội dung:** Một agent: nhận yêu cầu, quyết định, gọi tool, trả lời. Chưa cần multi-agent. Một vòng lặp chạy ổn đã là thành công.
- **Gợi ý hình ảnh/icon:** Vòng tròn 4 mũi tên: nhận → nghĩ → làm → trả lời.

**Slide 4**
- **Tiêu đề lớn:** 3. Vài tool, schema thật chặt
- **Nội dung:** Chỉ 2–3 tool. Mỗi tool có input schema rõ ràng, sai kiểu là chặn ngay. Ít tool nhưng đáng tin.
- **Gợi ý hình ảnh/icon:** Ba cờ lê, mỗi cái gắn nhãn "schema".

**Slide 5**
- **Tiêu đề lớn:** 4. Vector store, hoặc in-memory cũng được
- **Nội dung:** Cần RAG thì dùng một vector store đơn giản. Dữ liệu ít thì lưu trong bộ nhớ là đủ. Chưa cần hạ tầng phức tạp.
- **Gợi ý hình ảnh/icon:** Hộp database nhỏ, bên cạnh thanh RAM.

**Slide 6**
- **Tiêu đề lớn:** 5. Tracing và logging cơ bản
- **Nội dung:** Ghi lại prompt, tool call, input/output. Agent làm sai thì bạn có dấu vết để soi, không phải đoán mò.
- **Gợi ý hình ảnh/icon:** Kính lúp trên dòng log.

**Slide 7**
- **Tiêu đề lớn:** Ổn định rồi mới nâng cấp
- **Nội dung:** Khi hành vi đã ổn: chuyển sang graph rõ ràng với LangGraph, thêm UI bằng Streamlit, và xây bộ evaluation. Đừng làm ngược lại.
- **Gợi ý hình ảnh/icon:** Mũi tên đi lên với 3 nấc: LangGraph, Streamlit, Eval.

**Slide 8 (CTA)**
- **Tiêu đề lớn:** Lưu lại để dựng thử cuối tuần
- **Nội dung:** Python + FastAPI + 1 agent + vài tool + vector store + log. Bắt đầu nhỏ. Follow để học tiếp cách đưa nó lên production.
- **Gợi ý hình ảnh/icon:** Hộp đồ nghề đóng nắp, nút Lưu + Follow.

**Caption:**
Stack tối thiểu cho prototype agent: Python, FastAPI, một vòng lặp agent, vài tool có schema chặt, vector store đơn giản và log. Ổn rồi mới lên LangGraph, Streamlit, eval. Ít mà chắc 🧰

**Hashtag:** #FastAPI #Python #AIAgent #AgenticAI #HocAI

---

## Bài 7: Từ notebook demo lên production: 5 bước, không phải viết lại từ đầu

**Định dạng:** Carousel 8 slide

**Slide 1 (Hook)**
- **Tiêu đề lớn:** Notebook chạy ngon, lên production thì sập?
- **Nội dung:** Đừng đập đi viết lại. Đi từng bước một, demo của bạn có thể thành sản phẩm thật. 5 bước đây.
- **Gợi ý hình ảnh/icon:** Icon Jupyter notebook biến dần thành icon máy chủ.

**Slide 2 (Bước 1)**
- **Tiêu đề lớn:** 1. Tách code ra package, thêm config
- **Nội dung:** Đưa code từ notebook vào package có cấu trúc. Tách cấu hình (key, model, URL) ra khỏi code để chạy được ở local, dev, prod.
- **Gợi ý hình ảnh/icon:** Các ô code rời rạc xếp gọn vào thư mục; file `.env`.

**Slide 3 (Bước 2)**
- **Tiêu đề lớn:** 2. Đặt agent sau một API
- **Nội dung:** Bọc agent bằng một API (ví dụ FastAPI). Từ đây frontend, hệ thống khác hay người test đều gọi được.
- **Gợi ý hình ảnh/icon:** Agent nằm sau cánh cửa có chữ "API".

**Slide 4 (Bước 3)**
- **Tiêu đề lớn:** 3. Schema, xử lý lỗi, retry, rate limit
- **Nội dung:** Input/output có kiểu rõ ràng. Lỗi được bắt và trả về có cấu trúc. Retry có giới hạn. Rate limit để không bị quá tải hay cháy tiền.
- **Gợi ý hình ảnh/icon:** Khiên bảo vệ với 4 biểu tượng nhỏ.

**Slide 5 (Bước 4)**
- **Tiêu đề lớn:** 4. Đo chất lượng bằng golden dataset
- **Nội dung:** Tạo một bộ câu hỏi chuẩn nhỏ có đáp án mong đợi. Mỗi lần sửa code hay đổi prompt, chạy lại để biết tốt lên hay tệ đi.
- **Gợi ý hình ảnh/icon:** Bảng điểm với vài dòng tick xanh/đỏ, ngôi sao vàng.

**Slide 6 (Bước 5)**
- **Tiêu đề lớn:** 5. Đóng container, deploy, giám sát
- **Nội dung:** Đóng gói bằng Docker, deploy lên cloud, bật monitoring. Có chuyện là biết ngay, không đợi người dùng báo.
- **Gợi ý hình ảnh/icon:** Container Docker, đám mây, màn hình dashboard.

**Slide 7 (Vì sao)**
- **Tiêu đề lớn:** Đi từng bước để tránh "viết lại toàn bộ"
- **Nội dung:** Mỗi bước thêm một lớp, code cũ vẫn dùng được. Viết lại từ đầu thường tốn gấp đôi thời gian và dễ thất bại.
- **Gợi ý hình ảnh/icon:** Tòa nhà xây thêm từng tầng, không phải đập đi.

**Slide 8 (CTA)**
- **Tiêu đề lớn:** Lưu lại cho project tiếp theo
- **Nội dung:** Package + config → API → schema/lỗi/retry/rate limit → golden dataset → Docker + deploy + monitoring. Follow để học tiếp.
- **Gợi ý hình ảnh/icon:** Thanh tiến trình 5 chặng, nút Lưu + Follow.

**Caption:**
Demo trong notebook không phải là vô dụng. Nó là điểm xuất phát. Thêm từng lớp: package, API, schema, eval, deploy. Không cần đập đi xây lại 🏗️

**Hashtag:** #MLOps #Production #AgenticAI #AIEngineer #Docker

---

## Bài 8: Checklist in ra dán tường: 9 chặng đường Agentic AI

**Định dạng:** 1 ảnh infographic (khổ dọc 1080x1350 hoặc A4 dọc để in)

### Mô tả bố cục
- **Nền:** tối (xanh navy đậm), chữ trắng; màu nhấn xanh ngọc cho số thứ tự và ô tick.
- **Phần đầu (khoảng 15% chiều cao):** tiêu đề lớn căn giữa, phụ đề nhỏ bên dưới.
- **Phần thân (khoảng 70%):** một "con đường" uốn lượn từ trên xuống dưới với 9 trạm (chặng). Mỗi trạm gồm: vòng tròn đánh số, ô checkbox trống bên trái để người xem tự tick, tên chặng in đậm, một dòng mô tả ngắn, và một icon nhỏ bên phải. Chặng 1–2 tô màu "Nền tảng", 3–4 "Framework", 5–8 "Xây agent", 9 "Ra sản phẩm" (4 nhóm màu nhạt khác nhau, có chú thích nhỏ ở mép).
- **Phần cuối (khoảng 15%):** ô "Mẹo phỏng vấn" có viền nổi bật, dưới cùng là dòng tên kênh và dòng nguồn tham khảo cỡ chữ nhỏ.
- Chừa lề an toàn ít nhất 64px mỗi cạnh để in không bị cắt chữ.

### Toàn bộ chữ trên ảnh

**Tiêu đề:** 9 CHẶNG ĐƯỜNG AGENTIC AI 2026
**Phụ đề:** Học đúng thứ tự. Tick từng ô khi xong.

**Chú thích nhóm màu:** Nền tảng • Framework • Xây agent • Ra sản phẩm

☐ **1. Python nền tảng**
Type, gọi API, async, cấu trúc project, viết test

☐ **2. Hiểu LLM**
Token, ngân sách context, prompt, tool calling

☐ **3. Chọn framework**
Bắt đầu đơn giản, ổn định rồi mới lên graph/workflow

☐ **4. Khái niệm nâng cao**
Ghép pipeline, retry, fallback, kiểm chứng kết quả

☐ **5. Memory**
Tóm tắt + truy xuất vector + checkpoint

☐ **6. Tools**
Schema rõ ràng, cổng an toàn, quan sát được (log/trace)

☐ **7. RAG**
Chunking, hybrid retrieval, re-ranking, đánh giá

☐ **8. Agents**
ReAct, supervisor, giao thức giao tiếp, an toàn

☐ **9. Project thật**
FastAPI + UI + Docker + cloud + CI/CD + evaluation

**Ô "Mẹo phỏng vấn":**
Mang 2–3 project (nhỏ cũng được) thể hiện: tool use, RAG, evaluation, tư duy production.
Chuẩn bị kể 1 lỗi bạn từng debug: retrieval nhiễu, tool timeout hoặc lỗi parse schema, và cách bạn sửa.

**Chân trang:** Agentic AI cho người Việt, mỗi ngày 60 giây
**Dòng nguồn (chữ nhỏ):** Tham khảo: Lamhot Siagian, Complete Roadmap to Become an Agentic AI Engineer (2026)

**Caption:**
Lưu ảnh này, in ra, dán cạnh bàn học. Xong chặng nào tick chặng đó. 9 chặng, đúng thứ tự, không nhảy cóc. Bạn đang ở chặng mấy? 📌

**Hashtag:** #ChecklistAI #AgenticAI #LoTrinhAI #AIEngineer #AIchoNguoiViet
