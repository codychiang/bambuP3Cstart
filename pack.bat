@echo off
cd /d "%~dp0"
if not exist P3CPacker.exe (
  echo P3CPacker.exe not found. Building it first, please wait...
  if not exist .venv\Scripts\python.exe call setup.bat || goto :fail
  if not exist assets\packer.ico .venv\Scripts\python.exe tools\make_icon.py || goto :fail
  call tools\build_packer.bat || goto :fail
)
start "" "%~dp0P3CPacker.exe"
exit /b 0
:fail
echo Failed to build P3CPacker.exe.
pause
exit /b 1
