# CANDLEGRIM — owner decisions & conversation log
Read this before any work on the channel. PIPELINE.md holds the build rules; this file explains *why* and records what the owner liked and rejected so nobody repeats it.

## Who we are
- **Channel:** CANDLEGRIM (renamed 2026-12-22 from "Dread Archive"; earlier "Night Shift Tales"). Faceless animated horror: 2D cartoon ("realtoon") stories, narrator Kokoro am_michael.
- **Handle:** currently @DREAD-ARCGIVE (typo). Owner switches to **@Candlegrim** when YouTube allows (~2026-12-26). TikTok: @scary_shorts67 (owner may rename).
- **Goal (owner):** "We are going to make an awesome channel." Growth, subscribers, likes, comments, interaction. Owner has a limited budget: **do it right the first time, no re-renders.** Owner also runs other important daily tasks (trading scans) — keep compute lean.
- **Audience (YouTube analytics, Dec 2026):** 25-34 (53%), 71% male, ~70% US. Week of Dec 15-22: ~2.0K views, 42 likes, 5 comments, 10 shares, 5 subscribers. Shorts get 150-200 views each (ep009 "The 14th Step": 201 views / 4 likes in 12 h, best so far); long videos only 12-79 views.

## Schedule (2026-12-22: owner asked to spread work out — his Claude usage also runs his trading; nothing before 4 PM ET)
- **Daily 4:17 PM ET:** make one Short, auto-upload at 6:00 PM ET. **Saturday 4:47 PM ET:** make next Friday's long video + its teaser. Never batch a week in one day (the 5-hour usage limit was hit on 2026-12-22 doing that).
- (2026-12-30) The daily maker task "CANDLEGRIM daily Short (make one, 4:17 PM ET)" was only created on 2026-12-30 (until then only the old Monday batch task existed, so Dec 29 had no Short). The Saturday long-video task still does not exist; the old Monday batch task is still scheduled.

### Older schedule (2026-12-21, retired)
- **Monday** scheduled task (10:47 AM ET) makes the whole week: 6 standalone Shorts + 1 long video (25-35 min) + its teaser Short.
- **One Short auto-uploads every day at 6:00 PM ET** via Windsor.ai (free plan: 1 upload/day) — Mon, Tue, Wed, Thu, Sat, Sun = standalone Shorts; **Friday = the teaser Short** for the long story. Task: "CANDLEGRIM daily Short upload".
- **Friday:** owner uploads the long video by hand (~5 PM ET).
- Each Short is its own complete story (NOT clips of the long video — owner retired that idea). Shorts are committed to `videos/` (Windsor needs the raw URL); the long video is never committed (sent as a file). GitHub Releases are refused for these sessions.
- The 15-minute daily long video and the separate Dread Archive daily Short / evening Short tasks are retired.

## What the owner wants in every video
- Genuinely scary, original stories; every story different (rotate subgenre, POV, setting, lead, creature, structure, ending). Occult/supernatural often. Sometimes an original **forum-confession** story (owner asked for "Reddit horror stories" — write originals in that style; never copy real posts or name real sites).
- **Sound (owner, strict):** effects only when they match what's on screen (a dragged couch = wood scraping, never a piano) and add something eerie or important. No repeated sounds, no random stingers. Cycle sounds, music beds, characters and monsters.
- **Engagement:** ask to like/comment/subscribe in every video; an easy one-tap comment prompt ("Comment 1 if..., 2 if..."); a hidden detail; pinned comment; weekly two-part Short; community poll; curiosity titles; custom thumbnails/covers.
- Post at the time that's best for views (6 PM ET, just before the US evening peak). Owner pushed back on early posting.

## Branding history (so we don't repeat rejected ideas)
- **Name search (2026-12-22):** owner rejected: Wickwatch, Hushfall, The Unlit Room, Shiverlight, Last Candle, Old Wick, Midnight Ink, Knock Twice, Nightlight Off, Toon Terrors, Don't Watch Alone, Too Scared To Sleep, One More Story, You Shouldn't Watch This, Scary Toons, Animated Nightmares, Black Candle, Ravenhollow, Bonechill, Hollow Tales, Gloomwood, Grimtold, Grimlore, Grimwick, Dreadtold, Gravetale(s), Gloomtales, Wicktales, Mister Hush, Uncle Grim, The Candleman (taken by a video game), Mortimer Black, The Night Teller, Silas Wick, Mr. Ashby, Mr. Blackwood, The Ember Man, Creeptoon, Hauntly, Frightly, Scarelet, Shrieky, Wisp, Glim, Gutter, Flickerwick. "Grimtales" was liked but a 324K-sub channel "Grim Tales" (@realgrimtales) exists. Owner's taste: real words, dark storytelling feel, candle in the dark; not dares, not gimmicks, not made-up spellings. **Chosen: Candlegrim** (combines the two he liked: Grimtales + The Candleman).
- **Mascot:** owner rejected code-drawn mascots (hooded figures, candle-with-a-face, grins, fangs, Peeker sketches: "looks like a kid drew those"). Claude can't produce polished character art with code — for art, write a prompt/brief and let the owner generate it. The owner generated **Grim**: tall, pale, hairless creature, huge black eye(s), needle-tooth grin, long knuckly claws, peeking around a door frame. Brand art (one-eyed, candle) → banner + profile picture (`pipeline/branding/grim_brand.py`). Video sprites (two-eyed painted versions) → `pipeline/shared/mascot/` (edge-peek is the owner's favorite; keep it).
- **Grim in videos:** hidden ~1 s in every Short and long video ("Did you spot Grim? Drop the timestamp" pinned comment), peeks in on end cards; never the story's monster.

## Owner actions pending (as of 2026-12-22)
- Upload the new banner + profile picture (YouTube Studio → Customization → Branding); rename channel to Candlegrim; switch handle to @Candlegrim after ~Dec 26.
- Pin the suggested comment on each new Short (the daily notification includes it); reply to comments.
- Fix the Tank Zero long video's thumbnail (still the old "SCARY SHORTS" banner).

## Working style with this owner
- Be direct, keep answers short, don't flood with lists of options. When unsure what he means, ask one clear question (AskUserQuestion with examples worked well).
- He'll say plainly when something is bad; take it, fix the cause, don't send more of the same.
