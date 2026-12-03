# Voice Studio

A free, **fully local** text-to-speech studio for Windows, built on Alibaba's open-source
[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS). It runs on your own NVIDIA GPU: no cloud, no account, and no usage limits.

- 🎨 **Design voices** from a text description ("very old man, raspy, slow and gentle"), then **save them by name**. A saved voice sounds the same every time.
- 📖 **Read a script**: paste any amount of text and get one audio file in a saved voice.
- 🎭 **Conversations**: write `Name: line` scripts for **2–8 characters**, give each one a voice, and get one audio file.
- 🎙️ **Add voices from a recording**, from 5–15 s of speech.
- 💾 Everything is **auto-saved**, and each piece is kept separately so one bad line is easy to redo.

Also included: launchers for the three official Qwen demo pages (voice clone, 9 preset speakers with emotion instructions, and voice design).

🔊 **Hear it:** [3-person conversation](samples/3-person_conversation.wav) · [4-person conversation](samples/4-person_conversation.wav). All voices were designed from text prompts.

## Requirements
- Windows 10/11
- NVIDIA GPU, **12 GB VRAM recommended**. The heaviest case peaked at ~9 GB on an RTX 3080 Ti; normal conversations use ~7.5 GB. On 8 GB cards, add `set "VOICES_BATCH=1"` to `_env.bat`.
- [Python 3.10–3.13](https://www.python.org/downloads/windows/) with the `py` launcher
- ~20 GB free disk space

## Install
1. Download this repo (green **Code** button → *Download ZIP*, or `git clone`) into a folder, e.g. `D:\Voices`.
2. Double-click **`setup.bat`**. It creates a virtual environment, installs PyTorch (CUDA) and `qwen-tts`, downloads the three 1.7B models (~12.6 GB) into `models\`, and runs a test.
   Everything, including caches and temp files, stays inside the folder.
3. Double-click **`Start Voices.bat`** and pick **1 (Voice Studio)**. Your browser opens at http://127.0.0.1:8000.

Startup warnings about **SoX** and **flash-attn** are harmless.

## Usage
See **[docs/usage.md](docs/usage.md)** for the full guide. In short:

| Tab | What to do |
|---|---|
| 1 · Design a Voice | Describe → **Create** → listen → repeat → name it → **Save** |
| 2 · Read a Script | Paste text, pick a voice → **Read it** |
| 3 · Conversation | Write `Mia: Hi!` lines → **Find characters** → pick voices → **Perform** |
| 4 · My Voices | Preview, delete, or add a voice from a recording |

Tips:
- Emotion comes from the words. Saved voices don't take instructions like "(angry)", so save variants such as "Mia angry".
- Text in `[brackets]`, text in `*asterisks*`, and a `(direction)` at the start of a line is skipped, not read aloud.

## Docs
| | |
|---|---|
| [docs/usage.md](docs/usage.md) | Full user guide |
| [docs/install.md](docs/install.md) | Manual install steps, plus the ComfyUI alternative |
| [docs/python-api.md](docs/python-api.md) | Using Qwen3-TTS from Python |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Normal warnings, common errors |
| [docs/models-and-alternatives.md](docs/models-and-alternatives.md) | Models, speakers, languages, other TTS options |

Example paths in the docs use `D:\Voices`; substitute your own folder.

## How it works
- `studio/engine.py` holds all the logic and no UI: the voice library, sentence splitting, batched generation (4 lines at once, ~3× faster) and stitching.
  `studio/app.py` is a thin [Gradio](https://gradio.app) UI on top.
- A **saved voice** is the approved design preview stored as a voice-clone reference (`voices/<name>/reference.wav` + `voice.json`) for the Qwen3-TTS *Base* model. That's why it stays consistent.
- Only one model is kept on the GPU at a time. The design model and speaking model swap automatically, since both together plus generation overflow 12 GB.

## Responsible use
Only clone voices you have permission to use. Don't use this to impersonate real people or to deceive.

## Credits & license
- Voice Studio code: [MIT](LICENSE).
- [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) models and the `qwen-tts` package © Alibaba Qwen team, [Apache-2.0](https://github.com/QwenLM/Qwen3-TTS/blob/main/LICENSE). The models are downloaded by `setup.bat` and are not included in this repo.
- This is an independent project, not affiliated with Alibaba or the Qwen team.
