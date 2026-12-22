# Brief: build ONE vertical Short for CANDLEGRIM (this week's batch)

Repo: the cloned davidloveshallie21-dot/Scary-shorts. (When a subagent builds the Short it does not commit; the lead merges, logs EPISODES/LIBRARY and commits.)

The owner can't pay for re-renders: get it right the first time, and check carefully before the final render.

## Read first
- PIPELINE.md: read ALL of it. The WEEKLY BATCH section at the top wins over everything else (pre-render checklist, sound rules, no repeated sounds, engagement). Also read OFFICIAL STYLE, STORY RULES, LENGTH, VARIETY RULES and Voice.
- LIBRARY.md (creatures + sounds already used: do NOT reuse any of them).
- NEWEST example: pipeline/ep009 (The 14th Step, made yesterday: vertical toonkit with crf 24 / maxrate 2M so Shorts stay under 25 MB, forum UI, Mix.cello bed, beard/temples in realtoon). Older example: pipeline/ep008 (ep8.py + ep8art.py + thumb.py + outline.md + ep8_lines.json) shows the full workflow: lines json -> make_vo3 -> timeline -> scenes -> stills -> audio -> video.

## Setup
- mkdir pipeline/ep<NNN>; copy pipeline/shared/* into it; set `W, H, FPS = 1080, 1920, 30` in its toonkit.py (vertical; compare with pipeline/ep008/toonkit.py and keep caption placement right for vertical).
- Install Kokoro per the Voice section of PIPELINE.md (pip install kokoro-onnx soundfile; download kokoro.onnx + voices.bin) and put/symlink them in pipeline/ep<NNN>/ (never commit them). Narrator = am_michael via make_vo3.py.
- Put your new creature function(s) and new scare sound(s) in YOUR folder's copies of entities.py / mix.py (or in your epNart.py), clearly named, so the lead can copy them into shared later.
- Only 2 CPU cores and 7 GB RAM: render with encode_par jobs=2 when nothing else runs, and never run two heavy jobs at once.

## The Short
- 65-90 s total (ffprobe-checked), 1080x1920, 30 fps, under 25 MB (crf 23 is fine; lower the bitrate if needed).
- Outline first (outline.md). A hook in the FIRST SECOND: the scariest frame or line plus bold on-screen hook text (Anton font, /usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf). Steady escalation, then a sharp ending or twist that makes people comment or rewatch. The last shot loops into the first.
- Don't announce scares in the narration at the moment they happen; let picture and sound land, then the narration reacts.
- realtoon style: the lead big in frame with expressions, blinks and lip-sync; lowbody.full_body for any standing, walking or entering shot; detailed set(s) and props; readable light; a new shot or camera move every 3-6 s; plain white subtitle-box captions never over faces and hidden during the jump scare. Inclusive casting as specified.
- ENGAGEMENT BOOSTERS (PIPELINE.md, all required): (1) an easy one-tap comment prompt on screen + narrated in the last 2-3 s before the end card (e.g. "Comment 1 if you'd ..., 2 if you'd ..."), fresh wording; (2) a like + subscribe ask on the end card; (3) ONE hidden creepy detail most people will miss (plan it in outline.md; note its timestamp), and the pinned comment in upload.md asks about it ("Did anyone else see ... at 0:41?"); (4) a curiosity title whose first 3 words hook.
- GRIM (the channel mascot; read the GRIM section of PIPELINE.md and CHANNEL_NOTES.md): hide Grim ONCE for ~1-1.5 s as your hidden detail, using a sprite from pipeline/shared/mascot/ (grim-peek-edge.png lined up with a door frame / wall corner / screen edge is the owner's favorite; grim-peek-post.png; grim-full-body*.png far back in a dark corner). Small, darkened/tinted to match the scene's light, no sound, never over a face or caption, never the story's monster. Paste it with alpha (PIL/numpy) inside your render(t). Note the timestamp; the pinned comment in upload.md is a fresh wording of "Did you spot Grim? 👀 Drop the timestamp." Also add a small Grim peeking in from the side of the end card. Check both on the contact sheet (add stills at those exact times).
- SUBSCRIBE: end with a ~3-4 s end card: "CANDLEGRIM", "SUBSCRIBE", "a new full story every Friday", with a narrated line over it in your own fresh wording (e.g. "Subscribe. There's a new full story every Friday."). The comment question goes in upload.md.
- SOUND (owner rules, strict): an effect only where it matches what we see or hear about AND adds something eerie or an important detail. No musical stingers on ordinary physical actions. The scare hit must fit the threat's material. Never repeat an effect over and over; one different scare sound per scare. Don't use any sound listed in LIBRARY.md (retired or recent); use the new sounds named in your assignment, plus the ambient/music bed named there. Write sound_cues.md: time | sound | what it represents | why it's there. Delete any cue you can't justify.
- PRE-RENDER CHECK: render a contact sheet that covers EVERY shot (e.g. a still every 2-3 s, labelled with the time) and LOOK at it with the Read tool. Fix: characters off-frame or cut by the edge, captions over faces, people passing through furniture, stick arms, placeholder props, unreadable dark shots, static stretches, and a creature that isn't scary or clear. Re-check after fixing. Then run the audio and the one final video render. Afterwards pull 6 stills from the final mp4 and look at them, and check that the audio isn't clipping (ffmpeg volumedetect max_volume < -0.5 dB).

## Deliverables (in your folder unless noted)
- videos/ep<NNN>-<slug>.mp4 (repo videos/ folder)
- videos/ep<NNN>-<slug>-thumbnail.jpg: a 1080x1920 cover (scared lead big, threat clearly visible, 2-3 heavy Anton words that don't repeat the title; see pipeline/ep008/thumb.py)
- outline.md, ep<N>_lines.json, ep<N>.py, ep<N>art.py, sound_cues.md, thumb.py, vo/timeline.json (no other vo files), a .gitignore like pipeline/long003/.gitignore (ignore vo/* except timeline.json, work dirs, wav, mp4, jpg, kokoro files)
- upload.md: YouTube title (curiosity-style, under 100 characters, ending in "#shorts #horror"), description (2-3 sentences + "Subscribe for a new full story every Friday." + hashtags), 10-15 tags, a PINNED COMMENT (the hidden-detail question or the 1/2 vote, ready to paste), and a TikTok caption with hashtags.
- Delete your work/frames dirs and wav files when you're done.

## Final reply to the lead (keep it short)
Title, final length (ffprobe), file size, the video path, the cover path, the contact sheet path, a one-paragraph premise, the lead character (age, look, skin tone, build), the creature (name, function name, look and how it moves), the new sounds (name + what they sound like + function names), the music bed, the scare structure with times, and anything that didn't go to plan.
