# SMK Tudan – Video Pengenalan (HyperFrames)

Bahan video asal tidak disimpan di sini. Letakkan/pautkan folder klip DJI sebagai `source/`.

```bash
python3 build.py   # script.py -> index.html, build/shots.json, build/cues.json
python3 voice_mix.py  # susun + master suara -> vo/voice.wav
python3 sfx.py     # kesan bunyi halus (tiada muzik)
python3 prep.py    # potong + stabil + gred warna -> assets/clips/  (perlu numpy, ffmpeg)
npx hyperframes@0.10.81 render -f 30000/1001 -q draft -o renders/preview.mp4
python3 verify.py  # sahkan skrip 100% sama
```

- `script.py` – naratif, highlight dan pilihan syot.
- `vo/raw/` + `vo/timings.json` – suara narator (kini AI: VITS-yasmin, dijana secara lokal oleh `vo_ai.py`) dan masa setiap perkataan.
  Untuk menukar kepada suara asal: ganti fail dalam `vo/raw/` dan `timings.json` dengan format yang sama.
- Render akhir (selepas kelulusan sahaja): `PREVIEW=0 python3 build.py`, kemudian render dengan `-q delivery`.
