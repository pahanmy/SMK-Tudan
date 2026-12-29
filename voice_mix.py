"""Susun ayat mengikut build/voice.json dan master: EQ lembut, pemampat ringan, -16 LUFS, puncak < -1.5 dBTP."""
import json, os, re, subprocess, wave
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); b = json.load(open(f"{ROOT}/build/voice.json"))
rd = lambda p: wave.open(p, "rb")
sr = rd(f"{ROOT}/{b['place'][0]['file']}").getframerate(); mix = np.zeros(int(b["total"] * sr)); last = 0
for p in b["place"]:
    y = np.frombuffer(rd(f"{ROOT}/{p['file']}").readframes(-1), "<i2").astype(float) / 32768
    if len(b["place"]) > 30: y *= 10 ** (-20 / 20) / np.sqrt(np.mean(y[np.abs(y) > .02] ** 2))        # suara AI per ayat: samakan kelantangan
    i = int(p["at"] * sr); assert i >= last, f"bertindih: {p}"; mix[i:i + len(y)] += y; last = i + len(y)
raw = f"{ROOT}/build/voice_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix * .7, -1, 1) * 32767).astype("<i2").tobytes())
eq = "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.2,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150,aresample=48000"
m = json.loads(re.search(r"\{[^{}]*\}\s*$", subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", eq + ",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)[0])
gain = -19.01 - float(m["input_i"])                    # -3 dB: mono disalin ke dua saluran
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"{eq},volume={gain:.2f}dB,alimiter=limit=0.8:level=0,pan=stereo|c0=c0|c1=c0", "-c:a", "pcm_s16le", f"{ROOT}/vo/voice.wav"], check=True)
print("suara siap, gain %.1f dB" % gain)
