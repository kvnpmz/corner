return {
    lines={
        joined={
            at=3, pick=5, why="The name comes first and is heard clearly, and the empty second after it is cut to half.",
            direction="Reading it off the phone, flat, then a plain fact for his partner. No accusation yet.",
            reads={
                "Gooners Anonymous. Marv, your phone just joined their WiFi.",
                "Gooners Anonymous, Marv. Your phone just joined their WiFi.",
                "Gooners Anonymous. Marv your phone just joined their WiFi.",
                "Gooners Anonymous? Marv, your phone just joined their WiFi.",
                "Gooners Anonymous... Marv, your phone just joined their Wi-Fi.",
                {tag="joined-2",delivery="Gooners Anonymous. Marv your phone just joined their WiFi.",shorten={47,81}}
            }
        },
        anonymous={
            gap=9, pick=5, why="Well gives him a breath to lean on. It is the only reading in which the next word is never lost.",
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
        month={
            gap=11, pick=0, why="A short rest after the month makes it sound counted.",
            direction="Tired and exact. He has said this to himself every night.",
            reads={
                "We've sat here a month to see which agent goes in there.",
                "We've sat here a month, to see which agent goes in there.",
                "We have sat here a month to see which agent goes in there.",
                "We've sat here a month to see which agent, goes in there."
            }
        },
        luck={
            gap=7, pick=0, why="Light and interested, with nothing behind it.",
            direction="Sincere interest. He would like it to go well.",
            reads={"Any luck?","Any luck.","Any luck...?","\"Any luck?\""}
        },
        desert={
            gap=24, pick=4, why="The sentence is passed, then the lotion on its own. The beat between them is trimmed to half a second.",
            direction="He looks at the phone, looks at Marv, and still says whoever. Flat, official.",
            reads={
                "Whoever it is gets ninety days in the desert. No lotion.",
                "Whoever it is, gets ninety days in the desert. No lotion.",
                "Whoever it is gets ninety days in the desert... No lotion.",
                "Whoever it is gets ninety days in the desert, no lotion.",
                {tag="desert-0",delivery="Whoever it is gets ninety days in the desert. No lotion.",shorten={87,97}}
            }
        },
        poor={
            gap=9, pick=0, why="Quiet and meant. The others put a stop in the middle of 2 words.",
            direction="He means it. Quiet sympathy for a stranger.",
            reads={"Poor guy.","Poor guy...","Poor, guy.","\"Poor guy.\""}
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
        years={
            gap=24, pick=1, why="One dry sentence. The readings with a comma drag out the word years.",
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
            gap=9, pick=0, why="Falls at the end, so it sounds like he really wants to know.",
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
        hugs={
            gap=22, pick=4, why="Both facts are clear and equally flat. The rest between them is cut to half a second.",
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
            gap=20, pick=0, why="Kind and quick. A longer pause would make it a joke he is telling.",
            direction="Kindly explained, with a look at the hand.",
            reads={
                "That's just good manners.",
                "That's just, good manners.",
                "That is just good manners.",
                "That's just good manners..."
            }
        },
        director={
            gap=46, pick=0, why="No stop anywhere, so ready to give him a name stays in 1 piece.",
            direction="Into the handset. Low and heavy. He takes no pleasure in it.",
            reads={
                "Tell the Director I'm ready to give him a name.",
                "Tell the Director, I'm ready to give him a name.",
                "Tell the director I'm ready to give him a name.",
                "Tell the Director I'm ready. To give him a name."
            }
        },
        name={
            gap=24, pick=0, why="A plain question for a form. The weight stays on name.",
            direction="The last question on the form.",
            reads={
                "What name do you use in there?",
                "What name do you use, in there?",
                "What name do you use in there.",
                "What name... do you use in there?"
            }
        },
        rhyme={
            gap=20, pick=5, why="Heard word for word, and Gus lands flat. The wait before the last sentence is half a second.",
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
        }
    }
}
