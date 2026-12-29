"""Suara narator AI (VITS-yasmin, Bahasa Melayu Malaysia, dijalankan secara lokal).

Paparan kapsyen kekal ejaan asal; SAY hanya membetulkan SEBUTAN untuk model.
Keluaran: vo/raw/<id>.wav + vo/timings.json (masa setiap perkataan, relatif kepada mula segmen).
  VITS_DIR = folder yang mengandungi pakej 'vits' (malaya_speech/torch_model/vits)
  VOICE    = folder model mesolitica/VITS-yasmin
"""
import json, os, re, sys, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ROOT, os.environ["VITS_DIR"]]
from script import SEGMENTS
SR, HOP = 22050, 256
SYM = ["pad", "start", "eos", "-"] + list("!'(),.:;? ") + list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
SAY = {"SMK": "es em kei", "Chiew": "Ciu", "Lee": "Li", "Mashitah": "Masyitah", "SEKOLAH": "Sekolah", "MENENGAH": "Menengah",
       "KEBANGSAAN": "Kebangsaan", "TUDAN": "Tudan", "MIRI": "Miri", "SARAWAK": "Sarawak"}
SPEED = float(os.environ.get("VO_LENGTH", "1.08")); NSEED = int(os.environ.get("VO_TAKES", "4"))


def sentences(text):
    """[[perkataan asal...], ...] – satu ayat setiap satu."""
    out = [[]]
    for w in text.replace("*", "").replace("|", " ").split():
        out[-1].append(w)
        if re.search(r"[.!]$", w): out.append([])
    return [s for s in out if s]


def tokens(words):
    """ids + julat [a,b) id bagi setiap perkataan."""
    s, span = "", []
    for w in words:
        core = w.strip(".,!"); tail = w[len(w.rstrip(".,!")):]
        if core == "–": span.append((len(s), len(s))); s = s.rstrip() + " , "; continue
        say = SAY.get(core, core).replace("-", " - ")
        a = len(s); s += say; span.append((a, len(s)))
        p = "." if "..." in tail else tail[:1]
        s += f" {p} " if p else " "
    s = s.strip()
    if s[-1] not in ".!": s += " ."
    ids = [1] + [SYM.index(c) for c in s] + [2]
    while len(ids) % 8: ids.append(0)
    return ids, span


def synth(job):
    import torch
    torch.set_num_threads(1)
    from vits.model_infer import SynthesizerTrn
    key, words = job
    h = json.load(open(os.environ["VOICE"] + "/config.json"))
    m = SynthesizerTrn(len(SYM), 513, 32, **h["model"]).eval()
    m.load_state_dict(torch.load(os.environ["VOICE"] + "/model.pth", map_location="cpu", weights_only=True))
    ids, span = tokens(words); x = [0] * (2 * len(ids) + 1); x[1::2] = ids; res = []
    for k in range(NSEED):
        torch.manual_seed(100 + k)
        with torch.no_grad():
            o, attn, _, _ = m.infer(torch.tensor([x]), torch.tensor([len(x)]), noise_scale=.5, noise_scale_w=.45, length_scale=SPEED)
        y = o[0, 0].numpy(); al = attn[0, 0].numpy()                     # [bingkai, token]
        dur = al.sum(0) if al.shape[1] == len(x) else al.sum(1)
        c = np.concatenate([[0], np.cumsum(dur)]) * HOP / SR
        T = []
        for a, b in span:                                                # id ke-i berada di x[2(i+1)+1]
            T.append([float(c[2 * (a + 1) + 1]), float(c[2 * (b + 1)] if b > a else c[2 * (a + 1) + 1])])
        end = T[-1][1] + .22; y = y[:int(end * SR)].copy(); n = int(.06 * SR); y[-n:] *= np.linspace(1, 0, n)
        # buang senyap di awal
        lead = max(0, T[0][0] - .02); y = y[int(lead * SR):]; T = [[a - lead, b - lead] for a, b in T]
        p = f"{ROOT}/vo/takes/{key}_{k}.wav"
        with wave.open(p, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y / np.abs(y).max() * .9, -1, 1) * 32767).astype("<i2").tobytes())
        res.append(dict(file=p, words=T, dur=len(y) / SR))
    return key, words, res


if __name__ == "__main__":
    os.makedirs(f"{ROOT}/vo/takes", exist_ok=True)
    jobs = [(f"{s['id']}-{i}", w) for s in SEGMENTS for i, w in enumerate(sentences(s["text"]))]
    with ProcessPoolExecutor(4) as ex: R = {k: dict(words=w, takes=r) for k, w, r in ex.map(synth, jobs)}
    json.dump(R, open(f"{ROOT}/vo/takes.json", "w"), indent=1)
    print(len(R), "ayat,", sum(r["takes"][0]["dur"] for r in R.values()).__round__(1), "saat suara")
