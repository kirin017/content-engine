# Nguồn research và cách chấm điểm: kênh Agentic AI cho người Việt

Agent research đọc file này ở Bước 2 và Bước 3 của `agents/research_daily.md`.

## Nhóm nguồn (4 agent con chạy song song)

1. **Tin chính thức** (7 ngày): blog Anthropic, OpenAI, Google DeepMind/Gemini, LangChain/LangGraph, CrewAI, Hugging Face, Microsoft AutoGen.
   Tìm tính năng mới, release, hướng dẫn liên quan đến agent, tool use, RAG, memory, evaluation.
2. **Cộng đồng dev** (7 ngày): vấn đề dev đang bàn nhiều, lỗi hay gặp, công cụ đang nổi. Lấy ít nhất 2 trong 3 nguồn:
   - Hacker News: WebFetch `https://hn.algolia.com/api/v1/search_by_date?query=agent&tags=story&numericFilters=points>30`
     (JSON, có created_at và points; chỉ giữ bài trong 7 ngày).
   - Reddit: WebSearch với `site:reddit.com/r/LocalLLaMA`, `site:reddit.com/r/LangChain`, `site:reddit.com/r/AI_Agents`
     cộng từ khoá (agent, MCP, RAG, eval) và năm hiện tại.
   - GitHub: WebFetch `https://github.com/trending/python?since=weekly`, tìm repo về agent/MCP/RAG.
3. **Nghiên cứu** (7 ngày): arXiv (cs.AI, cs.CL) về agent, RAG, evaluation, multi-agent. Chọn paper giải thích được cho người mới.
4. **Câu hỏi của khán giả Việt** (30 ngày): người Việt đang hỏi gì về AI agent, học AI, phỏng vấn AI engineer,
   dùng ChatGPT/Claude trong công việc. Tìm nỗi đau và câu hỏi, không phải tin tức.
   Nguồn gợi ý: viblo.asia, voz.vn, tinhte.vn, spiderum.com, vnexpress số hoá, genk, ictnews, tiêu đề video YouTube/TikTok tiếng Việt.
   Ví dụ cụm tìm: "học AI agent", "AI agent là gì", "lộ trình AI engineer", "phỏng vấn AI".

## Điểm cộng, điểm trừ khi chọn chủ đề
- Cộng tối đa 3 điểm cho góc **lộ trình, nghề nghiệp, cách học**, hoặc gắn với hệ quả người mới quan tâm
  (mất thời gian, trượt phỏng vấn, tốn tiền).
- Trừ 2 điểm cho chủ đề kỹ thuật hẹp chỉ dân code hiểu.

## Thuật ngữ
Mọi văn bản bằng tiếng Việt. Thuật ngữ kỹ thuật giữ tiếng Anh theo mục 3 của `agents/STYLE.md`.
