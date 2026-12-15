@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -X utf8 run.py
) else (
  "E:\Thesis Work\XGBoost_Baseline\.venv\Scripts\python.exe" -X utf8 run.py
)
pause
