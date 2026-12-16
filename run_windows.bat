@echo off
cd /d "%~dp0"
py hk_sub_styler.py
if errorlevel 1 (
  echo.
  echo If Python or Tkinter is missing, install Python 3 from python.org.
  pause
)
