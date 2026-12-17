"""Writes long1_lines.json: [spoken, caption, pause, voice]. Lines marked 'g' are Walt on the phone."""
import json
S = r"""
At 1:12 AM, camera seven showed someone standing in front of Tank Zero.|0.6
Tank Zero had been empty for thirty years.|0.5
And the rule card taped to the security desk was very clear about what to do.|0.4
If you see a visitor at the glass after closing, do not look at them.|0.7
Ines had been looking for eleven minutes.|1.2
Four hours earlier, she had laughed at that card.|0.7
Ines was forty-four years old. She had spent twenty of those years on the night line at a fish cannery, until the cannery closed and the whole town went quiet. She was used to the dark, and the cold, and the quiet. She was not used to being scared.|0.5
So when the Harborlight Aquarium needed a night guard, she took the job without asking too many questions.|0.6
It was a strange old building at the edge of the harbor. Concrete and glass, with a lighthouse painted on the side, and the sea pounding the rocks below it all night long. At night, its windows glowed blue, like a lantern somebody had left burning out at sea.|0.7
On her first night, the evening guard was waiting for her in the lobby.|0.4
His name was Walt. He was seventy years old, with a white mustache and a heavy coat that smelled like salt and cigarettes.|0.5
He didn't give her a tour. He didn't show her the alarm codes. He didn't even ask her name. He just kept looking at the clock over the ticket desk, like he was counting the minutes until he could leave.|0.4
He just handed her a laminated card, and made her read it out loud.|0.8
Rule one. The lights in the Deep Hall stay off after midnight. Do not turn them on.|0.7
Rule two. Tank Zero is empty. If there is anything inside Tank Zero, do not write it in the log.|0.7
Rule three. If you see a visitor at the glass after closing, do not speak to them. Do not let them see you looking. Walk away slowly. Do not run.|0.9
Ines smiled. She asked him if this was some kind of tradition. A little prank for the new girl.|0.6
Walt didn't smile back.|0.6
He said, the last guard thought it was a prank too. He lasted four nights.|0.7
Then he buttoned up his coat, and he left her alone with a million gallons of dark water, and the low hum of the filters. The front doors clicked shut behind him. And Ines heard him lock them from the outside.|1.2
The aquarium at night was a different place.|0.4
During the day, it was school groups, and birthday balloons, and the smell of popcorn from the snack bar.|0.5
At night, the only light came from the tanks themselves. Pale blue light, rippling across the floors and the ceilings, like the whole building had sunk to the bottom of the sea. Every sound echoed. The bubbling of the filters. The slow drip of water somewhere inside the walls. Her own footsteps, coming back to her half a second late.|0.7
Her rounds took forty minutes. The lobby. The jellyfish room. The touch pool. The long glass tunnel.|0.4
And at the very end, behind a velvet rope, the Deep Hall.|0.9
The jellyfish room was her favorite. Hundreds of them, glowing and drifting, pulsing like slow heartbeats.|0.5
She stood there for a long time, just watching them. There was something peaceful about them. No brains. No hearts. No bones. They just drifted, and glowed, and never worried about anything.|0.6
That was when she noticed that every single jellyfish had drifted to one side of the tank.|0.5
The side facing away from the Deep Hall.|0.5
Like they were trying to get as far away from it as they possibly could.|0.7
She told herself it was the current. The pumps. Something normal. But in her stomach, a small cold feeling had started to grow. The same feeling she used to get on the cannery floor, right before a machine broke down.|0.7
In the touch pool, the starfish had dragged themselves up the walls, out of the water, and they clung there, curled up and stiff.|0.7
And in the long glass tunnel, there were no fish at all.|0.6
Hundreds of fish lived in that tank. Sharks. Rays. A grouper the size of a sofa. She had watched them that afternoon on her orientation tour, circling lazily over the heads of the children. And now every one of them was gone.|0.5
Not gone. Hiding. Pressed into the rocks at the far end, as deep in the dark as they could get.|0.7
Ines walked through the tunnel slowly, her flashlight sweeping the empty water above her head.|0.5
The glass was curved, and her reflection bent and stretched along it, following her.|0.6
Halfway through, she stopped.|0.7
Because there were two reflections.|0.8
Hers. And just behind her shoulder, a tall pale shape, bending the way she bent, stopping when she stopped.|0.6
She spun around.|1.6
Something slammed into the glass, right beside her face.|0.6
It was the grouper. Huge and gray, its mouth opening and closing, throwing itself against the tunnel again and again.|0.5
Like it was trying to warn her. Or like it was trying to get out.|0.6
And behind her, the tunnel was empty.|0.6
Ines walked back to the security office very, very fast. She did not go into the Deep Hall. And she didn't look back. Not once. Somehow, she knew that looking back would be a mistake.|1.0
The security office was a small room behind the gift shop. A desk, a coffee machine, and a wall of twelve little monitors.|0.5
She made coffee. She wrote, all quiet, in the log. She told herself she had imagined it. She drank the coffee too fast and burned her tongue, and the pain felt good, because pain was real, and simple, and normal.|0.7
At 1:12 AM, she looked up at camera seven.|0.4
Camera seven covered the Deep Hall. It was supposed to show nothing but darkness, and the black glass wall of Tank Zero.|0.6
But the lights in the Deep Hall were on.|0.6
And someone was standing at the glass.|0.7
Tall. Thin. Perfectly still. Its back to the camera, its face almost touching the glass, like a child looking at the fish.|0.5
Except there were no fish in Tank Zero. There was nothing in Tank Zero. Just a dry concrete box behind a wall of glass. And yet the figure stood there, staring into it, like it was watching something swim.|0.6
Ines grabbed the desk phone and called the number printed at the bottom of the card. Walt picked up on the first ring, like he had been waiting.|0.5
Which way is it facing?|g0.5
She said, toward the tank. Its back is to the camera.|0.4
Good. That's good. Then it hasn't noticed you yet.|g0.4
Don't go down there, Ines. Turn off the monitor. Stay in the office until six.|g0.6
And then he hung up.|0.8
Ines stared at the phone. Then at the screen.|0.5
Her whole life, people had told her what to be afraid of. Bosses. Landlords. Men in parking lots. When she was nine, her mother swore the old pier was haunted. The ghost turned out to be a man named Carl, who liked to sleep under the boards.|0.5
And she had learned that most of the time, the thing they told you to fear was just a person. And people could be dealt with.|0.6
So she picked up her flashlight, and she went to the Deep Hall.|1.0
The velvet rope was lying on the floor. The lights were on, buzzing, much too bright. Somewhere above her, one of the long tubes flickered, and hissed, and came back on.|0.5
Tank Zero filled the whole far wall. Forty feet of thick black glass. A sign in front of it said, closed for renovation.|0.6
Nobody was standing there.|0.5
She swept her flashlight across the benches, the corners, the shadows behind the old fiberglass whale.|0.5
Nothing.|0.8
Then something moved at the very edge of her light.|0.4
A shape lunged out of the dark, straight at her.|1.4
Ines screamed, and swung the flashlight like a club.|0.4
And a cardboard sea lion fell flat on the floor at her feet.|0.5
It was the old mascot cutout. Sammy the Sea Lion, grinning, holding a sign that said, welcome, explorers.|0.5
She laughed until her hands stopped shaking.|0.7
And then she stopped laughing.|0.6
Because the floor around her was wet.|0.5
Footprints. Long, narrow, bare footprints, with far too many toes, leading away from Tank Zero. They were still wet. Whatever had made them had walked through here only a few minutes ago.|0.6
She pointed the flashlight at the glass.|0.5
There were handprints on it. Dozens of them. Long, webbed, smeared handprints.|0.8
On the inside.|1.0
And at the very bottom of the tank, where there should have been nothing but dust and dry concrete, there was water.|0.5
Black water. About an inch of it.|0.7
And while she watched, it rose.|1.3
Ines ran back to the office. Rule three said don't run. She ran anyway.|0.5
She locked the door. She sat down in front of the monitors, and she watched Tank Zero fill. The coffee went cold in her hands. She didn't drink it. She didn't move.|0.6
There were no pipes connected to Tank Zero. They had been cut and capped thirty years ago. She had read it in the safety binder.|0.5
But the water rose all the same. An inch. A foot. Half the glass. Slow and steady, like something breathing. And every few minutes, something large shifted in that black water. A slow ripple. A shadow that was there, and then wasn't.|0.9
At 2:04 AM, the visitor came back.|0.5
Not in the Deep Hall this time. Camera five. The glass tunnel.|0.5
It stood with its back to the camera, its long hands flat against the glass, staring into the empty water.|0.7
At 2:20, it was on camera three. The jellyfish room.|0.5
At 2:41, it was on camera two. The touch pool. Closer.|0.6
Every time it appeared, it was a little closer to the office. And every time, it was standing a little bit more like a person. Its head tilted the way she tilted hers. Its shoulders slumped the way hers did when she was tired.|0.8
Ines called Walt again. This time, it rang for a very long time.|0.8
You went down there, didn't you.|g0.8
She didn't answer. She didn't have to.|0.5
And then Walt told her about Tank Zero.|0.6
It used to be the deep sea exhibit. Biggest tank on the whole coast. They filled it with things from the trench. Things nobody had ever put names to.|g0.6
One night, a diver went in to clean the glass. Alone. After closing. He never came back up.|g0.6
They drained the whole tank looking for him. Found his mask. His air tank. His wetsuit. All of it empty. The suit was still zipped all the way up.|g0.6
Nothing else. Whatever was living in that water, it was gone too.|g0.5
Except it wasn't gone. It just learned to stand at the glass. The way the visitors do.|g0.6
That's what it does, Ines. It watches people. It learns how to be one.|g0.6
And when it catches somebody watching it back, it learns them.|g1.0
Ines looked up at camera two.|0.5
The visitor was still standing at the touch pool, with its back to her.|0.6
But now it had hair.|0.8
Short, black hair, with a streak of silver at the front.|0.7
Ines touched her own hair. Short. Black. A streak of silver at the front.|0.7
On the screen, the visitor lifted its long gray hand, and touched its head in exactly the same way.|1.3
And then every light in the building went out.|0.6
The monitors died. The filters stopped humming. For three long seconds, the whole aquarium was perfectly silent. Ines could hear her own heartbeat. She could hear the water settling in a hundred tanks around her, like the whole building was holding its breath.|0.8
Then the red emergency lights flickered on.|0.6
Ines knew she couldn't stay in the office. It had one door, and that door opened onto the gift shop, and the gift shop opened onto the whole building.|0.5
The staff exit was on the far side. Through the lobby. Through the tunnel.|0.5
She remembered the rules. Don't look at it. Don't let it see you looking. Walk. Don't run.|0.6
So she kept her eyes on the floor, and she walked.|0.5
Through the gift shop, past the rows of plush sharks and snow globes. A hundred little glass eyes watched her go by.|0.5
Through the lobby, under the hanging skeleton of the whale, its ribs like the bars of a cage in the red light.|0.6
Into the tunnel.|0.7
The tunnel tank was dark now. No pumps. No lights. Just black water pressing in on every side, and the glass creaking under the weight of it. Somewhere out in that dark water, something big brushed against the tunnel, and slid away.|0.7
Halfway through, she heard it.|0.6
Footsteps. Wet, slapping footsteps, somewhere behind her.|0.5
When she walked, they walked. When she stopped, they stopped. Three steps behind her. She could hear it dripping onto the carpet.|0.7
She didn't turn around. She kept her eyes down. But the glass was curved, and the glass reflected everything.|0.6
And out of the corner of her eye, she saw it.|0.8
It was wearing her face.|0.9
Almost. The hair was right. The jacket was right. Even the little silver badge on its chest was right.|0.5
But the skin was gray and wet. The eyes were too big, and too black. And the smile went much too far back on both sides.|0.6
It was practicing. Copying the way she walked. The way she held her shoulders. The way she breathed. It was getting better at it. With every step, it looked a little more like her.|0.7
Ines reached the end of the tunnel. The staff door. She hit the push bar.|0.5
Locked. The emergency power had sealed every door in the building.|0.7
Behind her, the footsteps stopped.|0.9
And then a voice said her name.|0.6
It was her own voice. Soft. Curious. Exactly right.|0.8
And before she could stop herself, she looked.|2.8
At six AM, Walt unlocked the front doors of the Harborlight Aquarium.|0.5
The power was back on. The filters were humming. The fish had all come out of hiding, swimming slow, lazy circles in the morning light. Like nothing had ever happened.|0.6
Ines was sitting in the security office, with a cup of coffee, and the log book open in front of her.|0.5
She smiled at him. A big, warm smile.|0.5
She said, quiet night.|0.9
Walt looked at her for a long time. Then he looked down at the log book.|0.5
Every line was filled with the same two words, written over and over, in handwriting that started out neat, and got worse and worse all the way down the page. The last lines weren't really words at all. Just long, deep scratches, pressed so hard they had torn through the paper.|0.5
Quiet night. Quiet night. Quiet night.|0.9
Walt looked up at camera seven.|0.6
Tank Zero was full now. Full to the very top with dark, still water.|0.6
And pressed against the inside of the glass, her hands flat, her mouth open in a scream that made no sound at all, was a woman in a guard's jacket.|0.5
Short black hair. A streak of silver at the front.|1.0
Walt didn't say a word. He just reached up, and switched off the monitor.|0.6
Then he turned back to the smiling woman at the desk, and handed her a laminated card.|0.5
He said, read it out loud.|0.7
And the thing that was wearing Ines looked down at the card, and began to read.|0.5
Rule one. The lights in the Deep Hall stay off after midnight.|0.9
Somewhere far below them, something knocked on the glass. Three times. Slow. Patient. Like someone who had all the time in the world.|0.9
Walt didn't look. He never looked.|0.7
Thirty years ago, he had gone down into that tank to clean the glass. Alone. After closing.|0.8
And only one of him had come back up.|1.5
"""
out = []
for ln in S.strip().splitlines():
    txt, p = ln.rsplit("|", 1); v = "narr"
    if p.startswith("g"): v = "guard"; p = p[1:]
    cap = txt
    if v == "guard": cap = "\u201c" + txt + "\u201d"
    out.append([txt.replace("Ines", "Inez"), cap, float(p), v])
json.dump(out, open("long1_lines.json", "w"), indent=0)
print(len(out), "lines", sum(len(o[0].split()) for o in out), "words")
