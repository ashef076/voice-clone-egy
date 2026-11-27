import os, re, sys
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE, "nile_model")
SR = 24000
_model = None
_cache = {}


def load_model(log=print):
    global _model
    if _model is not None:
        return _model
    import torch
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
    log("تحميل الموديل...")
    cfg = XttsConfig()
    cfg.load_json(os.path.join(MODEL_DIR, "config.json"))
    m = Xtts.init_from_config(cfg)
    m.load_checkpoint(cfg,
                      checkpoint_path=os.path.join(MODEL_DIR, "model.pth"),
                      vocab_path=os.path.join(MODEL_DIR, "vocab.json"),
                      use_deepspeed=False)
    if torch.cuda.is_available():
        m.cuda()
    m.eval()
    _model = m
    return m


def split_text(text, limit=150):
    parts = [p.strip() for p in re.split(r"(?<=[.!?؟،\n])", text) if p.strip()]
    chunks, cur = [], ""
    for p in parts:
        while len(p) > limit:
            cut = p.rfind(" ", 0, limit)
            cut = cut if cut > 0 else limit
            if cur:
                chunks.append(cur); cur = ""
            chunks.append(p[:cut].strip()); p = p[cut:].strip()
        if len(cur) + len(p) + 1 < limit:
            cur = (cur + " " + p).strip()
        else:
            if cur:
                chunks.append(cur)
            cur = p
    if cur:
        chunks.append(cur)
    return chunks


def clean_reference(ref_path):
    """Mono, 24k, trim silence at the ends, normalize peak, cap at 30s. Returns new path."""
    import soundfile as sf
    d, sr = sf.read(ref_path, dtype="float32", always_2d=True)
    d = d.mean(axis=1)
    if sr != SR:
        n = int(len(d) * SR / sr)
        d = np.interp(np.linspace(0, len(d) - 1, n), np.arange(len(d)), d).astype(np.float32)
    d = d - d.mean()
    thr = 0.02 * max(float(np.abs(d).max()), 1e-6)
    idx = np.where(np.abs(d) > thr)[0]
    if len(idx):
        d = d[max(idx[0] - 2400, 0): idx[-1] + 2400]
    d = d[: SR * 30]
    peak = float(np.abs(d).max())
    if peak > 0:
        d = d * (0.89 / peak)
    out = os.path.join(os.path.dirname(ref_path) or ".", "_ref_clean.wav")
    sf.write(out, d, SR)
    return out


def synthesize(text, ref_path, out_path, log=print, temperature=0.65):
    import torch, soundfile as sf
    m = load_model(log)
    key = (ref_path, os.path.getmtime(ref_path))
    if key not in _cache:
        log("تحليل صوتك...")
        clean = clean_reference(ref_path)
        _cache[key] = m.get_conditioning_latents(audio_path=clean, gpt_cond_len=30, max_ref_length=30)
    lat, emb = _cache[key]
    chunks = split_text(text)
    wavs = []
    for i, c in enumerate(chunks, 1):
        log("جملة %d من %d" % (i, len(chunks)))
        best = None
        for attempt in range(4):
            out = m.inference(c, "ar", lat, emb, temperature=temperature,
                              repetition_penalty=5.0, top_p=0.85, top_k=50)
            w = np.array(out["wav"], dtype=np.float32)
            secs = len(w) / SR
            expect = max(len(c) / 11.0, 0.8)  # rough chars per second
            ok = 0.45 * expect <= secs <= 2.2 * expect and float(np.abs(w).max()) < 1.5
            if ok:
                best = w
                break
            if best is None or abs(secs - expect) < abs(len(best) / SR - expect):
                best = w
            log("جملة %d: بعيد التوليد مرة تانية (%d)" % (i, attempt + 2))
        wavs.append(best)
        wavs.append(np.zeros(int(SR * 0.25), dtype=np.float32))
    audio = np.concatenate(wavs)
    sf.write(out_path, audio, SR)
    log("تم")
    return out_path
