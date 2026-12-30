return {
    lines={
        tries={
            at=3, pick=0, why="Runs straight on, so the first sentence is over quickly. The others stop before his name.",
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
        goodbye={
            gap=30, pick=11, why="Lower, slower and flatter than Marv, and it ends on a hard d. The others sound like comrades.",
            direction="Somebody else. Cold, slow and level.",
            reads={
                "Goodbye, comrade.",
                "Goodbye. Comrade.",
                "Goodbye... comrade.",
                {tag="goodbye-0",delivery="Goodbye, comrade.",repair="cold"},
                {tag="goodbye-0",delivery="Goodbye, comrade.",repair="colder"},
                {tag="goodbye-1",delivery="Goodbye. Comrade.",repair="cold"},
                {tag="goodbye-2",delivery="Goodbye... comrade.",repair="cold"},
                {tag="goodbye-2",delivery="Goodbye... comrade.",repair="colder"},
                "Goodbye comrade.",
                "Goodbye, comraid.",
                {tag="goodbye-8",delivery="Goodbye comrade.",repair="colder"},
                {tag="goodbye-9",delivery="Goodbye, comraid.",repair="colder"}
            }
        },
        cure={
            gap=5, pick=0, why="Low and routine.",
            direction="Routine. The fifth dose of the day.",
            reads={"Lotion.","Lotion...","\"Lotion.\"","Lotion","Lotion, Marv."}
        },
        where={
            gap=10, pick=1, why="Calm and a little sleepy, with the word whole at the end. Nothing left of the man who said goodbye.",
            direction="Himself again. The way he'd ask the time.",
            reads={"Where?","Where.","Where...?","\"Where?\""}
        },
        five={
            gap=56, pick=0, why="Flat count, clear enough to stand alone.",
            direction="Keeping count, nothing more.",
            reads={"Five.","\"Five.\"","Five...","Number five."}
        },
        figure={
            gap=12, pick=0, why="Light and curious, with every word in place.",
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
        belgium={
            gap=5, pick=0, why="Belgium comes through whole at the end.",
            direction="Same low voice. An old grievance.",
            reads={"It's why we're banned from Belgium.","It's why we're banned. From Belgium.","It's why we're banned from Belgium!"}
        },
        promise={
            gap=8, pick=0, why="Solemn, with goon whole at the end.",
            direction="A solemn promise, already broken by the end of it.",
            reads={
                "Oh. You have my word, Gus. I'll never say goon.",
                "Oh. You have my word. Gus. I'll never say goon.",
                "Oh. You have my word, gus. I'll never say goon.",
                "Oh... you have my word, Gus. I'll never say goon."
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
            gap=12, pick=10, why="The same treatment as goodbye, with both words clear.",
            direction="The same cold, level voice as goodbye.",
            reads={
                "Glove box, comrade.",
                "Glove box. Comrade.",
                "Glove box... comrade.",
                {tag="glovebox-0",delivery="Glove box, comrade.",repair="cold"},
                {tag="glovebox-0",delivery="Glove box, comrade.",repair="colder"},
                {tag="glovebox-1",delivery="Glove box. Comrade.",repair="cold"},
                {tag="glovebox-2",delivery="Glove box... comrade.",repair="cold"},
                {tag="glovebox-2",delivery="Glove box... comrade.",repair="colder"},
                "Glove box comrade.",
                "Glove box, comraid.",
                {tag="glovebox-8",delivery="Glove box comrade.",repair="colder"},
                {tag="glovebox-9",delivery="Glove box, comraid.",repair="colder"}
            }
        },
        lab={
            gap=128, pick=0, why="Dry, with clean in one piece.",
            direction="Reading it off the phone. He doesn't like it.",
            reads={"Lab says you're clean.","Lab says, you're clean.","The lab says you're clean."}
        },
        nobody={
            gap=5, pick=0, why="Steady. The split reading loses the thread.",
            direction="Slower. Four bottles are on his mind.",
            reads={"Nobody got brainwashed.","Nobody, got brainwashed.","Nobody got brainwashed..."}
        },
        wouldnt={
            gap=15, pick=0, why="Mild, with nobody clear.",
            direction="Mild. A small correction.",
            reads={"I wouldn't say nobody.","I wouldn't say, nobody.","I wouldn't say \"nobody\"."}
        },
        rhyme={
            gap=12, pick=5, why="Easy and regular, with goon low and whole. The stop between the 2 sentences is cut to half a second.",
            direction="Easy and unhurried, a man admiring his own work. Goon lands low and whole.",
            reads={
                "A dog learns a bell and a bird learns a tune. It took you four bottles to learn the word goon.",
                "A dog learns a bell, and a bird learns a tune. It took you four bottles to learn the word goon.",
                "A dog learns a bell and a bird learns a tune. It took you four bottles, to learn the word goon.",
                "A dog learns a bell and a bird learns a tune... It took you four bottles to learn the word, goon.",
                "A dog learns a bell. And a bird learns a tune. It took you four bottles to learn the word goon.",
                {tag="rhyme-0",delivery="A dog learns a bell and a bird learns a tune. It took you four bottles to learn the word goon.",shorten={74,92}}
            }
        }
    }
}
