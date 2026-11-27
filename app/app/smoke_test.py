import numpy as np, soundfile as sf, os, tts_core
t = np.arange(24000 * 8) / 24000
sig = 0.3 * np.sin(2 * np.pi * 120 * t) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t)) + 0.05 * np.random.randn(len(t))
sf.write("ref_test.wav", sig.astype("float32"), 24000)
tts_core.synthesize("اهلا بيكم في دقيقة مع شيفو. النهارده هحكيلكم حكاية.", "ref_test.wav", "out_test.wav", log=lambda s: print(s, flush=True))
d, sr = sf.read("out_test.wav")
print("seconds of audio:", len(d) / sr)
assert len(d) / sr > 2
