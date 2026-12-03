"""Both models resident + worst-case batch (4 x ~250 chars). Also checks batch vs single tails."""
import subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import engine as E  # noqa: E402

def smi():
    return subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()

# tails: RMS of last 0.3 s relative to whole clip (high = speech/junk running into the end)
job = E.OUTPUTS_DIR / "zz_test_batch"; job.mkdir(exist_ok=True)
for f in sorted(job.glob("bs*.wav")):
    w, sr = sf.read(f, dtype="float32")
    tail = w[-int(0.3 * sr):]
    print(f"  {f.name}: dur {len(w)/sr:.2f}s  tail_rms/overall = {np.sqrt((tail**2).mean()) / (np.sqrt((w**2).mean()) + 1e-9):.2f}")

E.get_model("design"); E.get_model("base")
print("  loaded (design then base; with KEEP_ONE_MODEL only base stays):", smi(), " torch alloc GB", round(torch.cuda.memory_allocated() / 1e9, 2))
long = ("The committee met on a grey Tuesday morning to discuss the proposal, which, after months of debate, "
        "had finally reached the floor. Nobody expected it to pass, yet the mood in the room was strangely hopeful, "
        "as if everyone had quietly agreed to try something new for once.")
w0, sr0 = sf.read(str(E.OUTPUTS_DIR / "test_ryan.wav"), dtype="float32")  # made by selftest.py
E.save_voice("zz_test_vram", w0, sr0, "Hello! Your new text to speech system is installed and working.", overwrite=True)
items = [("zz_test_vram", long, "english")] * 4
torch.cuda.reset_peak_memory_stats()
t = time.time()
wavs = E._generate_items(items, job)
print(f"  4x{len(long)} chars: {time.time()-t:.1f}s, durs {[round(len(w)/24000,1) for w in wavs]}")
print("  after batch:", smi(), " torch peak GB", round(torch.cuda.max_memory_allocated() / 1e9, 2),
      " reserved GB", round(torch.cuda.memory_reserved() / 1e9, 2))

E.delete_voice("zz_test_vram")
