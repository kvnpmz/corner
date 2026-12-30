return {
    lines={
        mail={
            pick=4, why="The clearer second reading, with a short beat after Anonymous before he mentions the mail.",
            at=2, direction="A complaint made in the strictest confidence. Let six land.",
            reads={
                "Gooners Anonymous mailed the Director my six year award.",
                "Gooners Anonymous, mailed the director my six-year award.",
                "Gooners Anonymous mailed the director my six-year award.",
                "Gooners Anonymous mailed the Director... my six year award.",
                {tag="mail-1",delivery="Gooners Anonymous, mailed the director my six-year award.",shorten={44,55}}
            }
        },
        congrats={
            pick=0, why="Gus gets a clear beat with no awkward stop before the name.",
            gap=8, direction="Ordinary courtesy. As if the achievement were his.",
            reads={"Congratulations, Gus.","Congratulations Gus.","Congratulations. Gus."}
        },
        never={
            pick=0, why="Straight through in a low voice. He is correcting a fact.",
            gap=9, direction="Flat contradicting fact. He knows who he is.",
            reads={"I've never been in there.","I've never been in there!","I've never, been in there."}
        },
        signed={
            pick=2, why="The low final name is more resigned than the pitch jump in the first take.",
            gap=8, direction="Someone has used him. Lean on my.",
            reads={"Somebody signed up under my name.","Somebody signed up, under my name.","Somebody signed up under my name..."}
        },
        anonymous={
            gap=6, pick=5, why="Well gives him a breath to lean on. It is the only reading in which the next word is never lost.",
            direction="A mild complaint about somebody else's manners. He is not caught.",
            reads={
                "It's supposed to be anonymous, Gus.",
                "It is supposed to be anonymous, Gus.",
                "It's supposed to be anonymous. Gus.",
                "It's... supposed to be anonymous, Gus.",
                "It's supposed to be anonymous Gus.",
                "Well, it's supposed to be anonymous, Gus.",
                "\"It's supposed to be anonymous, Gus.\"",
                "It's supposed to be, anonymous, Gus."
            }
        },
        form={
            pick=3, why="The first take keeps form distinct. About 12 frames leave No picture on its own without losing him.",
            gap=8, direction="All the evidence the Director had. Stop before the missing piece.",
            reads={
                "All he got was the name off the form. No picture.",
                "All he got was the name off the form... No picture.",
                "All he got was the name off the form, no picture.",
                {tag="form-0",delivery="All he got was the name off the form. No picture.",shorten={74,102}}
            }
        },
        hugs={
            gap=9, pick=4, why="Both facts are clear and equally flat. The rest between them is cut to half a second.",
            direction="A small complaint he has been carrying around. He doesn't see why it matters.",
            reads={
                "Everybody at work keeps hugging me. Nobody will shake my hand.",
                "Everybody at work keeps hugging me... Nobody will shake my hand.",
                "Everybody at work, keeps hugging me. Nobody will shake my hand.",
                "Everybody at work keeps hugging me. And nobody will shake my hand.",
                {tag="hugs-0",delivery="Everybody at work keeps hugging me. Nobody will shake my hand.",shorten={69,83}}
            }
        },
        manners={
            gap=15, pick=0, why="Kind and quick. A longer pause would make it a joke he is telling.",
            direction="Kindly explained, with a look at the hand.",
            reads={
                "That's just good manners.",
                "That's just, good manners.",
                "That is just good manners.",
                "That's just good manners..."
            }
        },
        tonight={
            pick=0, why="Runs through in one breath to picture. No second pause at the door.",
            gap=10, direction="A quiet decision, looking at the door.",
            reads={"Tonight I'm getting a picture.","Tonight, I'm getting a picture.","Tonight... I'm getting a picture."}
        },
        lamp={
            gap=80, pick=0, why="Runs straight through to his name with the weight on last.",
            direction="Still looking through the binoculars. An item for the report.",
            reads={
                "That was the last streetlight, Marv.",
                "That was the last street light, Marv.",
                "That was the last streetlight. Marv.",
                "That was the last streetlight Marv."
            }
        },
        gentleman={
            gap=10, pick=0, why="Even and unhurried, like a rule he grew up with.",
            direction="A principle, calmly stated to his own window.",
            reads={
                "A gentleman looks the other way.",
                "A gentleman, looks the other way.",
                "A gentleman... looks the other way.",
                "\"A gentleman looks the other way.\""
            }
        },
        joined={
            pick=2, why="Marv is clear and the rest comes straight after it. No false break.",
            gap=23, direction="A dry identification of the owner. Make Marv unmistakable.",
            reads={
                "Marv, your phone just joined their WiFi.",
                "Marv. Your phone just joined their Wi-Fi.",
                "Marv your phone just joined their WiFi.",
                "Marv, your phone just joined their Wi-Fi."
            }
        },
        years={
            gap=25, pick=1, why="One dry sentence. The readings with a comma drag out the word years.",
            direction="Reading the phone again. Dry arithmetic.",
            reads={
                "Six years, and you haven't quit.",
                "Six years and you haven't quit.",
                "Six years. And you haven't quit.",
                "Six years... and you haven't quit.",
                {tag="years-0",delivery="Six years, and you haven't quit.",shorten={42,60}}
            }
        },
        quit={
            gap=9, pick=10, why="The only one with a natural pause and the whole of the word after. Most of the others lose its last syllable.",
            direction="Correcting the record. Then the small print, just as calm.",
            reads={
                "I quit every night, Gus. Right after.",
                "I quit every night Gus. Right after.",
                "I quit every night, Gus... Right after.",
                "I quit every night, Gus, right after.",
                {tag="quit-0",delivery="I quit every night, Gus. Right after.",shorten={43,67}},
                {tag="quit-2",delivery="I quit every night, Gus... Right after.",shorten={45,67}},
                "I quit every night, Gus. Right after...",
                "I quit every night, Gus. Right... after.",
                "I quit every night, Gus. Right after,",
                "\"I quit every night, Gus. Right after.\"",
                "I quit every night, Gus... right after...",
                "I quit every night, Gus. Right after",
                "I quit, every night, Gus. Right after."
            }
        },
        why={
            gap=12, pick=0, why="Falls at the end, so it sounds like he really wants to know.",
            direction="A real question.",
            reads={"Then why go?","Then, why go?","Then why go.","So... then why go?"}
        },
        claps={
            gap=9, pick=0, why="Steady all the way to claps, which has to be heard for the ending.",
            direction="Simple and content, the way another man describes his bowling team.",
            reads={
                "I say I'm a gooner, and everybody claps.",
                "I say I'm a gooner and everybody claps.",
                "I say I'm a gooner. And everybody claps.",
                "I say, I'm a gooner, and everybody claps."
            }
        },
        name={
            pick=0, why="The whole question in one breath, with a lift at the end. The middle read stalls before did.",
            gap=42, direction="Asking a question he knows the answer to.",
            reads={
                "What name did you put on the form?",
                "What name, did you put on the form?",
                "What name did you put on the form."
            }
        },
        rhyme={
            gap=14, pick=5, why="Heard word for word, and Gus lands flat. The wait before the last sentence is half a second.",
            direction="A code of conduct, recited while his hands are busy. Gus lands flat and final.",
            reads={
                "A gentleman goons without any fuss. Out here I'm Marv. In there I'm Gus.",
                "A gentleman goons without any fuss. Out here, I'm Marv. In there, I'm Gus.",
                "A gentleman, goons without any fuss. Out here I'm Marv. In there I'm Gus.",
                "A gentleman goons, without any fuss. Out here I'm Marv. In there I'm Gus.",
                "A gentleman goons without any fuss. Out here I'm Marv... In there I'm Gus.",
                {tag="rhyme-4",delivery="A gentleman goons without any fuss. Out here I'm Marv... In there I'm Gus.",shorten={76,90}},
                {tag="rhyme-1",delivery="A gentleman goons without any fuss. Out here, I'm Marv. In there, I'm Gus.",shorten={72,89}}
            }
        },
    }
}
