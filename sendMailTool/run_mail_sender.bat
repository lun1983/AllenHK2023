@echo off
cd /d "%~dp0"
MailSender.exe %*
if errorlevel 1 (
    echo.
    echo Email sending failed. Check config.json and your network connection.
)
echo.
pause
