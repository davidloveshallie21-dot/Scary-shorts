# Night Shift Tales – daily Short pipeline

Each episode is a ~45–58s vertical (1080x1920, 30fps) animated horror Short, made entirely in code:

1. `vo/make_vo.py` – narration with ffmpeg's built-in `flite` voices (narrator `rms`; phone voices `slt`/`kal16`/`awb` with phone filters). Writes `vo/timeline.json` + `vo/vo.npy`. Each line has spoken text, caption text, and a pause.
2. `render.py` – base layers (lobby, phone, bedroom, hallway, door), camera moves, grain, vignette, end card.
3. `render2.py` – creature sprite (long limbs, hair, grin), jump-scare face, narration-timed word-by-word captions, scene timeline. `python3 render2.py stills 12.0 30.0` to preview, `python3 render2.py video` to render.
4. `audio3.py` – synthesized sound design (drone, rings, footsteps, heartbeat, stingers) ducked under the narration → `audio3.wav`.
5. Concat scenes (`-c copy`), mux audio, keep the file under 100 MB (crf 23, maxrate 14M).

New episodes: copy the latest `pipeline/epNNN` folder, write a NEW original story, change scenes/settings/creature so each episode looks different, render, commit to `videos/epNNN-slug.mp4`, then upload via Windsor.ai YouTube `upload_video` using the raw URL
`https://raw.githubusercontent.com/davidloveshallie21-dot/Scary-shorts/main/videos/<file>`.

Log every episode in `EPISODES.md` so stories never repeat.
