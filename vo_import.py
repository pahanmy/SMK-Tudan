"""Potong rakaman narator penuh kepada segmen skrip.  python3 vo_import.py <audio 48k mono.wav> <words.json>
words.json = [[perkataan, mula, tamat], ...] daripada pengecaman suara."""
import difflib, json, os, re, shutil, sys, wave
import numpy as np
from script import SEGMENTS
ROOT = os.path.dirname(os.path.abspath(__file__)); wavp, wj = sys.argv[1:3]
f = wave.open(wavp); SR = f.getframerate(); x = np.frombuffer(f.readframes(-1), "<i2").astype(float) / 32768
MAP = dict(snk="smk", ciu="chiew", chiu="chiew", chun="choon", li="lee", muhammad="mohamad", dato="datuk", dua="ii")   # ejaan pengecaman -> skrip
def N(s): s = re.sub("[^a-z0-9]", "", s.lower()).replace("2", "ii"); return MAP.get(s, s)
H = []
for w, a, b in json.load(open(wj)):                       # "anak" + "-anak" -> satu perkataan
    if w.startswith("-") and H: H[-1] = [H[-1][0] + w, H[-1][1], b]
    elif w.lower() == "disinilah": H += [["Di", a, a + .12], ["sinilah", a + .12, b]]
    else: H.append([w, a, b])
E = [("title", w) for w in "Penantian berakhir, masa depan bermula.".split()] + \
    [(s["id"], w) for s in SEGMENTS for w in s["text"].replace("*", "").replace("|", " ").split()]
exp = [(k, w) for k, w in E if N(w)]
a, b = [N(w) for _, w in exp], [N(h[0]) for h in H]
if a != b:
    for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op[0] != "equal": print("BEZA", op[0], a[op[1]:op[2]], "->", b[op[3]:op[4]])
    sys.exit(1)
print("rakaman = skrip,", len(a), "perkataan")
hop = SR // 100; e = np.sqrt(np.convolve(x ** 2, np.ones(hop * 2) / hop / 2, "same"))[::hop]   # 10 ms
quiet = lambda t0, t1: (int(t0 * 100) + int(np.argmin(np.convolve(e[int(t0 * 100):int(t1 * 100) + 1], np.ones(5), "same")))) / 100
seg, i = [], 0
while i < len(exp):
    j = i
    while j < len(exp) and exp[j][0] == exp[i][0]: j += 1
    seg.append((exp[i][0], i, j)); i = j
cut = [0.0] + [quiet(H[q - 1][2] - .12, max(H[q][1] + .3, H[q - 1][2] + .1)) for _, q, _ in seg[1:]] + [len(x) / SR]
shutil.rmtree(f"{ROOT}/vo/raw", ignore_errors=True); os.makedirs(f"{ROOT}/vo/raw"); T = {}
for n, (k, i, j) in enumerate(seg):
    c0, c1 = cut[n], cut[n + 1]; v = np.where(e[int(c0 * 100):int(c1 * 100)] > .011)[0]
    t0, t1 = max(c0, c0 + v[0] / 100 - .05), min(c1, c0 + v[-1] / 100 + .16)
    y = x[int(t0 * SR):int(t1 * SR)].copy(); m = int(.012 * SR); y[:m] *= np.linspace(0, 1, m); m = int(.05 * SR); y[-m:] *= np.linspace(1, 0, m)
    with wave.open(f"{ROOT}/vo/raw/{k}.wav", "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype("<i2").tobytes())
    ws, q = [], i
    for kk, w in E:
        if kk != k: continue
        if N(w): ws.append([max(.04, H[q][1] - t0), max(.08, H[q][2] - t0)]); q += 1
        else: ws.append([ws[-1][1]] * 2)
    T[k] = [dict(file=f"vo/raw/{k}.wav", dur=round(len(y) / SR, 3), words=[[round(p, 3), round(r, 3)] for p, r in ws])]
json.dump(T, open(f"{ROOT}/vo/timings.json", "w"), indent=0)
print({k: v[0]["dur"] for k, v in T.items()})
