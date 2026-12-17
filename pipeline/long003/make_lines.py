"""Long #3: The Winter House. Writes long3_lines.json: [spoken, caption, pause, voice]. Format: text | pause [| voice]
voices: narr (Marcus narrating) | me (Marcus speaking, same voice, caption in quotes) | zoe | theo | varga | frost (Rosie's frost writing, read by the narrator)"""
import json
S = r"""
There's a little wooden house on my mantel, with twenty four tiny windows.|0.6
Every morning in December, you open one. Behind each window there's a painting, no bigger than a postage stamp.|0.6
On the first of December, the painting showed a snowy yard.|0.5
On the seventh, a tall, thin man was standing in that yard. Smiling.|0.6
Every morning after that, he was a little bit closer.|0.8
And on the morning of the twenty third, I opened the window and saw my own bedroom door.|0.5
With him standing right outside it.|1.4
I want to tell you how it happened. I have a lot of time to tell it.|1.0
My name is Marcus Bell. I fix school buses for a living. I'm forty four, I'm not a superstitious man, and until this winter, the scariest thing in my life was a custody hearing.|0.6
My divorce was final in October. Renee kept the apartment in the city. I got a rented house in Alder Falls, three hours north, near the bus depot where I'd found work.|0.6
And for the first time since the divorce, I got the kids for Christmas. The whole month of December.|0.6
Zoe was seventeen. She painted, she wore her headphones like armor, and she hadn't said a full sentence to me since the summer.|0.6
Theo was thirteen. He still believed in things. Bigfoot, lucky socks, and, on good days, me.|0.7
I wanted to give them one good December. Just one. Something to prove that Dad's house could be a home, too.|0.6
The house on Wren Street was tall and narrow, with a crooked mailbox, a broken tire swing in the front yard, and stairs that complained about every single step.|0.6
It came half furnished. Old green wallpaper. A fireplace that actually worked. Somebody else's paintings on the walls. And a mantel that looked very, very empty.|0.7
On the first Saturday, we drove out to an estate sale at an old farm on Mill Road. I thought we could find some decorations. Something with a little history.|0.6
The farmhouse was colder inside than out. Everything in it had a paper tag on a string. Dead people's coats. Dead people's dishes. Dead people's clocks, all stopped at different times.|0.6
The man running the sale was very old and very thin, with white hair and gray wool gloves that he never took off. He said his name was Abel Varga.|0.6
Theo found it first, on a shelf in the back room. A wooden house about as tall as my arm, painted dark green, with a peaked roof and twenty four little shuttered windows. Each one had a number, in gold.|0.6
A countdown calendar. You open one window every morning, and the last one is Christmas Eve.|0.6
Ah. The Winter House. That one is for a family.|0.7|varga
How much?|0.4|me
Varga looked at Theo for a long time. Then at Zoe. Then at me.|0.6
One dollar. But you must open one window every morning. Not two. Not none. One.|0.7|varga
He wouldn't take more than that. He folded my dollar into a tiny square, and tucked it into his glove.|0.8
Then he bent down to Theo, and said something I only half heard.|0.5
Look after it, young man. It likes to be looked after.|0.9|varga
When I picked the house up, I noticed the back. Somebody had scratched words into the wood with a knife, a long time ago.|0.6
Family names, with years beside them. Holm, nineteen eleven. Adler, nineteen forty six. Pruitt, nineteen seventy nine. Cross, two thousand three.|0.6
And under each family name, one smaller name, scratched deeper than the rest.|0.6
I thought it was sweet. A gift handed down. Every family adding their name.|0.6
I didn't wonder why each family only kept it for one year.|1.0
That night we put it on the mantel. It looked perfect there. Like it had been made for that exact spot.|0.6
Theo and I hung lights on a tree that leaned a little to the left. Zoe watched from the stairs with her headphones on, but she watched.|0.6
On December first, Theo opened window one.|0.5
Inside was a painting of a snowy yard at night, with a little fence and a moon. Very old fashioned. Very detailed. You could see every tiny flake of snow.|0.6
Window two was a black cat, asleep on a windowsill.|0.4
Window three was a little girl in a yellow dress, standing at a frosted window, looking out.|0.6
Window four was a crackling fire.|0.6
Theo opened every one of them. He was up before me every morning, in his socks, standing at the mantel. It was the first thing in months he'd been excited about.|0.6
Even Zoe came down to look. She said the brushwork was, quote, actually insane. That was the closest thing to a compliment I'd heard from her all year.|0.7
On the fourth night, Theo told me the girl in window three had waved at him.|0.5
I laughed. He didn't.|0.5
Her name is Rosie. She doesn't like it in there. She says it's cold.|0.8|theo
Kids say things. I told myself that. I told myself a lot of things that month.|1.0
On December sixth, I was drinking my coffee by the mantel, and I looked at window one again. The snowy yard.|0.6
There was a crooked mailbox by the fence. And a tire swing, hanging from a tree by one rope.|0.6
I went to the front window and looked outside.|0.5
A crooked mailbox. A broken tire swing, hanging by one rope.|0.8
It was our yard. Painted on a toy that was older than my grandmother.|0.6
I told myself it was a coincidence. Every old yard has a mailbox. Lots of swings break.|0.6
But I didn't tell the kids.|0.9
On the morning of December seventh, Theo opened window seven, and he didn't say anything at all.|0.6
I came over and looked.|0.5
It was the yard again. Our yard. The mailbox, the swing, the snow.|0.5
And in the middle of the yard stood a man.|0.6
He was very tall and very thin, in a long black coat and a tall black hat. His face was painted round and pink, like an old wooden soldier's, with two red circles on his cheeks.|0.6
And he was smiling. A wide, flat smile, full of small square teeth.|0.6
He's not supposed to be in the yard. That's Rosie's yard.|0.8|theo
Zoe glanced at it on her way to the kitchen.|0.4
Creepy. Cool.|0.8|zoe
That night, I woke up at three in the morning. I don't know why.|0.6
The house was quiet. The furnace ticked. Outside, the snow had stopped, and the moon was out.|0.6
I went to the bathroom for a glass of water, and I looked out the little window at the front yard.|1.0
He was standing by the swing.|0.6
Tall. Thin. A black coat. A tall black hat. Perfectly still in the moonlight, facing the house.|0.6
Facing my window.|0.8
And then he turned.|0.5
Not his head. All of him, the way a door turns on its hinges. And as he turned sideways, he got thinner. And thinner.|0.6
Until he was a line. A black pencil line, standing in the snow.|0.5
And then he was nothing at all.|1.0
I stood in that bathroom for a long time.|0.6
In the morning, I went out to the yard in my boots. There were no footprints by the swing.|0.6
There were only two long, thin slots pressed into the snow, side by side, as neat as if someone had stood a sheet of cardboard there all night.|1.0
Window eight showed the man at our gate.|0.5
Window nine showed him halfway up the path, one long leg lifted, stiff at the knee, like a puppet's.|0.5
Window ten, he was at the foot of the porch steps.|0.6
And the house started to change.|0.6
It began to smell like an old library. Dry paper, and glue, and dust.|0.6
I started finding little brass pins on the floor. The kind with two flat legs that you push through paper and bend open. Paper fasteners. One by the front door. One on the stairs.|0.6
I don't own paper fasteners. Nobody owns paper fasteners.|0.7
Theo stopped sleeping well. He said Rosie had told him the man's name.|0.6
She calls him the Lodger. Because he comes to stay.|0.8|theo
How long does he stay?|0.4|me
I said it with a smile, trying to make it a game. Theo didn't smile back.|0.5
Forever. He stays forever. But he only needs one of us.|1.0|theo
On the night of the eleventh, I heard something downstairs.|0.5
A soft, dry sound. Like a page being turned.|0.6
I took the flashlight and the fire poker, and I went down the stairs, one creaking step at a time.|0.6
At the bottom of the stairs, in the dark front hall, something tall and thin was standing by the door.|0.6
A long black coat. Square shoulders. Perfectly still.|0.8
I hit the light switch and swung the poker as hard as I could.|0.6
It was the ironing board.|0.6
Zoe had left it folded against the wall, and my black winter coat was hanging on it.|0.6
I stood there with my heart going like a drum, and I laughed out loud, alone, at an ironing board.|0.6
Then I looked down.|0.5
On the mat by the door, there was a fresh brass pin. Shiny. Still warm, somehow.|0.6
And the mail slot in the front door was swinging gently. Back and forth. As if something very flat had just slid through it.|1.2
On December twelfth, Theo opened window twelve, and the Lodger was on our porch, one long hand raised to knock.|0.6
That was enough. I said the thing was going in the trash.|0.5
Zoe stopped me. That was the strange part. Zoe, who didn't care about anything in my house, grabbed my arm.|0.6
Don't. Dad, don't. It's just a painting. Leave it.|0.8|zoe
That night, around two, I heard the stairs creak, and I went to see.|0.5
Zoe was standing at the mantel in the dark, with her phone light, a tiny brush, and a little jar of black paint.|0.6
She was painting inside window twelve.|0.8
I turned on the lamp. She jumped so hard she dropped the brush.|0.6
And then it all came out.|0.5
She'd been painting the windows. Every night, after we went to bed. The man in the yard. The man at the gate. The man on the path.|0.6
I thought you'd give up. I thought if this place got creepy enough, you'd send us back to Mom's early. I hate it here, Dad.|0.8|zoe
I should have been angry. Mostly, I was relieved. My daughter hated my house, but at least there was no monster.|0.6
I explained it all to myself, right there. She'd painted our yard because she could see it from her window. I'd been half asleep at the bathroom window. The pins were from her art box.|0.6
I don't have paper fasteners, Dad.|0.6|zoe
She said it quietly. But I was already kneeling by the mantel with a butter knife.|0.6
I wanted to fix it. I wanted to scrape her paint off window twelve, see what the painting was supposed to look like, and put things back the way they were.|0.6
Her paint was fresh. It came off in little black curls.|0.6
Underneath was the original painting. Old, cracked, a hundred years old.|0.6
It wasn't the porch.|0.6
It was the inside of our house. The front hall. The bottom of our stairs.|0.6
And the Lodger was standing on the first step, smiling up toward the bedrooms.|1.0
Zoe made a sound I had never heard her make.|0.5
I didn't paint the man, Dad. He was already there. Every morning he was closer, and it scared me, so I painted him back outside. Every night I painted him a little farther away.|0.8|zoe
I wasn't bringing him here. I was keeping him out.|1.0|zoe
I looked at the black curls of paint on my butter knife.|0.6
Then I looked at the stairs.|1.2
We didn't sleep in our rooms that night. We all slept in the living room, Theo between us on the couch, every light in the house on.|0.6
Except the lights didn't stay on.|0.5
At four in the morning, the house went dark. Not a fuse. One bulb at a time, from the top of the stairs down, like someone walking through the house, turning them off.|0.6
I heard it on the stairs. Not footsteps. Something stiff and flat, tapping each step. Tock. Tock. Tock.|0.6
And a sound like a big sheet of cardboard being bent.|0.8
Then nothing.|0.6
I held my breath. I counted to a hundred. I told myself it was gone.|0.6
Then I felt something slide under the blanket. Flat, and cold, against my foot.|0.8
And it stood up.|1.6
It unfolded right there, at the end of the couch, in pieces, like a pop up book. Legs. Body. Arms. Hat. Every joint snapping open on a brass pin.|0.6
Its painted face was a foot from mine. Those red circles on its cheeks. That flat little smile.|0.6
And its painted eyes moved. They slid across the paint, and looked at Theo.|0.8
I screamed. I grabbed the lamp and swung it, and the lamp hit nothing. Then the lights came back on.|0.6
It was gone. On Theo's pillow, there was a brass pin.|1.2
In the morning, Zoe sat down at the mantel with her paints, and she didn't get up for an hour.|0.6
She painted window twelve again. She painted the Lodger back out in the snow, far away by the fence, so small you could barely see him.|0.6
And that night, nothing came.|0.8
The next day, before the snow, I drove back out to Mill Road. I wanted to give Mr. Varga his Winter House back. I wanted my dollar back. I wanted to ask him who Rosie was.|0.6
The farmhouse was boarded up. Plywood on every window. Snow drifted against the door, smooth and unbroken, like nobody had walked through it all winter.|0.6
A woman at the next farm came out in her robe to see who I was. I asked about the estate sale.|0.6
She said there hadn't been any sale. She said nobody had lived in that house for twenty years.|0.6
I asked about an old man named Varga, with gray wool gloves. She went back inside and locked her door.|1.0
So that was our life now. Every morning, Theo opened a window, because Varga had said one every morning, and none of us dared to skip one.|0.6
And every morning, the Lodger was in the house again. The hall. The kitchen doorway. The bottom of the stairs.|0.6
And every night, Zoe painted him back out, and I held the flashlight for her.|0.6
But her paint wouldn't hold. It started to peel. By morning there were long, thin scratches through it, as if something had pushed at it from the other side, with very flat fingers.|0.6
Each night she had to paint more. Each morning, there was less of it left.|0.6
On the fourteenth, I found a long scratch in the wallpaper along the upstairs hall. Straight as a ruler, at the height of a very tall man's hand.|0.8
And the paintings that came with the house, the old landscapes on the walls, the ones I'd never really looked at. A lake. A barn. A field of wheat.|0.6
In every one of them, there was a thin black line now. Standing upright, somewhere in the distance. As if something had been in each picture, and turned sideways when I looked.|0.8
I tried to end it on the fifteenth. I put the Winter House in the fireplace and lit it, with half a bottle of lighter fluid.|0.6
It wouldn't burn. The flames slid around it like water around a stone. The green paint didn't even blister.|0.6
And all of the little shutters opened at once. The paintings inside were full of fire, and in every single one, the Lodger was standing in the flames, smiling.|0.8
I pulled it out with the tongs. It wasn't even warm.|0.6
And the next morning, windows twelve through fifteen were shut again, as if we had never opened them. We had to open them all over, one at a time, and look at him again in every room.|0.8
I called Renee that afternoon. I told her the heating was broken. I asked if the kids could come home early.|0.6
Zoe took the phone. For a second I thought she was going to tell her mother everything.|0.6
She didn't. She said, Dad's okay, Mom. We're okay. Then she gave the phone back, and went to wash her brushes.|0.6
Renee said she'd drive up on the eighteenth. She sounded worried about me. She was right to be.|0.6
That night, the snow came.|0.5
Two feet by morning. Four feet by the next. The road out of Alder Falls was closed. The bus depot was closed. The plow crews said maybe Christmas, maybe after.|0.6
We weren't going anywhere. Neither was he.|1.0
On the nineteenth, I took a magnifying glass from my toolbox, and I looked at the first windows again. The nice ones. The ones from before.|0.6
Window two. The black cat asleep on the windowsill. Behind it, in the shadows of the painted room, there was a man I had never noticed. A young man in an army jacket, sitting very still.|0.6
His eyes were open. Painted eyes. But they weren't calm. He looked terrified.|0.6
Window four, the fire. In the corner, an old woman in a shawl, with her hands pressed flat against the inside of the glass.|0.6
And window three. Rosie. The little girl in the yellow dress, at the frosted window.|0.6
Under the magnifying glass, I could see her face clearly for the first time. She wasn't looking out at the snow.|0.6
She was looking at me.|1.0
I turned the house around and read the back again. Holm, nineteen eleven. Adler, nineteen forty six. Pruitt, nineteen seventy nine. Cross, two thousand three.|0.6
And under Pruitt, the smaller name, scratched deep. Rosie.|0.8
They weren't gift tags. It was a list of who it took.|0.6
One from every family.|1.0
That night, Theo woke me up. He was shaking.|0.5
Rosie wrote something. On her window. Come look.|0.6|theo
Window three had frost on the inside of the glass now. Real frost, on a painting. And in the frost, in tiny, careful letters, like a child writing with a fingernail, it said:|0.8
He takes the one who opens the doors.|1.2|frost
I looked at my son. At his socks. At his hands.|0.6
Theo had opened every single window. Every morning. Nineteen of them. He had let the Lodger into our house one little door at a time.|0.6
And it hadn't looked at Theo by accident, that night on the couch.|1.2
So on the morning of the twentieth, I got up before Theo. I sat by the mantel with my coffee, and I opened window twenty myself.|0.6
The Lodger was on the landing upstairs, with one long hand on the banister.|0.6
Theo cried. He said it should be him, because he started it. I told him that in this house, Dad opens the doors now. That's the rule.|0.6
Zoe looked at me for a long time. Then she went and got her paints, and she sat down beside me, and she didn't put her headphones on.|0.6
We talked that night. Really talked. About her mother, about the divorce, about the summer, about how she thought I'd left them, when really I'd just been too ashamed to call.|0.6
It was the longest conversation we'd had in two years. I want you to know that. Whatever else happened, we had that.|1.0
On the twenty first, I opened the window. The Lodger was at the far end of the upstairs hall.|0.5
On the twenty second, he was halfway down it, past the bathroom, where I'd stood and watched him in the yard that first night.|0.6
And on the morning of the twenty third, I opened window twenty three, and I saw my own bedroom door.|0.6
With him standing right outside it.|1.0
Zoe painted until her fingers were raw. He came back through every coat.|0.6
And then, on the morning of the twenty fourth, she put her brush down, and looked at me with a strange look on her face.|0.6
Dad. It's paint. He's paint. Whatever I paint in there comes true.|0.6|zoe
So what if I don't paint him out? What if I paint him in?|1.0|zoe
Here was the plan. Window twenty four was still closed. When I opened it at midnight, the Lodger would come through it for the last time.|0.6
And the second he did, Zoe would paint a room inside the window. A tiny painted room, with a door, and a lock on the door. And she would paint him inside it.|0.6
A home for the Lodger. A place to stay. Forever.|0.6
That was our Christmas Eve. Cocoa in mugs that didn't match. A fire. Zoe's brushes lined up on the hearth like surgical tools. And Theo, holding the flashlight in both hands.|0.6
At eleven fifty nine, I put my thumb on the little gold number twenty four.|0.6
At midnight, I opened it.|1.0
Inside was our living room. The fire. The couch. Three tiny painted people by the mantel. And a fourth figure, much taller, standing right behind them.|0.8
Behind us, the fire went out.|0.8
I heard paper. Everywhere. Under the doors, behind the wallpaper, inside the walls. Sliding. Folding.|0.6
And it came out of the fireplace.|0.8
It came out flat, like a letter sliding out of an envelope, and it unfolded, and unfolded, and kept on unfolding, until its hat scraped the ceiling.|0.6
It was so much bigger than the paintings. Its coat was made of old card, glued in layers and painted black. Its hands were long flat paddles, with fingers that bent on brass pins.|0.6
And its face. That round pink painted face, with those red cheeks and that smile. Up close, the paint was cracked, and under the cracks there were other faces, painted over, again and again.|0.6
Rosie's. The young soldier's. The old woman's.|1.0
Now, Zoe!|0.4|me
She dipped her brush and started painting inside window twenty four, fast and tiny. A little door. A little room.|0.6
And the Lodger turned toward her.|0.6
Its painted eyes slid across its face. It reached for her with one long, flat hand, and I knew, if it touched her, she would never finish.|0.6
So I stepped in front of my daughter.|0.6
I'm the one who opened the doors. I opened the last ones. You only need one of us. Take the one who let you in.|0.8|me
It stopped. It tilted its flat head, slowly, the way it had turned in the yard.|0.6
And then it folded around me.|0.8
I don't know how to describe it. It was like being wrapped in cold paper, layer after layer, tighter and tighter, and every layer made me thinner. Flatter. Smaller.|0.6
I heard Theo screaming my name. I heard Zoe crying, and painting, and saying I'm sorry, I'm sorry, I'm sorry.|0.6
Paint it shut, Zoe. Paint it shut. Don't stop.|0.8|me
The last thing I saw, from very far away, was my daughter's face, enormous, like the moon, and a brush full of green paint, coming down to close the shutters.|1.6
The plows came through on Christmas morning.|0.6
Renee drove up that afternoon. She found the kids at the kitchen table, holding hands. The police came after that.|0.6
The police report says Marcus Bell left the house on Wren Street sometime on Christmas Eve, on foot, in a snowstorm, without his coat or his boots. They searched the woods until March.|0.6
Zoe told them the truth. Nobody wrote it down.|0.6
Theo sleeps with the light on now. Zoe doesn't paint anymore.|0.6
Renee packed up the house in January. The Winter House went into a box marked donate, with the shutters of window twenty four painted shut in green. Zoe's paint. Thick as a scab.|0.6
Somebody had scratched one new line into the wood on the back. Bell, two thousand twenty six.|0.6
And under it, one smaller name. Marcus.|1.4
I'm still here. I want you to know that I'm all right. Mostly.|0.6
It's warm by the painted fire. Rosie sits with me. She likes it better now that she has someone to talk to.|0.6
And the Lodger stayed in the little room Zoe painted for him, behind the little door, with the little lock. All year long.|0.6
I watched the world go by through the glass. A donation box. A thrift store shelf. Months of dust.|0.6
And then, this morning, a woman with two little boys bought the Winter House. One dollar. The old man at the register wore gray wool gloves.|0.6
They put it on their mantel. It looked perfect there. Like it had been made for that exact spot.|0.6
It's December first.|0.8
A few minutes ago, the younger boy opened window one, and I tried to wave at him. I banged on the glass. He thought it was part of the picture.|0.6
Zoe's paint held for one whole year. That's longer than anyone has ever lasted.|0.6
But I just looked behind me, at the little painted door, with the little painted lock.|0.8
The door is open.|1.0
The room is empty.|1.2
And out in their yard, in the snow, beside a mailbox I don't recognize...|1.2
He's smiling.|1.6
"""
out = []
for ln in S.strip().splitlines():
    parts = ln.split("|"); txt = parts[0].strip(); p = float(parts[1]); v = parts[2] if len(parts) > 2 else "narr"
    cap = txt if v == "narr" else ("\u201c" + txt + "\u201d" if v != "frost" else txt.upper())
    spoken = txt.replace("Holm,", "Holm,")
    out.append([spoken, cap, p, "narr" if v == "frost" else v])
json.dump(out, open("long3_lines.json", "w"), indent=0)
print(len(out), "lines", sum(len(o[1].split()) for o in out), "words", round(sum(o[2] for o in out)), "s pauses")
