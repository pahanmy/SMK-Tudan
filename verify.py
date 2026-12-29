"""Semakan: skrip kekal 100%, dan tiada kapsyen/grafik menindih wajah (YuNet)."""
import json, re, sys
from html.parser import HTMLParser
sys.path.insert(0, ".")
from script import SEGMENTS
ORIG = open("skrip_asal.txt", encoding="utf8").read()
norm = lambda s: re.sub(r"\s+", " ", s).strip()
mine = norm(" ".join(s["text"].replace("*", "").replace("|", " ") for s in SEGMENTS))
PEMBETULAN = [("Yang Berhormat Chiew, Yang Berhormat Lee, Yang Berhormat Timbalan Menteri Pendidikan serta Datu Mashitah.",      # nama penuh daripada pengguna
    "Yang Berhormat Chiew Choon Man, Yang Berhormat Dato Sri Lee Kim Shin, Yang Berhormat Datuk Mohamad bin Alamin, Timbalan Menteri Pendidikan II Malaysia, "
    "serta Datuk Masyati binti Abang Ibrahim dari Kementerian Pendidikan Malaysia.")]
PEMBETULAN.append(("SMK Tudan. Penantian", "SMK TUDAN. Penantian"))
for a, b in PEMBETULAN: assert a in norm(ORIG); ORIG = norm(ORIG).replace(a, b)
print("Skrip sama 100% (selain pembetulan nama):", mine == norm(ORIG), "|", len(mine.split()), "perkataan")
if len(sys.argv) > 1:
    import cv2
    vid, model = sys.argv[1:3]
    boxes = []                       # (mula, tamat, x0,y0,x1,y1, nama) dalam ruang 1920x1080
    for m in re.finditer(r'<div id="(\w+)" class="clip (cap(?: alt)?|label)" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>(.*?)</div>', open("index.html").read()):
        i, c, a, d, h = m.groups(); a, d = float(a), float(d); txt = re.sub("<[^>]+>", "", h)
        w = len(txt) * 28
        boxes.append((a, a + d, *((960 - w / 2, 885, 960 + w / 2, 975) if c.startswith("cap") else (120, 120, 130 + len(txt) * 32, 200)), i))
    tot = float(re.search(r'data-duration="([\d.]+)"', open("index.html").read())[1])
    boxes.append((0, tot, 1670, 30, 1880, 90, "PREVIEW"))
    cap = cv2.VideoCapture(vid); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4)); k = 1920 / W
    det = cv2.FaceDetectorYN.create(model, "", (W, H), .7); n = seen = 0; hits = {}
    while cap.grab():
        n += 1
        if n % 15: continue
        t = n / fps; _, f = cap.retrieve(); _, r = det.detect(f)
        for q in (r if r is not None else []):
            seen += 1; x, y, w, h = q[:4] * k
            for a, b, x0, y0, x1, y1, i in boxes:
                if a <= t < b and x < x1 and x + w > x0 and y < y1 and y + h > y0: hits.setdefault(i, []).append((round(t, 1), int(x), int(y), int(w), int(h)))
    print("bingkai disemak:", n // 15, "| wajah dikesan:", seen, "| pertindihan:", hits or "tiada")
