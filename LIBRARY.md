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
| the Lodger | `entities.lodger(face, ex, ey, arms)` + `lodger_flat(spr, turn)` + `lodger_unfold(spr, u)` (also long003/long3art) | very tall jointed paper puppet: black card coat glued in layers, brass paper-fastener pins at every joint, long flat paddle hands, round pink painted face with red circle cheeks and a flat square-toothed smile, tall card hat; painted eye-dots slide across the face; sideways it narrows to a pencil line; slides under doors and unfolds like a pop-up book; older victims' faces show through cracks (`face="faces"`) | long003 | long003 |
| the Cairn Keeper | `entities.cairn_keeper(crack, frame, arms)` + `trail_cairn(n, seed, face, items, names)` + `flat_stone()` | very tall figure built like a trail cairn: legs of stacked flat slate, torso of wide mossy slabs, arms that are long chains of pebbles ending in three splinter-stone fingers, round pale river-stone head with drilled eye hollows and a hairline crack that opens into a jagged pebble-toothed smile; lost hikers' things (faded cap, yellow glove, carabiner on a red strap) wedged between its stones; it never moves on screen, only re-stacks closer between blinks. `trail_cairn` makes the ordinary-looking cairns (optional smiling top stone, tucked items, names scratched into the bottom stones) | ep008 | ep008 |
| the Stairwright | `pipeline/ep009/ep9art.py`: `stairwright_top(n,a,b,face,seed)`, `stairwright_side(n,a,b,lift)`, `stairwright_face(lift,fingers)` | very long flat body lying along the stairs like a stair runner, dark wood-grain skin with knots, dozens of thin knuckled pale-wood fingers curled over every step edge; a step's nosing peels up into a long narrow face (knot-hole eyes, split-grain splinter smile); never moves on screen, only one step closer after each cut | ep009 | ep009 |
| the Tress | `pipeline/ep010/ep10art.py`: `tress(rise, arms, blades, dressed, lean, seed)`, `drift()` | hunched figure packed from swept hair clippings of every colour, strands drifting off like smoke, two ragged hollows for eyes, long scissor-blade fingers; slides across tile like hair pulled down a drain; `dressed=True` wears the victim's apron | ep010 | ep010 |
| the Attendant | `pipeline/ep011/ep11art.py`: `attendant(neck, bend, arms, reach, tilt)`, `attendant_head`, `attendant_scare` | too-tall elevator operator: maroon tunic, brass buttons, pillbox cap, white gloves, gray-green face with a painted-on red smile; never walks; neck longer every time you look away | ep011 | ep011 |
| the Gift-Giver (human) | `pipeline/ep012/ep12art.py`: `gift_giver(turn, hat, hands)`, `giver_gap(k, blow)` | very tall narrow man in a long gray overcoat, scarf, dark gloves and a striped paper party hat; always out of focus, never faces the camera; stoops into a door gap with a party blower | ep012 | ep012 |
| the Underice | `pipeline/ep013/ep13art.py`: `underice(press, tap, reach, mouth, eyes, seed, ferns)`, `ui_head`, `ui_hand`, `frost_fern`; Part 2 extras in `pipeline/ep014/ep14art.py` | drowned-white glowing figure that lives under lake ice: lantern eyes, slit nose, far-too-wide smile of translucent teeth, hair spreading as frost ferns, long jointed tapping fingers; presses up against the ice; breaks the surface once | ep013 | ep014 |
| the Guest | long002 `long2art.guest(face)` | a tall figure of living candle wax: sliding face, flame eyes, burning wicks for hair, stained lace shawl; grows stronger as candles die | long002 | long002 |
| the Husker | `pipeline/ep015/ep15art.py` (also `shared/entities.py`): `husker(look, cardigan, post, seed)`, `husker_face(look, bg)`, `husker_glass(k)` | scarecrow of bundled dried corn husks tied with twine, long drooping husk arms with split-husk fingers, on a gray post; head is a warty dried bottle-gourd with carved round eye holes rimmed in stuck seeds (a pinprick of light deep inside) and a split seed-toothed mouth; husk tufts for hair. Never moves on screen: each morning only the head has turned to a new window, then it steps off its stake one hole at a time; whoever turns it toward their house becomes the next one on the stake | ep015 | ep015 |
| the Answerer | `pipeline/ep016/ep16art.py` (also `shared/entities.py`): `answerer(unfold, glow, seed)`, `answerer_scare(k)` | tall thin thing folded out of charred paper: overlapping burnt sheets for a body with ember-glowing edges, long rolled black-paper arms ending in five matchstick fingers with glowing tips; head is a crumpled burnt page (faint ruled lines) with ragged burned-through eye holes glowing inside, scattered small burn holes and a torn jagged ember mouth. Folded small it looks like a burnt paper square on cold ash; it answers every wish it is fed in ash on the back and never burns them | ep016 | ep016 |
| the Bright Man | `pipeline/long005/long5art.py` (also `shared/entities.py`): `bright_man(face, reach, glow_k, rags)`, `bright_face_close(face, glow_k, bg, fingers)`, `lens_face`, `prism_hand`, `glass_finger` | very tall figure built of thick lighthouse-lens glass rings (spine, ribcage, long ringed legs on brass points) with brass bands and light burning inside; long brass-rod arms with glass-ring elbows and prism-splinter fingers (rainbow edges); a round faceted lens head with ONE white burning point that cracks into a jagged radial grin; the shredded yellow oilskin of the keeper it took. Lives in the light: walks the lighthouse beam and steps out of ANY lit light; whatever the light touches it keeps, leaving a burned shadow | long005 | long005 |
| the Mitter | `pipeline/ep017/ep17art.py` (also `shared/entities.py`): `mitter(reach, face, seed)`, `mitter_scare(k)`, `foam_layer()` | tall hunched thing made of hanging car-wash cloth strips (soaked slate-blue felt, foam caught in it) like a mitter curtain for a body, arms of bundled strips ending in long flat strip-fingers; a long pale rubbery face with two round drain-grate eyes (dark holes barred with a cross, wet glint) and a wide flat smile that is a black squeegee blade in a steel channel, water dripping off it. Slides its strips over glass slowly like hands, wipes a hole to look in, writes in foam in a dead man's handwriting, pops the locks and rides home in the back seat | ep017 | ep017 |

## Scare sounds
| name | what it sounds like | first used | last used |
|------|---------------------|------------|-----------|
| old sting (`Mix.sting` + `scream_burst`) | dissonant high cluster + noise screech — OVERUSED, retire it | ep1 | teaser |
| violin_stab | sharp bowed string cluster | long003 | long003 |
| reverse_swell | reversed rush that cuts off on the hit | long003 | long005 |
| sub_drop | deep falling boom | ep007 | long003 |
| metal_scrape | resonant scraping metal | long003 | ep008 |
| choir | dissonant "ah" choir swell | long003 | long003 |
| static_burst | stuttering digital static | — | — |
| bell_toll | low inharmonic bell | ep007 | ep008 |
| breath_rush | whispering inhale rising to the hit | long003 | long003 |
| piano_cluster | slammed low piano chord | ep007 | long003 |
| wail | bending ghostly wail | long003 | long003 |
| creak_slam | door creak then slam | — | — |
| silence_click | everything drops out, one tiny click | long003 | long003 |
| wax_shriek | sizzle rising into a thin squeal — owner heard it as the same old screech; don't use | — | — |
| chair_drag | heavy wooden chair scraping slowly across floorboards | long002 | long002 |
| wax_groan | deep wet gurgling groan sliding down in pitch, bubbles popping (the Guest) | long002 | long002 |
| steam_collapse | big steam hiss (water on fire) with a low moan collapsing under it | long002 | long002 |
| flame_whoomp | soft low whoomp of air and fire (use instead of the old `boom`) | long002 | long002 |
| `Mix.stair_steps` | hollow wooden knocks per step, some boards creak (use instead of old `steps`) | long002 | long002 |
| `Mix.drip_steps` | heavy wet squelch step + wax drips plinking (something following) | long002 | long002 |
| wing_swarm | ~90 papery moth wingbeats swelling into a burst + low thump (the Moth Groom) | ep007 | ep007 |
| flash_charge | old camera flash charging: thin whine climbing for 1.35 s, then a hard POP + crackle (pop lands on the hit) | ep007 | ep007 |
| paper_unfold | a huge sheet of card snapping open in four hard stages (pop-up book) with crackle and a low air whump | long003 | long003 |
| card_slide | long dry paper hiss of something flat sliding under a door, stopping dead | long003 | long003 |
| pin_tock | stiff flat foot on a stair: dry 'tock' + tiny brass rattle (use for creature steps) | long003 | long003 |
| stone_stack | click . click . CLACK of flat stones being set on each other, then a deep grinding settle and a low thud (the Cairn Keeper) | ep008 | ep008 |
| stone_click | one small flat stone set down on another (use for tension, not a scare) | ep008 | ep008 |
| rock_tumble | a kicked cairn: a dozen stones clattering down and rolling | ep008 | ep008 |
| stone_grind | slow crunching grind with a low moan (stone forming under skin) | ep008 | ep008 |
| board_settle | one old wooden step bowing under weight: sagging low groan, fibrous dry ticks, soft thump (not a looped creak) | ep009 | ep009 |
| knuckle_count | 7 soft dry knocks, each different, counting up stairs and getting closer | ep009 | ep009 |
| timber_split | deep splintering crack with a hollow low boom (wood creature scare) | ep009 | ep009 |
| `Mix.cello` (music bed) | sparse low bowed-cello drone, D minor, long silences, no percussion | ep009 | ep009 |
| hair_hiss | grainy dry-strand hiss that swells (hair moving) | ep010 | ep010 |
| shear_snip | one slow blade slide, steel ring, crisp click (only on scissor close-ups) | ep010 | ep010 |
| blade_sweep | breathy whoosh into a metallic shing (scare) | ep010 | ep010 |
| dryer_clatter | plastic hair dryer drop, bounce, knocks on its cord (fake-out) | ep010 | ep010 |
| `Mix.fluoro` + radio lounge (bed, ep010) | fluorescent hum + distant band-limited original lounge chords that warp | ep010 | ep010 |
| cable_groan | elevator cables straining: deep bending metal moan, juddering creak | ep011 | ep011 |
| chime_wrong | elevator arrival chime whose second note is flat, late and sagging | ep011 | ep011 |
| doors_slam_echo | heavy steel doors slamming, long cavernous shaft echo (scare) | ep011 | ep011 |
| elevator jazz (bed, ep011 `Mix.lounge`) | original slow e-piano lounge jazz from a ceiling speaker, detuning with `warp` | ep011 | ep011 |
| tape_tear | slow tape peel + paper crinkle + one long tear (gift opening) | ep012 | ep012 |
| key_turn | deadbolt thumb-turned from inside: clicks, dry slide, heavy clunk | ep012 | ep012 |
| party_horn_dead | paper party blower blast that deflates and wheezes out, silence, hard low thud (scare) | ep012 | ep012 |
| `Mix.music_box` (bed) | original 3/4 carol-like waltz on comb tines; spring runs down (tempo drags, detunes) | ep012 | ep012 |
| ice_sing | real lake-ice 'pew' chirps, deep whoomp, singing tail | ep013 | ep014 |
| under_knock | muffled knocks through ice in a family rhythm (`dist` = depth) | ep013 | ep014 |
| ice_crack_ring | crackle racing round a ring, heavy boom, ice sheet ringing (cliffhanger hit) | ep013 | ep013 |
| ice_slap | flat palm thud under ice + ring + slosh (scare) | ep014 | ep014 |
| surface_gasp | water bursting up, droplets, long rattling inhale (scare) | ep014 | ep014 |
| `Mix.cold_wind` + `Mix.glass` (bed) | thin hissing wind with faint whistle + sparse high bowed-glass drones | ep013 | ep014 |
| `Mix.gravel_steps` | boots on a gravel trail (crunchy bursts) | ep008 | ep008 |
| `Mix.flutter` | soft moths batting against a lampshade (bed texture) | ep007 | ep007 |
| husk_drag | a husk scarecrow dragged over lawn and gravel: dry rustling scrape in two pulls + crackles | ep015 | ep015 |
| husk_burst | dry corn husks crushed in a crackle burst + hollow dried-gourd knock on a window pane (woody modes + glass ring), husks settling (scare) | ep015 | ep015 |
| `Mix.harmonium` (bed) | old pump organ: slow reedy minor chords, uneven bellows pressure; `sag` lowers pitch and adds a wheeze | ep015 | ep015 |
| `Mix.birds` (bed texture) | sparse dawn birdsong phrases (swept whistles) | ep015 | ep015 |
| latch_puff | cast-iron stove latch clank (metal partials), short dry hinge squeal, soft low whump of cold ash (fake-out) | ep016 | ep016 |
| paper_rustle | a few dry paper crinkles in silence (something folded stirring; tension, not a scare) | ep016 | ep016 |
| ash_roar | stove draft roaring out in a burst + 200 fluttering burnt-paper crackles + low iron boom (scare) | ep016 | ep016 |
| `Mix.saw` (bed) | bowed musical saw: one pure wavering tone sliding between notes, wide slow vibrato, bow noise, long near-silent gaps; `low` sags the pitch | ep016 | ep016 |
| `Mix.hearth_fire` | wood-stove fire: low breathy roar + irregular pops (never looped) | ep016 | ep016 |
| prism_shriek | wet-finger glass-harmonica tone bending up into a shriek, then a hard glass crack (the Bright Man's face in the lens) | long005 | long005 |
| lens_grind | old lighthouse clockwork starting: brass ratchet clunks speeding up, deep grinding rumble, faint glass ring | long005 | long005 |
| shadow_sear | airy suck, white-hot sear, hard cut to silence with a sizzle (someone kept by the light) | long005 | long005 |
| grid_surge | chain of relay clunks running into the distance, rising mains hum + buzzing lamps (every light coming on) | long005 | long005 |
| lens_burst | thick glass shattering cascade + deep heavy-glass ring + thump (BIG scare) | long005 | long005 |
| lamp_click | desk-lamp switch clicking on by itself, filament tick, faint buzz (quiet sting) | long005 | long005 |
| truck_arrive | pickup engine rising, tyres on gravel, braking stop (fake-out) | long005 | long005 |
| canvas_slide | heavy canvas curtain hauled along a brass rail: fabric hiss + ring rattle + soft stop | long005 | long005 |
| bolt_slide | old iron bolt shot across a wooden hatch: scrape + clunk | long005 | long005 |
| harbor_bell / beam_pass / tape_click (textures) | one distant bell stroke; a low airy hum as the beam passes; cassette PLAY clunk + hiss | long005 | long005 |
| `Mix.surf` + `Mix.zither` (bed) | slow sea surf against rocks (8-13 s swells, foam hiss) + sparse plucked Karplus-Strong zither in E minor, long silences; low E drone | long005 | long005 |
| belt_halt | car-wash conveyor jerking to a stop: heavy chain clank + jolt thump, motors winding down to nothing | ep017 | ep017 |
| glass_squeak | a fingertip dragged over wet glass: one stuttering rubbery squeak, pitch/length vary by rng (writing in foam; tension) | ep017 | ep017 |
| lock_pops | four car-door lock posts popping up one after another (thunk + spring tick, each different) | ep017 | ep017 |
| squeegee_shriek | rubber squeegee blade juddering up into a shriek on wet glass + soaked cloth strips slapping + low wet thump (scare) | ep017 | ep017 |
| `Mix.vibes` (bed) | slow vibraphone chords in G# minor with a wobbling motor tremolo, long decays, no percussion; `low` sags the pitch | ep017 | ep017 |
| `Mix.wash_spray` | inside a car-wash tunnel: water jets hissing/drumming on the roof, brush-motor thrum; `dryer=True` adds the blower roar | ep017 | ep017 |
| RETIRED: `Mix.steps`, `Mix.boom`, `Mix.sting`, `scream_burst` | the owner hears these as "the same sounds as before" — never use again | ep1 | long001 |

- (long003) `mix.py` now has memory-light `wind`, `whisper_tex`, `drone` and `write` (a 25-minute mix used to be OOM-killed at ~6 GB). Run `python3 longN.py audio` alone, never alongside a sheet or render.
