@echo off
cd /d "%~dp0.."
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name P3CPacker --icon "%CD%\assets\packer.ico" --add-data "%CD%\assets\packer.ico;assets" --specpath build --workpath build\packer --distpath . packer.py
