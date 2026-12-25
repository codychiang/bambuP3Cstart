@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe call setup.bat || exit /b 1
.venv\Scripts\python.exe tools\make_icon.py || exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name P3CGuide --icon "%~dp0assets\app.ico" --version-file "%~dp0assets\version.txt" --add-data "%~dp0web;web" --add-data "%~dp0data;data" --specpath build app.py
