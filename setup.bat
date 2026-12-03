@echo off
setlocal
title Voice Studio - setup
call "%~dp0_env.bat"
cd /d "%VOICES%"
echo ==============================================================
echo   Voice Studio setup  -  installs into: %VOICES%
echo   Downloads ~17 GB: Python packages + 3 Qwen3-TTS models.
echo   Safe to re-run: finished steps are skipped.
echo ==============================================================
echo.

where nvidia-smi >nul 2>&1
if errorlevel 1 (
  echo ERROR: No NVIDIA driver found. An NVIDIA GPU with a recent driver is required.
  goto fail
)

set "PYV="
for %%v in (3.12 3.11 3.10 3.13) do if not defined PYV py -%%v -c "import sys" >nul 2>&1 && set "PYV=%%v"
if not defined PYV (
  echo ERROR: Python 3.10 - 3.13 not found. Install it from https://www.python.org/downloads/windows/
  echo        and make sure the "py launcher" option is ticked, then run setup.bat again.
  goto fail
)
echo [1/5] Using Python %PYV%

if not exist "venv\Scripts\python.exe" (
  py -%PYV% -m venv venv || goto fail
)
"venv\Scripts\python.exe" -m pip install -U pip || goto fail

echo.
echo [2/5] Installing PyTorch with CUDA - about 3 GB, takes a while...
"venv\Scripts\python.exe" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128 || goto fail

echo.
echo [3/5] Installing Qwen3-TTS...
"venv\Scripts\python.exe" -m pip install -U qwen-tts "huggingface_hub[cli]" || goto fail
"venv\Scripts\python.exe" -c "import torch,sys; ok=torch.cuda.is_available(); print('   torch', torch.__version__, '- GPU OK' if ok else '- GPU NOT AVAILABLE'); sys.exit(0 if ok else 1)" || goto fail

echo.
echo [4/5] Downloading models - about 4.2 GB each...
for %%m in (Base CustomVoice VoiceDesign) do (
  if not exist "models\Qwen3-TTS-12Hz-1.7B-%%m\model.safetensors" (
    echo    Qwen3-TTS-12Hz-1.7B-%%m
    "venv\Scripts\python.exe" -c "import sys; from huggingface_hub import snapshot_download; snapshot_download(sys.argv[1], local_dir=sys.argv[2])" "Qwen/Qwen3-TTS-12Hz-1.7B-%%m" "models\Qwen3-TTS-12Hz-1.7B-%%m" || goto fail
  ) else (
    echo    Qwen3-TTS-12Hz-1.7B-%%m already downloaded
  )
)

echo.
echo [5/5] Test generation...
"venv\Scripts\python.exe" studio\tests\selftest.py || goto fail

echo.
echo ==============================================================
echo   Setup complete!  Double-click "Start Voices.bat" and pick 1.
echo   ("SoX could not be found" / "flash-attn" warnings are harmless.)
echo ==============================================================
pause
exit /b 0

:fail
echo.
echo Setup did not finish. Read the messages above, fix the problem, and run setup.bat again.
pause
exit /b 1
