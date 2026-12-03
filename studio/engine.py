"""Voice Studio engine: voice library, text splitting, batched generation, stitching.

No UI code here, so everything can be tested headlessly. The Gradio app (app.py) is a thin layer on top.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import shutil
import threading
import time
from dataclasses import asdict
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
import torch

ROOT = Path(__file__).resolve().parent.parent          # D:\Voices
MODELS_DIR = ROOT / "models"
VOICES_DIR = ROOT / "voices"
OUTPUTS_DIR = ROOT / "outputs"
MODEL_PATHS = {
    "design": MODELS_DIR / "Qwen3-TTS-12Hz-1.7B-VoiceDesign",
    "base": MODELS_DIR / "Qwen3-TTS-12Hz-1.7B-Base",
}

# Keep only one model on the GPU at a time (default). Both resident = 8.4 GB of weights, and a 4-line batch on top
# peaked at 11.3 GB allocated / 13.6 GB reserved on the 12 GB RTX 3080 Ti, spilling into slow shared memory.
# Set VOICES_ONE_MODEL=0 to keep both loaded (only on a 16 GB+ card).
KEEP_ONE_MODEL = os.environ.get("VOICES_ONE_MODEL", "1") == "1"
BATCH_SIZE = int(os.environ.get("VOICES_BATCH", "4"))
MAX_CHUNK_CHARS = 250
REF_MIN_S, REF_WARN_S, REF_MAX_S = 2.0, 20.0, 40.0

Progress = Optional[Callable[[float, str], None]]

for d in (VOICES_DIR, OUTPUTS_DIR):
    d.mkdir(parents=True, exist_ok=True)


# ----------------------------------------------------------------------------- languages
def languages() -> List[str]:
    """Language names the model accepts (lowercase), 'auto' first. Read from config so no model load is needed."""
    try:
        cfg = json.loads((MODEL_PATHS["base"] / "config.json").read_text(encoding="utf-8"))

        def find(o):
            if isinstance(o, dict):
                if "codec_language_id" in o:
                    return o["codec_language_id"]
                for v in o.values():
                    r = find(v)
                    if r:
                        return r
            return None

        langs = sorted(k for k in (find(cfg) or {}) if "dialect" not in k)
    except Exception:
        langs = ["chinese", "english", "french", "german", "italian", "japanese",
                 "korean", "portuguese", "russian", "spanish"]
    return ["auto"] + langs


# ----------------------------------------------------------------------------- models
_models: Dict[str, object] = {}
_gpu_lock = threading.RLock()


def get_model(kind: str):
    from qwen_tts import Qwen3TTSModel

    with _gpu_lock:
        if kind in _models:
            return _models[kind]
        if KEEP_ONE_MODEL:
            for k in list(_models):
                del _models[k]
            torch.cuda.empty_cache()
        _models[kind] = Qwen3TTSModel.from_pretrained(
            str(MODEL_PATHS[kind]), device_map="cuda:0", dtype=torch.bfloat16
        )
        return _models[kind]


# ----------------------------------------------------------------------------- helpers
def _stamp() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def _slug(text: str, n: int = 30) -> str:
    s = re.sub(r"[^\w\- ]+", "", text, flags=re.UNICODE).strip().replace(" ", "_")
    return (s[:n] or "audio").strip("_")


def _to_mono_float(wav: np.ndarray) -> np.ndarray:
    x = np.asarray(wav)
    if np.issubdtype(x.dtype, np.integer):
        x = x.astype(np.float32) / max(abs(np.iinfo(x.dtype).min), np.iinfo(x.dtype).max)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=-1 if x.shape[-1] <= 8 else 0)
    peak = float(np.max(np.abs(x))) if x.size else 0.0
    if peak > 1.0:
        x = x / peak
    return x


def _weight(text: str) -> float:
    """Rough 'Latin-character equivalents': CJK/kana/hangul chars take ~3x longer to say."""
    cjk = len(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))
    return cjk * 3 + (len(text) - cjk)


def _max_tokens(text: str) -> int:
    # 12 Hz codec: 12 tokens per second of audio. Allow ~0.2 s per Latin char + 6 s slack.
    return int((_weight(text) * 0.2 + 6) * 12)


def _looks_wrong(text: str, n_samples: int, sr: int) -> bool:
    dur = n_samples / sr
    w = _weight(text)
    return dur < 0.25 or dur > w * 0.2 + 5


# ----------------------------------------------------------------------------- voice library
_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}


def safe_name(name: str) -> str:
    n = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", (name or "")).strip()
    n = re.sub(r"\s+", " ", n).strip(" .")[:40].strip(" .")
    if not n or n in (".", "..") or n.lower() in _RESERVED:
        raise ValueError("Please give the voice a name (letters/numbers; no \\ / : * ? \" < > |).")
    return n


def _voice_dir(name: str) -> Path:
    p = (VOICES_DIR / safe_name(name)).resolve()
    if p.parent != VOICES_DIR.resolve():
        raise ValueError("Invalid voice name.")
    return p


def list_voices() -> List[str]:
    if not VOICES_DIR.exists():
        return []
    return sorted((p.name for p in VOICES_DIR.iterdir() if (p / "voice.json").exists()), key=str.lower)


def voice_info(name: str) -> dict:
    d = _voice_dir(name)
    return json.loads((d / "voice.json").read_text(encoding="utf-8"))


def voice_reference_path(name: str) -> str:
    return str(_voice_dir(name) / "reference.wav")


_prompt_cache: Dict[str, list] = {}


def _build_prompt(name: str):
    from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem  # noqa: F401  (type only)

    info = voice_info(name)
    wav, sr = sf.read(voice_reference_path(name), dtype="float32")
    base = get_model("base")
    xvec = bool(info.get("x_vector_only", False))
    with _gpu_lock:
        items = base.create_voice_clone_prompt(
            ref_audio=(_to_mono_float(wav), int(sr)),
            ref_text=None if xvec else info["ref_text"],
            x_vector_only_mode=xvec,
        )
    # prompt.pt is only a cache; reference.wav + voice.json are the source of truth.
    try:
        torch.save({"qwen_tts_version": _qwen_version(), "items": [asdict(it) for it in items]},
                   _voice_dir(name) / "prompt.pt")
    except Exception:
        pass
    return items


def _qwen_version() -> str:
    try:
        from importlib.metadata import version
        return version("qwen-tts")
    except Exception:
        return "?"


def _load_prompt(name: str):
    from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem

    if name in _prompt_cache:
        return _prompt_cache[name]
    items = None
    pt = _voice_dir(name) / "prompt.pt"
    if pt.exists():
        try:
            payload = torch.load(pt, map_location="cpu", weights_only=True)
            if payload.get("qwen_tts_version") == _qwen_version():
                items = []
                for d in payload["items"]:
                    rc = d.get("ref_code")
                    items.append(VoiceClonePromptItem(
                        ref_code=None if rc is None else torch.as_tensor(rc),
                        ref_spk_embedding=torch.as_tensor(d["ref_spk_embedding"]),
                        x_vector_only_mode=bool(d["x_vector_only_mode"]),
                        icl_mode=bool(d["icl_mode"]),
                        ref_text=d.get("ref_text"),
                    ))
        except Exception:
            items = None
    if items is None:
        items = _build_prompt(name)
    _prompt_cache[name] = items
    return items


def save_voice(name: str, wav: np.ndarray, sr: int, ref_text: str, *, description: str = "",
               language: str = "auto", source: str = "design", x_vector_only: bool = False,
               overwrite: bool = False) -> str:
    """Save a voice to the library. Returns a status message. Raises ValueError on bad input."""
    name = safe_name(name)
    wav = _to_mono_float(wav)
    dur = len(wav) / sr
    if dur < REF_MIN_S:
        raise ValueError(f"The reference clip is too short ({dur:.1f} s). Use at least {REF_MIN_S:.0f} seconds.")
    if dur > REF_MAX_S:
        raise ValueError(f"The reference clip is too long ({dur:.0f} s). Keep it under {REF_WARN_S:.0f} seconds.")
    if not x_vector_only and not (ref_text or "").strip():
        raise ValueError("The exact words spoken in the clip are needed (or tick 'I don't have the transcript').")
    d = _voice_dir(name)
    if d.exists() and not overwrite:
        raise ValueError(f"A voice called '{name}' already exists. Pick another name or tick 'Replace'.")
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    sf.write(d / "reference.wav", wav, sr)
    info = {
        "name": name, "ref_text": (ref_text or "").strip(), "description": description.strip(),
        "language": language, "source": source, "x_vector_only": bool(x_vector_only),
        "created": _dt.datetime.now().isoformat(timespec="seconds"), "ref_seconds": round(dur, 2),
    }
    (d / "voice.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    _prompt_cache.pop(name, None)
    _load_prompt(name)  # build + cache now so errors show up immediately
    msg = f"Saved voice '{name}' ({dur:.1f} s reference)."
    if dur > REF_WARN_S:
        msg += f" Tip: references over {REF_WARN_S:.0f} s make every line slower; 5-15 s is ideal."
    return msg


def delete_voice(name: str) -> str:
    d = _voice_dir(name)
    if not (d / "voice.json").exists():
        raise ValueError(f"No voice called '{name}'.")
    shutil.rmtree(d)
    _prompt_cache.pop(d.name, None)
    return f"Deleted voice '{d.name}'."


# ----------------------------------------------------------------------------- voice design
def design_preview(description: str, text: str, language: str = "auto") -> Tuple[str, float]:
    """Generate a designed-voice sample. Returns (saved wav path, seconds)."""
    if not (description or "").strip():
        raise ValueError("Describe the voice first.")
    if not (text or "").strip():
        raise ValueError("Type a sample sentence for the voice to say.")
    model = get_model("design")
    with _gpu_lock:
        wavs, sr = model.generate_voice_design(text=text.strip(), instruct=description.strip(),
                                               language=language, max_new_tokens=_max_tokens(text))
    out = OUTPUTS_DIR / "designs" / f"{_stamp()}_{_slug(description)}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, wavs[0], sr)
    return str(out), len(wavs[0]) / sr


# ----------------------------------------------------------------------------- text handling
_STAGE = re.compile(r"\[[^\]]*\]|\*[^*\n]+\*")       # [laughs]  *sighs*  -> removed (the model would read them aloud)
_LEAD_PAREN = re.compile(r"^\s*\([^)]*\)\s*")          # "(angrily) Get out!" -> "Get out!"
_SENT = re.compile(r"(?<=[.!?…。！？])[\"'”’)\]]*\s+")


def clean(text: str) -> str:
    text = _STAGE.sub(" ", text)
    text = _LEAD_PAREN.sub("", text)
    return re.sub(r"[ \t]+", " ", text).strip()


def _split_long(sentence: str, limit: int) -> List[str]:
    if len(sentence) <= limit:
        return [sentence]
    parts, cur = [], ""
    for piece in re.split(r"(?<=[,;:，；：])\s*", sentence):
        if len(piece) > limit:  # no commas: split on words
            words, piece_parts, c = piece.split(), [], ""
            for w in words:
                if c and len(c) + 1 + len(w) > limit:
                    piece_parts.append(c); c = w
                else:
                    c = f"{c} {w}".strip()
            if c:
                piece_parts.append(c)
            if cur:
                parts.append(cur); cur = ""
            parts.extend(piece_parts[:-1]); cur = piece_parts[-1] if piece_parts else ""
        elif cur and len(cur) + 1 + len(piece) > limit:
            parts.append(cur); cur = piece
        else:
            cur = f"{cur} {piece}".strip()
    if cur:
        parts.append(cur)
    return parts


def split_text(text: str, limit: int = MAX_CHUNK_CHARS) -> List[Tuple[str, bool]]:
    """Split into chunks of <= limit chars at sentence boundaries.
    Returns [(chunk, ends_paragraph)]."""
    out: List[Tuple[str, bool]] = []
    paragraphs = [p for p in re.split(r"\n\s*\n", text.replace("\r\n", "\n")) if p.strip()]
    for para in paragraphs:
        para = clean(" ".join(para.split("\n")))
        if not para:
            continue
        sentences = [s for s in _SENT.split(para) if s.strip()]
        chunks, cur = [], ""
        for s in sentences:
            for piece in _split_long(s.strip(), limit):
                if cur and len(cur) + 1 + len(piece) > limit:
                    chunks.append(cur); cur = piece
                else:
                    cur = f"{cur} {piece}".strip()
        if cur:
            chunks.append(cur)
        out.extend((c, i == len(chunks) - 1) for i, c in enumerate(chunks))
    return out


_LABEL = re.compile(r"^\s*([^\W\d_][\w .'\-]{0,29}?)\s*:\s*(.*)$", re.UNICODE)


def detect_speakers(script: str) -> List[str]:
    """Names used as 'Name: line' at the start of lines, in order of first appearance."""
    seen: Dict[str, str] = {}
    for line in script.splitlines():
        m = _LABEL.match(line)
        if m and len(m.group(1).split()) <= 3:
            key = m.group(1).strip().lower()
            seen.setdefault(key, m.group(1).strip())
    return list(seen.values())


def parse_conversation(script: str, cast: Dict[str, str]) -> List[Tuple[str, str]]:
    """Return [(voice_name, line_text)]. Lines without a known 'Name:' continue the previous speaker."""
    cast_l = {k.strip().lower(): v for k, v in cast.items() if k.strip()}
    turns: List[List[str]] = []
    for n, raw in enumerate(script.replace("\r\n", "\n").split("\n"), 1):
        if not raw.strip():
            continue
        m = _LABEL.match(raw)
        if m and m.group(1).strip().lower() in cast_l:
            turns.append([cast_l[m.group(1).strip().lower()], m.group(2)])
        elif turns:
            turns[-1][1] += " " + raw.strip()
        else:
            raise ValueError(f"Line {n} doesn't start with a character name from the cast: {raw.strip()[:60]!r}")
    out = [(v, clean(t)) for v, t in turns]
    return [(v, t) for v, t in out if t]


# ----------------------------------------------------------------------------- generation
def _generate_items(items: List[Tuple[str, str, str]], job_dir: Path, progress: Progress = None) -> List[np.ndarray]:
    """items: [(voice_name, text, language)] -> list of float32 wavs (24 kHz), in order.
    Each finished piece is written to job_dir/part_###.wav immediately."""
    base = get_model("base")
    prompts = {v: _load_prompt(v) for v in {v for v, _, _ in items}}
    results: List[Optional[np.ndarray]] = [None] * len(items)
    order = sorted(range(len(items)), key=lambda i: _weight(items[i][1]))  # similar lengths batch together
    batches = [order[i:i + BATCH_SIZE] for i in range(0, len(order), BATCH_SIZE)]
    done = 0
    sr_out = 24000

    def run(idxs: List[int]):
        texts = [items[i][1] for i in idxs]
        with _gpu_lock:
            wavs, sr = base.generate_voice_clone(
                text=texts,
                language=[items[i][2] for i in idxs],
                voice_clone_prompt=[prompts[items[i][0]][0] for i in idxs],
                max_new_tokens=max(_max_tokens(t) for t in texts),
            )
        return wavs, sr

    for b in batches:
        wavs, sr_out = run(b)
        for i, w in zip(b, wavs):
            if _looks_wrong(items[i][1], len(w), sr_out):        # runaway/empty: retry alone once
                w2, _ = run([i])
                w = w2[0]
            results[i] = np.asarray(w, dtype=np.float32)
            sf.write(job_dir / f"part_{i + 1:03d}.wav", results[i], sr_out)
        done += len(b)
        if progress:
            progress(done / len(items), f"Generated {done} of {len(items)} pieces")
    return results  # type: ignore[return-value]


def _fade(w: np.ndarray, sr: int, ms: float = 8) -> np.ndarray:
    n = min(int(sr * ms / 1000), len(w) // 2)
    if n > 0:
        w = w.copy()
        ramp = np.linspace(0, 1, n, dtype=np.float32)
        w[:n] *= ramp
        w[-n:] *= ramp[::-1]
    return w


def _stitch(pieces: List[np.ndarray], gaps_s: List[float], sr: int = 24000) -> np.ndarray:
    out = []
    for w, g in zip(pieces, gaps_s):
        out.append(_fade(w, sr))
        if g > 0:
            out.append(np.zeros(int(sr * g), dtype=np.float32))
    return np.concatenate(out) if out else np.zeros(0, dtype=np.float32)


def read_script(voice: str, text: str, language: str = "auto", sentence_pause: float = 0.25,
                paragraph_pause: float = 0.7, progress: Progress = None) -> Tuple[str, str]:
    """Read a long text in one saved voice. Returns (final wav path, summary)."""
    if voice not in list_voices():
        raise ValueError("Pick a voice from My Voices first (design or add one).")
    chunks = split_text(text or "")
    if not chunks:
        raise ValueError("Paste some text to read.")
    lang = language or voice_info(voice).get("language", "auto")
    job = OUTPUTS_DIR / "scripts" / f"{_stamp()}_{_slug(voice)}"
    job.mkdir(parents=True, exist_ok=True)
    (job / "script.txt").write_text(text, encoding="utf-8")
    t = time.time()
    wavs = _generate_items([(voice, c, lang) for c, _ in chunks], job, progress)
    gaps = [paragraph_pause if end_p else sentence_pause for _, end_p in chunks]
    gaps[-1] = 0
    final = _stitch(wavs, gaps)
    out = job.with_suffix(".wav")
    sf.write(out, final, 24000)
    return str(out), (f"Done: {len(final) / 24000:.0f} s of audio from {len(chunks)} pieces "
                      f"in {time.time() - t:.0f} s. Saved to {out}")


def conversation(script: str, cast: Dict[str, str], language: str = "auto", line_pause: float = 0.45,
                 progress: Progress = None, not_characters: Optional[List[str]] = None) -> Tuple[str, str]:
    """Multi-speaker script. cast maps character name -> saved voice name.
    not_characters: labels the user marked as '(not a character)' (their lines join the previous speaker)."""
    voices = set(list_voices())
    cast = {k: v for k, v in cast.items() if (k or "").strip()}
    if not cast:
        raise ValueError("Click 'Find characters' first, then pick a voice for each one.")
    missing = [k for k, v in cast.items() if v not in voices]
    if missing:
        raise ValueError("Pick a voice for: " + ", ".join(missing))
    known = {k.strip().lower() for k in cast} | {n.strip().lower() for n in (not_characters or [])}
    new = [n for n in detect_speakers(script or "") if n.lower() not in known]
    if new:
        raise ValueError(f"New name(s) in the script that aren't in the cast: {', '.join(new)}. "
                         "Click 'Find characters' again and pick a voice (or '(not a character)').")
    turns = parse_conversation(script or "", cast)
    if not turns:
        raise ValueError("Write the conversation as lines like  Mia: Hello there!")
    items, gaps = [], []
    for voice, line in turns:
        pieces = split_text(line)
        for j, (c, _) in enumerate(pieces):
            items.append((voice, c, language))
            gaps.append(line_pause if j == len(pieces) - 1 else 0.2)
    gaps[-1] = 0
    job = OUTPUTS_DIR / "conversations" / f"{_stamp()}_{_slug('_'.join(dict.fromkeys(cast.values())))}"
    job.mkdir(parents=True, exist_ok=True)
    (job / "script.txt").write_text(script, encoding="utf-8")
    (job / "cast.json").write_text(json.dumps(cast, indent=2, ensure_ascii=False), encoding="utf-8")
    t = time.time()
    wavs = _generate_items(items, job, progress)
    final = _stitch(wavs, gaps)
    out = job.with_suffix(".wav")
    sf.write(out, final, 24000)
    return str(out), (f"Done: {len(turns)} lines, {len(set(v for v, _ in turns))} voices, "
                      f"{len(final) / 24000:.0f} s of audio in {time.time() - t:.0f} s. Saved to {out}")
