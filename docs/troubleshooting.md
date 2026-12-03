# Troubleshooting

## Normal messages (ignore)
| Message | Why it's fine |
|---|---|
| `'sox' is not recognized...` / `SoX could not be found!` | The Python `sox` wrapper looks for the SoX program. Nothing tested so far needed it. |
| `Warning: flash-attn is not installed. Will only run the manual PyTorch version.` | flash-attn is optional. The launcher passes `--no-flash-attn`. |
| `UserWarning: The parameters have been moved from the Blocks constructor to the launch() method in Gradio 6.0` | Cosmetic warning from a Gradio version change. |
| `Setting pad_token_id to eos_token_id` | Normal transformers info message. |

## Problems
**Browser says "can't connect" or "refused"**
The model is still loading. Wait 10–30 s and refresh. If it never loads, read the black window for an error.

**"Address already in use" / port 8000 busy**
Another copy is still running. Close the other black window. Or, in PowerShell:
`Get-NetTCPConnection -LocalPort 8000 -State Listen | % { Stop-Process -Id $_.OwningProcess }`
Or use a different port: edit `--port 8000` in `Start Voices.bat`.

**CUDA out of memory**
Close other GPU programs (games, Stable Diffusion, other copies of this tool). Use shorter texts. As a last resort, download and use a 0.6B model.

**`torch.cuda.is_available()` is False / it runs on CPU very slowly**
The CPU build of torch got installed. Reinstall it from the CUDA index:
`D:\Voices\venv\Scripts\python.exe -m pip install --force-reinstall torch torchaudio --index-url https://download.pytorch.org/whl/cu128`

**Launcher window flashes and closes, or the menu misbehaves**
The `.bat` file probably got Unix (LF) line endings. Re-save it with CRLF line endings. Claude can fix it with:
`$t=[IO.File]::ReadAllText($f) -replace "`r?`n","`r`n"; [IO.File]::WriteAllText($f,$t)`

**Voice Studio: "Value: X is not in the list of choices"**
The voice list on the page is out of date. This can happen with two browser tabs open, for example. Refresh the page (F5).

**Voice Studio: the first click is slow, or switching between Design and Read/Conversation pauses for a few seconds**
This is normal. Only one model fits on the GPU at a time alongside generation, so the Studio swaps between the design model and the speaking model.

**Voice Studio is slow while a game or other GPU-heavy app is open**
The worst case uses about 9 GB of the 12 GB of GPU memory. If other GPU programs are running, Windows overflows into much slower system memory. Close them, or add the line `set "VOICES_BATCH=2"` to `D:\Voices\_env.bat`.

**Voice Studio: an error box saying "Pick a voice for: X"** or **"New name(s) in the script..."**
A character in the conversation has no voice selected. Pick one, or choose "(not a character)".

**Voice Studio: something in the script was read wrongly or skipped**
Each piece is saved separately in the job folder (`outputs\scripts\<job>\part_###.wav`), so you can find the bad piece. Re-run, or edit the text, e.g. spell out numbers and abbreviations.

**Cloned voice sounds off**
- Type the exact reference transcript, and untick x-vector only.
- Use a cleaner clip, 5–15 s long, with one speaker and no music.
- Generate again. Each take differs.

**Something downloaded to C:**
A Python command was run without `_env.bat`. Delete the stray folder under `C:\Users\<you>\.cache\huggingface\hub\models--Qwen--...`. Leave alone folders from before you installed this, since other projects may use them.

## Updating
```powershell
cmd /c 'call D:\Voices\_env.bat && D:\Voices\venv\Scripts\python.exe -m pip install -U qwen-tts'
```
Check afterwards that torch is still a `+cu` build. Record the update in `changelog.md`.
