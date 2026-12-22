@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Project virtual environment was not found.
    echo Open this folder in a terminal and install the project dependencies first.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$url='http://127.0.0.1:5001'; try { $page=Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1; if ($page.Content.Contains('Profile') -and $page.Content.Contains('Predict a genre')) { Start-Process $url; exit 0 } } catch {}; exit 1"
if not errorlevel 1 exit /b 0

start "Music Genre Classifier server" "%~dp0.venv\Scripts\python.exe" "%~dp0app.py"

powershell -NoProfile -ExecutionPolicy Bypass -Command "$url='http://127.0.0.1:5001'; for ($i=0; $i -lt 40; $i++) { try { $page=Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1; if ($page.Content.Contains('Profile') -and $page.Content.Contains('Predict a genre')) { Start-Process $url; exit 0 } } catch { Start-Sleep -Milliseconds 500 } }; Write-Error 'The updated app did not start. Check the server window for details.'; exit 1"
if errorlevel 1 pause

endlocal
