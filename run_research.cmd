@echo off
rem Chạy mỗi sáng bởi Task Scheduler: agent research tạo tối đa 2 bài nháp, gửi preview lên Discord để duyệt.
cd /d "%~dp0"
call "%~dp0env.cmd"
echo ===== %date% %time% >> logs\research.log
type agents\research_daily.md | "%CLAUDEEXE%" -p --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep,WebSearch,WebFetch,Agent,Bash(python -I -X utf8 render_slides.py:*),Bash(python -I -X utf8 tiktok_post.py:*)" >> logs\research.log 2>&1
if errorlevel 1 %PY% tiktok_post.py discord-msg "Research hom nay bi loi" "Xem logs\research.log" --error
call "%~dp0run_rewrite.cmd"
%PY% tiktok_post.py heartbeat research >> logs\research.log 2>&1
git add -A >> logs\research.log 2>&1
git commit -q -m "Research %date%" >> logs\research.log 2>&1
git push -q >> logs\research.log 2>&1
