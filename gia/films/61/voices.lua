return {
    lines={
        saw={
            pick=2, why="He gets the question out in one breath. No long wait for the name.",
            at=2, direction="He has just read the text. Is that really what it says?",
            reads={"Marv, you saw Bigfoot?","Marv. You saw Bigfoot?","Marv you saw Bigfoot?","Marv, you saw Bigfoot."}
        },
        using={
            gap=5, pick=0, why="Runs straight on. He sees nothing in it worth a pause.",
            direction="A plain account of a small inconvenience. That tree, not a tree.",
            reads={
                "I went behind that tree to goon. He was already using it.",
                "I went behind that tree to goon, he was already using it.",
                "I went behind that tree, to goon. He was already using it.",
                "I went behind that tree to goon... He was already using it."
            }
        },
        forwhat={
            gap=5, pick=0, why="The only one that rises like a real question.",
            direction="A real question. He regrets it as soon as it's out.",
            reads={"For what?","For what.","For, what?","For what...?"}
        },
        math={
            gap=5, pick=0, why="One patient breath. The split readings lose the thread.",
            direction="Patient. He is explaining something obvious about a neighbor.",
            reads={
                "He's the only one of his kind, Gus. Do the math.",
                "He's the only one of his kind, Gus. Do... the math.",
                "He's the only one of his kind. Gus. Do the math.",
                "He's the only one of his kind Gus. Do the math."
            }
        },
        real={
            pick=2, why="Low and flat. A denial he can say to himself.",
            gap=27, direction="His only defense against what he just pictured.",
            reads={"Bigfoot isn't real.","Bigfoot, isn't real.","Bigfoot isn't real..."}
        },
        wants={
            gap=5, pick=0, why="The lightest of the 4, no weight on wants.",
            direction="Himself. He respects the man for it.",
            reads={
                "That's what he wants you to think.",
                "That's what he wants you, to think.",
                "That's... what he wants you to think.",
                "That is what he wants you to think."
            }
        },
        map={
            pick=0, why="One unbroken question with room to hear me.",
            gap=7, direction="He looks down at the evidence. Why the map?",
            reads={"Why'd you send me a map?","Why'd you send me, a map?","Why'd you send me a map."}
        },
        warn={
            pick=2, why="The listener caught him twice, even in isolation. No break after you.",
            gap=5, direction="Just looking out for his partner.",
            reads={"So you wouldn't walk in on him.","So you, wouldn't walk in on him.","So you wouldn't walk in, on him."}
        },
        town={
            pick=4, why="The low reading keeps Wrong chat together. Only 8 quiet frames before he names the audience.",
            gap=8, direction="Gently breaking the news. Let whole town land.",
            reads={"Wrong chat, Marv. You sent it to the whole town.","Wrong chat Marv, you sent it to the whole town.","Wrong chat, Marv, you sent it to the whole town.","Wrong chat Marv. You sent it to the whole town.",
                {tag="town-1",delivery="Wrong chat Marv, you sent it to the whole town.",shorten={45,71}}
            }
        },
        away={
            pick=0, why="He has a little think after Good before he says the wrong thing.",
            gap=7, direction="He considers this an improvement.",
            reads={"Good. They'll stay away.","Good, they'll stay away.","Good... they'll stay away."}
        },
        sixty={
            gap=60, pick=0, why="No stop after years, so the picture keeps the attention.",
            direction="The most famous picture in the world, as evidence.",
            reads={
                "For sixty years this was the best look they got.",
                "For sixty years this was the best look, they got.",
                "For sixty years this was the best look they ever got.",
                "For sixty years, this was the best look they got."
            }
        },
        look={
            gap=8, pick=0, why="Recognition and verdict in one breath.",
            direction="Recognition. He has been that man.",
            reads={
                "I know that look. Somebody just walked in on him.",
                "I know that look, somebody just walked in on him.",
                "I know that look. Somebody, just walked in on him.",
                "I know that look... somebody just walked in on him."
            }
        },
        knocking={
            gap=24, pick=0, why="A question, and the clearest knocking.",
            direction="His last piece of evidence, already slipping.",
            reads={
                "And the knocking in the trees?",
                "And the knocking, in the trees?",
                "And the knocking in the trees.",
                "And the knocking people hear in the trees?"
            }
        },
        occupied={
            gap=4, pick=0, why="Occupied is whole and quick, like reading a sign.",
            direction="Plain. What a sign on a door would say. Occupied is whole and clear.",
            reads={
                "That means it's occupied.",
                "That means, it's occupied.",
                "That means it's, occupied.",
                "That means it is occupied."
            }
        },
        door={
            gap=15, pick=0, why="Level all the way to door.",
            direction="Looking at the road. He could be checking the weather.",
            reads={
                "They're all about to walk in on a man with no door.",
                "They're all about to walk in, on a man with no door.",
                "They're all about to walk in on a man, with no door.",
                "They are all about to walk in on a man with no door."
            }
        },
        alarm={
            pick=4, why="A short stop makes the second sentence official. The g comes through clearly.",
            gap=111, direction="An official correction for everyone down in the valley. Completely unashamed.",
            reads={
                "False alarm. Bigfoot was just me gooning.",
                "False alarm, Bigfoot was just me gooning.",
                "False alarm. Bigfoot was just me, gooning.",
                "False alarm... Bigfoot was just me gooning.",
                {tag="alarm-0",delivery="False alarm. Bigfoot was just me gooning.",shorten={30,40}},
                {tag="alarm-2",delivery="False alarm. Bigfoot was just me, gooning.",shorten={30,41}}
            }
        },
        question={
            gap=128, pick=0, why="Even and dry. The rest stop inside the 3 words.",
            direction="Faintly impressed. The whole road left without asking.",
            reads={"Not one question.","Not, one question.","Not one. Question.","Not a single question."}
        },
        ask={
            gap=4, pick=2, why="Lower and flatter than the one with a question mark.",
            direction="A fair point, offered kindly.",
            reads={"What would you ask?","What would, you ask?","What would you ask.","What would you even ask?"}
        },
        really={
            gap=17, pick=0, why="Low and level. He hardly wants to be asking.",
            direction="Quiet, now that nobody else can hear.",
            reads={"Did you really see him?","Did you really, see him?","Did you, really see him?","Did you really see him."}
        },
        rhyme={
            gap=15, pick=4, why="A beat after around lets the 2 rhymes answer each other. It is cut from a second to a quarter.",
            direction="Easy and unhurried, facing the valley. An old saying he is fond of. Around and sound both land.",
            reads={
                "If a man goons in the woods and no one's around, I didn't see a thing and he didn't make a sound.",
                "If a man goons in the woods and no one's around. I didn't see a thing, and he didn't make a sound.",
                "If a man goons in the woods, and no one's around, I didn't see a thing, and he didn't make a sound.",
                "If a man goons in the woods and no one's around... I didn't see a thing and he didn't make a sound.",
                {tag="rhyme-3",delivery="If a man goons in the woods and no one's around... I didn't see a thing and he didn't make a sound.",shorten={70,92}}
            }
        }
    }
}
