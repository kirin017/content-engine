@echo off
rem Gọi từ run_research.cmd: viết lại các bài sắp gửi theo cấu trúc mới, bài nào hỏng thì tự trả về bản cũ.
cd /d "%~dp0"
call "%~dp0env.cmd"
echo ===== %date% %time% >> logs\rewrite.log
%PY% tiktok_post.py rewrite-begin --count 5 >> logs\rewrite.log 2>&1
type agents\rewrite_daily.md | "%CLAUDEEXE%" -p --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep,Bash(python -I -X utf8 render_slides.py:*)" >> logs\rewrite.log 2>&1
%PY% tiktok_post.py rewrite-finish >> logs\rewrite.log 2>&1
