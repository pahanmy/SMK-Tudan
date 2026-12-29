# SMK Tudan – Video Pengenalan (HyperFrames)

Bahan video asal tidak disimpan di sini. Letakkan/pautkan folder klip DJI sebagai `source/`.

```bash
python3 build.py   # script.py -> index.html, build/shots.json, build/cues.json
python3 sfx.py     # kesan bunyi halus (tiada muzik)
python3 prep.py    # potong + stabil + gred warna -> assets/clips/  (perlu numpy, ffmpeg)
npx hyperframes@0.10.81 render -f 30000/1001 -q draft -o renders/preview.mp4
python3 verify.py  # sahkan skrip 100% sama
```

- `script.py` – naratif, highlight dan pilihan syot.
- `vo/voice.wav` + `vo/timings.json` – letakkan suara asal di sini; semua kapsyen, grafik dan syot mengikut masanya.
  Format: `{"hook": {"words": [[mula, tamat], ...]}, ...}`, satu pasangan bagi setiap perkataan.
- Render akhir (selepas kelulusan sahaja): `PREVIEW=0 python3 build.py`, kemudian render dengan `-q delivery`.
