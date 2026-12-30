return {
    voices={K="Delia"},
    lines={
        xray={
            pick=0, why="The driest of the 4. He asks a man, not a room.",
            at=3, direction="Bent down to the rubber flaps. A tired, practical question.",
            reads={
                "Marv are you gooning in the X-ray machine?",
                "Marv, are you gooning in the X-ray machine?",
                "Marv are you gooning in the X-ray machine.",
                "Marv are you gooning, in the X-ray machine?"
            }
        },
        front={
            pick=1, why="The small stop before Gus makes it an answer, and he sounds a little shocked.",
            gap=6, direction="Himself. A little shocked that Gus would ask.",
            reads={
                "Not in front of my girlfriend, Gus.",
                "Not in front of my girlfriend. Gus.",
                "Not, in front of my girlfriend, Gus.",
                "Not in front of my girlfriend Gus."
            }
        },
        doll={
            pick=3, why="An even observation with no push on doll.",
            gap=12, direction="A plain observation. No judgment in it.",
            reads={
                "Your girlfriend's a blow-up doll.",
                "Your girlfriend's a blow up doll.",
                "Your girlfriend's, a blow-up doll.",
                "Your girlfriend's a blow-up doll..."
            }
        },
        secret={
            pick=0, why="I goon is 2 clear words and the tone is private.",
            gap=7, direction="Lower, over her covered ear. The secret is that he goons.",
            reads={
                "She doesn't know I goon.",
                "She doesn't know, I goon.",
                "She doesn't know I goon...",
                "\"She doesn't know I goon.\""
            }
        },
        spy={
            pick=0, why="Quick and flat with no pause in the wrong place.",
            gap=10, direction="Getting to work. Flat and quick.",
            reads={
                "There's a spy boarding our flight with the launch codes.",
                "There's a spy boarding our flight, with the launch codes.",
                "There's a spy, boarding our flight with the launch codes.",
                "There's a spy boarding our flight with the launch codes..."
            }
        },
        disguise={
            pick=0, why="One more fact. The others make a show of master.",
            gap=4, direction="One more fact.",
            reads={"A master of disguise.","\"A master of disguise.\"","A master of disguise...","A master, of disguise."}
        },
        letgo={
            pick=0, why="Even and unforced.",
            gap=6, direction="An instruction, not an argument.",
            reads={"Let go of her hand.","Let go, of her hand.","Let go of her hand...","\"Let go of her hand.\""}
        },
        nervous={
            pick=3, why="Said alone, warm and casual. It is clear that he talks about her.",
            gap=7, direction="Explaining her to a stranger, kindly.",
            reads={"Gail's a nervous flyer.","Gail's a nervous flier.","Gail's... a nervous flyer.","\"Gail's a nervous flyer.\""}
        },
        told={
            pick=0, why="Calm and settled. The ending is clean.",
            gap=4, direction="That settles it.",
            reads={"I told her I wouldn't.","I told her, I wouldn't.","I told her I wouldn't...","\"I told her I wouldn't.\""}
        },
        hold={
            pick=0, why="Bored and natural, all in 1 breath.",
            gap=12, direction="Reading a rule off the inside of her head. She doesn't look up.",
            reads={
                "Inflatables go in the hold, sir.",
                "Inflatables go in the hold sir.",
                "Inflatables, go in the hold, sir.",
                {tag="hold-b",delivery="Inflatables go in the hold, sir."}
            }
        },
        seats={
            pick=2, why="It rises like a real question.",
            gap=6, direction="A fair question from a man making plans.",
            reads={"Any seats down there?","Any seats down there.","Any seats, down there?","\"Any seats down there?\""}
        },
        nosir={
            pick=3, why="Flat, with a proper stop before sir.",
            gap=4, direction="The next rule.",
            reads={"No, sir.","No sir.","No, sir...","\"No, sir.\""}
        },
        stand={
            pick=0, why="Settled. No sacrifice in it.",
            gap=7, direction="Settled. No sacrifice in it.",
            reads={"I'll stand.","I'll stand...","\"I'll stand.\"","I'll, stand."}
        },
        real={
            pick=3, why="Direct and natural. The voice he would use to give his name.",
            gap=28, direction="The voice he'd use to give his name.",
            reads={
                "Ma'am that's a real person.",
                "Ma'am, that's a real person.",
                "Ma'am that's, a real person.",
                "Ma'am that's a real person..."
            }
        },
        aisle={
            pick=1, why="Sincere, then brisk. Ma'am is clearly ma'am.",
            gap=30, direction="Sincere about the mistake, then straight back to work.",
            reads={
                "Sorry, ma'am. Window or aisle?",
                "Sorry ma'am. Window or aisle?",
                "Sorry, ma'am... Window or aisle?",
                "Sorry, ma'am. Window, or aisle?",
                {tag="aisle-b",delivery="Sorry, ma'am. Window or aisle?"}
            }
        },
        bones={
            pick=4, why="The name stands alone and the question stays dry. Shorter pause.",
            gap=40, direction="He has seen a lot today. This is a new one.",
            reads={
                "Marv why does Gail have bones?",
                "Marv, why does Gail have bones?",
                "Marv why does Gail, have bones?",
                "Marv why does Gail have bones.",
                {tag="bones-1",delivery="Marv, why does Gail have bones?",shorten={27,41}}
            }
        },
        weight={
            pick=0, why="Natural stop between the sentences, and polite.",
            gap=9, direction="Low, over her covered ear. A gentleman doesn't mention it.",
            reads={
                "I noticed the weight. I wasn't gonna say anything.",
                "I noticed the weight... I wasn't gonna say anything.",
                "I noticed, the weight. I wasn't gonna say anything.",
                "I noticed the weight, I wasn't gonna say anything."
            }
        },
        time={
            pick=0, why="Gentle with no pause in the wrong place.",
            gap=12, direction="Gentle for Gus. He knows exactly what he's doing.",
            reads={"It's time you told her.","It's time, you told her.","It's time you told her...","\"It's time you told her.\""}
        },
        goon={
            pick=3, why="I goon is 2 clear words, said like the time of day.",
            gap=14, direction="The way he'd tell her the time.",
            reads={"Gail. I goon.","Gail, I goon.","Gail... I goon.","Gail. I, goon."}
        },
        well={
            pick=3, why="Mildly pleased.",
            gap=45, direction="Mildly pleased with how that went.",
            reads={"She's taking it well.","She's taking it, well.","She's taking it well...","\"She's taking it well.\""}
        },
        which={
            pick=0, why="Quiet and exact.",
            gap=7, direction="Quiet and exact.",
            reads={"Tell her which hand.","Tell her, which hand.","Tell her which hand...","\"Tell her which hand.\""}
        },
        thisone={
            pick=2, why="Relaxed and helpful, and short.",
            gap=13, direction="Helpful. He holds it up for her.",
            reads={"This one.","This one...","\"This one.\"","This, one."}
        },
        dont={
            pick=0, why="Calm in the middle of a fight.",
            gap=78, direction="Calm. He is getting the cuffs out.",
            reads={"Don't let go.","\"Don't let go.\"","Don't, let go.","Don't let go..."}
        },
        wouldnt={
            pick=0, why="The same reading as before, so the words and the tone match.",
            gap=5, direction="Word for word what he said before, and in the same tone.",
            reads={"I told her I wouldn't.","I told her, I wouldn't.","I told her I wouldn't...","\"I told her I wouldn't.\""}
        },
        lost={
            pick=3, why="Warm. He means it.",
            gap=60, direction="Warm. He means it as a compliment.",
            reads={"You've lost weight.","You've lost, weight.","You've lost weight...","\"You've lost weight.\""}
        },
        rhyme={
            pick=5, why="Land and hand get the same weight, and it is the calmest. Shorter pause.",
            gap=22, direction="Low and unhurried, one hand on the wheel. Land and hand get the same weight.",
            reads={
                "Spies hold secrets, kings hold land. It takes a real woman to hold this hand.",
                "Spies hold secrets. Kings hold land. It takes a real woman to hold this hand.",
                "Spies hold secrets, kings hold land... It takes a real woman to hold this hand.",
                "Spies hold secrets, kings hold land. It takes a real woman, to hold this hand.",
                "Spies hold secrets, kings hold land, it takes a real woman to hold this hand.",
                {tag="rhyme-3",delivery="Spies hold secrets, kings hold land. It takes a real woman, to hold this hand.",shorten={70,84}}
            }
        }
    }
}
