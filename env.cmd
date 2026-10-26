@echo off
rem Đường dẫn Python và Claude Code dùng chung cho các run_*.cmd. Sửa nếu Task Scheduler không thấy lệnh trong PATH.
if not defined PYEXE set PYEXE=python
if not defined CLAUDEEXE set CLAUDEEXE=claude
set PY="%PYEXE%" -I -X utf8
if not exist logs mkdir logs
