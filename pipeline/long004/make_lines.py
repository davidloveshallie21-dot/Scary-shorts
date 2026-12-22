"""Long #4: THE LAST LOAD. Writes long4_lines.json: [spoken, caption, pause, voice]. Format: text | pause [| voice]
voices: narr | lou | benny | wendell | kasia | text (the client's texts, read flat by the narrator; caption in quotes) | journal (Edda's journal, narrator)"""
import json, re
S = r"""
Kasia's video starts at three twelve AM, on the stairs of a dead woman's house.|0.5
Three movers are carrying a green velvet couch down to the truck. Lou at the bottom. Benny and Wendell in the middle. Kasia is the one holding the phone.|0.6
Now count the hands on that couch.|1.2
There are four people carrying it.|0.9
The fourth one is very tall. He's wearing three coats at once. And his shoes never touch the stairs.|1.0
Ocampo and Son Moving has four employees. And one of them was behind the camera.|1.3
This is the story of their last load.|4.6
Before we go in. If you like your stories cold, slow, and standing a little too close behind you, subscribe to Candlegrim. A new full tale goes up every Friday night, and we always keep the lights low.|0.9
Lourdes Ocampo, Lou to everyone but her mother, had been moving other people's lives for nineteen years.|0.5
She was forty seven. Short gray undercut, a company polo under a reflective vest, and a back that cracked like knuckles every morning.|0.5
Ocampo and Son Moving was one truck, one dolly with a bad wheel, and a phone number painted on the side in letters that had started to peel.|0.6
And on Monday morning, the bank was taking the truck.|0.6
Six thousand eight hundred dollars behind. She'd done the math so many times that the numbers had stopped meaning anything. Except Monday.|0.7
So when her phone buzzed at nine fourteen on a Tuesday night, in a freezing rain, she almost didn't look.|0.6
The text said: Rush job tonight. Empty the Hollis house on Coldwater Road before dawn. Triple your rate. Cash.|0.6|text
Then a second one. Take everything. Every room. Every closet.|0.5|text
And a third. Except the tall wardrobe on the landing. Do not move the wardrobe.|0.9|text
Lou called the number back. It rang, and rang, and rang. Nobody picked up. A minute later, another text.|0.5
I don't do calls. The key is under the mat. Half the money is inside the door.|0.6|text
It was signed, The family.|1.0
Triple. Benny! Get your boots.|0.7|lou
Benny was her son. Twenty years old, built like a linebacker, buzz cut, and he had never once in his life walked when he could jog.|0.5
He was the son in Ocampo and Son. He'd painted that part on the truck himself, when he was nine, and it was still a little crooked.|0.6
Wendell Pryce was sixty three. Tall and thin, with a gray beard and thirty years of carrying other people's pianos. His back was held together with a brace and pure stubbornness.|0.5
Wendell had rules. Never carry a mirror face out. Never leave a house with the closet doors open. And never take anything from a job that you weren't paid to carry.|0.6
And Kasia Nowak was twenty nine, three weeks into the job, with a long red braid and her phone always up, filming for the company page. It had forty seven followers. She was very proud of all forty seven.|0.6
Say hi to the page, Wendell.|0.4|kasia
Hi, page. Now put that thing away before you drop it in the road.|0.8|wendell
The Hollis house was forty minutes out of town, at the end of a gravel road, in woods so thick the headlights only lit the next ten feet of rain.|0.5
The rain was freezing as it fell. Every branch was wrapped in ice, and it ticked against the truck roof like a thousand tiny fingernails.|0.6
The house came up out of the dark all at once. Three stories of gray shingles, a porch that ran all the way around, and every single window black.|0.7
The key was under the mat. Inside the front door, an envelope was taped at eye level. Three thousand seven hundred and fifty dollars, in old twenties.|0.6
Lou counted it twice. Then she stopped counting and just held it.|0.8
Ma. We're actually doing this, right?|0.4|benny
We're doing this. Lights up, blankets out. We are gone before sunrise.|0.8|lou
Edda Hollis had died nine days earlier, at ninety one, in the upstairs bedroom. Nobody had touched a thing since.|0.6
Her reading glasses were still folded on the arm of her chair. A cup of tea had dried to a brown ring. Every clock in the house had stopped, and none of them agreed.|0.6
And there were coats. Everywhere. Coats on every hook in the front hall. Coats over the backs of chairs. Coats hanging off the doors on wire hangers, three and four deep.|0.6
How many coats does one old lady need?|0.4|benny
Depends what she was keeping warm.|0.9|wendell
By the front door hung a little framed card, yellow with age, hand lettered. Room to let. Tenant wanted. Inquire within.|0.5
Lou figured Edda had rented out rooms, a long time ago. She was half right.|0.8
Benny's hoodie was soaked through after the first trip, so he pulled a long brown wool coat off a hook in the hall. Heavy. Old. It fit him like it had been waiting for him.|0.6
Put it back, son. We're paid to carry it. Not wear it.|0.4|wendell
It's going in the truck anyway. I'm just carrying it on me.|0.8|benny
Wendell didn't laugh. Lou didn't notice. Later, she would think about that coat a lot.|0.9
Kasia found the wardrobe first, because she was filming the stairs.|0.5
It stood on the landing, halfway up, taller than any door in the house. Dark old walnut, two narrow doors, a keyhole, and no key.|0.6
And all the way around the edges of both doors, somebody had hammered in nails. Big, square, black iron nails, a few inches apart, like a picture frame. Hundreds of them.|0.7
Okay. That is the creepiest piece of furniture I have ever seen.|0.4|kasia
Those nails go in from the outside. Somebody wanted it shut from out here.|0.6|wendell
Client says leave it, so we leave it. Nobody touches the wardrobe. Got it?|0.9|lou
Benny tapped it with one knuckle on his way past, just to hear it. It sounded hollow. Then, very faintly, something inside it rang. Like a hanger, swinging on a rod.|1.2
Lou ran every job off a clipboard. Every piece got a line. Every line got a check when it went on the truck. That's how you don't lose somebody's grandmother's dresser.|0.6
At ten fifty, she wrote the first page. Couch, green velvet. Dresser, oak. Dining table and eight chairs. Kitchen boxes, twelve. And on down.|0.8
They worked fast. Blankets, tape, dolly. Benny on the heavy end, Wendell calling the turns, and Kasia filming every second of it.|0.5
By eleven thirty the truck was a quarter full, and the freezing rain had turned the ramp into a skating rink.|0.6
Benny carried the last stack of kitchen boxes up the ramp, set it down, and turned to go.|0.5
His work light swung across the back of the truck, behind the mattresses.|2.6
Benny yelled loud enough that Lou dropped a lamp on the porch.|0.6
It was a coat rack. An old brass coat rack, piled with coats, standing at the very back of the truck.|0.6
Who loaded this? I didn't load this.|0.4|benny
Wendell did. Or Kasia. Somebody did. Just strap it down.|0.6|lou
Nobody had. Wendell hadn't. Kasia hadn't. And Lou would remember, a lot later, that there had never been a coat rack on her list.|0.8
When Benny climbed back up to strap it, the coat rack was lying on its side, the way he should have loaded it. The coats on it were still swinging.|1.1
At midnight they went back inside for the dining room, which nobody had touched yet.|0.5
The dining room was done.|1.1
The cabinet was empty. The china was wrapped in newspaper, packed in boxes, and taped shut. The boxes were labeled in thin, slanted, old fashioned handwriting. Dishes. Silver. Linens.|0.6
The eight chairs were stacked by the front door. The table's legs were off, wrapped in blankets, and lined up in the hall, like they were waiting to be carried.|0.6
Did one of you do this?|0.4|kasia
I've been out in that truck with you for an hour.|0.4|wendell
Maybe the family came, Ma. To help.|0.5|benny
There was no other car. There were no footprints in the ice on the porch but theirs. Just a dining room that had packed itself, very neatly, while nobody was looking.|0.6
Somebody else was moving this house too. Somebody who wanted it empty even faster than they did.|1.0
Then we finish faster. Clock's running.|0.8|lou
Lou went to check off the dining room on her clipboard, and stopped.|0.6
At the bottom of her list, under her own handwriting, there was a new line. Thin. Slanted. The same hand as the boxes.|0.7
One wardrobe, tall.|1.1
She crossed it out. Twice. Hard enough to tear the paper.|0.5
We are not moving the wardrobe. Everybody hear me? We are not moving it.|0.9|lou
Kasia kept filming the wall beside the stairs, because it was the only thing in the house that nobody had touched. Family photos, in frames, climbing up the wall with the steps.|0.6
The oldest one was from nineteen thirty one. A man and a woman on the front porch of this house, with a little girl in a white dress between them. Edda, probably. Maybe five years old.|0.6
Behind them, far back at the edge of the woods, there was a tall, dark shape. You'd think it was a tree. Kasia did.|0.6
Nineteen fifty two. Edda as a young woman, her new husband's arm around her. The tall shape was closer now, standing at the bottom of the porch steps.|0.6
Nineteen seventy four. Edda with two little kids on her lap. The shape was up on the porch, right behind them. Too tall for the photo. You could see where its head should have been, cut off by the top of the picture.|0.6
Nineteen ninety eight. Edda, gray now, alone on the porch swing. And behind her, very close, a long hand resting on her shoulder. The fingers were thin and bent and silver. Like wire.|0.7
The last photo was from two thousand nineteen. Edda, old and small, in her chair by the window.|0.6
She was looking straight at the camera, like she was asking for help. And the long wire fingers were resting on both of her shoulders.|1.3
Lou. Lou, you need to come look at these.|0.4|kasia
Later. We're behind.|0.7|lou
Kasia filmed every one of them anyway. Later, that footage would be the only reason any of them figured it out in time.|0.9
At twelve forty, Wendell went out to make room in the truck, and came back in without saying anything for almost a whole minute.|0.6
Lou. Come outside.|0.6|wendell
Inside the truck, the furniture had been rearranged.|0.7
The dining chairs weren't stacked anymore. Somebody had set them around the table, and the table had its legs back on. The mattress lay flat on the floor with a blanket pulled up neat across it. And the lamp Lou had dropped stood upright in the corner, right beside the coat rack.|0.6
It looked like a room. Like somebody was setting up a home in the back of their truck.|0.6
That's not funny. Whoever's doing this, it's not funny!|0.5|benny
Nobody laughed. They took it all apart, stacked it again, and strapped it down twice as tight. Wendell didn't say a word. He just kept rubbing his back and looking up at the house.|0.8
At one AM, the line was back on Lou's list. One wardrobe, tall. Right under the one she'd crossed out. Fresh ink.|1.0
Lou took Edda's bedroom herself. It was the room the old woman had died in, and she didn't want the kids in there.|0.5
The bed was stripped. The curtains were drawn. On the dresser, four empty wire hangers were laid out in a neat row, beside a fat leather journal held shut with a rubber band.|0.6
Lou didn't read it. She put it in her vest pocket, because that's what you do with personal papers. You give them to the family.|0.8
Behind her, out in the dark hallway, something started to roll.|2.6
Lou spun around with the flashlight so fast she cracked her elbow on the door frame.|0.6
It was the dolly. Their dolly, the one with the bad wheel. It had rolled the whole length of the hallway by itself, and stopped against the wall, still rocking.|0.6
Old house. Old floors. They all lean a little, Wendell always said. Things roll.|0.6
Lou laughed at herself, a little too loud. Then she pushed the dolly back to the top of the stairs.|0.6
And looked down at the landing.|1.0
The wardrobe door was open an inch.|1.3
Not broken. The nails were all still there, every single one. It had just opened. A dark, narrow inch.|0.6
She thought she could see coats inside. Lots of coats, hanging very still.|0.6
And then, in the dark of that inch, low down, something white. Smooth. Like porcelain.|1.1
Lou did what anyone would do. She walked backwards down the hallway until she couldn't see it anymore.|0.8
When Benny came up a minute later, the wardrobe was shut tight.|1.0
Her phone buzzed. The client.|0.5
You are doing very well. Keep loading.|0.7|text
Lou looked out the landing window at the truck, sitting in the driveway under the work lights. It was almost half full.|0.5
Then she looked back at the text. How did they know that?|0.5
Are you here? Are you watching us?|0.4|lou
The answer came back before she had even lowered the phone.|0.6
I am always here. Please hurry. It is so cold in here.|1.0|text
In here.|1.3
Kasia didn't wait for permission. She was twenty nine, she'd seen a lot of internet, and she was done being scared of furniture.|0.5
She took Benny's pry bar up to the landing and started pulling nails.|0.5
Kasia, no. Kasia!|0.4|lou
If somebody is in there, Lou, then somebody is in there. We have to look.|0.6|kasia
The nails came out screaming, one after another. The last one came out easy, like the wood just let go of it. Kasia put her phone up, got the light on, and pulled the left door open.|3.2
It was folded up in there.|1.0
Something very tall, folded in three, like a man packed into a suitcase. A body made of old coats, hanging one over another. Wool and fur and oilcloth. Shoulders made of wire hangers.|0.6
Long fingers, bent out of hangers, curled over its knees. And at the bottom, a pair of old black shoes, hanging, not touching the wood.|0.6
And a face. Long and narrow, and white as a mothball. Like the porcelain plate behind an old door handle, with two little screw holes for eyes, and a keyhole where a mouth should be.|0.8
In its wire fingers there was a phone. An old woman's phone, in a flowered case.|0.6
The screen was lit. And as they watched, the wire fingers moved over it, very slowly. Typing.|1.3
Lou's phone buzzed in her hand.|1.1
Please close the door. It's drafty.|2.4|text
Nobody said anything for a long time. Wendell went out to the truck for a ratchet strap, wound it around the wardrobe three times, and cranked it until the old walnut groaned.|0.6
Then Lou sat down on the stairs, took Edda's journal out of her vest, and read it by flashlight.|0.6
The first page was from nineteen thirty one, in a little girl's handwriting. Edda's.|0.5
Mama put a card in the window. Room to let. Tenant wanted. A tall man answered it. He came in a wardrobe, carried up the porch steps by two hired men.|0.6|journal
Mama says a tenant is a tenant, and this one pays in gold. Mama says we must never carry him out. What is carried in can only be carried out.|0.7|journal
The handwriting grew up as Lou turned the pages. Edda's mother died. Edda kept the house. And Edda kept the rules.|0.6
It cannot cross a doorway on its own. It has to be carried, by hired hands, paid to carry it. Then it goes wherever the load goes, and it lives with whoever carried it.|0.6|journal
Every night I hold its door until the sun comes up. It pushes hardest in the last hour.|0.7|journal
And on the last written page, in shaking letters, from just ten days ago.|0.6
I can't hold it anymore. When I'm gone, it will call for movers. Don't let them take it. Don't let them take anything it packs.|1.2|journal
Lou closed the journal.|0.6
Edda had died nine days ago. For nine nights, nobody had held the door.|0.6
And it had been busy. Packing boxes. Labeling them. Hiding itself, a coat at a time, a hanger at a time, in everything they'd carried out to that truck.|0.6
Take everything, the client had said. Except the wardrobe.|0.6
Because the wardrobe was the cage. Everything else was the luggage.|0.7
This isn't a job. It's a moving day. Its moving day.|0.7|wendell
Then Lou's phone buzzed one more time. The client had finally sent the delivery address.|0.8
Fourteen Pell Street.|1.1
Lou's address. Her house. Her kitchen, her hallway, her son's bedroom.|0.6
It wasn't moving out. It was moving in.|1.5
That's it. We're done. We leave everything. We just go.|0.4|lou
Ma, the money.|0.3|benny
I don't care about the money. Out. Now.|0.6|lou
It was two thirty. They ran for the front door. Lou had her hand on the knob when they all heard it, out in the driveway.|2.6
The truck's roll door had come down by itself, all the way, with a crash like a car wreck.|0.6
And under Lou's hand, the front door locked. Not the deadbolt on the inside. Something on the porch side, a bolt sliding home, on the outside of the door.|0.6
The back door was locked. The kitchen door was locked. Every window was painted shut, and outside every one of them the ice was so thick it looked like frosted glass.|0.6
Half of it was already out there, in the truck. And that half was locking them in.|0.9
Lou's phone buzzed.|0.5
You may go when the load is finished.|1.2|text
There was no signal. Lou tried nine one one four times, and the call just spun. But the texts kept coming through, clear as a bell.|0.6
I know about Monday. Finish the load, and Monday goes away.|1.1|text
Lou had never told anyone about Monday. Not even Benny.|1.1
So they did the only thing they could think of. They stalled. They pretended to keep loading, slowly, and they watched the hallways, and they waited for daylight.|0.6
If it only moves when you're not looking, then we look. All of us. All the time. Nobody alone. Nobody turns their back on a closet. Nobody touches a coat.|0.8|wendell
At three twelve, they carried the green velvet couch down the stairs, because the texts kept asking for it, over and over, and because they needed something to do with their hands.|0.6
Lou at the bottom. Benny and Wendell in the middle. Kasia filming, because Kasia was always filming.|0.6
The couch was heavier than any couch should be. Wendell said it was his back. Benny said it was the stairs.|0.6
Nobody looked at the top end of the couch, where the fourth pair of hands was.|1.3
At three forty, the front door was still locked, and Kasia was going back through her footage, looking for anything. Who packed the dining room. Who moved the truck.|0.6
She found the couch clip first.|0.8
Lou. Count. Just count.|0.6|kasia
Three movers on the couch. Then four.|0.7
The fourth one was at the top, behind Benny. Very tall, stooped under the ceiling, wearing three coats at once. Its long wire fingers were wrapped around the couch, right next to Benny's hands.|0.6
Its face was turned toward Benny. Not toward the camera. Just Benny.|0.6
And its shoes, those old black shoes, were swinging an inch above the stairs.|1.0
Kasia scrolled back. It was in the dining room clip at midnight, behind Benny. In the truck clip at twelve forty, behind Benny. In every clip since they'd arrived. Always a little closer to Benny.|0.6
Always closest to the one wearing the coat.|1.3
Lou turned around.|0.7
Benny wasn't in the room.|1.5
They found him on the stairs.|0.9
Benny was halfway down the staircase with the dolly, walking backwards, one careful step at a time, the way Wendell had taught him, so the weight stays above you.|0.7
Strapped to the dolly, with Benny's own ratchet straps, was the thing from the wardrobe.|0.8
Folded long and narrow. Its coats hanging over the sides. Its white porcelain face resting on Benny's shoulder, like a tired child being carried up to bed.|0.6
Its wire fingers were curled over Benny's hands on the dolly handles. Holding them there.|0.7
Benny. Benny, stop. Put it down.|0.4|lou
Put what down, Ma? I'm just carrying the last load.|0.9|benny
He looked right at her. His eyes were open and kind, and completely empty. He didn't remember the last forty minutes. He didn't remember going up to the landing. He didn't remember cutting the strap.|0.6
Up on the landing, the wardrobe stood open. The strap was cut clean through. The nails lay on the floor in a neat little pile.|0.6
And at the bottom of the stairs, the front door wasn't locked anymore. It stood wide open, with freezing rain blowing in across the floor.|0.6
Everything in the house had been waiting for this. One last load. Out the door, in hired hands.|0.8
If it goes over that doorstep in his hands, it's his. It goes where he goes. Forever.|0.9|wendell
Lou didn't think. She ran down past the dolly, put her back against the open front door, and pushed it shut.|0.6
Benny stopped on the bottom step. The dolly wheels touched the hall floor.|0.7
The porcelain face turned, very slowly, away from Benny's shoulder. Toward Lou.|1.1
The keyhole mouth stretched open, long and black. There was nothing behind it. Just the dark at the back of a closet.|0.9
Wendell got to Benny first. He took Benny's face in both hands and talked to him low and steady, the way you'd talk a man down off a ledge.|0.6
Son. Look at me. You're wearing a dead woman's coat. Take it off.|0.5|wendell
Benny blinked. He looked down at the brown wool coat. He looked at the wire fingers wrapped over his hands.|0.6
And he started screaming.|0.8
Wendell tore the coat off Benny's shoulders and threw it down on the hall floor. The wire fingers let go, one by one, the way a hand lets go in its sleep.|0.6
Now there were four people at the bottom of the stairs, and a dolly with something very tall strapped to it, and two hours until dawn.|0.6
Edda's rule. What is carried in can only be carried out.|0.5
Which meant it could be carried back up.|0.8
We put it back. Right now. All of us. We carry it up.|0.6|lou
It was the hardest carry of Wendell's life, and he had once carried a baby grand piano up four flights in Chicago.|0.5
Going down, the thing had been light as a coat. Going up, it got heavier with every step. Like it was holding on to the stairs.|0.6
Its coat sleeves slid off the dolly and wrapped around the banister spindles. Kasia beat them loose with the pry bar. Its shoes kicked, slowly, at nothing.|0.6
Wendell's back went out on the ninth step. Lou heard something in his spine pop like a knuckle. And he just kept lifting.|0.6
On the landing they tipped the dolly back, cut the straps, and shoved it into the wardrobe. Folded. Coats and wire and white face, crammed back into the dark.|0.6
Lou slammed both doors and put her whole weight against them.|0.8
Then she felt it push back.|1.1
Every night I hold its door until the sun comes up.|0.6|journal
It was four fifty one. Sunrise was at six fifty eight.|0.6
Everybody else, go. Unload the truck. Every box, every chair, every coat, back inside this house. Everything it packed stays here. Nothing leaves.|0.6|lou
Ma, I'm not leaving you in here with it.|0.4|benny
You are the son in Ocampo and Son. Go do your job.|0.9|lou
So they went. Benny, Kasia, and Wendell, bent nearly in half, out into the freezing rain, to unload a truck by work light, as fast as three people have ever unloaded anything.|0.6
And Lou held the door.|1.1
For the first hour it was quiet. Just pressure. Steady. Like a big dog leaning on the other side.|0.6
Then her phone started buzzing in her vest pocket. Over and over.|0.6
Lourdes.|0.6|text
Let me out, and Monday goes away.|0.6|text
Let me out, and the truck is yours forever. I pay in gold. Ask Edda's mother.|0.9|text
Lou didn't answer. She counted the boxes coming back into the house below her. She counted Kasia's footsteps on the porch. Benny's. Wendell's, slower every trip.|0.6
At six twenty, the wardrobe went quiet.|1.0
Completely quiet. No pressure on the doors at all.|0.7
Lou almost stepped back. Almost.|0.8
Then something touched her fingers.|0.8
A thin wire finger, sliding out through the crack between the doors. Cold. Then another. Then four of them, curling around her hand like they were asking her to dance.|0.7
It pushes hardest in the last hour.|2.8|journal
Lou screamed, and threw her whole body against the doors, and held. She held with her shoulder and her hip and both of her hands, with those wire fingers wrapped around her wrist, pulling.|0.6
She held for thirty eight minutes.|1.0
At six fifty eight, the first gray light came through the landing window and touched the walnut.|0.8
And the fingers went soft, and slid back through the crack. Just wire again. Just hangers.|0.6
Lou took the hammer from Kasia, and drove every nail back in, all the way around. Then she found nine more in the truck's toolbox, and drove those in too.|1.0
The front door opened easily. The ice was melting off the porch rail, dripping like a clock.|0.6
Everything they'd loaded was piled in the front hall, under blankets. Every chair, every box, every coat.|0.6
And on the floor just inside the door, there was a second envelope. The other half. Three thousand seven hundred and fifty dollars, in old twenties. On the front, in thin, slanted handwriting. Paid in full.|0.8
Wendell told her to leave it. Kasia told her to burn it.|0.6
Lou picked it up.|1.0
It was Monday in four days. You'd have picked it up too.|1.3
The bank didn't take the truck.|0.6
Kasia's video of the couch on the stairs went up on the company page that weekend. Everybody said it was fake. It got two million views. Ocampo and Son had more jobs that winter than in the whole year before.|0.6
Wendell retired. His back was never the same. He still calls Lou every Sunday, and the first thing he always asks is, did you check the closets.|0.7
On the drive home that morning, Benny fell asleep against the window of the cab. Lou looked over at him at a red light, and her heart stopped.|0.6
Somebody had tucked a coat over him while he slept. A long brown wool coat. Heavy. Old.|0.8
Nobody remembered bringing it. Nobody remembered putting it on him.|0.8
Lou threw it out the window, into a ditch, at sixty miles an hour. She told herself that was the end of it.|1.0
The new booking came in by text, eight days later. Lou almost didn't look.|0.6
Rush job. Next Friday. Triple your rate. Cash. And a photo of a clipboard, with one line on it, in thin, slanted, old fashioned handwriting.|0.6
One wardrobe, tall.|0.9
Pickup address. Fourteen Pell Street.|1.1
Lou has never owned a wardrobe.|0.8
She went upstairs to check anyway.|1.0
There's one on her landing now. Dark old walnut. Taller than any door in the house.|0.9
No nails.|1.3
And the door is open an inch.|3.4
So. Comment one if you'd have taken the job for triple pay. Two if you'd have walked out the second you saw those nails.|1.0
If that one got under your skin, hit like, and subscribe to Candlegrim. Next Friday, you pick the story. Vote in the community tab. One of the choices is a lighthouse that's been dark for forty years, and just turned its light back on.|1.0
"""
SPOKEN = [("Candlegrim", "Candle grim"), ("Kasia", "Kasha"), ("Lourdes", "Lordes"), ("Nowak", "Novak")]
out = []
for ln in S.strip().splitlines():
    parts = ln.split("|"); txt = parts[0].strip(); p = float(parts[1]); v = parts[2] if len(parts) > 2 else "narr"
    cap = txt
    if v in ("lou", "benny", "wendell", "kasia", "text"): cap = "\u201c" + txt + "\u201d"
    for pre in ("The text said: ", "Then a second one. ", "And a third. "):
        if v == "text" and txt.startswith(pre): cap = pre + "\u201c" + txt[len(pre):] + "\u201d"
    if v == "journal": cap = "\u201c" + txt + "\u201d"
    sp = txt
    for a, b in SPOKEN: sp = sp.replace(a, b)
    out.append([sp, cap, p, {"text": "narr", "journal": "narr"}.get(v, v), v])
json.dump(out, open("long4_lines.json", "w"), indent=0)
print(len(out), "lines", sum(len(o[1].split()) for o in out), "words", round(sum(o[2] for o in out)), "s pauses")
