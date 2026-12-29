"""Kesan bunyi halus, disintesis sendiri (tiada muzik, tiada sampel berhak cipta)."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); SR = 48000
rng = np.random.default_rng(7)


def band(n, f0, f1, width=0.9):
    """Hingar dengan jalur frekuensi bergerak f0->f1 (overlap-add FFT)."""
    N, H = 2048, 512
    out = np.zeros((n + N, 2)); w = np.hanning(N); fr = np.fft.rfftfreq(N, 1 / SR) + 1
    for i in range(0, n, H):
        c = f0 * (f1 / f0) ** (i / n)
        env = np.exp(-(np.log2(fr / c) / width) ** 2)
        for ch in range(2):
            out[i:i + N, ch] += np.fft.irfft(np.fft.rfft(rng.standard_normal(N) * w) * env) * w
    out = out[:n]
    return out / (np.abs(out).max() + 1e-9)


def whoosh(d=1.1, f0=250, f1=1500, peak=.5):
    n = int(d * SR); x = np.linspace(0, 1, n)
    env = np.where(x < peak, np.sin(np.pi / 2 * x / peak) ** 2, np.cos(np.pi / 2 * (x - peak) / (1 - peak)) ** 2)
    pan = np.stack([np.cos(x * np.pi / 2 * .6 + .16), np.sin(x * np.pi / 2 * .6 + .16)], 1) * 1.2
    return band(n, f0, f1) * env[:, None] * pan


def impact(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR
    f = 42 + 30 * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) * np.minimum(1, t / .012)
    air = band(n, 500, 120, 1.2) * (np.exp(-t * 4.5) * np.minimum(1, t / .02))[:, None] * .35
    y = body[:, None] * .8 + air
    return y * np.minimum(1, (d - t) / .3)[:, None]


def tick():
    n = int(.16 * SR); t = np.arange(n) / SR
    return band(n, 2600, 1700, .5) * (np.exp(-t * 42) * np.minimum(1, t / .003))[:, None]


K = dict(whoosh=(whoosh(), .17), soft=(whoosh(.9, 180, 700, .55), .12), rise=(whoosh(1.8, 160, 1900, .85), .15),
         impact=(impact(), .26), tick=(tick(), .10))
OFF = dict(whoosh=-.5, soft=-.45, rise=-1.5, impact=0, tick=0)
b = json.load(open(f"{ROOT}/build/cues.json"))
mix = np.zeros((int(b["total"] * SR) + SR, 2))
for t, k in b["cues"]:
    y, g = K[k]; i = max(0, int((t + OFF[k]) * SR)); e = min(len(mix), i + len(y)); mix[i:e] += y[:e - i] * g
mix = mix[:int(b["total"] * SR)]
pk = np.abs(mix).max(); mix *= min(1, .30 / pk)          # siling ~ -10.5 dBFS
os.makedirs(f"{ROOT}/assets/sfx", exist_ok=True)
with wave.open(f"{ROOT}/assets/sfx/sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx:", len(b["cues"]), "cue, puncak %.1f dBFS" % (20 * np.log10(np.abs(mix).max())))
