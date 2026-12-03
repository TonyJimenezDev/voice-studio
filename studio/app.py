"""Voice Studio: a simple web UI over engine.py.  Run via 'Start Voices.bat' (option 1)."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import gradio as gr
import soundfile as sf

import engine as E

MAX_CAST = 8
NOT_CHAR = "(not a character)"

LANGS = E.languages()
LANG_DISPLAY = [l.capitalize() for l in LANGS]          # "Auto", "English", ...
def _lang(disp: str) -> str:
    return (disp or "Auto").lower()


def _err(e: Exception):
    raise gr.Error(str(e), duration=None)


def _progress_cb(progress: gr.Progress):
    return lambda frac, desc: progress(frac, desc=desc)


# ----------------------------------------------------------------------------- handlers
def h_design(desc, text, lang, progress=gr.Progress()):
    try:
        progress(0.1, desc="Creating voice (first time takes ~20 s to load the model)...")
        path, dur = E.design_preview(desc, text, _lang(lang))
        state = {"path": path, "text": text.strip(), "desc": desc.strip(), "lang": _lang(lang)}
        msg = f"Preview ready ({dur:.1f} s). Like it? Give it a name below and click Save. Not quite? Click Create again."
        if dur > E.REF_WARN_S:
            msg += f"\nNote: it's {dur:.0f} s long. Use a shorter sample sentence (5-15 s is ideal) before saving."
        return path, state, msg
    except Exception as e:
        _err(e)


def h_save_design(name, replace, state, progress=gr.Progress()):
    try:
        if not state:
            raise ValueError("Create a preview first.")
        progress(0.3, desc="Saving voice...")
        wav, sr = sf.read(state["path"], dtype="float32")
        msg = E.save_voice(name, wav, sr, state["text"], description=state["desc"], language=state["lang"],
                           source="design", overwrite=bool(replace))
        return msg + " It's now available in 'Read a Script' and 'Conversation'."
    except Exception as e:
        _err(e)


def h_add_recording(audio_path, transcript, no_transcript, name, lang, replace, progress=gr.Progress()):
    try:
        if not audio_path:
            raise ValueError("Upload or record a clip first.")
        progress(0.3, desc="Saving voice...")
        wav, sr = sf.read(audio_path, dtype="float32")
        return E.save_voice(name, wav, sr, "" if no_transcript else transcript, description="(from recording)",
                            language=_lang(lang), source="recording", x_vector_only=bool(no_transcript),
                            overwrite=bool(replace))
    except Exception as e:
        _err(e)


def h_read(voice, lang, text, sent_pause, para_pause, progress=gr.Progress()):
    try:
        lang_code = None if lang == "Voice's own" else _lang(lang)
        return E.read_script(voice, text, lang_code, float(sent_pause), float(para_pause), _progress_cb(progress))
    except Exception as e:
        _err(e)


def h_load_txt(file):
    if not file:
        return gr.update()
    p = Path(file if isinstance(file, str) else file.name)
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return p.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    raise gr.Error("Couldn't read that file as text.")


def h_find(script):
    names = E.detect_speakers(script or "")
    voices = E.list_voices()
    by_lower = {v.lower(): v for v in voices}
    rows, labels, picks = [], [], []
    for i in range(MAX_CAST):
        if i < len(names):
            n = names[i]
            rows.append(gr.update(visible=True))
            labels.append(n)
            picks.append(gr.update(choices=voices + [NOT_CHAR], value=by_lower.get(n.lower())))
        else:
            rows.append(gr.update(visible=False)); labels.append(""); picks.append(gr.update(value=None))
    if not names:
        msg = "No characters found. Write lines like:  Mia: Hello there!"
    else:
        msg = f"Found {len(names)}: {', '.join(names)}. Pick a voice for each"
        msg += " (names that match a saved voice were filled in)."
        if len(names) > MAX_CAST:
            msg += f"\nOnly the first {MAX_CAST} are shown - the cast limit is {MAX_CAST}."
    return [*rows, *labels, *picks, msg]


def h_convo(script, lang, pause, *cast_fields, progress=gr.Progress()):
    try:
        names, picks = cast_fields[:MAX_CAST], cast_fields[MAX_CAST:]
        cast, ignored = {}, []
        for n, v in zip(names, picks):
            if not (n or "").strip():
                continue
            if v == NOT_CHAR:
                ignored.append(n)
            else:
                cast[n] = v or ""
        return E.conversation(script, cast, _lang(lang), float(pause), _progress_cb(progress), ignored)
    except Exception as e:
        _err(e)


def h_voice_info(voice):
    if not voice or voice not in E.list_voices():
        return None, "Pick a voice."
    info = E.voice_info(voice)
    md = (f"**{info['name']}** - {info.get('source', '')}, {info.get('ref_seconds', '?')} s reference, "
          f"language: {info.get('language', 'auto')}, created {info.get('created', '')}\n\n"
          f"**Description:** {info.get('description') or '-'}\n\n**Reference words:** {info.get('ref_text') or '(none)'}")
    return E.voice_reference_path(voice), md


def h_delete(voice, confirm):
    try:
        if not confirm:
            raise ValueError("Tick 'Yes, delete it' first.")
        return E.delete_voice(voice), False
    except Exception as e:
        _err(e)


def refresh_dropdowns():
    v = E.list_voices()
    first = v[0] if v else None
    return [gr.update(choices=v, value=first), gr.update(choices=v, value=first)] + \
           [gr.update(choices=v + [NOT_CHAR]) for _ in range(MAX_CAST)]


# ----------------------------------------------------------------------------- layout
EXAMPLE_CONVO = """Mia: Grandpa! You'll never guess what I found in the attic.
Grandpa: Let me guess. My old fishing hat?
Mia: No! A box of letters. They're from Grandma.
Narrator: The old man went quiet for a long moment.
Grandpa: Well now. I haven't seen those in fifty years."""

DESIGN_EXAMPLES = [
    ["Calm middle-aged man, warm deep voice, steady unhurried pace, like a documentary narrator."],
    ["Energetic young woman in her twenties, bright and expressive, quick pace, often laughing."],
    ["Very old man, raspy and slightly shaky voice, slow and gentle."],
    ["Sarcastic teenage girl, crisp enunciation, dry and unimpressed tone."],
    ["Deep booming movie-trailer announcer, dramatic pauses, very intense."],
    ["Cute cartoon chipmunk, high-pitched, fast and excited."],
]


def build() -> gr.Blocks:
    voices = E.list_voices()
    with gr.Blocks(title="Voice Studio") as demo:
        gr.Markdown("# 🎙️ Voice Studio\nDesign voices, save them, then use them to read scripts or perform "
                    f"conversations. Everything runs on your PC and is saved automatically to `{E.OUTPUTS_DIR}`.")

        # ---- 1. Design
        with gr.Tab("1 · Design a Voice"):
            gr.Markdown("Describe a voice → **Create** → listen. Repeat until you like it, then **name and save** it. "
                        "Saved voices sound the same every time.")
            with gr.Row():
                with gr.Column():
                    d_desc = gr.Textbox(label="Describe the voice", lines=3,
                                        placeholder="Age, gender, texture (raspy, breathy, deep), pace, energy, emotion...")
                    gr.Examples(DESIGN_EXAMPLES, inputs=[d_desc], label="Ideas (click to use)")
                    d_text = gr.Textbox(label="Sample sentence (1-2 sentences; this becomes the voice's reference)",
                                        value="Hello there! This is what my voice sounds like. I hope you like it.",
                                        lines=2)
                    d_lang = gr.Dropdown(LANG_DISPLAY, value="English", label="Language")
                    d_btn = gr.Button("Create voice", variant="primary")
                with gr.Column():
                    d_audio = gr.Audio(label="Preview", type="filepath", interactive=False)
                    d_status = gr.Textbox(label="Status", lines=2, interactive=False)
                    d_name = gr.Textbox(label="Name this voice", placeholder="e.g. Narrator, Mia, Grandpa")
                    d_replace = gr.Checkbox(label="Replace if a voice with this name exists", value=False)
                    d_save = gr.Button("Save to My Voices", variant="primary")
            d_state = gr.State(None)

        # ---- 2. Read a script
        with gr.Tab("2 · Read a Script"):
            gr.Markdown("Paste any amount of text. It's split into sentences, read in one voice, and joined into "
                        "one file. Tip: words in [brackets] or *asterisks* are skipped, so they won't be read aloud.")
            with gr.Row():
                with gr.Column(scale=3):
                    r_text = gr.Textbox(label="Script", lines=16, placeholder="Paste your text here...")
                    r_file = gr.File(label="...or load a .txt file", file_types=[".txt"], height=80)
                with gr.Column(scale=2):
                    r_voice = gr.Dropdown(voices, value=voices[0] if voices else None, label="Voice")
                    r_lang = gr.Dropdown(["Voice's own"] + LANG_DISPLAY, value="Voice's own", label="Language")
                    r_sp = gr.Slider(0, 1.5, value=0.25, step=0.05, label="Pause between sentences (s)")
                    r_pp = gr.Slider(0, 3, value=0.7, step=0.1, label="Pause between paragraphs (s)")
                    r_btn = gr.Button("Read it", variant="primary")
                    r_audio = gr.Audio(label="Result", type="filepath", interactive=False)
                    r_status = gr.Textbox(label="Status", lines=3, interactive=False)

        # ---- 3. Conversation
        with gr.Tab("3 · Conversation"):
            gr.Markdown("Write one line per turn as **`Name: what they say`**. Lines without a name continue the "
                        "previous speaker. Then click **Find characters** and give each one a saved voice "
                        f"(up to {MAX_CAST}). Emotion comes from the words themselves; (directions) at the start "
                        "of a line and [brackets] are skipped.")
            with gr.Row():
                with gr.Column(scale=3):
                    c_script = gr.Textbox(label="Conversation", lines=16, value=EXAMPLE_CONVO)
                    c_find = gr.Button("Find characters")
                    c_find_msg = gr.Markdown()
                with gr.Column(scale=2):
                    rows, labels, picks = [], [], []
                    for i in range(MAX_CAST):
                        with gr.Row(visible=False) as row:
                            lab = gr.Textbox(show_label=False, interactive=False, container=False, scale=1)
                            pick = gr.Dropdown(voices + [NOT_CHAR], value=None, show_label=False,
                                               container=False, scale=2)
                        rows.append(row); labels.append(lab); picks.append(pick)
                    c_lang = gr.Dropdown(LANG_DISPLAY, value="Auto", label="Language")
                    c_pause = gr.Slider(0, 2, value=0.45, step=0.05, label="Pause between lines (s)")
                    c_btn = gr.Button("Perform conversation", variant="primary")
                    c_audio = gr.Audio(label="Result", type="filepath", interactive=False)
                    c_status = gr.Textbox(label="Status", lines=3, interactive=False)

        # ---- 4. My Voices
        with gr.Tab("4 · My Voices"):
            with gr.Row():
                with gr.Column():
                    v_pick = gr.Dropdown(voices, value=voices[0] if voices else None, label="Voice")
                    v_audio = gr.Audio(label="Reference clip", type="filepath", interactive=False)
                    v_info = gr.Markdown()
                    with gr.Row():
                        v_confirm = gr.Checkbox(label="Yes, delete it", value=False)
                        v_del = gr.Button("Delete voice", variant="stop")
                    v_status = gr.Textbox(label="Status", interactive=False)
                with gr.Column():
                    gr.Markdown("### Add a voice from a recording\nUpload or record 5-15 s of clear speech "
                                "(one person, no music). Only use voices you have permission to copy.")
                    a_audio = gr.Audio(label="Clip", type="filepath", sources=["upload", "microphone"])
                    a_text = gr.Textbox(label="Exactly what is said in the clip (best quality)", lines=2)
                    a_notext = gr.Checkbox(label="I don't have the transcript (lower quality)", value=False)
                    a_name = gr.Textbox(label="Name this voice")
                    a_lang = gr.Dropdown(LANG_DISPLAY, value="Auto", label="Language")
                    a_replace = gr.Checkbox(label="Replace if a voice with this name exists", value=False)
                    a_btn = gr.Button("Save to My Voices", variant="primary")
                    a_status = gr.Textbox(label="Status", interactive=False)

        # ---- wiring
        dd_targets = [r_voice, v_pick, *picks]
        d_btn.click(h_design, [d_desc, d_text, d_lang], [d_audio, d_state, d_status])
        d_save.click(h_save_design, [d_name, d_replace, d_state], [d_status]) \
              .success(refresh_dropdowns, None, dd_targets)
        a_btn.click(h_add_recording, [a_audio, a_text, a_notext, a_name, a_lang, a_replace], [a_status]) \
             .success(refresh_dropdowns, None, dd_targets)
        r_file.upload(h_load_txt, [r_file], [r_text])
        r_btn.click(h_read, [r_voice, r_lang, r_text, r_sp, r_pp], [r_audio, r_status])
        c_find.click(h_find, [c_script], [*rows, *labels, *picks, c_find_msg])
        c_btn.click(h_convo, [c_script, c_lang, c_pause, *labels, *picks], [c_audio, c_status])
        v_pick.change(h_voice_info, [v_pick], [v_audio, v_info])
        v_del.click(h_delete, [v_pick, v_confirm], [v_status, v_confirm]) \
             .success(refresh_dropdowns, None, dd_targets)
        demo.load(refresh_dropdowns, None, dd_targets).then(h_voice_info, [v_pick], [v_audio, v_info])
    return demo


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    build().queue(default_concurrency_limit=1).launch(
        server_name="127.0.0.1", server_port=args.port,
        inbrowser=not (args.no_browser or os.environ.get("VOICES_NO_BROWSER") == "1"),
        allowed_paths=[str(E.OUTPUTS_DIR), str(E.VOICES_DIR)],
        theme=gr.themes.Soft(), css=".gradio-container {max-width: 1400px !important; margin: auto;}",
    )
