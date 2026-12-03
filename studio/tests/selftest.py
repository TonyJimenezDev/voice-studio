"""Install self-test: one preset-voice sentence on the GPU.
Usage:  call _env.bat && venv\\Scripts\\python.exe studio\\tests\\selftest.py [out.wav]"""
import sys, time
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs" / "test_ryan.wav"
out.parent.mkdir(parents=True, exist_ok=True)

print("CUDA available:", torch.cuda.is_available(), "| torch", torch.__version__)
t = time.time()
model = Qwen3TTSModel.from_pretrained(str(ROOT / "models" / "Qwen3-TTS-12Hz-1.7B-CustomVoice"),
                                      device_map="cuda:0", dtype=torch.bfloat16)
print("load s", round(time.time() - t, 1))
t = time.time()
wavs, sr = model.generate_custom_voice(
    text="Hello! Your new text to speech system is installed and working.",
    language="English", speaker="Ryan", instruct="Cheerful and upbeat.")
sf.write(out, wavs[0], sr)
print("gen s", round(time.time() - t, 1), "duration s", round(len(wavs[0]) / sr, 2), "sr", sr)
print("vram GB", round(torch.cuda.max_memory_allocated() / 1e9, 2))
print("saved", out)
