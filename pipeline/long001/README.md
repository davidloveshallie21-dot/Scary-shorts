# long001 — The Visitor at Tank Zero (landscape long-form toolkit)

First long-form (15+ min, 1920x1080) Night Shift Tales video. Copy this folder for the next long<NNN>.

- `make_lines.py` writes `long1_lines.json` (story text; "Ines" is spoken as "Inez"); `python3 make_vo3.py long1_lines.json long1vo` (Kokoro am_michael, ~10 min for ~2,700 words).
- `toonkit.py` is landscape (W, H = 1920, 1080): captions bottom-anchored lower-center (`draw_subs(bottom=1046)`), `build_subs(offset=)` shifts captions by the title-card length, landscape `end_card`, and `encode_par()` renders scene chunks in 2 forked processes (resumable: finished `sN.mp4` chunks are kept), crf 23.
- `long1art.py`: sets drawn 2400x1350 (aquarium exterior, lobby, office with live CCTV monitor wall, jellyfish room, touch pool, glass tunnel with swimming fish, Deep Hall / Tank Zero with rising water, gift shop, staff door, rule card, log book, Walt's home), characters `ines()`, `walt()`, `visitor_back()`, `visitor_face()`, CCTV look `cctv()`, `put()` fast sprite paste.
- `long1.py`: data-driven shot list `S(line, frac, layer, cam0, cam1, chars, tint, fx)` keyed to narration lines; shots longer than 6 s get an extra camera move automatically. `python3 long1.py sheet` (one still per shot), `python3 long1.py audio` (run alone: the 16-min mix needs ~3 GB), then `python3 long1.py video` (~45-60 min on 2 cores).
- `mix.py` now uses float32 + overlap-add reverb so a 16-minute mix fits in memory.
- Do not commit kokoro.onnx / voices.bin / long1vo / long1work / the mp4.
