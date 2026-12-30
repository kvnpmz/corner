return {
    lines={
        tries={
            at=2, pick=0, why="Runs straight on, so the first sentence is over quickly. The others stop before his name.",
            direction="A tired inventory. The fourth time has stopped being news.",
            reads={
                "You've tried to kill me four times today, Marv.",
                "You've tried to kill me four times today. Marv.",
                "You've tried to kill me, four times today, Marv.",
                "You've tried to kill me four times today Marv."
            }
        },
        russians={
            gap=5, pick=0, why="Dry and unbroken. The split readings leave a second of nothing in the middle.",
            direction="A diagnosis he is completely sure of. Flat, no alarm.",
            reads={
                "The Russians brainwashed you.",
                "The Russians, brainwashed you.",
                "The Russians brainwashed you!",
                "The Russians. Brainwashed you."
            }
        },
        when={
            gap=7, pick=5, why="The clearest when of all, followed by a real beat. The long pause is cut to half a second.",
            direction="Honest and unbothered. A beat after when, then a plain account of his day.",
            reads={
                "When? All I did today was goon.",
                "When? ... All I did today was goon.",
                "When... All I did today was goon.",
                "Hm. When? All I did today was goon.",
                "When? All I did today, was goon.",
                {tag="when-1",delivery="When? ... All I did today was goon.",shorten={20,43}}
            }
        },
        lastwords={
            gap=26, pick=0, why="A light, friendly question, exactly as he asks about the lotion 5 seconds later. The flat one sounds serious.",
            direction="Himself. Polite small talk, the way he'd ask how Gus takes his coffee.",
            reads={
                "Any last words?",
                "Any last words.",
                "\"Any last words?\"",
                "Any last words...?",
                "Any, last words?"
            }
        },
        cure={
            gap=14, pick=0, why="Low and routine.",
            direction="Routine. The fifth dose of the day.",
            reads={"Lotion.","Lotion...","\"Lotion.\"","Lotion","Lotion, Marv."}
        },
        where={
            gap=11, pick=1, why="Calm and a little sleepy, with the word whole at the end.",
            direction="Himself. The way he'd ask the time.",
            reads={"Where?","Where.","Where...?","\"Where?\""}
        },
        five={
            gap=56, pick=0, why="Flat count, clear enough to stand alone.",
            direction="Keeping count, nothing more.",
            reads={"Five.","\"Five.\"","Five...","Number five."}
        },
        figure={
            gap=10, pick=0, why="Light and curious, with every word in place.",
            direction="Idle curiosity.",
            reads={
                "How'd you figure out lotion?",
                "How'd you figure out, lotion?",
                "How'd you figure out lotion.",
                "So how'd you figure out lotion?"
            }
        },
        please={
            gap=6, pick=0, why="Says please without leaning on it.",
            direction="A dry fact. He doesn't know it's funny.",
            reads={"I tried please first.","I tried, please, first.","I tried \"please\" first.","I tried please, first."}
        },
        word={
            gap=14, pick=0, why="One low, even sentence. The others stop dead after word.",
            direction="Close and low, in case anybody hears.",
            reads={"There's a word that sets you off.","There's a word... that sets you off.","There's a word, that sets you off."}
        },
        nottelling={
            gap=5, pick=0, why="Straight through and final. The split reading stops dead after you.",
            direction="Same low voice. That part is final.",
            reads={
                "I'm not telling you what it is.",
                "I'm not telling you, what it is.",
                "I'm not telling you what it is...",
                "\"I'm not telling you what it is.\""
            }
        },
        promise={
            gap=14, pick=5, why="A solemn stop after his name, then the clearest goon of the 6. The long pause is cut to half a second.",
            direction="A plain, solemn promise, already broken by the end of it.",
            reads={
                "You have my word, Gus. I'll never say goon.",
                "You have my word. Gus. I'll never say goon.",
                "You have my word, gus. I'll never say goon.",
                "You have my word Gus. I'll never say goon.",
                "You have my word, Gus... I'll never say goon.",
                {tag="promise-4",delivery="You have my word, Gus... I'll never say goon.",shorten={41,70}}
            }
        },
        bless={
            gap=14, pick=3, why="The shortest and most offhand of the 4, like bless you.",
            direction="Quick and automatic, like bless you.",
            reads={"Lotion.","Lotion!","Lotion...","\"Lotion.\""}
        },
        mind={
            gap=26, pick=0, why="Warm and short.",
            direction="Warm, a little impressed.",
            reads={"You read my mind.","You read, my mind.","You read my mind..."}
        },
        call={
            gap=8, pick=0, why="Quick and reasonable.",
            direction="Reasonable. He wants to get this right.",
            reads={"So what do I call it?","So, what do I call it?","So what do I call it."}
        },
        jogging={
            gap=5, pick=0, why="Straight out, without a pause that would explain the joke.",
            direction="First thing that comes to mind.",
            reads={"Call it jogging.","Call it, jogging.","Call it \"jogging\"."}
        },
        twice={
            gap=5, pick=0, why="Proud of the number, no stop before breakfast.",
            direction="Trying it out. Proud of the number.",
            reads={"I jogged twice before breakfast.","I jogged twice, before breakfast.","I jogged twice. Before breakfast."}
        },
        car={
            gap=14, pick=0, why="Same easy tone as the line before.",
            direction="Still trying it out. Nothing to hide.",
            reads={"I jogged in your car.","I jogged, in your car.","I jogged in your car..."}
        },
        gooned={
            gap=20, pick=4, why="He stops after you, so we hear him work it out. The stop is cut to a third of a second.",
            direction="Quiet. He has worked it out and wishes he hadn't.",
            reads={"You gooned in my car?","You gooned... in my car?","You gooned in my car.","You, gooned in my car?",
                {tag="gooned-3",delivery="You, gooned in my car?",shorten={24,36}}}
        },
        empty={
            gap=58, pick=1, why="The most tired and drawn out of the 4.",
            direction="Eyes shut. Resigned.",
            reads={"Lotion.","Lotion...","Lotion?","\"Lotion.\""}
        },
        glovebox={
            gap=12, pick=2, why="The one with a whole glove. The first 2 come back as love box.",
            direction="Helpful. Himself, and that is the slip.",
            reads={
                "Glove box.",
                "Glovebox.",
                "Glove box...",
                "\"Glove box.\"",
                "Glove, box."
            }
        },
        lab={
            gap=116, pick=0, why="Dry, with clean in one piece.",
            direction="Reading it off the phone. He doesn't like it.",
            reads={"Lab says you're clean.","Lab says, you're clean.","The lab says you're clean."}
        },
        faked={
            gap=8, pick=0, why="One flat breath with every word there. The others break after faked.",
            direction="Flat. He has the answer in his hand and still has to ask.",
            reads={
                "You faked it for lotion?",
                "You faked it, for lotion?",
                "You faked it for lotion.",
                "You... faked it for lotion?",
                "You faked it. For lotion?"
            }
        },
        asked={
            gap=20, pick=4, why="2 plain statements, with nicely and no both clear. The quicker ones rush them.",
            direction="Reasonable. He did try it the other way first.",
            reads={
                "I asked nicely. You said no.",
                "I asked nicely, you said no.",
                "I asked nicely... you said no.",
                "I asked nicely. You said, no.",
                "I asked, nicely. You said no."
            }
        },
        rhyme={
            gap=14, pick=6, why="A beat after afternoon lets the 2 lines rhyme, and goon is held. The pause is cut to a third of a second.",
            direction="Easy and unhurried, a man admiring his own work. Goon lands low and whole.",
            reads={
                "I taught you a trick in one afternoon. You fetch me lotion when I say goon.",
                "I taught you a trick, in one afternoon. You fetch me lotion, when I say goon.",
                "I taught you a trick in one afternoon, you fetch me lotion when I say goon.",
                "I taught you a trick in one afternoon. You fetch me lotion, when I say goon.",
                "I taught you a trick in one afternoon... You fetch me lotion when I say goon.",
                "I taught you a trick in one afternoon. You fetch me lotion when I say, goon.",
                {tag="rhyme-4",delivery="I taught you a trick in one afternoon... You fetch me lotion when I say goon.",shorten={57,70}}
            }
        }
    }
}
