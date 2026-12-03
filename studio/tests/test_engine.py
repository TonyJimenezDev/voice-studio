"""Headless engine test. Run:  call D:\\Voices\\_env.bat && venv\\Scripts\\python.exe studio\\tests\\test_engine.py [step]
steps: text | design | reload | batch   (default: all)"""
import subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import engine as E  # noqa: E402

import soundfile as sf  # noqa: E402

def vram():
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader"],
                              capture_output=True, text=True).stdout.strip()
    except Exception:
        return "?"

TEST_VOICES = {
    "zz_test_Narrator": ("Calm middle-aged man, warm deep voice, steady unhurried pace, like a documentary narrator.",
                         "Welcome. Tonight we explore the quiet corners of the ocean, where light never reaches."),
    "zz_test_Mia": ("Energetic young woman in her twenties, bright and expressive, quick pace.",
                    "Oh my gosh, you will not believe what just happened to me on the way here!"),
    "zz_test_Grandpa": ("Very old man, raspy and slightly shaky voice, slow and gentle.",
                        "Back in my day, we didn't have much, but we knew how to make it last."),
}

def step_text():
    chunks = E.split_text("First sentence. Second one here!\n\nNew paragraph [laughs] with *sighs* stuff. " + "word " * 120)
    for c, p in chunks:
        print(f"  [{len(c):3d}] para_end={p} :: {c[:70]}")
    assert all(len(c) <= E.MAX_CHUNK_CHARS for c, _ in chunks)
    assert "[laughs]" not in " ".join(c for c, _ in chunks)
    script = "Mia: Hi!\nNote: not a speaker\nGrandpa: (slowly) Hello there.\n10:30 is late\nMia: Ok."
    print("  speakers:", E.detect_speakers(script))
    turns = E.parse_conversation(script, {"Mia": "a", "Grandpa": "b"})
    print("  turns:", turns)
    assert turns[0] == ("a", "Hi! Note: not a speaker") and turns[1] == ("b", "Hello there. 10:30 is late")
    for bad in ["", "..", "CON", "a/b?"]:
        try:
            print("  safe_name", repr(bad), "->", repr(E.safe_name(bad)))
        except ValueError as e:
            print("  safe_name", repr(bad), "rejected:", str(e)[:40])
    print("  languages:", E.languages())

def step_design():
    for name, (desc, text) in TEST_VOICES.items():
        t = time.time()
        path, dur = E.design_preview(desc, text, "english")
        print(f"  designed {name}: {dur:.1f}s audio in {time.time()-t:.1f}s -> {path}")
        wav, sr = sf.read(path, dtype="float32")
        print("  ", E.save_voice(name, wav, sr, text, description=desc, language="english", overwrite=True))
    print("  VRAM after design+base:", vram())

def step_reload():
    # fresh process: prompts must load from prompt.pt
    t = time.time()
    path, msg = E.read_script("zz_test_Narrator",
        "The ocean covers most of our planet. Yet we know so little about it.\n\n"
        "In the deepest trenches, creatures glow with their own light. They hunt, they hide, and they wait.\n\n"
        "Scientists believe there are thousands of species still undiscovered.", "english",
        progress=lambda f, d: print(f"   progress {f:.0%} {d}"))
    print("  script:", msg, f"(wall {time.time()-t:.1f}s)")
    convo = ("Mia: Grandpa! You'll never guess what I found in the attic.\n"
             "Grandpa: Let me guess. My old fishing hat?\n"
             "Mia: No! A box of letters. They're from Grandma.\n"
             "Narrator: The old man went quiet for a long moment.\n"
             "Grandpa: Well now. I haven't seen those in fifty years.")
    cast = {n: f"zz_test_{n}" for n in E.detect_speakers(convo)}
    path, msg = E.conversation(convo, cast, "english", progress=lambda f, d: print(f"   progress {f:.0%} {d}"))
    print("  convo:", msg)
    print("  VRAM:", vram())

def step_batch():
    texts = ["Yes.", "I think we should leave before the storm gets any worse out there.",
             "Did you hear that noise coming from the kitchen just now?", "Absolutely not, under no circumstances."]
    items = [("zz_test_Mia", t, "english") for t in texts]
    job = E.OUTPUTS_DIR / "zz_test_batch"; job.mkdir(exist_ok=True)
    for bs in (4, 1):
        E.BATCH_SIZE = bs
        t = time.time()
        wavs = E._generate_items(items, job)
        print(f"  batch={bs}: {time.time()-t:.1f}s  durations=" + ", ".join(f"{len(w)/24000:.2f}" for w in wavs))
        for i, w in enumerate(wavs):
            sf.write(job / f"bs{bs}_{i}.wav", w, 24000)
    print("  VRAM:", vram())

steps = sys.argv[1:] or ["text", "design", "reload", "batch"]
for s in steps:
    print(f"== {s}")
    globals()[f"step_{s}"]()
