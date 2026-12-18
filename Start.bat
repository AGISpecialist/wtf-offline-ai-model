@echo off
title WTF
cd /d "%~dp0"
where ollama >nul 2>nul && start "" /min ollama serve
where pyw >nul 2>nul && (start "" pyw "%~dp0app\wtf_ai.py" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "%~dp0app\wtf_ai.py" & exit /b)
echo Python paoa jayni. Age Setup.bat chalan.
pause
