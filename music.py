"""Muzik latar motivasi asli (gitar, piano, string, dram lembut) – digubah mengikut babak dalam build/voice.json.
Bunyi: FluidR3 GM (lesen MIT) melalui fluidsynth. Dikecilkan automatik di bawah suara (sidechain).
Perlu: mido, numpy, fluidsynth, fluid-soundfont-gm."""
import json, os, random, re, subprocess
import mido
ROOT = os.path.dirname(os.path.abspath(__file__)); random.seed(11)
V = json.load(open(f"{ROOT}/build/voice.json")); TOTAL = V["total"]; ST = {k: a for k, a, _ in V["segs"]}
shots = json.load(open(f"{ROOT}/build/shots.json"))
R = [s for s in shots if s["seg"] == "inilah"][1]["start"] + .75            # tajuk sekolah muncul
W = json.load(open(f"{ROOT}/build/words.json")); F = [a for w, a, b in W if w == "SMK"][-1] - .1 if [1 for w, *_ in W if w == "SMK"] else TOTAL - 7
# (mula, lapisan, kekuatan) - gaya motivasi: tempo tetap ~120 BPM, lapisan bertambah mengikut cerita
SEC = [(0, "pad piano", .55), (ST["title"] + .6, "pad piano str", .75), (ST["perjalanan"], "pad piano gtr cello", .62), (ST["kini"], "pad piano gtr cello shk", .72),
       (R, "pad piano gtr str cello bass kick clap shk hit", 1.0),
       (ST["sebalik"], "pad piano gtr cello shk", .7), (ST["serah1"], "pad piano gtr cello bass kick shk hit", .8), (ST["serah2"], "pad piano gtr cello bass kick clap shk", .85),
       (ST["serah3"], "pad piano gtr str cello bass kick clap shk", .92), (ST["tiga"], "pad piano gtr str cello bass kick clap shk mel hit", 1.0),
       (ST["usaha"], "pad piano gtr cello bass kick shk", .8), (ST["kunjungan"], "pad piano gtr str cello bass kick clap shk", .86),
       (ST["hadir"], "pad piano gtr str cello bass kick clap shk mel hit", .95), (ST["bukan"], "pad piano", .55),
       (ST["tempat"], "pad piano gtr str cello shk", .78), (ST["bimbingan"], "pad piano gtr str cello bass kick shk mel", .88), (ST["kepada"], "pad piano gtr cello", .66),
       (ST["alu"], "pad piano gtr str cello bass kick shk", .84), (ST["jadikan"], "pad piano gtr str cello bass kick clap shk mel", .94),
       (ST["tutup"], "pad piano gtr str cello bass kick clap shk mel hit", 1.0), (F, "end", 1.0)]
#  akord: (bass, [nada]) – D major
P = [(38, [62, 66, 69, 74]), (45, [61, 64, 69, 76]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74]),      # I V vi IV
     (38, [62, 66, 69, 78]), (45, [64, 69, 73, 76]), (43, [62, 67, 71, 74]), (45, [62, 64, 69, 73])]
MEL = [[78, 81], [76, 73], [74, 78], [79, 78, 74], [81, 78], [76, 81], [79, 83, 81], [81, 76]]
CH = dict(piano=(0, 0, 92), pad=(1, 89, 62), str=(2, 48, 74), cello=(3, 42, 66), bass=(4, 43, 60), pizz=(5, 45, 58), arp=(6, 46, 60), mel=(7, 60, 58), hit=(8, 47, 70), gtr=(11, 28, 58), drum=(9, 0, 62))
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
    bars = max(1, round((b - a) / 2.0)); L = (b - a) / bars; e = L / 8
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
            note("piano", p, t + q * e, e * (4 if g < .6 else 3), (60 if q == 0 else 47 + 5 * (q == 4)) * (.55 + .45 * g))
        if "arp" in lay:
            for q in range(0, 8, 2): note("arp", c[(q // 2) % 4] + 12, t + q * e + e, e * 2, 40 * g)
        if "pizz" in lay:
            for q in (0, 3, 4, 6): note("pizz", (root + 24) if q == 0 else c[q % 3], t + q * e, e, 46 * g)
        if "gtr" in lay:                                                             # petikan gitar berdenyut
            for q in range(8): note("gtr", c[(0, 2, 1, 2, 3, 2, 1, 2)[q]] - (12 if q in (0, 4) else 0), t + q * e, e * .9, (58 if q in (0, 3, 6) else 44) * g)
        if "bass" in lay:
            for q in (3, 6): note("bass", root, t + q * e, e * 1.4, 50 * g)
        if "kick" in lay:
            for q in (0, 4): note("drum", 36, t + q * e, .2, 58 * g)
        if "clap" in lay:
            for q in (2, 6): note("drum", 39, t + q * e, .2, 34 * g)
        if "shk" in lay:
            for q in range(8): note("drum", 70, t + q * e, .1, (30 if q % 2 else 20) * g)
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
fc = (f"[0:a]atrim=0:{TOTAL},apad=whole_dur={TOTAL},{eq},volume={-20 - i:.2f}dB,acompressor=threshold=-32dB:ratio=2.2:attack=60:release=700:makeup=2.2[m];[1:a]apad=whole_dur={TOTAL}[v];"
      f"[m][v]sidechaincompress=threshold=0.03:ratio=2:attack=120:release=900:knee=6[d];[d]afade=t=in:d=1.2,afade=t=out:st={TOTAL-2.6}:d=2.5,alimiter=limit=0.2:level=0[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", f"{ROOT}/vo/voice.wav", "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s16le", f"{ROOT}/assets/music/bed.wav"], check=True)
print(f"muzik siap: {TOTAL}s, {len(SEC)} babak, tajuk {R:.2f}s, penutup {F:.2f}s")
