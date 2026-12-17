# Creature + scare-sound library (owner rule: keep making NEW ones, try hard not to reuse)
The master code lives in `pipeline/shared/` (`entities.py` for creatures, `mix.py` → `SCARES` / `scare_sound()` for scare sounds).
Every run: (1) read this file, (2) design at least ONE brand-new creature and at least ONE brand-new scare sound for the video,
(3) add them to `pipeline/shared/entities.py` / `pipeline/shared/mix.py` (and copy into the episode folder), (4) add rows below and update "last used".
Prefer things never used before; reuse only an entry that hasn't appeared in the last 10 videos, and never the same one twice in a row.

## Creatures
| name | function | look / how it moves | first used | last used |
|------|----------|---------------------|------------|-----------|
| the smiling woman | toonkit `ghost()` | pale woman, black eyes, huge grin (old style) | ep1 | ep4 |
| the Returner | ep5art | long gray fingers, tall thin dark figure (old style) | ep5 | ep5 |
| the Tangle | ep6art | mound of lost laundry, porcelain face, grin (old style) | ep6 | ep6 |
| the Visitor | long1art `visitor_back/face` | gray wet mimic, gills, needle grin, copies its victim | long001 | long001 |
| the copy of Maya | teaser-seance | gray double with black eyes and grin (teaser only) | teaser | teaser |
| shadow man | `shadow_man()` + `smoke_edges()` | hatted silhouette of smoke, pinprick eyes | — | — |
| veiled bride | `veiled_bride(smile)` | lace veil hides the face; a smile shows through | — | — |
| drowned | `drowned(lift)` + `drips()` | soaked, hair over the face, pond weed, hollow face under | — | — |
| porcelain | `porcelain(crack)` | doll face that cracks open onto darkness | — | — |
| horned | `horned(glow)` | goat skull, tattered robe, burning invented sigil | — | — |
| many eyes | `many_eyes(opened)` | gaunt; eyes open across the skin one after another | — | — |
| the Moth Groom | `moth_groom(frame, spread, lean)` + `moth()` | gaunt figure in an old black wedding tailcoat (wing collar, wilted boutonniere, long gray-gloved fingers); head is a packed swarm of pale moths, two big moths' eyespots stare like eyes; head bursts apart (`spread`) | ep007 | ep007 |
| the Guest | long002 `long2art.guest(face)` | a tall figure of living candle wax: sliding face, flame eyes, burning wicks for hair, stained lace shawl; grows stronger as candles die | long002 | long002 |

## Scare sounds
| name | what it sounds like | first used | last used |
|------|---------------------|------------|-----------|
| old sting (`Mix.sting` + `scream_burst`) | dissonant high cluster + noise screech — OVERUSED, retire it | ep1 | teaser |
| violin_stab | sharp bowed string cluster | — | — |
| reverse_swell | reversed rush that cuts off on the hit | — | — |
| sub_drop | deep falling boom | ep007 | ep007 |
| metal_scrape | resonant scraping metal | — | — |
| choir | dissonant "ah" choir swell | — | — |
| static_burst | stuttering digital static | — | — |
| bell_toll | low inharmonic bell | ep007 | ep007 |
| breath_rush | whispering inhale rising to the hit | — | — |
| piano_cluster | slammed low piano chord | ep007 | ep007 |
| wail | bending ghostly wail | — | — |
| creak_slam | door creak then slam | — | — |
| silence_click | everything drops out, one tiny click | — | — |
| wax_shriek | sizzle rising into a thin squeal — owner heard it as the same old screech; don't use | — | — |
| chair_drag | heavy wooden chair scraping slowly across floorboards | long002 | long002 |
| wax_groan | deep wet gurgling groan sliding down in pitch, bubbles popping (the Guest) | long002 | long002 |
| steam_collapse | big steam hiss (water on fire) with a low moan collapsing under it | long002 | long002 |
| flame_whoomp | soft low whoomp of air and fire (use instead of the old `boom`) | long002 | long002 |
| `Mix.stair_steps` | hollow wooden knocks per step, some boards creak (use instead of old `steps`) | long002 | long002 |
| `Mix.drip_steps` | heavy wet squelch step + wax drips plinking (something following) | long002 | long002 |
| wing_swarm | ~90 papery moth wingbeats swelling into a burst + low thump (the Moth Groom) | ep007 | ep007 |
| flash_charge | old camera flash charging: thin whine climbing for 1.35 s, then a hard POP + crackle (pop lands on the hit) | ep007 | ep007 |
| `Mix.flutter` | soft moths batting against a lampshade (bed texture) | ep007 | ep007 |
| RETIRED: `Mix.steps`, `Mix.boom`, `Mix.sting`, `scream_burst` | the owner hears these as "the same sounds as before" — never use again | ep1 | long001 |
