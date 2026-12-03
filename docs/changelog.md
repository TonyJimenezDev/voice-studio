# Changelog

Newest first. Add a line for every change: installs, updates, new models, fixes.

## 2026-12-03 (GitHub release)
- Published as a public repo, `voice-studio`, under the MIT license.
- Added `setup.bat`, a one-click installer for any folder. Install paths are now relative, and the self-test moved to `studio\tests\selftest.py`.
- Added `README.md`, `LICENSE`, `.gitignore`, `.gitattributes` and `samples\`.
- Kept out of the repo: models, venv, cache, outputs, voices and `CLAUDE.md`.

## 2026-12-03 (later)
- Added **Voice Studio** (`studio\app.py` + `studio\engine.py`) as launcher option 1. It has four tabs: Design a Voice (design and save named voices), Read a Script (long text in one voice), Conversation (2–8 characters), and My Voices (preview, delete, add from a recording). Everything auto-saves to `outputs\`.
- Saved voices live in `voices\<name>\`. They are clone references, so they sound the same every time.
- The Studio keeps only one model on the GPU at a time. Both models plus a batch overflowed 12 GB.
- Lines are generated 4 at a time, about 3x faster.
- Tested headlessly and through the real UI endpoints:
  - design, save and script reading
  - 3- and 4-person conversations
  - Auto language
  - adding voices from a recording, with and without a transcript
  - delete and .txt loading
  - error cases, including a script that names a character not in the cast
- Peak VRAM was about 7.5 GB for conversations and 9.0 GB in the worst case.
- The launcher menu is now 1 Studio / 2 Clone / 3 Preset / 4 Design.
- Docs updated.

## 2026-12-03
- Initial install of Qwen3-TTS using the official `qwen-tts` package and its Gradio UI. The YouTube video's ComfyUI route was not used.
- Created the venv at `D:\Voices\venv` (Python 3.10.9) with torch 2.11.0+cu128, torchaudio 2.11.0+cu128, qwen-tts 0.1.1, transformers 4.57.3 and gradio 6.17.3.
- Downloaded the 1.7B Base, CustomVoice and VoiceDesign models to `D:\Voices\models` (~12.6 GB).
- Added `_env.bat`, which keeps all caches on D:, and the `Start Voices.bat` menu launcher.
- Self-test passed: Ryan, 3.84 s of audio in 8.9 s, 4.31 GB VRAM. The web UI returned HTTP 200 on 127.0.0.1:8000.
- Added README.txt, CLAUDE.md and the docs folder.
