# Voices — Documentation Index

Local text-to-speech on this PC using **Qwen3-TTS** (free, open source, offline, runs on the RTX 3080 Ti).

| Doc | What's in it | Who it's for |
|---|---|---|
| [usage.md](usage.md) | How to start it, **Voice Studio** (design/save voices, scripts, conversations), the original 3 pages, prompt tips | You (start here) |
| [install.md](install.md) | Exact step-by-step install, to rebuild it from scratch | You / Claude |
| [python-api.md](python-api.md) | Using it from Python scripts (batch jobs, long texts) | Claude / advanced |
| [troubleshooting.md](troubleshooting.md) | Warnings that are normal, errors and fixes | Everyone |
| [models-and-alternatives.md](models-and-alternatives.md) | Model variants, speakers, languages, other TTS options | Everyone |
| [changelog.md](changelog.md) | Dated log of every change made to this setup | Everyone |

**Quick start:** double-click `D:\Voices\Start Voices.bat`, pick **1 (Voice Studio)**, and the browser opens at http://127.0.0.1:8000.

Upstream sources:
- Code: https://github.com/QwenLM/Qwen3-TTS
- Models: https://huggingface.co/Qwen (search "Qwen3-TTS")
- Video this setup was based on: AI Search YouTube tutorial on Qwen3-TTS (used ComfyUI; we used the official web UI instead).
