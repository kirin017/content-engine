@echo off
rem Chạy mỗi 30 phút: duyệt/bỏ bài nháp theo reaction ✅/❌ trên Discord.
cd /d "%~dp0"
call "%~dp0env.cmd"
%PY% tiktok_post.py discord-poll >> logs\poll.log 2>&1
