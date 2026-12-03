QWEN3-TTS  -  local text-to-speech (free, offline, runs on your RTX 3080 Ti)
==========================================================================

HOW TO START
  Double-click "Start Voices.bat", pick 1 (Voice Studio), and your browser
  opens at http://127.0.0.1:8000. Close the black window to stop it.

VOICE STUDIO (option 1 - recommended)
  Tab 1  Design a Voice  - describe a voice, click Create, listen, repeat.
                           When you like it: give it a name and Save.
                           Saved voices sound the same every time.
  Tab 2  Read a Script   - paste any amount of text, pick a saved voice,
                           click Read it -> one audio file.
  Tab 3  Conversation    - write lines like   Mia: Hello there!
                           click Find characters, pick a voice for each
                           (up to 8), click Perform -> one audio file.
  Tab 4  My Voices       - listen to / delete voices, or add one from a
                           recording.
  Everything is saved automatically in outputs\ (scripts\, conversations\,
  designs\). Listen to outputs\SAMPLE_*.wav for examples.

ORIGINAL QWEN PAGES (options 2-4, same as the 3 nodes in the YouTube video)
  2. Voice Clone   - upload 3-15 s of someone talking + what they say.
  3. Preset Voices - 9 built-in speakers (English: Ryan, Aiden) with an
                     emotion instruction box.
  4. Voice Design  - describe the voice in words.
  These pages do NOT auto-save - use the download button on the player.

FOLDERS (everything lives on this drive)
  studio\             Voice Studio program
  voices\             your saved voices (copy this folder to back them up)
  outputs\            your audio
  venv\               Python + PyTorch (CUDA) + qwen-tts
  models\             the three 1.7B models (~12.6 GB)
  cache\              downloads / temp files (safe to empty cache\tmp)
  reference_voices\   handy place for clips you want to clone

NOTES
  - "SoX could not be found" and "flash-attn is not installed" warnings at
    startup are harmless.
  - Only clone voices you have permission to use.
  - Full documentation: docs\README.md   (notes for Claude: CLAUDE.md)
