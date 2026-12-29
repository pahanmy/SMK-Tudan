"""Bina index.html (HyperFrames) daripada script.py.

PREVIEW=1 (lalai)  : tera kecil PREVIEW + kod masa di penjuru.
vo/timings.json    : jika wujud {"id": [{"file", "dur", "words": [[mula, tamat], ...]}, ...]} (satu entri setiap ayat,
                     masa relatif kepada fail) – masa sebenar suara menggantikan anggaran. Kedudukan ditulis ke
                     build/voice.json untuk voice_mix.py, yang menghasilkan vo/voice.wav.
"""
import html, json, os, re
from script import KAD_MASA, PEMIMPIN, SEGMENTS
ROOT = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f"{ROOT}/build", exist_ok=True)
PREVIEW = os.environ.get("PREVIEW", "1") == "1"
XF = 0.55                   # tempoh peralihan
RATE = 5.9                  # suku kata/saat – rentak bacaan dokumentari
LEN = json.load(open(f"{ROOT}/lengths.json"))
VO = json.load(open(f"{ROOT}/vo/timings.json")) if os.path.exists(f"{ROOT}/vo/timings.json") else None


def syl(w):
    if re.fullmatch(r"[A-Z]{2,4}", w.strip(".,!–")) and not re.search("[AEIOU].*[AEIOU]", w): return 3
    return max(1, len(re.findall(r"[aeiou]", re.sub("ai|au|oi", "a", w.lower()))))


t, segs, shots, cues, place = 0.0, [], [], [], []
PAUSE = 0.42                # jeda antara ayat dalam segmen yang sama
for s in SEGMENTS:
    s = dict(s); start = t; cur = t + s.get("pre", 0.35)
    chunks = []; wi = 0; spoken = []
    if VO and s["text"]:
        p = cur
        for k, u in enumerate(VO[s["id"]]):
            place.append(dict(file=u["file"], at=round(p, 3)))
            spoken += [[p + a, p + b] for a, b in u["words"]]; p += u["dur"] + PAUSE
    for ch in [c.strip() for c in s["text"].split("|") if c.strip()]:
        ws, hl = [], False
        for tok in ch.split():
            on = hl or tok.startswith("*") or "*" in tok
            if tok.count("*") == 1: hl = not hl
            w = tok.replace("*", "")
            d = syl(w) / RATE + 0.03
            if VO: a, b = spoken[wi]
            else: a, b = cur, cur + d
            ws.append(dict(w=w, a=round(a, 3), b=round(b, 3), hl=on)); wi += 1
            cur = b + (.42 if w.endswith("...") else .34 if re.search(r"[.!]$", w) else .2 if w.endswith(",") else 0)
        cur += .06
        chunks.append(ws)
    if VO and s["id"] == "title" and "title" in VO:   # tajuk turut dibaca oleh narator
        u = VO["title"][0]; s["say"] = start + .75; place.append(dict(file=u["file"], at=round(s["say"], 3)))
        s["line2"] = s["say"] + u["words"][2][0]; s["hold"] = .4 + u["dur"] + .9
    end = cur + s.get("gap", .5) + s.get("hold", 0)
    s.update(start=round(start, 3), end=round(end, 3), chunks=chunks); segs.append(s); t = end
TOTAL = round(t, 2)
json.dump([[w['w'], w['a'], w['b']] for s in segs for c in s['chunks'] for w in c], open(f"{ROOT}/build/words.json", "w"))

problems = []
for i, s in enumerate(segs):
    W = sum(x[2] for x in s["shots"]); c = s["start"]; D = s["end"] - s["start"]
    if s["id"] == "inilah":                          # dedahkan tajuk tepat ketika nama sekolah disebut
        f = (s["chunks"][0][1]["a"] - .35 - c) / D
        s["shots"] = [(*x[:2], w, *x[3:]) for x, w in zip(s["shots"], (f, 1 - f))]; W = 1
    for j, (src, tin, w, mv, tr) in enumerate(s["shots"]):
        d = D * w / W; last = i == len(segs) - 1 and j == len(s["shots"]) - 1
        dur = d + (0 if last else XF)                 # ekor bertindih di bawah syot berikut
        n = len(shots); jpg = src.endswith("JPG") or src.startswith("FOTO")
        if not jpg and tin + dur > LEN[src]:
            alt = LEN[src] - dur - .05
            if alt < 0: problems.append(f"{s['id']} {src}: perlu {dur:.1f}s, klip {LEN[src]:.1f}s")
            tin = max(0, alt)
        shots.append(dict(n=n, seg=s["id"], src=src, **{"in": round(tin, 3)}, start=round(c, 3), dur=round(min(dur, TOTAL - c), 3),
                          body=round(d, 3), mv=mv, tr=tr, file=f"s{n:02d}_{src.replace('.JPG','')}" + (".jpg" if jpg else ".mp4")))
        if n: cues.append([round(c + XF / 2, 3), {"fade": "soft", "zoom": "whoosh", "wipe": "whoosh", "push": "whoosh"}[tr]])
        c += d
if problems: print("KLIP TERLALU PENDEK:\n  " + "\n  ".join(problems))
json.dump(dict(total=TOTAL, place=place, segs=[[s["id"], s["start"], s["end"]] for s in segs]), open(f"{ROOT}/build/voice.json", "w"), indent=1)

S = {s["id"]: s for s in segs}
def wt(sid, word, k=0):
    """Masa sesuatu perkataan disebut."""
    return [w["a"] for c in S[sid]["chunks"] for w in c if word.lower() in w["w"].lower()][k]

kad = []                    # kad video garis masa
_t = [wt("sebalik", "perancangan"), wt("sebalik", "usaha"), wt("sebalik", "komitmen"), wt("penantian", "titik")]
for q, ((src, tin), a) in enumerate(zip(KAD_MASA, _t)):
    d = min(S["penantian"]["end"] + .2 - a, LEN[src] - tin - .1)
    kad.append(dict(n=q, seg="kad", src=src, **{"in": tin}, start=round(a - .25, 3), dur=round(d, 3), file=f"k{q}_{src}.mp4"))
json.dump([s for s in shots if not s["src"].startswith("FOTO")] + kad, open(f"{ROOT}/build/shots.json", "w"), indent=1)

H, J = [], []        # html, js
def clip(id, a, b, cls, inner, z=20):
    H.append(f'<div id="{id}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="{z}" style="z-index:{z+100}">{inner}</div>')
def tw(sel, fr, to, at, d, ease="power3.out"):
    J.append(f'tl.fromTo({json.dumps(sel)},{json.dumps(fr)},{json.dumps({**to,"duration":round(d,3),"ease":ease,"immediateRender":True})},{at:.3f});')
def out(sel, at, d=.45, **to):
    J.append(f'tl.to({json.dumps(sel)},{json.dumps({"opacity":0,"duration":d,"ease":"power2.in",**to})},{at:.3f});')

# ---------------- SYOT ----------------
for s in shots:
    i, a, d = f"s{s['n']:02d}", s["start"], s["dur"]
    attr = f'id="{i}v" class="clip media" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="{s["n"]%2}" src="assets/clips/{s["file"]}"'
    m = f'<img {attr} alt="">' if s["file"].endswith("jpg") else f'<video {attr} data-media-start="0" muted playsinline></video>'
    if s["src"].startswith("FOTO"):                  # gambar 4:3 pengguna: bingkai penuh tanpa potong, latar kabur
        at = lambda k, c: f'<img id="{i}{k}" class="clip {c}" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="{s["n"]%2}" src="assets/foto/{s["src"][4:]}.jpg" alt="">'
        m = at("b", "media blurbg") + ("" if s["seg"] == "antara" else f'<div class="tint"></div><div id="{i}f" class="frame big">{at("v", "media")}</div>')
        if s["seg"] != "antara": tw(f"#{i}f", dict(scale=.9, rotationY=-9, y=30), dict(scale=1.03, rotationY=3, y=0), a, d, "power2.out")
    H.append(f'<div id="{i}" class="shot" style="z-index:{s["n"]+1}"><div id="{i}k" class="kb" data-layout-allow-overflow>{m}</div></div>')
    photo = s["file"].endswith("jpg"); z0, z1 = (1.0, 1.13)
    f, g = {"in": (dict(scale=z0), dict(scale=z1)), "out": (dict(scale=1.12), dict(scale=1.0)),
            "left": (dict(scale=1.12, xPercent=4.5), dict(scale=1.12, xPercent=-4.5)),
            "right": (dict(scale=1.12, xPercent=-4.5), dict(scale=1.12, xPercent=4.5)),
            "up": (dict(scale=1.08, yPercent=2.2), dict(scale=1.04, yPercent=-1))}[s["mv"]]
    tw(f"#{i}k", f, g, a, d, "sine.out" if s["tr"] in ("push", "zoom") else "none")
    if s["n"] == 0: tw(f"#{i}", dict(opacity=0), dict(opacity=1), a, 1.6, "power1.inOut")
    elif s["tr"] == "fade": tw(f"#{i}", dict(opacity=0), dict(opacity=1), a, XF, "power1.inOut")
    elif s["tr"] == "zoom":
        tw(f"#{i}", dict(opacity=0, scale=1.28), dict(opacity=1, scale=1), a, XF + .1, "power3.out")
    elif s["tr"] == "push":                          # tolak pantas; arah berselang-seli
        k = 1 if s["n"] % 2 else -1
        tw(f"#{i}", dict(xPercent=100 * k), dict(xPercent=0), a, XF, "power3.inOut")
        J.append(f'tl.to("#s{s["n"]-1:02d}",{{xPercent:{-32*k},duration:{XF},ease:"power3.inOut"}},{a:.3f});')
    else:
        tw(f"#{i}", dict(clipPath="polygon(0% 0%,0% 0%,-20% 100%,-20% 100%)"), dict(clipPath="polygon(0% 0%,120% 0%,100% 100%,-20% 100%)"), a, XF, "power2.inOut")
        clip(f"{i}w", a, a + XF, "sweep", "<i></i>", 70)
        tw(f"#{i}w i", dict(xPercent=-60, opacity=.9), dict(xPercent=1300, opacity=.2), a, XF, "power2.inOut")

# ---------------- KAPSYEN ----------------
NOCAP = {"hook", "title", "reveal", "kinetic", "closing"}
n = 0
for s in segs:
    if s.get("mode") in NOCAP: continue
    a0 = s["chunks"][0][0]["a"] - .25; b0 = s["chunks"][-1][-1]["b"] + .45
    clip(f"sc_{s['id']}", a0, b0, "scrim", "<i></i>", 60)
    tw(f"#sc_{s['id']} i", dict(opacity=0), dict(opacity=1), a0, .4); out(f"#sc_{s['id']} i", b0 - .4, .38)
    for k, c in enumerate(s["chunks"]):
        a = c[0]["a"] - .12
        b = s["chunks"][k + 1][0]["a"] - .13 if k + 1 < len(s["chunks"]) else c[-1]["b"] + .45
        clip(f"c{n:03d}", a, b, "cap" + " alt" * (n % 2), "<p>" + " ".join(f'<span class="{"hl" if w["hl"] else "w"}">{html.escape(w["w"])}</span>' for w in c) + "</p>", 65)
        tw(f"#c{n:03d} p", dict(opacity=0, y=10), dict(opacity=1, y=0), a, .2, "power2.out")
        for q, w in enumerate(c):
            tw(f"#c{n:03d} span:nth-child({q+1})", dict(opacity=.34, y=5), dict(opacity=1, y=0), max(a, w["a"] - .1), .26)
        out(f"#c{n:03d} p", b - .13, .12)
        n += 1

def lines(cls, items): return "".join(f'<div class="mask {cls}"><span>{x}</span></div>' for x in items)

# ---------------- HOOK ----------------
s = S["hook"]; a, b = s["start"], s["end"] + .1
ws = [w for c in s["chunks"] for w in c]
br = 3
clip("hook", a, b, "center", '<div class="veil"></div><p class="serif">' + " ".join(
    ("<br>" if q == br else "") + f'<span class="{"hl" if w["hl"] else "w"}">{w["w"]}</span>' for q, w in enumerate(ws)) + "</p>", 40)
for q, w in enumerate(ws):
    J.append(f'tl.fromTo(document.querySelectorAll("#hook p span")[{q}],{{opacity:0,y:26,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.75,ease:"power3.out",immediateRender:true}},{w["a"]-.1:.3f});')
tw("#hook p", dict(scale=1), dict(scale=1.05), a, b - a, "none"); out("#hook p", b - .5, .4)
cues += [[ws[0]["a"], "soft"], [ws[-1]["a"], "tick"]]

# ---------------- TAJUK ----------------
s = S["title"]; a, b = s["start"] + .35, s["end"] + .25
clip("ttl", a, b, "center", '<div class="veil dk"></div><div class="stack">' + lines("t1", ["PENANTIAN BERAKHIR,"]) + '<div class="rule"></div>' + lines("t1 grad", ["MASA DEPAN BERMULA"]) + "</div>", 40)
tw("#ttl .veil", dict(opacity=0), dict(opacity=1), a, .5)
l1, l2 = s.get("say", a + .3) - .15, s.get("line2", a + 1.1) - .15
tw("#ttl .mask:nth-child(1) span", dict(yPercent=115), dict(yPercent=0), l1, .9, "power4.out")
tw("#ttl .rule", dict(scaleX=0), dict(scaleX=1), l1 + .5, .9, "power3.inOut")
tw("#ttl .mask:nth-child(3) span", dict(yPercent=-115), dict(yPercent=0), l2, .9, "power4.out")
tw("#ttl .stack", dict(scale=1), dict(scale=1.045), a, b - a, "none"); out("#ttl", b - .5)
cues += [[l1 + .15, "impact"], [l2 + .1, "soft"]]

# ---------------- TITLE REVEAL SEKOLAH ----------------
s = S["inilah"]; tr_ = [x for x in shots if x["seg"] == "inilah"][1]["start"]
iw = s["chunks"][0][0]
clip("ini", iw["a"] - .1, tr_ + .3, "low", f'<p class="serif sm">{iw["w"]}</p>', 62)
tw("#ini p", dict(opacity=0, y=20), dict(opacity=1, y=0), iw["a"] - .1, .5); out("#ini p", tr_, .28)
a, b = tr_ + .2, s["end"] + .3
def school(id, a, b):
    clip(id, a, b, "center", '<div class="veil strong"></div><div class="stack">' + lines("t2", ["SEKOLAH MENENGAH KEBANGSAAN"]) + lines("t0", ["TUDAN"]) +
         '<div class="place"><i></i><b>MIRI, SARAWAK</b><i></i></div></div>', 40)
    tw(f"#{id} .veil", dict(opacity=0), dict(opacity=1), a, .5)
    tw(f"#{id} .t2 span", dict(yPercent=115), dict(yPercent=0), a + .1, .8, "power4.out")
    J.append(f'tl.fromTo("#{id} .t0 span",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:1.3,ease:"power3.out",immediateRender:true}},{a+.45:.3f});')
    tw(f"#{id} .place i", dict(scaleX=0), dict(scaleX=1), a + 1.2, .8, "power3.inOut")
    tw(f"#{id} .place b", dict(opacity=0, y=14), dict(opacity=1, y=0), a + 1.35, .6)
    tw(f"#{id} .stack", dict(scale=1), dict(scale=1.05), a, b - a, "none")
    cues.extend([[a + .5, "rise"], [a + .55, "impact"], [a + 1.4, "tick"]])
school("reveal", a, b); out("#reveal", b - .5)

def aura(sel):
    """Latar bergerak untuk panel: cahaya biru/ungu + jalur cahaya."""
    return f'<div class="aura" id="{sel}A"><u class="b1"></u><u class="b2"></u><u class="b3"></u></div><div class="streak" id="{sel}S">' + "<i></i>" * 7 + "</div>"
def aura_js(sel, a, b):
    D = b - a
    for q, (x0, y0, x1, y1) in enumerate([(-300, -120, 900, 260), (400, 200, -800, -260), (-200, 260, 500, -320)]):
        tw(f"#{sel}A u:nth-child({q+1})", dict(x=x0, y=y0, scale=.9), dict(x=x1, y=y1, scale=1.3), a, D, "sine.inOut")
    for q in range(7):
        tw(f"#{sel}S i:nth-child({q+1})", dict(x=-900 - q * 260), dict(x=2300 + (q * 370) % 900), a + q * .25, max(2.5, D - q * .25), "none")

ICON = dict(
 plan='<path d="M8 6h22l10 10v26H8z"/><path d="M30 6v10h10M15 24h18M15 31h18M15 17h8"/>',
 work='<path d="M7 34h34M11 34v-5a13 13 0 0 1 26 0v5M20 17v10M28 17v10M7 40h34"/>',
 hand='<path d="M24 40 9 25a9 9 0 0 1 15-9 9 9 0 0 1 15 9z"/>',
 done='<circle cx="24" cy="24" r="17"/><path d="m16 24 6 6 11-12"/>',
 gov='<path d="M6 18 24 7l18 11zM10 18v18M19 18v18M29 18v18M38 18v18M6 41h36"/>',
 school='<path d="M6 41V22l18-11 18 11v19zM20 41V30h8v11M24 11V5h7M13 27h3M32 27h3"/>',
 star='<path d="m24 6 5.500 11.500 12.500 1.600-9.200 8.700 2.400 12.400L24 34l-11.200 6.200 2.400-12.400L6 19.100l12.500-1.600z"/>',
 heart='<circle cx="24" cy="15" r="7"/><path d="M9 41c0-9 6-14 15-14s15 5 15 14"/>',
 climb='<path d="M6 41 20 20l8 10 5-7 9 18zM20 20V8l9 4-9 4"/>')
ico = lambda k: f'<svg viewBox="0 0 48 48">{ICON[k]}</svg>'

# ---------------- GARIS MASA ----------------
a, b = S["sebalik"]["start"] + .3, S["penantian"]["end"] + .2
nodes = [("plan", "Perancangan"), ("work", "Usaha"), ("hand", "Komitmen"), ("done", "Titik penyelesaian")]
clip("time", a, b, "panel", '<div class="veil lite"></div>' + aura("time") + '<h3>Sebuah perjalanan panjang</h3><div class="line"><i></i></div>' +
     "".join(f'<div class="node" id="nd{q}" style="left:{285+q*450}px"><div class="dot">{ico(k)}</div><b>{l}</b></div>' for q, (k, l) in enumerate(nodes)), 40)
aura_js("time", a, b)
tw("#time .veil", dict(opacity=0), dict(opacity=1), a, .5); tw("#time h3", dict(opacity=0, y=-30), dict(opacity=1, y=0), a + .2, .6)
tw("#time .line", dict(opacity=0), dict(opacity=1), a + .3, .5)
p = 0
for q, (x, tt) in enumerate(zip(kad, _t)):
    J.append(f'tl.fromTo("#time .line i",{{scaleX:{p:.4f}}},{{scaleX:{q/3:.4f},duration:.7,ease:"power3.inOut",immediateRender:{"true" if q==0 else "false"}}},{tt-.6:.3f});'); p = q / 3
    tw(f"#nd{q}", dict(opacity=0, scale=.5), dict(opacity=1, scale=1), tt - .1, .55, "back.out(1.7)"); cues += [[tt - .2, "whoosh"], [tt, "tick"]]
    H.append(f'<div id="kd{q}" class="frame kad" style="left:{285+q*450-200}px"><video id="kd{q}v" class="clip media" data-start="{x["start"]:.3f}" data-duration="{x["dur"]:.3f}" data-track-index="{45+q}" data-media-start="0" muted playsinline src="assets/clips/{x["file"]}"></video></div>')
    tw(f"#kd{q}", dict(opacity=0, y=-150, rotationX=55, scale=.8), dict(opacity=1, y=0, rotationX=0, scale=1), tt - .22, .75, "power3.out")
    e = min(b, x["start"] + x["dur"]); out(f"#kd{q}", e - .42, .38)
out("#time", b - .42, .38)

# ---------------- ALIRAN PENYERAHAN ----------------
a, b = S["serah1"]["start"] + .3, S["serah3"]["end"] + .3
cards = [("work", "Pihak Kontraktor", wt("serah1", "kontraktor")), ("gov", "Kementerian Pendidikan Malaysia", wt("serah1", "Kementerian")),
         ("gov", "Jabatan Pendidikan Negeri Sarawak", wt("serah2", "Jabatan")), ("school", "Pejabat Pendidikan Daerah Miri", wt("serah3", "Pejabat"))]
clip("flow", a, b, "panel", '<div class="veil lite"></div>' + aura("flow") + "".join(f'<div class="ghost" id="gh{q}">{q+1}</div>' for q in range(3)) + '<h3>Tiga peringkat penyerahan</h3><div id="fcam" data-layout-allow-overflow>' +
     "".join(f'<div class="card" id="fc{q}" style="left:{150+q*430}px"><div class="glow"></div>{ico(k)}<b>{l}</b></div>' for q, (k, l, _) in enumerate(cards)) +
     "".join(f'<div class="arrow" id="fa{q}" style="left:{480+q*430}px"><em>{q+1}</em><s><i></i></s><u></u></div>' for q in range(3)) + "</div>", 40)
aura_js("flow", a, b)
cam = lambda q, z: dict(x=round((960 - (530 + 430 * q)) * z), scale=z)      # kamera mengikut pasangan kad
tw("#fcam", dict(x=round((960 - 315) * 1.6), scale=1.6), cam(0, 1.36), cards[1][2] - 1.2, 1.1, "power3.inOut")
for q in (1, 2): J.append(f'tl.to("#fcam",{{x:{cam(q, 1.36)["x"]},duration:1.1,ease:"power3.inOut"}},{cards[q+1][2]-1.2:.3f});')
J.append(f'tl.to("#fcam",{{x:0,scale:1,duration:1.3,ease:"power3.inOut"}},{wt("serah3", "bagi")-.3:.3f});')
cues += [[cards[q][2] - 1.0, "whoosh"] for q in (1, 2, 3)] + [[wt("serah3", "bagi") - .1, "whoosh"]]
for q in range(3):
    t0 = cards[q+1][2] - .9; t1 = cards[q+2][2] - 1.2 if q < 2 else wt("serah3", "bagi") - .3
    tw(f"#gh{q}", dict(opacity=0, x=500), dict(opacity=.2, x=60), t0, .9); J.append(f'tl.to("#gh{q}",{{x:-420,opacity:0,duration:.8,ease:"power2.in"}},{t1:.3f});')
tw("#flow .veil", dict(opacity=0), dict(opacity=1), a, .6); tw("#flow h3", dict(opacity=0, y=18), dict(opacity=1, y=0), a + .3, .7)
for q, (_, _, tt) in enumerate(cards):
    tw(f"#fc{q}", dict(opacity=0, y=40, scale=.94), dict(opacity=1, y=0, scale=1), tt - .1, .7); cues.append([tt + .05, "tick"])
    tw(f"#fc{q} .glow", dict(opacity=0), dict(opacity=1), tt, .5)
    if q < 3: J.append(f'tl.to("#fc{q} .glow",{{opacity:.0,duration:.6}},{cards[q+1][2]+.4:.3f});')
    if q:
        at = tt - .75
        tw(f"#fa{q-1} em", dict(opacity=0, scale=.4), dict(opacity=1, scale=1), at, .5, "back.out(1.6)")
        tw(f"#fa{q-1} i", dict(scaleX=0), dict(scaleX=1), at + .1, .65, "power2.inOut")
        tw(f"#fa{q-1} u", dict(opacity=0, x=-14), dict(opacity=1, x=0), at + .55, .3); cues.append([at + .45, "soft"])
out("#flow", b - .5)

# ---------------- KINETIK: TIGA / SATU / SATU ----------------
s = S["tiga"]; a, b = s["start"] + .2, s["end"] + .25
rows = ""
for c in s["chunks"]:
    rows += f'<div class="krow"><strong>{c[0]["w"]}</strong><span>{" ".join(w["w"] for w in c[1:])}</span></div>'
clip("kin", a, b, "panel", f'<div class="veil lite"></div>{aura("kin")}<div class="krows">{rows}</div>', 41)
tw("#kin .veil", dict(opacity=0), dict(opacity=1), a, .5)
aura_js("kin", a, b); tw("#kin .krows", dict(scale=1), dict(scale=1.07), a, b - a, "none")
for q, c in enumerate(s["chunks"]):
    r = f"#kin .krow:nth-child({q+1})"
    tw(r + " strong", dict(opacity=0, x=-260, scale=1.5), dict(opacity=1, x=0, scale=1), c[0]["a"] - .15, .5, "power4.out"); tw(r + " span", dict(opacity=0, x=40), dict(opacity=1, x=0), c[1]["a"] - .1, .7)
    cues.append([c[0]["a"], "tick"])
cues.append([s["chunks"][2][0]["a"], "impact"]); out("#kin", b - .5)

# ---------------- NAMA PEMIMPIN ----------------
# Dua gambar pertama dipapar bersama; tiada nama dilekatkan pada wajah tertentu.
sh = [x for x in shots if x["seg"] == "antara"][1]
nm = [(n_, j_, wt("antara", w_, k_)) for n_, j_, w_, k_ in PEMIMPIN]
a, b = sh["start"] + .1, S["antara"]["end"] + .2; sw = wt("antara", "Turut") - .2
clip("names", a, b, "panel", '<div class="veil lite"></div>' + aura("names") + '<h3 class="side">Meninjau sendiri<br>perkembangan sekolah</h3><div class="col">' +
     "".join(f'<div class="nm"><i></i><b>{x}</b>' + (f'<small>{y}</small>' if y else "") + '</div>' for x, y, _ in nm) + "</div>", 40)
aura_js("names", a, b)
tw("#names .veil", dict(opacity=0), dict(opacity=1), a, .5); tw("#names h3", dict(opacity=0, x=80), dict(opacity=1, x=0), a + .15, .6)
def foto(id, src, a, b, box, r, dx):
    H.append(f'<div id="{id}" class="frame" style="left:{box[0]}px;top:{box[1]}px;width:{box[2]}px;height:{box[2]*3//4}px"><div class="kb" id="{id}k"><img id="{id}v" class="clip media" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="{r+50}" src="assets/foto/{src}.jpg" alt=""></div></div>')
    tw(f"#{id}", dict(opacity=0, x=dx, rotationY=35), dict(opacity=1, x=0, rotationY=0), a, .8, "power3.out"); tw(f"#{id}k", dict(scale=1), dict(scale=1.06), a, b - a, "none")
    cues.append([a + .1, "whoosh"])
foto("p1", 1, a + .15, sw + .5, (90, 90, 510), 0, -500); foto("p2", 2, a + .45, sw + .5, (340, 490, 480), 1, -500); foto("p3", 3, sw + .1, b, (90, 190, 770), 2, -700)
J.append(f'tl.to(["#p1","#p2"],{{x:-1000,opacity:0,duration:.45,ease:"power3.in",stagger:.05}},{sw-.05:.3f});'); out("#p3", b - .45, .4)
for q, (_, _, tt) in enumerate(nm):
    r = f"#names .nm:nth-child({q+1})"
    tw(r, dict(opacity=0, x=160), dict(opacity=1, x=0), max(a + .2, tt - .1), .6, "power4.out"); tw(r + " i", dict(scaleY=0), dict(scaleY=1), max(a + .2, tt - .05), .5); cues.append([tt, "tick"])
out("#names", b - .45, .4)

# ---------------- LABEL KEMUDAHAN ----------------
fs = [x for x in shots if x["seg"] == "ruang"]
for q, (l, x) in enumerate(zip(["Ruang pembelajaran", "Kemudahan sokongan", "Persekitaran sekolah"], fs)):
    a, b = x["start"] + .35, x["start"] + x["body"] + .1
    clip(f"lab{q}", a, b, "label", f"<i></i><b>{l}</b>", 45)
    tw(f"#lab{q} i", dict(scaleY=0), dict(scaleY=1), a, .4); tw(f"#lab{q} b", dict(opacity=0, x=-24), dict(opacity=1, x=0), a + .12, .5); out(f"#lab{q}", b - .3, .28)

# ---------------- MASA DEPAN MURID ----------------
s = S["tempat"]; a, b = s["start"] + .2, s["end"] + .3
dr = [("star", "Membina impian", wt("tempat", "impian")), ("heart", "Membentuk sahsiah", wt("tempat", "sahsiah")), ("climb", "Menghadapi cabaran", wt("tempat", "cabaran"))]
pts = "".join(f'<u style="left:{(q*397)%1900}px;top:{(q*251)%1000+60}px;width:{3+q%4*2}px;height:{3+q%4*2}px"></u>' for q in range(34))
clip("dream", a, b, "panel", f'<div class="veil lite"></div>{aura("dream")}<div class="pts" id="pA">{pts}</div><div class="pts far" id="pB">{pts}</div><svg class="arc" viewBox="0 0 1920 1080"><path pathLength="1" d="M200 720 C 620 700, 1060 560, 1720 210"/></svg>' +
     "".join(f'<div class="dn" style="left:{x}px;top:{y}px"><div class="dot">{ico(k)}</div><b>{l}</b></div>' for (k, l, _), x, y in zip(dr, (330, 830, 1330), (585, 465, 290))), 40)
tw("#dream .veil", dict(opacity=0), dict(opacity=1), a, .6); tw("#pA", dict(y=60, opacity=0), dict(y=-130, opacity=.85), a, b - a, "none"); tw("#pB", dict(y=20, opacity=0), dict(y=-50, opacity=.5), a, b - a, "none")
tw("#dream path", dict(strokeDashoffset=1), dict(strokeDashoffset=0), a + .4, dr[2][2] - a, "sine.inOut")
for q, (_, _, tt) in enumerate(dr):
    tw(f"#dream .dn:nth-of-type({q+6})", dict(opacity=0, y=34, scale=.9), dict(opacity=1, y=0, scale=1), tt - .1, .7); cues.append([tt, "tick"])
aura_js("dream", a, b); out("#dream", b - .5)

# ---------------- PENUTUP ----------------
s = S["tutup"]; c = s["chunks"]; sh = [x for x in shots if x["seg"] == "tutup"]; a = s["start"] + .2; fin = c[4][0]["a"] - .5
clip("close", a, fin + .45, "center", '<div class="veil strong"></div><div class="stack"><div class="c0">SMK TUDAN.</div><div class="c1">Penantian berakhir, <span class="hl">masa depan bermula.</span></div>'
     '<div class="c2"><b>Bersama</b> membina <span class="hl">potensi.</span></div><div class="c2"><b>Bersama</b> mencipta <span class="hl">kecemerlangan!</span></div></div>', 40)
tw("#close .veil", dict(opacity=0), dict(opacity=1), a, .5)
for q in range(4):
    tw(f"#close .stack div:nth-child({q+1})", dict(opacity=0, y=30), dict(opacity=1, y=0), c[q][0]["a"] - .1, .8); cues.append([c[q][0]["a"], "tick"])
out("#close .stack", fin, .4); 
# tajuk akhir: "SMK TUDAN – MIRI, SARAWAK."
clip("final", fin + .1, TOTAL, "center", '<div class="veil strong"></div><div class="stack">' + lines("t0 sm0", ["SMK TUDAN"]) + '<div class="place"><i></i><b>MIRI, SARAWAK</b><i></i></div></div>', 42)
f0 = fin + .1
tw("#final .veil", dict(opacity=0), dict(opacity=1), f0, .5)
J.append(f'tl.fromTo("#final .t0 span",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:1.5,ease:"power3.out",immediateRender:true}},{f0+.35:.3f});')
tw("#final .place i", dict(scaleX=0), dict(scaleX=1), f0 + 1.3, .9, "power3.inOut"); tw("#final .place b", dict(opacity=0, y=14), dict(opacity=1, y=0), f0 + 1.45, .7)
tw("#final .stack", dict(scale=1), dict(scale=1.05), f0, TOTAL - f0, "none")
cues += [[f0 + .5, "rise"], [f0 + .5, "impact"]]
clip("black", TOTAL - 1.4, TOTAL, "blk", "<i></i>", 90); tw("#black i", dict(opacity=0), dict(opacity=1), TOTAL - 1.4, 1.3, "power1.inOut")

cues.sort(); json.dump(dict(total=TOTAL, cues=cues), open(f"{ROOT}/build/cues.json", "w"))
audio = f'<audio id="sfx" src="assets/sfx/sfx.wav" data-start="0" data-duration="{TOTAL}" data-volume="{0.6 if VO else 1}"></audio>'
if VO: audio += f'<audio id="voice" src="vo/voice.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio>'
if os.path.exists(f"{ROOT}/music.py"): audio += f'<audio id="music" src="assets/music/bed.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio>'
if PREVIEW:
    clip("pv", 0, TOTAL, "pv", 'PREVIEW <b id="tc">00:00</b>', 95)
    J.append('const tc=document.getElementById("tc"),o={s:0};tl.to(o,{s:%s,duration:%s,ease:"none",onUpdate(){const s=Math.floor(o.s+1e-4);tc.textContent=String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%%60).padStart(2,"0")}},0);' % (TOTAL, TOTAL))
css = open(f"{ROOT}/style.css").read()
open(f"{ROOT}/index.html", "w").write(f'''<!doctype html>
<html lang="ms"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<title>SMK Tudan - Video Pengenalan</title><script src="assets/gsap.min.js"></script><style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{chr(10).join(H)}
{audio}
</div><script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
window.__timelines["main"] = tl;
</script></body></html>''')
print(f"jumlah {TOTAL}s ({int(TOTAL//60)}:{TOTAL%60:04.1f}), {len(shots)} syot, {n} kapsyen")
for s in segs: print(f"{s['start']:7.2f} {s['id']}")
