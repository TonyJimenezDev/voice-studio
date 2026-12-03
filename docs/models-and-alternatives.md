# Models and alternatives

## Qwen3-TTS (installed)
By Alibaba's Qwen team. Apache-2.0 license, so free to use, including commercially. Released early 2026.

| Model | Size on disk | Installed | Purpose |
|---|---|---|---|
| Qwen3-TTS-12Hz-1.7B-Base | ~4.2 GB | yes | Voice cloning from 3+ s of audio |
| Qwen3-TTS-12Hz-1.7B-CustomVoice | ~4.2 GB | yes | 9 preset speakers + instructions |
| Qwen3-TTS-12Hz-1.7B-VoiceDesign | ~4.2 GB | yes | Create a voice from a text description |
| Qwen3-TTS-12Hz-0.6B-Base | ~2 GB | no | Smaller and faster clone, slightly lower quality |
| Qwen3-TTS-12Hz-0.6B-CustomVoice | ~2 GB | no | Smaller and faster preset voices |
| Qwen3-TTS-Tokenizer-12Hz | — | not needed | Audio codec. Already bundled inside each model's `speech_tokenizer\` |

**Languages:** Chinese, English, German, Italian, Portuguese, Spanish, Japanese, Korean, French and Russian, plus the Beijing and Sichuan dialects.

**Preset speakers:**

| Speaker | Language |
|---|---|
| Ryan, Aiden | English |
| Vivian, Serena, Uncle_Fu | Mandarin |
| Dylan | Beijing dialect |
| Eric | Sichuan dialect |
| Ono_Anna | Japanese |
| Sohee | Korean |

**Measured on the RTX 3080 Ti (1.7B, bf16, no flash-attn):** about 9 s to generate 3.8 s of audio, with peak VRAM around 4.3 GB.

## Alternatives (checked 2026-12, not installed)
Online rankings disagree, and many figures are vendor claims. Qwen3-TTS is consistently near the top for local cloning, multilingual speech and voice design.

| Model | License | Notes |
|---|---|---|
| Chatterbox (Resemble AI) | MIT | Strong zero-shot cloning. Turbo version (350M, English) runs in 4–8 GB. No voice design. |
| CosyVoice 3.0 | Apache-2.0 | 0.5B, good cross-lingual cloning, 9 languages |
| VoxCPM2 | Apache-2.0 | 30 languages, 48 kHz output |
| Kokoro-82M | Apache-2.0 | Very fast, even on CPU. No cloning. |
| Pocket TTS | — | CPU-friendly cloning |

Sources: ocdevel.com/blog/20250720-tts, assemblyai.com/blog/free-open-source-text-to-speech, cekura.ai/blogs/open-source-tts, yaps.ai/blog/best-local-tts-models, localaimaster.com/blog/best-local-tts-models
