@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller || goto :fail
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --icon logo.ico --add-data "logo.ico;." --name "TelecomVision AI" run_app.py || goto :fail
echo Done: dist\TelecomVision AI.exe
pause
exit /b
:fail
echo Build failed. Copy the error above.
pause
