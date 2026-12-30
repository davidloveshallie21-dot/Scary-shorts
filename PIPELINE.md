# CANDLEGRIM – channel pipeline
> Read CHANNEL_NOTES.md first: the owner's decisions, taste, rejected ideas and working style.

## CHANNEL NAME = CANDLEGRIM (owner, 2026-12-22) — replaces "Dread Archive" and "Night Shift Tales" EVERYWHERE
- Title cards: `CANDLEGRIM · TALE #NNN` (long videos keep their LONG.md numbering). End cards: `CANDLEGRIM` + the subscribe line. Descriptions/hashtags: #candlegrim (never #dreadarchive). Upload kits and scheduled tasks use Candlegrim.
- Brand idea: the hooded figure holding a candle (current avatar) is the channel's mark; a candle flickering/lighting is a fine title-card motif. Wherever older text below says DREAD ARCHIVE, read CANDLEGRIM.
- Handle: the owner will switch to @Candlegrim when YouTube allows (after ~2026-12-26). Until then the old handle @DREAD-ARCGIVE still works.


## GRIM = the channel's mascot (owner art, 2026-12-22) — appears in EVERY video
- Grim is a tall, pale, hairless creature with huge black eyes and a needle-tooth grin who watches from behind door frames. Art (owner-supplied, painted style; never redraw or recolor him, only scale/darken to match a scene's light): `pipeline/shared/mascot/grim-peek-edge.png` (peeking around a straight edge: line its right edge up with a door frame, wall corner or the side of the screen), `grim-peek-post.png` (peeking from behind a wooden post, post included), `grim-full-body.png` / `grim-full-body-b.png` (standing, claws out), `grim-original-brand-art.png` (the brand art used for the banner + profile picture; `pipeline/branding/grim_brand.py` builds those).
- **Hide Grim once in every Short and every long video** (this is the HIDDEN DETAIL engagement booster): ~1-1.5 s, small, in a dark doorway/corner/background or peeking from behind a frame at a shot edge, lit to match the scene, NO sound cue, never over a face or caption. Log its timestamp in outline.md and upload.md. Pinned comment: "Did you spot Grim? 👀 Drop the timestamp." (vary wording).
- End cards: Grim peeks in from the side next to the CANDLEGRIM / like / subscribe text.
- Grim is the channel's watcher, never the story's monster (each story still gets its own new creature). Keep him rare on screen so finding him stays fun.
- These PNGs are assets, so committing them is fine (the no-media rule is about rendered videos/audio).

## WEEKLY BATCH (owner, 2026-12-21) — REPLACES every earlier schedule, length and Short rule below
- **SCHEDULE (owner, 2026-12-22, replaces the Monday batch): spread the work out — the owner's Claude usage is shared with his trading tasks (weekday scans 4:15 AM-3:35 PM ET), so NEVER make a whole week in one day and never start work before 4 PM ET.**
  - **Daily (every day, 4:17 PM ET):** task "CANDLEGRIM daily Short" makes ONE Short (if none is already queued for today) and auto-uploads it at 6:00 PM ET via Windsor.ai. Fridays it uploads the long story's teaser Short if one is queued, otherwise a standalone Short.
  - **Weekly (Saturday, 4:47 PM ET, no trading on weekends):** task "CANDLEGRIM weekly long video" makes the 25-35 min long video + its teaser Short, for the owner to upload by hand the FOLLOWING Friday (~5 PM ET); the teaser is queued for that Friday. The long video is sent to the owner as a file.
  - One build per run, one video per day. If a run hits a usage limit, stop cleanly, commit work-in-progress code/text, and say so; the next run picks it up.
- (retired 2026-12-22) **One run a week, everything on day 1.** Each batch = ONE 25-35 min long story (posted by the owner on FRIDAY) + 7 vertical Shorts: 6 standalone original 65-90 s stories plus Friday's teaser for the long story (see SCHEDULE). Plus all thumbnails/covers and one upload kit. The old daily Short tasks are paused; no 15-minute videos.
- Build order: Monday's standalone Short first (it posts that evening), then the other standalone Shorts, then the long video, then its Friday teaser. Each Short follows the Short rules (LENGTH, VARIETY RULES, vertical toonkit W, H = 1080, 1920): its own premise, lead, setting, threat, palette, scare structure and scare sound, all different from each other and from the long video. Mix subgenres across the 7 (e.g. occult, cryptid, psychological, haunted object, forum-confession, folk horror, liminal place).
- Only the daily upload task uploads (one Short per day, Windsor free plan = 1 upload/day). The batch run never uploads. The long video is never auto-uploaded.
- **Storage:** commit ONLY the 7 Short mp4s + their covers to `videos/` (needed for the raw URL that Windsor uploads from; keep each Short under 25 MB). Never commit the long video, audio, work files, kokoro.onnx or voices.bin. GitHub Releases are refused for these sessions, so send the long video to the owner as a file (keep it under 400 MB). Delete big work files when done.
- **Done right the first time (owner has no budget for re-renders):** follow the PRE-RENDER CHECKLIST below before the one full render. Never deliver something you haven't checked; never plan on a "v2".
- PRE-RENDER CHECKLIST: (1) outline checked against STORY RULES, engagement and anti-repetition; (2) continuity list; (3) contact sheets covering EVERY shot (not just samples), looked at and fixed: nobody off-frame or cut by the frame edge, no captions over faces, nobody through furniture, faces readable, creature visible and scary, no placeholder props; (4) the SOUND CUE SHEET (below) reviewed line by line; (5) a 60-90 s test render with the final audio around the first scare, watched as stills + checked for sync; only then (6) the full render; (7) ffprobe length/size, spot-check stills from the final file, listen-check levels (no clipping, narration always clear).
- **BACKGROUND LEVEL (owner, 2026-12-30: "the background sounds were way too loud in last week's shorts"):** music beds and ambience sit well under the narration. `Mix.write()` scales the whole bed to `mix.BED_PEAK` (now 0.2, was 0.5) and ducks it by `mix.DUCK` (0.6) under the voice, whatever gains you pass, so never raise those. Add scare hits after `write()` (like ep016's `audio()`) so they still land.
- **SOUND RULES (owner):** a sound effect must match what we see or hear about (a couch dragged = heavy wood scraping on floor, never a piano/musical hit; a door = a door). Use an effect ONLY when it adds something eerie or an important detail; silence and the ambient bed are better than a random effect. No musical stingers on ordinary physical actions. Scare hits must fit the creature's material/nature. Write `sound_cues.md` in the episode folder: every effect with its time, what on-screen/narrated thing it represents, and why it is there — delete any line you can't justify.
- **CYCLE EVERYTHING:** new lead character and cast every batch (inclusive casting), a brand-new creature, at least one brand-new scare sound, and a different music/ambient bed palette (drone key, instrument texture, tempo) from the last 3 batches. Log music beds in LIBRARY.md like creatures and sounds. Never reuse a creature or scare sound used in the last 10 videos.
- **GROWTH (owner, 2026-12-21: 5 subscribers, ~1.8K views/week, long videos only 12-79 views; audience 25-34, 71% male, 71% US):**
  - Long video: hook in the first 10 s, then a short spoken + on-screen subscribe ask after the hook (~0:40-1:30, one line, e.g. "If you like stories like this, subscribe - a new Dread Archive file drops every Friday"), a small animated subscribe lower-third once mid-video (not over faces or during scares), and a closing ask + comment question on the end card (20 s end screen space for YouTube end-screen elements).
  - Shorts: hook in the first second (scariest frame/line + bold text), a sharp ending or twist that makes people comment or rewatch (last shot loops into the first), and an end card "SUBSCRIBE - a new full story every Friday". Each Short gets its own title, description and comment question. Suggest setting the latest long video as each Short's Related video.
  - Upload kit: 3 curiosity titles per video, description with chapters, hashtags, tags, pinned comment, end screen, playlist "Dread Archive Files", and a 7-day posting calendar (which file to post which day and time).
  - Thumbnail every long video (1280x720) and a 1080x1920 cover per Short: big scared face, creature clearly visible, 2-4 Anton words.
- **NO REPEATED SOUNDS (owner, 2026-12-21):** inside one video every scare hit is a different sound, and no effect is used over and over (no looped footstep/creak/knock patterns that repeat identically; vary takes and pitch, or leave it out). Across videos, rotate: check LIBRARY.md "last used" and skip anything from the last 10 videos. Fewer, better sounds beat many.
- **EVERY STORY DIFFERENT:** rotate subgenre (occult, folk horror, cryptid, psychological, haunted object, cosmic, home invasion, survival, liminal places...), POV (first person / third person / told by a witness), setting type, structure and ending type. Log them in LONG.md so the next batch can check.
- **FORUM-CONFESSION STORIES (owner idea):** now and then (about one batch in three) tell the story in the style of a viral internet horror post: first person, "I've never told anyone this", posted as updates ("Update 2: it happened again"), with a reader-reply twist. Write it fully original: never copy, adapt or retell a real post, never name a real website or username. Show the "posts" on screen as an invented forum UI.
- **ENGAGEMENT (owner wants many more subscribers):** every long video and Short asks for ONE specific action (subscribe for Friday's file, or answer the comment question); vary the wording each time so it doesn't sound canned. Comment questions should invite choices or personal stories ("Would you have opened the door? Have you ever heard your name called in an empty house?"). Add a recurring channel hook: each file ends with a short teaser line for next Friday's story so viewers come back.
- **ENGAGEMENT BOOSTERS (owner, 2026-12-22; week stats: 2.0K views, 42 likes, 5 comments, 10 shares, 5 subs; Shorts get 150-200 views, long videos 12-79). Every video must have ALL of these:**
  1. **Easy comment prompt IN the video** (last 2-3 s before the end card, on screen + narrated): a question with a one-tap answer, e.g. "Comment 1 if you'd go down. 2 if you'd sell the house tonight." Easy formats get far more comments than open questions. Never the same wording twice.
  2. **Like + subscribe ask on the end card**, fresh wording each time (e.g. "If that got you, hit like. Subscribe for Friday's full story.").
  3. **A hidden detail** in every Short (a face in a window, a wrong number, a figure in the background) that most people miss; the pinned comment asks "Did anyone else see what's in the window at 0:41?" so people rewatch and comment. Plan it in outline.md.
  4. **One two-part story a week:** one standalone Short ends on a cliffhanger, "Part 2 tomorrow - subscribe so you don't miss it", and the next day's Short is Part 2 (it must still be scary on its own).
  5. **Pinned comment** written for every video in upload.md (the owner pins it; Windsor can't post top-level comments). It is the hidden-detail question or the 1/2 vote.
  6. **Weekly community poll** in the Monday upload kit for the channel's Posts tab, e.g. "Which story should be next Friday's long video? A) ... B) ... C) ...". The owner posts it Monday; the next batch's long video uses the winning option, so viewers feel ownership.
  7. **Titles:** the first 3 words are the hook; questions, confessions or "I/My ..." framing. Long-video thumbnails always custom (scared face + creature + 2-4 words); never the old banner.
- Long video file: target under 400 MB so it can be sent as a file (crf 23, lighter/static film grain; 2-pass to a size if needed). Shorts 65-90 s (TikTok-eligible), under 100 MB each.


## OFFICIAL STYLE (owner approved 2026-12-17) — use for EVERY video (both Shorts and the long video)
- (owner, 2026-12-17) Keep body definition but NEVER dramatic: chest forms on curvy women are soft (no ink outline, faint highlight), "curvy" is only slightly fuller hips and chest — never so wide that it pushes the arms out (no pinched waist / stretched torso). Long hair falls onto the shoulders and ends in uneven clumps (never flat panels stuck to the head). Caps must meet the brim with no skin gap. All of this is in `pipeline/shared/realtoon.py`; don't change other builds.
The owner approved the "realtoon" look after a long review (preview: Tank Zero scenes). It replaces the older `ep004-cartoon` look below.
Master code lives in `pipeline/shared/` (keep it up to date): copy `realtoon.py`, `rt2.py`, `toonfx.py`, `props.py`, `entities.py`, `toonkit.py`, `mix.py`, `make_vo3.py` into the new episode folder
(`long001/long1.py` shows how they are wired: `IN()`/`WA()` place `realtoon.person()` sprites by head center, `X.put_actor` breathing, `X.blink_eyes`, `SPEECH.mouth` lip-sync, `X.dof`, `X.caustics`/`X.dust`, `X.bloom`, `X.film`, `X.moody`).
For the vertical Shorts, keep `W, H = 1080, 1920` in toonkit.py (realtoon sprites are resolution independent); everything else is the same.
- **Characters**: `realtoon.person(Look(...), pose, eyes, mouth, look, brows)` — curved outlines, defined faces (almond eyes with heavy lids, shaped nose, colored lips for women), hair that grows from the head (thin line at the hairline, strands from the part, sheen), body definition (shoulders, arms with elbows and cuffs, chest form, waist/hips), crisp hand-placed cel shadows (light from upper left), clothing details (pockets, seams, straps, folds), smooth hands (no lines across fingers). Raised-arm poses (`phone`, `scared`, `hand_cheek`, `flash`) use full bent arms — never stick arms.
- **NO dark circles around the eyes** (`Look(tired=False)` default). Use `tired=True` only for a deliberately creepy/haunted moment; the monster variant (`monster=True`) has black eyes.
- **INCLUSIVE CASTING (owner rule)**: every episode's characters must differ in skin tone (`realtoon.SKIN_TONES`, use several, light to dark), body type (`build=` slim | average | athletic | buff | curvy | heavy, plus `chest_k`, `hip_k`, `shoulder_k`) — never a cast of only skinny people — and vary gender, age (`age=`), and hair (`hair_style`, `HAIR_COLORS`). Each character gets their own defining features. Men: broader shoulders, thicker neck, squarer jaw; women: narrower shoulders, chest form, waist and hips. Keep it tasteful (characters are clothed; no sexualized framing).
- **Backgrounds and props are detailed**, never placeholder shapes: real framed pictures (e.g. a sepia photo), pleated lamps, curtains, shelves with books, clocks, wallpaper/wainscot texture (`props.build_home` is the example). Fish/animals are drawn properly (`props.fish`: curved body, fins, belly, gills, eyes, markings) and swim head-first.
- **Ghosts and creatures (owner rule)**: NEVER default to "a pale person". Every story gets its own original entity with a distinct silhouette, look and way of moving. `entities.py` has six examples to adapt or learn from — `shadow_man` (smoke-edged silhouette, `smoke_edges()`), `veiled_bride` (lace veil, smile shows through), `drowned` (hair over the face, pond weed, `drips()`), `porcelain` (doll face that cracks open), `horned` (goat skull, burning invented sigil), `many_eyes` (eyes open across the skin). Design new ones too (e.g. something wearing a family member's clothes wrong, a figure made of hair, a thing that only exists in reflections, a choir of faces). Six is only a start: EVERY video must add at least one brand-new creature design to `pipeline/shared/entities.py` and to LIBRARY.md, and try hard never to reuse one (never two episodes in a row; otherwise only if unused in the last 10 videos). Use invented symbols, never real religious ones.
- **Scare sounds (owner rule)**: don't reuse the same screech. `mix.py` has `Mix.scare(time, kind, gain)` with 12 different hits (`mix.SCARES`): violin_stab, reverse_swell, sub_drop, metal_scrape, choir, static_burst, bell_toll, breath_rush, piano_cluster, wail, creak_slam, silence_click. EVERY video must also add at least one brand-new scare sound to `pipeline/shared/mix.py` (`SCARES` + a branch in `scare_sound()`) and LIBRARY.md. Use a different sound for each scare, match it to the creature, prefer sounds not used recently, and retire the old `sting`+`scream_burst` screech. Update the "last used" columns in LIBRARY.md.
- Mood: muted colors with one soft pool of light (`X.moody`), film grade, set texture (`X.enrich_set`). Check a contact sheet of stills from every scene before rendering and fix anything off-frame, captions over faces, stick arms or placeholder props.

## STORY RULES (owner request, 2026-12-17) — read before writing ANY Short or long video
Good stories take real work, and keeping them fresh takes even more. Outline first, check it against the logs, then write.
- **Tasteful horror**: dread, atmosphere and character over shock. No gore for its own sake, no sexual content, no cruelty to children or animals as spectacle, no real people, and no stereotypes of real religions or cultures.
- **The owner loves the supernatural and the occult** — lean into it OFTEN (not every video): hauntings, possession, cursed or bound objects, séances and spirit boards, folk magic and old folklore, witchcraft and covens, summonings, pacts and bargains, omens, liminal or "wrong" places, ancestral curses, cosmic dread. Keep any ritual fictional and vague — never real step-by-step occult instructions. Mix in other kinds now and then (cryptids, realistic human threats, psychological horror) so the channel doesn't become one note.
- **Outline before writing** (put it in the episode folder as `outline.md`): hook (first 10 s / first line) · who the main character is and what they WANT or stand to lose (a sick kid, money, a secret, guilt) · the strange thing · 3+ escalations · clues planted early that pay off · the reversal or twist that recasts earlier scenes · the ending.
- **Make it feel real**: specific small details, a narrator with a voice (dry humor, regret, the odd thing nobody else noticed). Try first-person ("I") stories regularly, not only third person. Don't label invented stories as true.
- **Don't announce scares**: build silence and let picture + sound land the scare, then let the narration react. No "Something slammed into the glass" said at the same moment it happens.
- **Anti-repetition checklist** — before writing, read EPISODES.md and LONG.md and make the new story differ from the last 5 entries in: premise, setting type, job/role, the threat/creature, subgenre, POV, structure and ending. Note the subgenre + main tropes in the log row so the next run can check them.
- **Overused so far — avoid for a while**: lone night-shift worker (every story so far), a list of rules / warning card, a phone call that explains the lore, a mimic or copy of the hero, a sealed/forbidden room or machine, "the old guard knew all along". Vary the jobs and situations: not every protagonist is at work at night (students, families, travellers, kids at a sleepover, a new homeowner, a priest, a babysitter, a hiker, a medium, a moving crew...).
- Shorts (70-90 s) need ONE strong idea and a sharp ending; long videos (15-20 min) need a full arc with acts, a cast of 2-5 distinct characters, and at least one genuine surprise.

## LONG-VIDEO LOOK (owner, 2026-12-17) — build long videos the way the Shorts look. Overrides the long-video scheduled task where they differ.
- Copy the toolkit from `pipeline/long002/` + `pipeline/shared/` (official realtoon style + `lowbody.py`), NOT an old ep folder. Channel is DREAD ARCHIVE (title card "DREAD ARCHIVE · FILE #NNN"), never "Night Shift Tales".
- FRAMING: characters must be big in the frame, like the Shorts. Mostly medium shots (one or two people, head to knees or full body) and close-ups. Wide group shots only to establish a room, then cut in. Never leave four or five tiny people across the frame for long.
- FEET: plan the story with people standing and moving, not only sitting at a table. Every standing, walking, entering, or arriving shot uses `lowbody.full_body` (with walk cycles), so characters have hips, legs and shoes.
- LIGHT: keep scenes readable on a phone. Spooky, but faces and bodies always clearly visible. No long stretches lit only by a small flashlight circle; add moonlight/lamp fill.
- QUALITY: `toonkit.encode_par` now uses crf 17 / preset medium / tune animation (about 4-8 Mbps). A 25-35 min video will be over the 400 MB file-send limit: deliver it through the owner's Google Drive connector if it's available; otherwise send the best version that fits under 400 MB and say so.
- (long003 note) The per-frame film grain makes crf 17 hit the 16 Mbps cap (~3 GB for 25 min), so `encode_par` now uses crf 18 with `-maxrate 8M` (about 1.5 GB for 25 min, still clean). Mixing a 25+ min soundtrack: run `audio` alone (the memory-light mixer is in `mix.py`).
- Make 2 vertical Shorts from each long video (best hook + a scare, 60-90 s, "full story on the channel" end card) and deliver them with it.

## CHANNEL = DREAD ARCHIVE (owner, 2026-12-17)
- Title cards say `DREAD ARCHIVE  ·  FILE #NNN` (long videos numbered in LONG.md order; Tank Zero = #001, The Empty Chair = #002). End cards say DREAD ARCHIVE plus a one-line question for the comments. Never "Night Shift Tales" again. Branding art: `pipeline/branding/brand.py`.
- LENGTH (owner, 2026-12-17): from long003 on, every long video is 25-35 minutes (about 4,000-5,500 narrated words, ~280-380 lines). Plan the outline with more escalations and a mid-video twist so the length is earned, not padded.
- ENGAGEMENT (owner, 2026-12-17): long videos must stay entertaining all the way through and never lose the plot.
  - The outline has one clear spine: what the lead wants, what stands in the way, and what it costs. Every scene must move that forward or deepen it. If a scene could be cut without losing anything, cut it.
  - Something changes every 2-3 minutes: a new clue, a reveal, a scare, a reversal or a decision. Never more than 3 minutes of pure setup or explanation.
  - Big beats at roughly 25%, 50% (a mid-video twist that reframes everything) and 75%, then the climax and a final sting.
  - Plant questions early and pay them off later. Keep at least one open question alive at all times so viewers stay to find out.
  - Before writing lines, check the outline against these rules and against the anti-repetition list.
  - CONTINUITY CHECK (owner, 2026-12-17): before VO, list every fact the story states more than once (how many chairs/people, who is seen on which camera, names, times) and make sure every mention, and every picture, agrees. Name pronunciations go in make_vo3.spoken() so every voice says them the same way.
  - VISUAL CHECK: whenever a line describes someone walking, standing up, entering or being found somewhere, use a full-body shot (`lowbody.py`). Nobody may pass through furniture (draw them behind the table), and contact (grabbing, hugging) must go over or around a body, never through it. Every picture on a wall is a real drawn portrait, never shapes or stick figures.
- Don't run heavy image jobs while a long render is running (a render died once, likely out of memory).

## THUMBNAILS & GROWTH (owner analytics review, 2026-12-17) — audience is 25-34, 71% male, 76% US
- EVERY long video ships with a custom 1280x720 thumbnail (copy `pipeline/long002/thumb.py`): the lead's scared face big on one side, the creature clearly visible (never covered by text), 2-4 heavy words (Anton font) that don't repeat the title. Never reuse the channel banner as a thumbnail.
- Titles: curiosity over labels ("She Set a Place for Me at a Séance… I Wasn't Invited"), keep "Animated Horror Story" at the end if room.
- Shorts: open on the scariest frame/line in the first second with bold on-screen text; make the last shot loop into the first.
- Cut 2-3 teaser Shorts from each long video and tell the owner to set the long video as each Short's "Related video".
- End every video with a one-line question for comments, and suggest a pinned comment with the same question.

## LONG-FORM VIDEO (from 2026-12-17, owner request) — separate from the two daily Shorts
A third daily run (starts 5:47 PM ET, ready ~8 PM ET) makes ONE regular, horizontal YouTube video of 15+ minutes. It does NOT change the two daily Shorts in any way.
- Standalone story each day (not chapters of the Shorts), new premise/character/creature/setting not used in EPISODES.md or LONG.md; same cartoon style, same narrator (Kokoro am_michael).
- 1920x1080 landscape, 30fps, 15:00-20:00 long (never under 15:00). Copy `pipeline/long001/` (landscape toolkit in the OFFICIAL STYLE: toonkit with W, H = 1920, 1080, captions lower-center below faces, sets drawn wide, `encode_par` renders chunks in 2 processes; run `python3 longN.py audio` alone first — the 16-min mix needs ~3 GB).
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

## OLDER STYLE (episodes 4-6, replaced by the OFFICIAL STYLE above): cartoon 2D animation — `pipeline/ep004-cartoon/`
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
- POSTING SCHEDULE (owner, 2026-12-17, replaces the lines below): ONE Short a day at 7:30 PM ET, Saturday-Thursday, auto-uploaded via Windsor.ai (task "daily Short (7:30 PM, Sat-Thu)"). FRIDAYS: no 7:30 Short; instead one Short auto-uploaded at 9:00 PM ET plus the long video, which the owner posts by hand at 9 PM. No daily long video and no second evening Short any more. Every Short also ships a 1080x1920 cover thumbnail (videos/ep<NNN>-<slug>-thumbnail.jpg; example pipeline/ep008/thumb.py).
- (old) TWO episodes a day (from 2026-12-16): the afternoon run (4:07 PM ET) makes one and auto-uploads it to YouTube (never post before 4:00 PM ET - owner rule); the evening run (7:13 PM ET) makes another, does NOT upload it, and logs it in EPISODES.md as "EVENING - owner posts by hand" (owner posts it to YouTube + TikTok). Each run must avoid the premise, character and scare structure of the run before it.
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
