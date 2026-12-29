# SMK Tudan – Video Pengenalan (HyperFrames)

Bahan video asal tidak disimpan di sini. Letakkan/pautkan folder klip DJI sebagai `source/`.

```bash
python3 build.py   # script.py -> index.html, build/shots.json, build/cues.json
python3 voice_mix.py  # susun + master suara -> vo/voice.wav
python3 music.py      # muzik latar asli -> assets/music/bed.wav
python3 sfx.py     # kesan bunyi halus 
python3 prep.py    # potong + stabil + gred warna -> assets/clips/  (perlu numpy, ffmpeg)
npx hyperframes@0.10.81 render -f 30000/1001 -q draft -o renders/preview.mp4
python3 verify.py  # sahkan skrip 100% sama
```

- `script.py` – naratif, highlight dan pilihan syot.
- `vo/raw/` + `vo/timings.json` – suara narator dan masa setiap perkataan. Dipotong daripada satu rakaman penuh oleh `vo_import.py`
  (atau dijana secara lokal oleh `vo_ai.py`).
- `music.py` – muzik latar asli (perlu fluidsynth, fluid-soundfont-gm, mido). Buang trek `music` dalam `build.py` jika tidak mahu muzik.
- Render akhir (selepas kelulusan sahaja): `PREVIEW=0 python3 build.py`, kemudian render dengan `-q delivery`.
