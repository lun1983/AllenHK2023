@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python 3 is required. Install it from https://www.python.org/downloads/windows/
        exit /b 1
    )
    set "PYTHON_CMD=python"
) else (
    set "PYTHON_CMD=py -3"
)

%PYTHON_CMD% -m venv .venv-build
if errorlevel 1 goto :failed

call .venv-build\Scripts\activate.bat
if errorlevel 1 goto :failed

python -m pip install --upgrade pyinstaller
if errorlevel 1 goto :failed

python -m PyInstaller --noconfirm --clean --onefile --console --name MailSender --distpath dist --workpath build mail_sender.py
if errorlevel 1 goto :failed

if not exist "dist\config.json" copy /Y "config.example.json" "dist\config.json" >nul
if errorlevel 1 goto :failed
copy /Y "README.md" "dist\README.md" >nul
if errorlevel 1 goto :failed
copy /Y "run_mail_sender.bat" "dist\Run-MailSender.bat" >nul
if errorlevel 1 goto :failed

echo.
echo Windows package created in "%CD%\dist".
echo Edit dist\config.json before sending email.
exit /b 0

:failed
echo.
echo Windows packaging failed. See the error above.
exit /b 1
