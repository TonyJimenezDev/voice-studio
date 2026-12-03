# Using Qwen3-TTS from Python

Always run with the venv Python, with the env vars from `_env.bat` set:
```bat
call D:\Voices\_env.bat
D:\Voices\venv\Scripts\python.exe my_script.py
```

## Loading a model
```python
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

M = r"D:\Voices\models"
model = Qwen3TTSModel.from_pretrained(
    rf"{M}\Qwen3-TTS-12Hz-1.7B-CustomVoice",   # or -Base / -VoiceDesign
    device_map="cuda:0",
    dtype=torch.bfloat16,
    # attn_implementation="flash_attention_2",  # DON'T: flash-attn isn't installed
)
```
Every `generate_*` call returns `(wavs, sr)`. `wavs` is a list of numpy arrays and `sr` is 24000.
Save with `sf.write(path, wavs[0], sr)`.

## Preset voices (CustomVoice model)
```python
wavs, sr = model.generate_custom_voice(
    text="She said she would be here by noon.",
    language="English",          # or "Auto"
    speaker="Ryan",              # Ryan, Aiden, Vivian, Serena, Uncle_Fu, Dylan, Eric, Ono_Anna, Sohee
    instruct="Very sad and tearful.",   # optional
)
model.get_supported_speakers(); model.get_supported_languages()
```

## Voice design (VoiceDesign model)
```python
wavs, sr = model.generate_voice_design(
    text="Back in my day, we didn't have much, but we knew how to make it last.",
    language="English",
    instruct="Very old man, raspy, weak voice, slow pace.",
)
```

## Voice clone (Base model)
```python
wavs, sr = model.generate_voice_clone(
    text="What the cloned voice should say.",
    language="English",
    ref_audio=r"D:\Voices\reference_voices\me.wav",   # path, URL, base64, or (np_array, sr)
    ref_text="Exact transcript of me.wav.",            # best quality
    # x_vector_only_mode=True,                         # use instead of ref_text (lower quality)
)

# Reuse one clone across many lines (faster):
prompt = model.create_voice_clone_prompt(ref_audio=..., ref_text=..., x_vector_only_mode=False)
wavs, sr = model.generate_voice_clone(text="Line 1", language="English", voice_clone_prompt=prompt)
```

## Batching
Pass lists to generate several clips in one call. For example, for `generate_custom_voice`, `text`, `language`, `speaker` and `instruct` can all be lists of the same length.

## Generation settings
Extra keyword arguments go to Hugging Face `generate`, for example `max_new_tokens`, `temperature`, `top_k`, `top_p` and `repetition_penalty`.
The web demo exposes the same settings as command-line flags (`qwen-tts-demo --help`).

## Long texts (pattern)
Split the text into sentences or short paragraphs and generate each one. Use a single `voice_clone_prompt` so the voice stays consistent. Then join the pieces with `numpy.concatenate`, adding about 0.3 s of silence (`np.zeros(int(0.3*sr))`) between them, and write a single WAV.

## Reference script
`D:\Voices\studio\tests\selftest.py` is the minimal working example used to verify the install.
