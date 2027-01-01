"""Long #5: STAY OUT OF THE LIGHT (CANDLEGRIM · TALE #005). Writes long5_lines.json: [spoken, caption, pause, voice, tag].
Format per line: text | pause [| voice]
voices: narr (Miles, narrating) | miles (Miles in the scene, same voice) | della | vita | vane | ezra (cassette tape, lo-fi)"""
import json
S = r"""
The Skerrow Point lighthouse had been dark for forty years.|0.5
At eleven fifty two on a Thursday night in December, it turned back on.|0.7
And it wasn't pointed at the sea.|1.0
Pete Harrow was on the harbor pier, finishing a cigarette, when the beam came around.|0.6
It passed over him, the way a lighthouse beam passes over anything.|1.6
When it had gone, there was nobody on the pier. Just a shadow burned into the boards, the shape of a man. And a cigarette, still lit, rolling toward the edge.|1.1
Everything the Skerrow light touches, it keeps. In nineteen eighty six it kept my grandfather, my grandmother, and my uncle.|0.6
My mother was the only one it ever missed.|0.8
This is the night it came back for her.|4.4
Quick thing before we go in. If you like the kind of story that makes you check your light switches twice, subscribe to Candlegrim. A new full tale every Friday night.|0.9
My name is Miles Crane. I was seventeen that winter, and I thought my mom was afraid of the dark.|0.6
She wasn't. She was afraid of the light.|0.9
We lived in a third floor apartment on the mainland, and my mother, Della Crane, had covered her bedroom windows with tinfoil and tape.|0.5
No night lights. No lamp by the bed. Her alarm clock had the display taped over.|0.5
When I was six, I left the hall light on so I could find the bathroom. I woke up at three in the morning and she was sitting on the floor outside my door, with her hand flat over the switch, like she was holding it shut.|0.7
She was forty four that winter. Short gray natural hair, little gold hoops, a mustard yellow raincoat she'd had since before I was born. She sold insurance, and she was very good at it, because she always knew exactly what could go wrong.|0.7
She never talked about where she grew up. I knew three things.|0.5
She was born on Skerrow, a little fishing island two hours out by ferry.|0.4
Her father kept the lighthouse there.|0.4
And one night in nineteen eighty six, her whole family disappeared, and the light went out, and nobody ever turned it on again.|0.9
They found my mother in the oil cellar under the tower the next morning. She was four. She was sitting in total darkness, holding a flashlight, and she had smashed the bulb.|1.0
That December, a man named Garrick Vane called her.|0.5
He ran a company that turned old buildings into expensive hotels, and he wanted to buy the Skerrow lighthouse. Forty years in probate, and it had finally landed in her name.|0.6
He offered three hundred and eighty thousand dollars.|0.6
The bank was foreclosing on our apartment in January. Mom had done the math on the kitchen table every night for a month.|0.6
So she said yes. She had to sign the papers on the island, in person, Friday morning.|0.6
You're not coming.|0.5|della
I'm seventeen. It's winter break. I've never seen where you're from.|0.5|miles
There's nothing to see. It's a rock with a light on it.|0.5|della
She lost that argument. I still don't know why she let me win.|1.0
The night before we left, I found her standing in the dark kitchen with the phone in her hand, not calling anybody. Just standing there.|0.5
When I asked what was wrong, she said, nothing, baby. Go to bed. And she said it in the insurance voice, which is how I knew it was something.|1.0
The ferry was called the Margaret Ann. It smelled like diesel and wet rope, and the deckhand was a girl named Vita Faleolo.|0.5
Vita was eighteen, built like she could throw me off the boat one handed, with her hair up in a knot and an orange float coat. She'd grown up on Skerrow. She thought I was hilarious, and not in a good way.|0.6
You're the lighthouse Cranes.|0.5|vita
She didn't say it like a question. She said it the way you'd say, you're the ones with the dog that bites.|0.6
Nobody here calls it the lighthouse. We call it the Eye.|0.5|vita
When the island came up out of the fog, I saw what she meant. The village was a row of little houses around the harbor, painted red and blue and yellow.|0.5
And every single house on the side that faced the point had its windows bricked up.|0.9
After eighty six. Everybody did it. My grandma says you don't leave a window where the Eye can look in.|0.6|vita
What happened in eighty six?|0.5|miles
Vita looked at my mom, then at me, and decided I was allowed to know one thing.|0.5
That night the light didn't point at the sea. It pointed at us. Fourteen people. My grandma's sister was one.|0.6|vita
And in the morning, it was dark, and it stayed dark. Forty years. Everybody here was fine with that.|0.8|vita
Mom didn't look at the lighthouse once, the whole ride in. She watched her own hands.|1.0
The lighthouse stood at the far end of the point, white and tall, with a little keeper's cottage tucked against the bottom of it.|0.5
Garrick Vane was waiting on the path in a camel coat that cost more than our car. Silver hair, nice teeth, a voice like a radio ad.|0.6
Della. Welcome home. It's a remarkable property. My electricians restored the wiring last week, just for the photographs.|0.6|vane
You didn't turn on the light.|0.5|della
Oh, it can't turn on. There's been no lamp in it since eighty six. The lens alone is worth a fortune, though. Twelve feet of hand ground glass.|0.6|vane
And the curtains. There are canvas curtains around the lens, to keep the sun off it in the daytime. I had some of them opened for the photographer. The light in there at sunset is unbelievable.|0.6|vane
Mom went a color I'd never seen on her.|0.5
Close them. Tonight. Before it gets dark.|0.5|della
Of course. First thing tomorrow.|0.9|vane
The bottom of the tower was a round stone room that Vane called the watch room. Whitewashed walls, an iron spiral staircase going up the middle, and a hatch in the floor to the oil cellar.|0.6
And on the wall, low down, there were four dark shapes.|0.7
Shadows. That's what they looked like. The shadow of a tall man in a cap. A woman with her hair tied up. A boy, maybe ten.|0.6
And a little girl. But only half of her. Her head and her shoulders were there. Below that, the shadow just faded out, like somebody had stopped drawing.|0.9
Damp. It bleeds through every coat of paint. We'll sandblast it.|0.6|vane
Mom crouched down in front of the little girl, and touched the wall where the face would be.|0.6
That's me.|0.6|della
Mom. It's damp. He just said.|0.5|miles
She didn't answer me.|1.1
Inside the cottage, on the mantel, there was one framed photo, faded orange the way old photos go. A tall man in a keeper's cap. A woman at a sewing machine, with a heap of tan canvas in her lap. A skinny boy making a face.|0.5
And a little girl, four years old, in a yellow raincoat way too big for her, pointing up at the tower.|0.6
I looked at the wall in the watch room, and then back at the photo. I counted. A man in a cap. A woman. A boy. A little girl.|1.2
Around four, Mom and Vane sat down in the cottage kitchen with the papers, and I went up the tower, because I was seventeen and nobody told me not to.|0.6
A hundred and twelve iron steps. At the top, a hatch, and the lantern room.|0.5
The lens filled the whole room. A giant glass beehive, taller than two of me, made of rings and rings of thick glass ribs set in brass.|0.5
Tan canvas curtains hung on a rail around it. Vane's guys had opened most of them. One was still shut, on the side facing the sea.|0.7
I wanted to see it whole. So I pulled the last curtain open.|1.0
The sun was going down right behind it. The light hit the lens, and the whole room filled up with rainbows, rings of color sliding over my hands and the floor and the ceiling.|0.6
It was the most beautiful thing I'd ever seen.|0.6
Then, in the glass, I saw somebody standing behind me.|1.6
I turned around. There was nobody there.|0.6
I turned back to the lens.|1.8
It was inside the glass. Right up against it, from the inside. Tall, taller than the lens should have held. And where its face should have been, there was one white burning point.|0.6
Then the sun slipped under the sea, and the room went gray, and there was nothing in the lens but my own face, in pieces.|0.9
I told myself it was a reflection. I didn't tell my mom. That's the part I think about the most.|1.2
That night, Mom went through the cottage and unscrewed every light bulb. Every lamp, the bathroom, the porch. She put them in a bowl on the counter.|0.5
Then she made Vane switch off the main breaker. He laughed, but he did it. I think he thought she was a little bit crazy, and he still wanted her signature.|0.6
We sat in the dark kitchen. And for the first time in my life, she told me about nineteen eighty six.|0.6
The official story was a storm. A boat went out, a family went missing, a little girl got lucky.|0.5
I don't remember much. I remember it was very bright. And I remember my brother Calvin, pushing me down the cellar ladder.|0.6|della
He said, when the light comes, Dee, you get small, and you get dark.|1.0|della
I went to bed on the couch at eleven. I couldn't sleep. I watched the clock on my phone under the blanket. Eleven fifty.|0.5
Eleven fifty one.|0.5
Eleven fifty two.|1.6
From the top of the tower, right above our heads, came a sound like a huge old clock being wound. Brass gears. Glass. Turning.|0.9
And then the light came on.|1.2
It came through every window in the cottage at once, white, and then it swept away, and the room was dark again.|0.6
Mom had me by the hoodie before I knew she was awake. She pulled me down under the kitchen table and put her hand over my mouth.|0.5
Count. It comes around every twenty seconds. Count.|0.6|della
She didn't whisper it like a scared person. She said it like she'd been practicing it for forty years.|0.6
I counted. At twenty, it came back. The light slid across the kitchen floor, over the chairs, over the bowl of bulbs.|0.5
Over Vane's camel coat, hanging on the back of a chair.|1.2
When it had passed, the chair was empty. And on the floorboards under it, there was a shadow. The shape of a coat.|0.9
Then the door to the back bedroom flew open, and Vane came out with his phone up, the flashlight on, filming.|0.5
Della! It's on! The breaker's off, there's no lamp, there's nothing, and it's running. Do you know what people will pay to see this?|0.5|vane
Turn that off. Turn your phone off!|0.5|della
He didn't even look at her. He went out the front door, holding his phone up at the tower like a kid at a concert.|0.5
We watched him from the window. He stood on the path, filming. Counting to nothing.|0.6
Twenty.|2.4
When the beam had passed, the path was empty.|0.6
His shadow was burned into the gravel. Arms up, holding the phone.|0.5
The phone was lying in the grass. Still recording. Flashlight still on.|1.0
In the little circle of its light, on the grass, something was coming up. Long, and thin, and made of glass. Like a finger, feeling its way out of a hole.|0.7
Mom was out the door before I could grab her. She ran through the dark, between sweeps, and stamped on the phone until the light died.|0.6
The glass finger went with it.|0.9
She came back in shaking, and crawled under the table with me, and said the thing I think she'd known her whole life.|0.5
It doesn't need the lighthouse. It can step out of any light that's on. Any light at all.|1.1|della
That's when my phone buzzed in my pocket.|0.9
It lit up through the fabric of my hoodie. A little glowing rectangle, right against my leg.|0.7
Mom was on it before the second buzz. She ripped it out of my pocket, jammed it face down into the floorboards, and held it there with both hands until it stopped.|0.6
Then she pulled the back off and dug the battery out with her fingernails.|0.6
It was a text from my aunt. Happy almost New Year, it said. I read it four days later.|1.0
Mom made me give her everything. Both phones. My watch. The stove clock, she pulled right out of the wall. We sat in a kind of dark I'd never been in before. The kind where you can't tell if your eyes are open.|0.9
Down in the village, windows were lighting up. People waking up, turning on lamps to see what the noise was.|0.6
Then the beam would come around, and pass over a house, and that window would go dark.|0.6
One by one, all the way around the harbor.|1.2
Then the harbor bell started ringing. Somebody down there, pulling the rope over and over, warning everybody.|0.7
The beam came around and swept across the harbor.|1.0
The bell stopped in the middle of a ring.|1.4
Around one, we heard an engine. Then headlights swung across the kitchen wall, big and white, filling the room.|0.7
Mom threw herself on top of me.|1.4
The lights cut out. A truck door slammed. Somebody hissed through the door.|0.5
It's me! It's Vita. I killed the lights. I'm not stupid.|0.6|vita
She'd driven her uncle's pickup up the point road with the headlights off most of the way, between sweeps, and only flicked them on to find the cottage.|0.5
Nine people so far. Pete Harrow, the Lindqvists, old Mrs. Dade. My uncle's going door to door telling everybody to pull their breakers. The ferry won't come till Saturday.|0.6|vita
So nobody was leaving. Not us, not anybody.|0.7
Mom said the safest place on the island was the oil cellar under the tower. The place where she'd sat in the dark when she was four.|0.5
So we went. Three of us, crawling between sweeps, across the watch room floor, past the four shadows on the wall.|0.6
We didn't use a light. Mom found the cellar hatch by touch, like she'd never stopped knowing where it was.|1.0
The cellar was cold and it smelled like old kerosene. We sat on the floor with our backs to the wall. Nobody talked.|0.6
Then my hand, feeling around in the dark, found a box. And in the box, a cassette recorder. And a shoebox of tapes.|0.6
The recorder still had batteries in it, somehow. When I pressed play, a tiny red light came on, and Mom's thumb was over it in half a second.|0.6
A man's voice came out. Deep, tired, a little bit of an accent I couldn't place.|0.5
Mom made a sound like she'd been punched.|0.5
That's my father.|1.0|della
Keeper's log. November the fourteenth, nineteen eighty six.|0.5|ezra
I lit it in seventy nine. After the Ansel went down on the Teeth with my brother aboard. I asked for a light that would never fail. That no ship would ever break on these rocks again.|0.6|ezra
Something answered. It came into the lens. It has kept its word. Seven years, and not one wreck.|0.6|ezra
It asks one thing. One of every Crane. In its time.|0.9|ezra
It only wakes when a Crane opens its curtains, and lets it see. So the curtains stay shut, day and night. Lorna sews them thicker every year.|0.9|ezra
The tape hissed. Then it clicked, and his voice came back, and it was different. Faster. Scared.|0.6
Dee opened the curtains. She climbed up while we were at supper. She's four years old. She only wanted to see the rainbows.|1.0|ezra
The tape ran out.|1.6
There were more tapes in the shoebox. Mom didn't want to hear them. I didn't blame her.|0.6
I put in one more anyway. Nineteen eighty six, the label said, in the same square handwriting. It was short.|0.6
If anyone finds this. The wall counts them. Every one it keeps leaves its shadow on the wall of the watch room. When the shadows are all finished, the debt is paid.|0.6|ezra
Dee's is not finished. Keep her in the dark.|1.2|ezra
I looked at my mother, in the dark, and I understood the tinfoil, and the taped clock, and the hand on the light switch.|0.6
She hadn't spent forty years being afraid of the light.|0.5
She'd spent forty years being sorry.|1.0
I know. I always knew. I was four, and I wanted to see the rainbows, and they all died in the light.|0.7|della
I should have said something kind. Instead I said the thing I'd been holding all night.|0.5
Mom. Somebody opened the last curtain today. At sunset.|0.8|miles
It was me.|1.6|miles
She didn't yell. She didn't say anything at all. She just pulled me in and held on, the way you'd hold somebody on the edge of a roof.|1.0
Vita said it very quietly, in the dark.|0.4
One of every Crane. How many Cranes are left?|0.6|vita
Two. And the wall upstairs already had a place saved for one of us.|1.0
Mom's voice changed. It got flat and practical. The insurance voice. The voice that knew what could go wrong.|0.5
It only wakes when the curtains are open. So somebody closes them. All eight of them. Tonight.|0.6|della
Mom, that's inside the light. That's where it lives.|0.5|miles
I opened them the first time. I'll close them.|1.0|della
That's when the island lit up.|0.7
All at once. Every streetlight down the harbor road. Every porch light. Every window, even in the houses where people had pulled their breakers. A long chain of clunks across the whole island, like somebody throwing switches, one after another.|0.9
Up through the crack around the cellar hatch, a thin line of white light drew itself across the floor.|0.6
The bulbs were in a bowl. The breaker was off. It didn't matter anymore.|0.6
Every light on Skerrow was on. And it could step out of any of them.|1.4
We had to move. Mom went up the ladder first, and pushed the hatch an inch, and looked.|0.6
The watch room was full of light. The bare bulb in the ceiling socket, the one Vane's electrician had put in, was burning, white and humming.|0.6
And under it, on the wall, the four shadows looked darker than before. Wetter.|0.9
Mom came back down the ladder. She took my face in both hands.|0.6
When the light comes, Miles, you get small, and you get dark. You stay right here. You promise me.|0.8|della
Before I could answer, she was up the ladder. The hatch dropped shut over my head. And I heard the bolt slide across, on top.|1.0
She'd locked me in. The same way Calvin had, forty years before.|1.2
I banged on the hatch until my hands hurt. Then I heard her feet on the iron stairs, going up. A hundred and twelve steps.|0.7
Vita found the old boat hook hanging on the cellar wall, by feel, and jammed it into the gap around the hatch, and leaned on it with everything she had.|0.6
The bolt was older than her grandma. It gave.|1.0
The watch room was bright and buzzing. We crawled along the bottom of the wall, under the shadows, into the shadow of the staircase itself.|0.6
And then we started to climb.|1.0
Light was pouring down the middle of the tower from the lantern room, a thick white column, straight down the center of the spiral.|0.5
We climbed on the outside edge, with our shoulders against the cold stone, in the one thin strip of dark.|0.7
Round and round. Past the narrow little windows, every one of them blazing white. You had to duck under each one.|0.6
At the fifth window, Vita's foot slipped on the iron, and her arm swung out, into the column of light.|1.0
I grabbed her hood and yanked her back against the wall.|0.9
She was okay. She was breathing. But the cuff of her float coat was gone. Cut off clean at the wrist, like somebody had taken scissors to it.|0.6
And on the stone beside us, a little shadow. The shape of a cuff.|0.9
Vita looked at it, and looked at me, and said, keep going. So we kept going.|1.0
Halfway up, something went past us in the light. Going up. Tall. Thin. Made of rings.|0.6
It didn't look at us. I don't think it needed to.|1.0
Near the top I could hear her. Canvas sliding on a brass rail. Then again. And again.|1.0
I put my head up through the hatch.|1.2
Mom had closed five of the eight curtains. The light was coming out of the last three, so bright it was like looking at the inside of the sun.|0.6
And it was standing half out of the lens.|0.8
It was very tall. Its body was made of glass, thick rings of it stacked up like a spine and a ribcage, the same ribs as the lens, with brass bands around them. Light burned inside it, between the ribs.|0.6
Its arms were long brass rods, and its fingers were splinters of prism, and it wore the rags of an old yellow oilskin coat around its shoulders.|0.7
A keeper's coat. My grandfather's coat.|1.0
Mom was hauling on the sixth curtain, and it was holding the other end.|0.6
I climbed up. Vita came up behind me, and the two of us grabbed the seventh curtain, and pulled.|0.6
It came across. Half the room went dark.|0.8
And the thing in the lens turned its face toward me.|1.2
Not toward Mom. Toward me.|1.0
The one who'd opened the curtain today.|2.0
Mom yanked the sixth curtain shut. One left. One strip of light. And it was standing in it.|0.7
She looked at me. Then she looked at the wall of canvas, where a little girl's shadow would have fit, forty years ago.|0.8
One of every Crane. You've been waiting for me. Here I am.|1.0|della
And she stepped into the light.|2.2
I want to tell you it was fast. It was. It was the fastest thing I've ever seen.|0.6
The light went through her, and then it was only light, and on the canvas behind where she'd been standing, there was a shadow. A woman, with her arms spread out, like she was blocking a door.|0.9
I screamed something. I don't know what. Vita grabbed the last curtain with me, and we pulled it all the way around.|0.8
And the lantern room went dark.|2.2
I don't know how long we sat there. Long enough for my eyes to stop seeing rainbows. Long enough for Vita to find my hand in the dark and hold onto it, really hard.|0.7
I kept waiting for the sound of the gears, the light coming back. It didn't come. There was only the wind, and the sea, and my own breathing.|0.6
And I kept thinking about the tape. One of every Crane. In its time.|1.0
I thought it meant one. I thought she'd paid it.|1.2
The sun came up at seven forty that morning. I know because I watched it, sitting on the floor of the lantern room, with my back against the canvas.|0.6
Every light on the island was off. The streetlights, the porches, the bulb in the watch room. Dead, like none of it had ever been wired.|0.6
Nine shadows in the village. One on the gravel path, holding up a phone.|0.6
And on the inside of the last curtain, my mother. Arms out.|1.0
In the watch room, on the wall, there were still four shadows. But the fourth one wasn't a little girl anymore.|0.6
It was a grown woman. All of her. Head to feet. Finished.|1.2
The ferry came on Saturday. Vita walked me down to the pier, and didn't say anything funny for once, and gave me her number.|0.5
Her uncle and half the island went up the point that same week and bricked in every window of the lantern room. Nobody has opened those curtains since.|0.6
There was no sale. Vane's company sent a lawyer, and then they stopped sending anything.|0.5
The bank took the apartment in February. I moved in with my dad's sister on the mainland.|0.6
I put tinfoil on my windows the first night. I didn't even think about it.|1.2
In April, Vita sent me a photo.|0.6
She'd gone up to the watch room. The wall. The four shadows, the way I'd left them.|0.6
And a fifth one.|1.0
Tall. Skinny. With a hood up.|0.6
Only half done.|1.6
One of every Crane, my grandfather said. Not one Crane. Every one. In its time.|1.0
Last night I was lying in bed in the dark, in the room with the tinfoil windows, when the lamp on my desk clicked on.|1.2
I hadn't touched it.|0.6
There's a circle of light on the wall now, and my shadow is in it.|0.6
And it's a second slower than me.|1.6
Comment one if you'd have stayed down in that dark cellar, like she asked. Comment two if you'd have climbed the tower after her.|1.2
Thanks for staying in the dark with us. If that one got to you, hit like, and subscribe to Candlegrim. Next Friday: twelve strangers wake up on a stalled night train, and the conductor is collecting tickets that none of them remember buying.|2.0
"""
SPOKEN = [("Candlegrim", "Candle grim"), ("Faleolo", "Fah-leh-oh-low"), ("Skerrow", "Skerro"), ("Lindqvists", "Lind-quists")]
out = []
for ln in S.strip().splitlines():
    parts = ln.split("|"); txt = parts[0].strip(); p = float(parts[1]); v = parts[2] if len(parts) > 2 else "narr"
    cap = txt
    if v in ("della", "vita", "vane", "ezra", "miles"): cap = "\u201c" + txt + "\u201d"
    sp = txt
    for a, b in SPOKEN: sp = sp.replace(a, b)
    out.append([sp, cap, p, {"miles": "narr"}.get(v, v), v])
json.dump(out, open("long5_lines.json", "w"), indent=0)
print(len(out), "lines", sum(len(o[1].split()) for o in out), "words", round(sum(o[2] for o in out)), "s pauses")
