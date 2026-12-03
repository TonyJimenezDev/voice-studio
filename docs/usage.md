# Using Qwen3-TTS

## Starting and stopping
1. Double-click **`D:\Voices\Start Voices.bat`**.
2. Type **1** for Voice Studio (recommended), or **2**, **3** or **4** for the original Qwen pages, and press Enter.
3. The browser opens **http://127.0.0.1:8000** by itself. If the page says it can't connect, wait a few seconds and refresh.
4. To stop: close the black command window.
5. To switch: close the window and run the launcher again. Only one page runs at a time.

---

# Voice Studio (option 1) — recommended

A page with four tabs. Everything you make is **saved automatically** under `D:\Voices\outputs\`.

## Tab 1 · Design a Voice
1. Describe the voice, or click one of the **Ideas** to fill it in.
2. Keep the **sample sentence** to 1–2 sentences. This clip becomes the voice's permanent reference, and 5–15 seconds is ideal.
3. Click **Create voice** and listen. If you don't like it, click Create again; each click gives a new variation.
4. When you like it, type a **name** (e.g. `Narrator`, `Mia`) and click **Save to My Voices**.

A saved voice sounds **the same every time** you use it. Behind the scenes it's stored as a voice clone of the preview you approved.

The first Create takes about 20 s while the model loads. Switching between designing and speaking also takes a few seconds, because only one model fits on the GPU at a time (see CLAUDE.md for the measurements).

## Tab 2 · Read a Script
1. Paste text of any length, or load a `.txt` file.
2. Pick a saved **Voice**. Language can stay on "Voice's own".
3. Adjust the pauses between sentences and paragraphs if you want.
4. Click **Read it**. It's split into sentences, read, and joined into one WAV file.

- Saved to: `outputs\scripts\<date>_<voice>.wav`. The folder of the same name holds every piece plus a copy of the script.
- Words in `[brackets]` or `*asterisks*` are skipped, so stage notes aren't read aloud.
- Speed on the RTX 3080 Ti: roughly real time or faster. For example, 18 s of audio took 24 s, and 13 s took 9 s.

## Tab 3 · Conversation (2 or more people)
1. Write one line per turn:
   ```
   Mia: Grandpa! You'll never guess what I found in the attic.
   Grandpa: Let me guess. My old fishing hat?
   Narrator: The old man went quiet for a long moment.
   ```
   A line without `Name:` continues the previous speaker's turn.
2. Click **Find characters**. Each name appears with a voice picker. If a saved voice has the same name, it's picked automatically.
3. Pick a voice for each character, up to **8** characters. If something that isn't a character was detected (e.g. `Note:`), choose **(not a character)**.
4. Click **Perform conversation**. It produces one WAV with all the voices and a pause between lines.

- Saved to: `outputs\conversations\<date>_<voices>.wav`. The folder holds each line, the script and the cast.
- **Emotion comes from the words themselves.** Saved voices can't take instructions like "(angry)". Those directions at the start of a line, and anything in `[brackets]`, are skipped rather than read. To make a line angrier, write it angrier ("Get OUT! Now!"), or design an angry variant of the voice and save it as e.g. `Mia angry`.

## Tab 4 · My Voices
- Listen to a voice's reference clip and see its description.
- **Delete**: tick "Yes, delete it", then click Delete.
- **Add a voice from a recording**: upload or record 5–15 s of one person speaking clearly. Type exactly what they say, which gives the best quality, or tick "I don't have the transcript". Only copy voices you have permission to use.

Voices are stored in `D:\Voices\voices\<name>\` (`reference.wav` and `voice.json`, plus `prompt.pt`, which is a cache that rebuilds itself). To back up your voices, copy that folder.

## Sample files
`outputs\SAMPLE_3-person_conversation_Mia_Grandpa_Narrator.wav` and `outputs\SAMPLE_4-person_conversation.wav` were made during testing.

---

# Original Qwen pages (options 2–4)

The first generation after starting is a little slower (GPU warming up). After that, a short sentence takes roughly 5–10 seconds.

## Option 2 — Voice Clone (Base model)
Copies someone's voice from a short recording.

**Tab "Clone & Generate"**
- **Reference Audio**: upload a clip or record with your mic. 3–15 seconds of clear speech is ideal.
  - Use clean audio: one speaker, no music, little background noise. The model copies the background noise too.
- **Reference Text**: type *exactly* what is said in the clip. This gives the best quality.
- **Use x-vector only**: tick this if you *don't* type the reference text. It still works but sounds a bit less like the person.
  (This is the "X vector only = true" setting from the video.)
- **Target Text**: what you want the voice to say.
- **Language**: leave on Auto, or pick one. The cloned voice can speak a different language than the clip, and it keeps the accent.
- Press **Generate**.

**Tab "Save / Load Voice"**: save a cloned voice as a file once, then reload it later without re-uploading the clip. Keep these files in `D:\Voices\reference_voices\`.

## Option 3 — Preset Voices (CustomVoice model)
Nine built-in speakers, with emotion and style controlled by an instruction.

| Speaker | Native language |
|---|---|
| **Ryan**, **Aiden** | English |
| Vivian, Serena, Uncle_Fu | Chinese (Mandarin) |
| Dylan | Chinese, Beijing dialect |
| Eric | Chinese, Sichuan dialect |
| Ono_Anna | Japanese |
| Sohee | Korean |

For English, use Ryan or Aiden and set Language to English.

**Instruction** (optional) controls how it's said. Examples:
- `Very sad and tearful, voice breaking.`
- `Furious and shouting.`
- `Flirty and playful.`
- `Whispering, nervous, fast.`

## Option 4 — Voice Design (VoiceDesign model)
Describe a voice in words and it creates a new one.

- **Text**: what to say.
- **Voice Design Instruction**: describe the voice. More detail gives better results. Useful things to describe:
  - **Who**: age, gender, character (e.g. "a sarcastic teenage girl", "a very old man").
  - **Voice quality**: raspy, breathy, deep, nasal, crisp enunciation.
  - **Pace**: slow and deliberate, rapid, speeds up when excited.
  - **Volume and energy**: soft, controlled, loud, booming.
  - **Emotion over time**: "starts calm, then rises sharply into anger".
  - **Non-speech sounds**: "begins with a loud laugh, then settles to a conversational tone".
- Examples:
  - `Very old man, raspy, weak voice, slow and shaky pace.`
  - `Cute cartoon chipmunk, high-pitched, fast and excited.`
  - `Middle-aged man, authoritative, confident and performative, like a game-show host.`
  - `Two speakers: Lucas, a shy teenage boy; Mia, a confident teenage girl.` (Then write the text as a dialogue.)

Tip: to reuse a designed voice, save the result, then save it in the **Voice Studio** (option 1), or load it into **Option 2 (Clone)** as the reference audio, with its text as the reference text.

## Tips
- **Different take**: press Generate again. Each run varies a little.
- **Long texts**: work best split into paragraphs of a few sentences. For whole scripts, ask Voice Studio's **Read a Script** tab.
- **Tricky text**: it handles math, homographs ("wind the kite" / "the wind") and mixed languages well.
- **Ethics**: only clone voices you have permission to use (your own, or with consent).

## Saving your audio
Voice Studio saves everything automatically. The original Qwen pages (options 2–4) do **not** auto-save. To keep a result, click the **download** icon on the output audio player. Save it to `D:\Voices\outputs\`. Output is a 24 kHz WAV file.
