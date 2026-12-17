# Night Shift Tales – daily Short pipeline

## SERIAL MODE (from 2026-12-17, owner request) — overrides the VARIETY RULES below
The owner wants ONE continuous story told in chapters, so he can edit all chapters together into one long video (15+ min).
Both daily runs (4:07 PM ET auto-posted chapter, 7:13 PM ET chapter the owner posts by hand) make the NEXT chapter of the current series.
- **SERIES.md is the story bible.** It holds: series title + slug, status (RUNNING / FINISHED), the full planned arc (12-14 chapters of 70-90 s ≈ 15-20 min total, beginning/middle/end, where each chapter's scare goes), the main character's look + sprite function, creature designs, palette, sets already built, recurring sounds, and a chapter log.
- **Chapter log (most important):** after each chapter record its number, episode number, title, a 2-3 line summary, and a precise HANDOFF for the next run: the exact last narration line, what the final frame shows (set, character position/pose/expression, camera framing, lighting, time of night), and what happens next in the arc.
- **Continuity:** a chapter starts EXACTLY where the previous one ended: same set, same character pose/expression, same lighting, same framing for the first shot (so the cut is seamless), continuing the action. No recap, no "previously", no "Part N" in the narration, no fade-in from black at the start. Still hook in the first 2 seconds by continuing the tension.
- **Shared art:** all art for the series lives in `pipeline/<series-slug>/seriesart.py` (character, creature, sets) plus a copy of toonkit.py/make_vo3.py/mix.py. Each chapter folder `pipeline/ep<NNN>/` imports it (sys.path) and ADDS new sets to seriesart.py instead of redrawing existing ones, so the characters look identical in every chapter. Same narrator (am_michael) and same grade/palette all series long.
- **Each chapter ends on a cliffhanger** (hold the final shot ~1 s, narration finished). Vary the scare structure chapter to chapter (early scare, fake-out, two scares, quiet dread) and keep escalating across the arc. The last planned chapter resolves the story; then set status FINISHED and the next run starts a new series (new character, creature, setting, palette per the VARIETY RULES).
- **Two files per chapter:**
  - `videos/ep<NNN>-<slug>-clean.mp4` — for the owner's long edit: NO end card, no fade to black at the end (last frame held ~1 s).
  - `videos/ep<NNN>-<slug>.mp4` — the Short to post: the same video + a ~3 s end card ("NIGHT SHIFT TALES" / "The story continues..." / FOLLOW). This is the one uploaded/posted.
  Both 1080x1920 30fps, over 65 s, under 100 MB. Render once and make the Short by concatenating an end-card clip onto the clean video (no second full render).
- YouTube/TikTok titles may say "Part N" (e.g. "The Night Ferry - Part 3 #shorts #horror"); the narration must not.
- Log every chapter in EPISODES.md as usual (premise column starts with "<Series title> ch N:").

## LENGTH (from 2026-12-16): TikTok-eligible
Every episode must be MORE than 60 seconds so it qualifies for TikTok's Creator Rewards (owner posts to TikTok by hand; we only auto-post to YouTube).
Target a total video length of 70-90 seconds (narration ~65-85 s + end card). Hard limits: at least 65 s total, at most 170 s (YouTube Shorts cap is 3 min).
Longer stories need more scenes and more visual change: a new shot or camera move every 3-6 seconds so it never sits still. Render takes roughly 15-20 minutes at this length.

## VARIETY RULES (owner request — keep episodes unpredictable) — apply BETWEEN series; inside a series see SERIAL MODE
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
- TWO episodes a day (from 2026-12-16): the afternoon run (4:07 PM ET) makes one and auto-uploads it to YouTube (never post before 4:00 PM ET - owner rule); the evening run (7:13 PM ET) makes another, does NOT upload it, and logs it in EPISODES.md as "EVENING - owner posts by hand" (owner posts it to YouTube + TikTok). In SERIAL MODE each run makes the next chapter of the current series (see SERIAL MODE).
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
