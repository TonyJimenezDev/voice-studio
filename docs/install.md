# Installing from scratch

This is exactly how the current setup was built on 2026-12-03. Follow it to rebuild after a wipe, or on a new PC.
Commands are for **PowerShell** unless marked `cmd`.

## Prerequisites
- NVIDIA GPU with a recent driver (`nvidia-smi` should work). 1.7B models need about 4–6 GB VRAM. Here: RTX 3080 Ti, 12 GB.
- Python 3.10–3.13 for Windows (`py -0` lists the installed versions). Here: 3.10.9.
- About 20 GB free disk space (models 12.6 GB, venv about 5 GB, cache).
- Internet access for the install. After that it runs fully offline.

## 1. Folders and env vars (keep everything on D:)
```powershell
New-Item -ItemType Directory -Force D:\Voices\models, D:\Voices\cache\pip, D:\Voices\cache\tmp, D:\Voices\outputs, D:\Voices\reference_voices
$env:PIP_CACHE_DIR="D:\Voices\cache\pip"; $env:TEMP="D:\Voices\cache\tmp"; $env:TMP="D:\Voices\cache\tmp"
$env:HF_HOME="D:\Voices\cache\hf"
```

## 2. Virtual environment
```powershell
py -3.10 -m venv D:\Voices\venv
D:\Voices\venv\Scripts\python.exe -m pip install -U pip
```

## 3. PyTorch with CUDA — must come BEFORE qwen-tts
```powershell
D:\Voices\venv\Scripts\python.exe -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
```
Why first: qwen-tts depends on `torchaudio` without pinning it. If it's installed first, pip grabs the CPU-only torch from PyPI.

To see which wheels exist, browse https://download.pytorch.org/whl/cu128/torch/ (look for `cp310-cp310-win_amd64`). cu130 also exists, and the 621.x driver supports it.

Verify:
```powershell
D:\Voices\venv\Scripts\python.exe -c "import torch;print(torch.__version__, torch.cuda.is_available())"
# expected: 2.11.0+cu128 True
```

## 4. Qwen3-TTS package
```powershell
D:\Voices\venv\Scripts\python.exe -m pip install -U qwen-tts "huggingface_hub[cli]"
```
This installs qwen-tts 0.1.1, transformers 4.57.3 (pinned), accelerate 1.12.0, gradio, librosa, soundfile, sox (Python wrapper only) and onnxruntime.

Skip **flash-attn**. It's optional, hard to build on Windows, and not needed.

## 5. Download the models
```powershell
foreach ($m in "Base","CustomVoice","VoiceDesign") {
  D:\Voices\venv\Scripts\huggingface-cli.exe download "Qwen/Qwen3-TTS-12Hz-1.7B-$m" --local-dir "D:\Voices\models\Qwen3-TTS-12Hz-1.7B-$m"
}
```
Each is about 4.2 GB. Total is about 12.6 GB, which took about 20 minutes here. Each folder contains its own `speech_tokenizer\`.

Optional smaller models, for GPUs with 4 GB or less: `Qwen/Qwen3-TTS-12Hz-0.6B-Base` and `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`. There is no 0.6B VoiceDesign.

## 6. Launcher files
- `D:\Voices\_env.bat` points HF_HOME, MODELSCOPE_CACHE, TORCH_HOME, PIP_CACHE_DIR, GRADIO_TEMP_DIR, TEMP and TMP at `D:\Voices\cache\...`. It uses `%~dp0`, so it works if the folder moves.
- `D:\Voices\Start Voices.bat` is the menu launcher. It runs:
  `qwen-tts-demo.exe <models\...-MODE> --ip 127.0.0.1 --port 8000 --no-flash-attn`
- **Both must be saved with CRLF line endings.**

## 6b. Voice Studio
`D:\Voices\studio\` (`engine.py`, `app.py`) needs no extra packages: it only uses qwen-tts, gradio, soundfile and torch from step 4. If you rebuild, copy the `studio\` and `voices\` folders back. Test it with:
```powershell
cmd /c 'call D:\Voices\_env.bat && D:\Voices\venv\Scripts\python.exe D:\Voices\studio\tests\test_engine.py text'
```

## 7. Test
```powershell
cmd /c 'call D:\Voices\_env.bat && D:\Voices\venv\Scripts\python.exe D:\Voices\studio\tests\selftest.py'
```
Expected: `gen s ~9  duration s ~3.8  vram GB ~4.3`. Then double-click the launcher and check that the page opens.

## Alternative route: ComfyUI (from the video, not installed)
1. Install ComfyUI Windows portable.
2. Go to `ComfyUI\custom_nodes`, then `git clone` the ComfyUI-Qwen-TTS node repo linked in the video.
3. From the portable root, run `python_embeded\python.exe -m pip install -r ComfyUI\custom_nodes\<qwen-tts-folder>\requirements.txt`.
4. Update ComfyUI, start it, then open Templates and choose the Qwen TTS example workflow. Models download on first run.

This route is more complex and adds about 2+ GB for ComfyUI itself. The official UI used here does the same three things.
