@echo off
rem Chạy mỗi sáng bởi Task Scheduler: duyệt reaction, gửi bài vào hộp nháp TikTok, kéo số liệu, sao lưu lên GitHub.
cd /d "%~dp0"
call "%~dp0env.cmd"
echo ===== %date% %time% >> logs\daily.log
%PY% tiktok_post.py discord-poll >> logs\daily.log 2>&1
%PY% tiktok_post.py schedule --discord --if-monday >> logs\daily.log 2>&1
%PY% tiktok_post.py send-next --count 5 --yes >> logs\daily.log 2>&1
%PY% tiktok_post.py stats --daily >> logs\daily.log 2>&1
%PY% tiktok_post.py heartbeat daily >> logs\daily.log 2>&1
git add -A >> logs\daily.log 2>&1
git commit -q -m "Tu dong sao luu %date%" >> logs\daily.log 2>&1
git push -q >> logs\daily.log 2>&1
