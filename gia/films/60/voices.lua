return {
    voices={B="Azgorath"},
    lines={
        wanted={
            at=2, pick=0, why="Runs straight through to weapon. The others stop on the way.",
            direction="A plain briefing to a friend who is lying down. No alarm. Goon chair is what the thing is called.",
            reads={
                "The world's most wanted arms dealer thinks your goon chair is a weapon.",
                "The world's most wanted arms dealer, thinks your goon chair is a weapon.",
                "The world's most wanted arms dealer thinks your goon chair is a weapon...",
                "The world's most wanted arms dealer thinks your, goon chair, is a weapon."
            }
        },
        hands={
            gap=5, pick=2, why="The flattest and sleepiest of the 4, with no wink before it is.",
            direction="A plain safety fact about his chair. Eyes half shut.",
            reads={"In the wrong hands, it is.","In the wrong hands... it is.","In the wrong hands it is.","In the wrong hands. It is."}
        },
        tracker={
            gap=12, pick=0, why="Quick and dry, one breath.",
            direction="Quiet housekeeping while his hand is busy.",
            reads={"I put a tracker in it.","I put a tracker, in it.","I put a tracker in it...","I put a tracker in it, Marv."}
        },
        dead={
            gap=5, pick=4, why="Read 0 with its pause cut short. A small dry beat before we're dead, and no drama.",
            direction="Flat arithmetic. He is watching the street.",
            reads={
                "If he finds out what you do in it, we're dead.",
                "If he finds out what you do in it... we're dead.",
                "If he finds out what you do in it we're dead.",
                "If he finds out, what you do in it, we're dead.",
                {tag="dead-0",delivery="If he finds out what you do in it, we're dead.",shorten={58,67}}
            }
        },
        solie={
            gap=5, pick=0, why="Short, both words whole.",
            direction="An instruction. Short.",
            reads={"So lie.","So, lie.","So lie...","\"So lie.\""}
        },
        mychair={
            gap=6, pick=0, why="Quick and honestly puzzled.",
            direction="Honestly puzzled that anybody would ask that of him. Not loud.",
            reads={"About my chair?","About, my chair?","About my chair...?","\"About my chair?\""}
        },
        barbara={
            gap=62, pick=2, why="The warmest and clearest Barbara, and he isn't in a hurry.",
            direction="Polite. He has checked, and he is satisfied.",
            reads={"You must be Barbara.","You must be, Barbara.","You must be Barbara...","\"You must be Barbara.\""}
        },
        cleaned={
            gap=30, pick=1, why="Even, low and dry, with no pause in it.",
            direction="A professional inspecting a weapon. Very low, slow and dry. Never raises his voice.",
            reads={"When was it last cleaned?","When was it last cleaned.","When was it last cleaned...?","When was it... last cleaned?"}
        },
        finish={
            gap=5, pick=0, why="Plain, with finish whole.",
            direction="A proud owner. The plain truth about the leather.",
            reads={"That's the original finish.","That's the original finish...","That's, the original finish.","That is the original finish."}
        },
        eyes={
            gap=11, pick=0, why="Reads like a label.",
            direction="Reads out a safety label.",
            reads={"Don't touch your eyes.","Don't touch, your eyes.","Don't touch your eyes...","Do not touch your eyes."}
        },
        bottle={
            gap=27, pick=0, why="Low and careful, every word there.",
            direction="Bent over something he takes for a chemical agent. Careful.",
            reads={"What's in the bottle?","What's in the bottle.","What's in the bottle...?","What's in, the bottle?"}
        },
        lotion={
            gap=4, pick=2, why="The shortest and plainest.",
            direction="The plain answer.",
            reads={"Lotion.","Lotion...","\"Lotion.\"","It's lotion."}
        },
        onhands={
            gap=3, pick=0, why="The same label voice, straight through.",
            direction="The same safety label, a little quicker.",
            reads={"Don't get it on your hands.","Don't get it, on your hands.","Don't get it on your hands...","Do not get it on your hands."}
        },
        goes={
            gap=4, pick=0, why="Light and helpful.",
            direction="Helpful. A small correction.",
            reads={"That's where it goes.","That's, where it goes.","That's where it goes...","That is where it goes."}
        },
        million={
            gap=32, pick=1, why="Low and level with a firm finish.",
            direction="An offer, already decided.",
            reads={"One million dollars.","One million dollars...","\"One million dollars.\"","One million, dollars."}
        },
        showme={
            gap=17, pick=1, why="No hole after first.",
            direction="Calm and final. He isn't asking.",
            reads={"But first, show me how you use it.","But first show me how you use it.","But first, show me how you use it...","But first. Show me how you use it."}
        },
        righthere={
            gap=4, pick=0, why="Quick and practical.",
            direction="A practical question. He would.",
            reads={"Right here?","Right, here?","\"Right here?\"","Right here...?"}
        },
        no={
            gap=0, pick=1, why="The shortest no, right on top of the question.",
            direction="Right on top of it. Short and flat.",
            reads={"No.","No!","\"No.\"","No..."}
        },
        happens={
            gap=235, pick=3, why="The slowest and softest. The others have a playful lilt.",
            direction="Kind, man to man, without a smile. The way you'd tell a friend not to worry about a spilled drink.",
            reads={"It happens, Barbara.","It happens... Barbara.","It happens Barbara.","It happens. Barbara."}
        },
        deliver={
            gap=52, pick=1, why="The softest, almost sheepish. The others rise more pointedly.",
            direction="Lower still, so the street can't hear.",
            reads={"Do you deliver?","Do you deliver.","Do you deliver...?","Do you... deliver?"}
        },
        month={
            gap=50, pick=0, why="Flat and unbroken.",
            direction="A flat field report.",
            reads={"The tracker hasn't moved in a month.","The tracker, hasn't moved in a month.","The tracker hasn't moved, in a month.","The tracker hasn't moved in a month..."}
        },
        neither={
            gap=4, pick=0, why="Dry and quietly respectful. The quicker one lifts at the end.",
            direction="Quiet respect.",
            reads={"Neither has he.","Neither, has he.","Neither has he...","\"Neither has he.\""}
        },
        give={
            gap=44, pick=1, why="Relaxed and evenly deadpan with every word clear.",
            direction="Flat and easy, an old saying his grandfather used to say.",
            reads={
                "Give a man a gun and he'll fight for a day.",
                "Give a man a gun, and he'll fight for a day.",
                "Give a man a gun... and he'll fight for a day.",
                "Give a man a gun, he'll fight for a day."
            }
        },
        teach={
            gap=8, pick=1, why="Goon is clear and nothing is played as a punchline.",
            direction="The other half of the old saying. Goon is whole and nothing leans on it.",
            reads={
                "Teach a man to goon and he'll give his guns away.",
                "Teach a man to goon, and he'll give his guns away.",
                "Teach a man to goon... and he'll give his guns away.",
                "Teach a man to goon and he'll give, his guns away.",
                "Teach a man to goon, he'll give his guns away."
            }
        }
    }
}
