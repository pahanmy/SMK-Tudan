"""Potong, stabilkan dan gred warna setiap syot dalam build/shots.json -> assets/clips/.

Klip dalaman mempunyai tona hijau lampu kalimantang: imbangan putih dikira daripada
piksel terang (dinding/siling) setiap klip, supaya warna kulit kembali semula jadi.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = f"{ROOT}/source", f"{ROOT}/assets/clips"
DRONE = {"0601", "0602", "0605", "0606", "0656"}
EXTERIOR = {"0621", "0622", "0624", "0629", "0635", "0636", "0639", "0640", "0646", "0647", "0648", "0649",
            "0664", "0665", "0623", "0634"}
CRF = os.environ.get("CLIP_CRF", "17")


def run(*a, **k):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", *a], check=True, **k)


def white_gains(path, t):
    raw = run("-ss", str(t), "-i", path, "-frames:v", "1", "-vf", "scale=160:90", "-f", "rawvideo",
              "-pix_fmt", "rgb24", "-", stdout=subprocess.PIPE).stdout
    p = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    y = p @ [.2126, .7152, .0722]
    lo, hi = np.percentile(y, [55, 92])
    m = p[(y >= lo) & (y <= hi)].mean(0)
    g = m.mean() / m
    g = 1 + (g - 1) * 0.72                       # kekalkan sedikit suasana asal
    g = np.clip(g, .8, 1.3)
    return g / (g @ [.2126, .7152, .0722])


def grade(src, path, t):
    if path.endswith("JPG"):                     # foto terlalu cerah: turunkan highlight
        return ("curves=all='0/0.01 0.25/0.2 0.5/0.42 0.75/0.65 1/0.9',"
                "eq=saturation=0.96,colorbalance=bs=.02:rh=.015:bh=-.015,unsharp=5:5:0.35")
    if src in DRONE:
        return ("curves=all='0/0.012 0.25/0.215 0.5/0.475 0.75/0.735 1/0.955',"
                "eq=saturation=0.94,colorbalance=bs=.02:rh=.015:bh=-.015,unsharp=5:5:0.35")
    if src in EXTERIOR:
        return ("curves=all='0/0.012 0.25/0.245 0.5/0.515 0.75/0.765 1/0.965',"
                "eq=saturation=0.97,colorbalance=bs=.02:rh=.015:bh=-.015,unsharp=5:5:0.4")
    r, g, b = white_gains(path, t)
    return (f"colorchannelmixer=rr={r:.3f}:gg={g:.3f}:bb={b:.3f},"
            "curves=all='0/0.01 0.25/0.305 0.5/0.605 0.75/0.83 1/0.97',"
            "eq=saturation=1.06,colorbalance=bs=.015:rh=.015:bh=-.01,unsharp=5:5:0.4")


def one(s):
    dst = f"{OUT}/{s['file']}"
    stamp = dst + ".key"
    key = json.dumps([s["src"], s["in"], s["dur"], CRF, 3 if s["src"] in DRONE | EXTERIOR else 4])
    if os.path.exists(dst) and os.path.exists(stamp):
        o, n = json.loads(open(stamp).read()), json.loads(key)
        if o[:2] == n[:2] and o[3:] == n[3:] and o[2] >= n[2]:     # klip sedia ada cukup panjang
            return
    if s["src"].endswith(".JPG"):
        p = f"{SRC}/DJI_{s['src']}"
        run("-i", p, "-vf", "scale=2880:-2," + grade(s["src"], p, 0), "-q:v", "2", dst)
    else:
        p = f"{SRC}/DJI_{s['src']}.MP4"
        g = grade(s["src"], p, s["in"] + s["dur"] / 2)
        seek = ["-ss", str(s["in"]), "-t", str(round(s["dur"] + 0.1, 3)), "-i", p]
        stab = ""
        if s["src"] not in DRONE:                # hanya klip pegang tangan
            trf = dst + ".trf"
            run(*seek, "-an", "-vf", f"scale=1920:1080:flags=lanczos,vidstabdetect=shakiness=5:accuracy=4:stepsize=12:result='{trf}'", "-f", "null", "-")
            stab = f"scale=1920:1080:flags=lanczos,vidstabtransform=input='{trf}':smoothing=18:optzoom=1:interpol=bicubic,"
        else:
            stab = "scale=1920:1080:flags=lanczos,"
        run(*seek, "-an", "-sn", "-dn", "-vf", stab + g + ",format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", CRF, "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", dst)
        if os.path.exists(dst + ".trf"):
            os.remove(dst + ".trf")
    open(stamp, "w").write(key)


shots = json.load(open(f"{ROOT}/build/shots.json"))
os.makedirs(OUT, exist_ok=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, shots))
print("klip siap:", len(shots))
