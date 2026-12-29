"""Muzik latar asli (piano, string, cello) – digubah mengikut babak dalam build/voice.json.
Bunyi: FluidR3 GM (lesen MIT) melalui fluidsynth. Dikecilkan automatik di bawah suara (sidechain).
Perlu: mido, numpy, fluidsynth, fluid-soundfont-gm."""
import json, os, random, re, subprocess
import mido
ROOT = os.path.dirname(os.path.abspath(__file__)); random.seed(11)
V = json.load(open(f"{ROOT}/build/voice.json")); TOTAL = V["total"]; ST = {k: a for k, a, _ in V["segs"]}
shots = json.load(open(f"{ROOT}/build/shots.json"))
R = [s for s in shots if s["seg"] == "inilah"][1]["start"] + .75            # tajuk sekolah muncul
W = json.load(open(f"{ROOT}/build/words.json")); F = [a for w, a, b in W if w == "SMK"][-1] - .1 if [1 for w, *_ in W if w == "SMK"] else TOTAL - 7
# (mula, lapisan, kekuatan)
SEC = [(0, "pad piano", .55), (ST["title"] + .6, "pad piano str", .75), (ST["perjalanan"], "pad piano cello", .6), (R, "pad piano str cello bass arp hit", 1.0),
       (ST["sebalik"], "pad piano str cello pizz arp", .7), (ST["serah1"], "pad piano cello bass pizz arp hit", .78), (ST["serah2"], "pad piano cello bass pizz arp beat", .82), (ST["serah3"], "pad piano str cello bass pizz arp beat", .88), (ST["tiga"], "pad piano str cello bass arp beat hit", .98),
       (ST["usaha"], "pad piano str cello bass pizz arp beat", .8), (ST["hadir"], "pad piano str cello bass arp pizz beat", .9), (ST["bukan"], "pad piano", .5),
       (ST["tempat"], "pad piano str cello mel", .75), (ST["bimbingan"], "pad piano str cello bass mel", .82), (ST["kepada"], "pad piano cello", .6),
       (ST["jadikan"], "pad piano str cello bass arp", .85), (ST["tutup"], "pad piano str cello bass arp mel hit", 1.0), (F, "end", 1.0)]
#  akord: (bass, [nada]) – D major
P = [(38, [62, 66, 69, 74]), (37, [61, 64, 69, 73]), (35, [59, 62, 66, 74]), (43, [59, 62, 67, 69]),
     (42, [62, 66, 69, 74]), (43, [59, 62, 67, 74]), (40, [59, 64, 67, 74]), (45, [61, 64, 69, 74])]
MEL = [[78, 76], [76, 73], [74, 78], [79, 78, 74], [81, 78], [79, 74], [76, 79], [78, 76]]
CH = dict(piano=(0, 0, 92), pad=(1, 89, 62), str=(2, 48, 74), cello=(3, 42, 66), bass=(4, 43, 60), pizz=(5, 45, 58), arp=(6, 46, 60), mel=(7, 60, 58), hit=(8, 47, 70), beat=(10, 116, 46))
ev = []
def note(ch, p, t, d, v):
    v = max(8, min(112, int(v + random.uniform(-4, 4)))); t = max(0, t + random.uniform(0, .012))
    ev.append((t, 1, mido.Message("note_on", channel=CH[ch][0], note=p, velocity=v))); ev.append((t + d, 0, mido.Message("note_off", channel=CH[ch][0], note=p)))
ci = 0
for n, (a, lay, g) in enumerate(SEC):
    b = SEC[n + 1][0] if n + 1 < len(SEC) else TOTAL; lay = lay.split()
    if lay == ["end"]:
        for p in (38, 45, 50, 57, 62, 66, 69, 74): note("str", p + (0 if p > 45 else 12), a, b - a - .8, 62); note("piano", p, a + (p - 38) * .012, b - a, 60)
        note("pad", 62, a, b - a - .5, 60); note("pad", 57, a, b - a - .5, 55); note("cello", 38, a, b - a - .8, 62); note("hit", 38, a, 3, 58); note("piano", 86, a + 1.2, 4, 40); break
    bars = max(1, round((b - a) / 3.25)); L = (b - a) / bars; e = L / 8
    if "hit" in lay: note("hit", 38, a, 3, 52 * g); note("piano", 26, a, L, 46 * g)
    for k in range(bars):
        root, c = P[ci % 8]; t = a + k * L; ci += 1; lift = .92 + .08 * (k % 4) / 3
        for p in c[:3]: note("pad", p, t, L * 1.04, 60 * g)
        if "str" in lay:
            for p in (c[0], c[1], c[2], c[3]): note("str", p, t, L * 1.03, 58 * g * lift)
        if "cello" in lay: note("cello", root + 12, t, L * .98, 60 * g)
        if "bass" in lay: note("bass", root, t, L * .95, 56 * g)
        pat = [root + 12, c[0], c[1], c[2], c[3], c[2], c[1], c[2]]                  # piano mengalir
        for q, p in enumerate(pat):
            if g < .6 and q in (1, 3, 5, 7): continue                                # babak tenang: lebih jarang
            note("piano", p, t + q * e, e * (3.2 if g < .6 else 2.4), (60 if q == 0 else 47 + 5 * (q == 4)) * (.55 + .45 * g))
        if "arp" in lay:
            for q in range(0, 8, 2): note("arp", c[(q // 2) % 4] + 12, t + q * e + e, e * 2, 40 * g)
        if "pizz" in lay:
            for q in (0, 3, 4, 6): note("pizz", (root + 24) if q == 0 else c[q % 3], t + q * e, e, 46 * g)
        if "beat" in lay:
            for q, vv in ((0, 62), (3, 40), (4, 52), (7, 38)): note("beat", 50 if q in (0, 4) else 57, t + q * e, e, vv * g)
        if "mel" in lay:
            m = MEL[(ci - 1) % 8]
            for q, p in enumerate(m): note("mel", p - 12, t + q * L / len(m), L / len(m) * 1.02, 50 * g)
mid = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
for k, (c, prog, vol) in CH.items():
    tr.append(mido.Message("program_change", channel=c, program=prog)); tr.append(mido.Message("control_change", channel=c, control=7, value=vol))
    tr.append(mido.Message("control_change", channel=c, control=91, value=70)); tr.append(mido.Message("control_change", channel=c, control=10, value=dict(piano=58, str=74, cello=50, arp=84, pizz=42, mel=70).get(k, 64)))
last = 0
for t, _, m in sorted(ev, key=lambda q: (q[0], q[1])): tk = int(t * 1000); tr.append(m.copy(time=tk - last)); last = tk
mid.save(f"{ROOT}/build/music.mid"); raw = f"{ROOT}/build/music_raw.wav"
subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "48000", "-o", "synth.reverb.room-size=0.8", "-o", "synth.reverb.level=0.7", "-o", "synth.reverb.damp=0.3", "-F", raw,
                "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{ROOT}/build/music.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
i = float(re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
eq = "highpass=f=45,equalizer=f=1900:t=q:w=.8:g=-4,equalizer=f=300:t=q:w=1:g=-2,lowpass=f=9500"      # ruang untuk suara
fc = (f"[0:a]atrim=0:{TOTAL},apad=whole_dur={TOTAL},{eq},volume={-20 - i:.2f}dB,acompressor=threshold=-32dB:ratio=2.2:attack=60:release=700:makeup=1.85[m];[1:a]apad=whole_dur={TOTAL}[v];"
      f"[m][v]sidechaincompress=threshold=0.03:ratio=2:attack=120:release=900:knee=6[d];[d]afade=t=in:d=1.2,afade=t=out:st={TOTAL-2.6}:d=2.5,alimiter=limit=0.35:level=0[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", f"{ROOT}/vo/voice.wav", "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s16le", f"{ROOT}/assets/music/bed.wav"], check=True)
print(f"muzik siap: {TOTAL}s, {len(SEC)} babak, tajuk {R:.2f}s, penutup {F:.2f}s")
