@echo off
title Qwen3-TTS Voices
call "%~dp0_env.bat"
:menu
set "MODEL="
set "choice="
cls
echo ==============================================
echo    Qwen3-TTS  (runs 100%% locally on your GPU)
echo ==============================================
echo.
echo   1. Voice Studio   - design + save voices, read scripts,
echo                       multi-person conversations  (RECOMMENDED)
echo.
echo   -- original Qwen demo pages --
echo   2. Voice Clone    - copy a voice from a short audio clip
echo   3. Preset Voices  - 9 built-in speakers + emotion instructions
echo   4. Voice Design   - describe a voice in words, it creates it
echo.
echo   Q. Quit
echo.
set /p "choice=Pick 1-4: "
if /i "%choice%"=="q" exit /b
if "%choice%"=="1" goto studio
if "%choice%"=="2" set "MODEL=Base"
if "%choice%"=="3" set "MODEL=CustomVoice"
if "%choice%"=="4" set "MODEL=VoiceDesign"
if not defined MODEL goto menu
echo.
echo Loading %MODEL% model... your browser will open at http://127.0.0.1:8000
echo (Close this window to stop the server.)
echo.
start "" cmd /c "timeout /t 25 >nul & start http://127.0.0.1:8000"
"%VOICES%\venv\Scripts\qwen-tts-demo.exe" "%VOICES%\models\Qwen3-TTS-12Hz-1.7B-%MODEL%" --ip 127.0.0.1 --port 8000 --no-flash-attn
pause
goto menu

:studio
echo.
echo Starting Voice Studio... your browser will open at http://127.0.0.1:8000
echo (The first Create/Read click loads the model, ~20 s. Close this window to stop.)
echo.
cd /d "%VOICES%\studio"
"%VOICES%\venv\Scripts\python.exe" app.py --port 8000
pause
goto menu
