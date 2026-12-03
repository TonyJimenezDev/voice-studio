"""Second UI pass against a Studio on :8010: recording voices, Auto language, mixed batch, errors, delete, txt load."""
import time
from pathlib import Path
from gradio_client import Client, handle_file

c = Client("http://127.0.0.1:8010/", verbose=False)
ROOT = Path(__file__).resolve().parents[2]
RYAN = str(ROOT / "outputs" / "test_ryan.wav")  # made by selftest.py
RYAN_TEXT = "Hello! Your new text to speech system is installed and working."

def call(ep, *a, expect_error=False):
    t = time.time()
    try:
        r = c.predict(*a, api_name=ep)
    except Exception as e:
        print(f"{ep}: {'EXPECTED ' if expect_error else '!! UNEXPECTED '}error: {str(e)[:160]}")
        return None
    if expect_error:
        print(f"{ep}: !! expected an error but got {str(r)[:100]}")
    else:
        short = r if not isinstance(r, (list, tuple)) else [str(x)[:100] for x in r]
        print(f"{ep} ({time.time()-t:.1f}s): {short}")
    return r

call("/h_add_recording", handle_file(RYAN), RYAN_TEXT, False, "zz_test_Ryan", "Auto", True)
call("/h_add_recording", handle_file(RYAN), "", True, "zz_test_RyanX", "Auto", True)
call("/h_add_recording", handle_file(RYAN), "", False, "zz_test_bad", "Auto", True, expect_error=True)  # no transcript
r = call("/h_design", "Energetic young woman in her twenties, bright and expressive.",
         "Oh wow, this is so exciting, I can't wait to get started!", "English")
call("/h_save_design", "zz_test_Mia", True, r[1])
call("/refresh_dropdowns")

script = ("Mia: Ryan! Did you hear the news?\nRyan: No, what happened?\n"
          "Note: this line is a stage note and joins the previous speaker.\n"
          "Echo: I am the same voice but without a transcript.\nMia: We won the contest!")
call("/h_find", script)
names = ["Mia", "Ryan", "Note", "Echo"] + [""] * 4
picks = ["zz_test_Mia", "zz_test_Ryan", "(not a character)", "zz_test_RyanX"] + [None] * 4
call("/h_convo", script, "Auto", 0.45, *names, *picks)                      # Auto + mixed x-vector/ICL batch
call("/h_convo", script + "\nBob: Surprise!", "Auto", 0.45, *names, *picks, expect_error=True)  # new character

txt = ROOT / "cache" / "tmp" / "zz_test.txt"; txt.parent.mkdir(parents=True, exist_ok=True); txt.write_text("Line one.\n\nLine two.", encoding="utf-8")
call("/h_load_txt", handle_file(str(txt)))
call("/h_delete", "zz_test_RyanX", False, expect_error=True)                 # not confirmed
for v in ("zz_test_Ryan", "zz_test_RyanX", "zz_test_Mia"):
    call("/h_delete", v, True)
print("remaining voices:", [p.name for p in (ROOT / "voices").iterdir()])
