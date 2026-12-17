# Night Shift Tales – daily Short pipeline

## LONG-FORM VIDEO (from 2026-12-17, owner request) — separate from the two daily Shorts
A third daily run (starts 5:47 PM ET, ready ~8 PM ET) makes ONE regular, horizontal YouTube video of 15+ minutes. It does NOT change the two daily Shorts in any way.
- Standalone story each day (not chapters of the Shorts), new premise/character/creature/setting not used in EPISODES.md or LONG.md; same cartoon style, same narrator (Kokoro am_michael).
- 1920x1080 landscape, 30fps, 15:00-20:00 long (never under 15:00). Use a landscape copy of the toolkit (`pipeline/long<NNN>/`, toonkit with W, H = 1920, 1080; captions lower-center, below faces; sets drawn wide).
- Plan it as 5-6 acts of ~3 min (~2,000-2,500 words narration), 10-14 sets reused with different lighting/camera, 150+ shots (new shot or camera move every 4-7 s), the main character on screen with expressions, 3-4 scares spread through the story, sound design with mix.py, an intro title card and an end card.
- Render in scene chunks (encode() already does this); expect ~90-120 min on 2 cores. Encode at crf 23, keep the file under 2 GB.
- The file is too big for the repo (GitHub's 100 MB limit): upload it as an asset of a GitHub Release tagged long<NNN>, and commit only the pipeline folder (no video). Never auto-upload it to YouTube (Windsor.ai's daily upload is used by the 4 PM Short); the owner posts it by hand.
- Log it in LONG.md (number, date, title, premise, main character, length, download link).

## LENGTH (from 2026-12-16): TikTok-eligible
Every episode must be MORE than 60 seconds so it qualifies for TikTok's Creator Rewards (owner posts to TikTok by hand; we only auto-post to YouTube).
Target a total video length of 70-90 seconds (narration ~65-85 s + end card). Hard limits: at least 65 s total, at most 170 s (YouTube Shorts cap is 3 min).
Longer stories need more scenes and more visual change: a new shot or camera move every 3-6 seconds so it never sits still. Render takes roughly 15-20 minutes at this length.

## VARIETY RULES (owner request — keep episodes unpredictable)
- Do NOT reuse the same main character every time. Design a new protagonist for most stories (different age, gender, look, job, setting) using the same drawing style; the night clerk `clerk()` is only for occasional returns.
- Do NOT always put the scare at the end. Vary the structure: an early jump scare in the first 10 seconds then a slow-burn ending; a fake-out scare mid-story then the real one; a quiet, unsettling ending with no jump scare at all; two scares; a final twist that is creepy rather than loud. Don't use the same structure two episodes in a row, and note the structure used in EPISODES.md.
- Vary settings, creatures, color palettes and endings (not always "Follow for Part N").

## CURRENT STYLE (from episode 4 on): cartoon 2D animation — use `pipeline/ep004-cartoon/`
The owner wants the look of animated horror-story channels: semi-realistic 2D cartoon art with thin ink outlines,
flat colors + cel shading, muted purple-gray night grade, detailed interior sets, the main character ON SCREEN,
and plain white subtitle captions in a dark box (not the yellow word-by-word captions).
- `toonkit.py`: `Toon` drawing class (outlined shapes at 2x, glow layer, `sprite=True` gives RGBA), `cam`, `paste` (sprite with scale/rotation/alpha), `grade` (night tint, vignette, `red=` for alarms/danger), subtitles (`build_subs`, `finish(fr, t, subs)`), `end_card`, `encode`, `contact`.
- Recurring characters: `clerk(pose, eyes, mouth, look)` — the night clerk (curly brown hair, navy staff jacket); poses idle/phone, eyes open/wide/half/closed, mouth closed/open/gasp. `ghost(tilt, grin)` — the smiling woman (Room 408 arc). Add new characters in the same style (thin ink lines, cel shade) for new stories; the clerk can narrate any "night shift" story.
- `ep4.py` is the full template: sets drawn once with `Toon`, scenes in `render(t)`, blinks/expressions by swapping cached sprite variants, shakes, smoke, phone display text, jump scare, sound design (`mix.py`), `python3 ep4.py stills …` then `python3 ep4.py video`.
- Narration: `make_vo3.py` (Kokoro, voice am_michael — see Voice section). Scene times come from the narration timeline, so write the lines first, then set scene boundaries from `ep4vo/timeline.json`.
- A full render takes ~9 minutes on 2 cores.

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

## Latest toolkit (use this): `pipeline/ep002-003/`
- `make_vo2.py lines.json outdir` – narration from a JSON list of [spoken text, caption, pause, voice]; voices: narr, narrphone, woman, guard, man, manclose.
- `nst.py` – shared helpers: set_timeline, finish (vignette/grain/captions), fog, whip pan, scare (full-frame face jump scare), end_card(lines), encode (renders scenes, joins, muxes), stills (contact sheet).
- `mix.py` – Mix class: drone, ring, ticks, steps, heartbeat, buzz, crackles, wind, creak, ding, knock, whoosh, thud, sting, boom, riser, scream_burst, whisper_tex; `write()` ducks the bed under the narration.
- `ep2.py`, `ep3.py` – full episode examples (`python3 epN.py stills 3 10 20` / `python3 epN.py video`). Run from a folder that has render.py, render2.py and ep1's `vo/timeline.json` (copy from pipeline/ep001/).
- Hide captions on the jump scare and end card (`caption=t < scare_start`).

## Limits
- TWO episodes a day (from 2026-12-16): the afternoon run (4:07 PM ET) makes one and auto-uploads it to YouTube (never post before 4:00 PM ET - owner rule); the evening run (7:13 PM ET) makes another, does NOT upload it, and logs it in EPISODES.md as "EVENING - owner posts by hand" (owner posts it to YouTube + TikTok). Each run must avoid the premise, character and scare structure of the run before it.
- Windsor.ai free plan: **1 YouTube upload per day** (resets midnight Pacific). Upload only one video per run.
- Videos must be under 100 MB for Windsor.ai.

## Voice (use this, not flite): `pipeline/ep002-003/make_vo3.py`
Natural neural narration with Kokoro. Setup each run (files are too big for the repo):
```
pip install --break-system-packages -q kokoro-onnx soundfile
curl -sL -o pipeline/ep002-003/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sL -o pipeline/ep002-003/voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
(Do not commit kokoro.onnx / voices.bin.) Then `python3 make_vo3.py lines.json outdir` (same lines.json format as make_vo2). Voices: narr = am_michael (the user picked this one; keep it), woman = af_bella (phone), guard = bm_george (phone), man/manclose = am_fenrir pitched down. Lines play at natural speed; never slow them down. Write times like "3:12 AM" normally: make_vo3 normalizes A.M. / A M to "AM", which the voice says correctly as "ay-em" with no pause (never write "ay em": it is read as "I am"). If the install or download fails, fall back to make_vo2.py (flite) and say so in the run summary.
