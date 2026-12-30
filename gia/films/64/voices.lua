return {
    lines={
        bed={
            at=1, pick=0, why="Lowest question with the name clear and no stop before the bed.",
            direction="The bed is the part that bothers him.",
            reads={
                "Why's Hank over your bed?",
                "Why is Hank over your bed?",
                "Why's Hank, over your bed?",
                "Why's Hank over your bed."
            }
        },
        prison={
            gap=3, pick=1, why="Pause after prison keeps the name separate from goon.",
            direction="He says it the way you'd say your brother made captain. Goon is a plain verb.",
            reads={
                "Hank broke out of prison to goon, Gus.",
                "Hank broke out of prison, to goon, Gus.",
                "Hank broke out of prison to goon. Gus.",
                "Hank broke out of prison to, goon, Gus."
            }
        },
        jury={
            gap=3, pick=0, why="Clean you at the start and no hesitation about duty.",
            direction="Mild disappointment in a grown man.",
            reads={
                "You couldn't get out of jury duty.",
                "You, couldn't get out of jury duty.",
                "You could not get out of jury duty.",
                "You couldn't get out, of jury duty."
            }
        },
        great={
            gap=3, pick=0, why="Low and matter of fact, without the gap before great.",
            direction="Flat. He has thought about this before.",
            reads={
                "I was great at jury duty.",
                "I was great, at jury duty.",
                "I was... great at jury duty.",
                "I was great at jury duty..."
            }
        },
        hunting={
            gap=3, pick=0, why="Flat reminder with no pause before him.",
            direction="A plain reminder of the job.",
            reads={
                "We're hunting him.",
                "We're hunting, him.",
                "We are hunting him.",
                "We're hunting him..."
            }
        },
        turn={
            gap=5, pick=5, why="A small separation preserves him and the end of goon.",
            direction="Answering a question nobody asked out loud. Ordinary good manners.",
            reads={
                "I turn him around when I goon.",
                "I turn him around, when I goon.",
                "I turn him around when I, goon.",
                "I turn him around. When I goon.",
                "I turn HIM around when I goon.",
                "I turn him, around when I goon."
            }
        },
        respect={
            gap=4, pick=0, why="Short, with room to hold the blank page.",
            direction="Obvious to any gentleman.",
            reads={
                "Out of respect.",
                "Out, of respect.",
                "Out of respect...",
                "Out of, respect."
            }
        },
        partner={
            gap=12, pick=1, why="An almost level aside leading into the real question.",
            direction="Reminding him how long he has been here.",
            reads={
                "I'm your partner.",
                "I'm your partner...",
                "I'm your, partner."
            }
        },
        picture={
            gap=2, pick=0, why="Low register keeps the question ordinary.",
            direction="The voice he'd use for a parking ticket.",
            reads={
                "Where's my picture?",
                "Where is my picture?",
                "Where's, my picture?",
                "Where's my picture."
            }
        },
        rule={
            gap=4, pick=1, why="Both longer unbroken endings were intelligible. The comma keeps wanted posters together.",
            direction="As well established as no shoes on the bed.",
            reads={
                "Only wanted posters go over my bed.",
                "Only wanted posters, go over my bed.",
                "Only, wanted posters go over my bed.",
                "Only wanted posters go over my bed..."
            }
        },
        notwanted={
            gap=4, pick=0, why="Clear words on wanted and Gus together.",
            direction="Just a fact. Nobody is looking for him.",
            reads={
                "You're not wanted, Gus.",
                "You're not wanted Gus.",
                "You are not wanted, Gus.",
                "You're not, wanted, Gus."
            }
        },
        chase={
            gap=11, pick=0, why="Low and even without a pause before me.",
            direction="Flat. He is only mentioning it.",
            reads={
                "You never chase me.",
                "You never, chase me.",
                "You never chase, me.",
                "You never chase me..."
            }
        },
        run={
            gap=4, pick=0, why="Shortest answer, just returning the fact.",
            direction="Another fact, and a fair one.",
            reads={
                "You never run.",
                "You never, run.",
                "You, never run.",
                "You never run..."
            }
        },
        fine={
            gap=28, pick=3, why="Much lower than the other readings, an aside.",
            direction="Small. Nobody asked.",
            reads={
                "I'm fine.",
                "I'm, fine.",
                "I am fine.",
                "I'm fine..."
            }
        },
        units={
            gap=39, pick=0, why="Level pitch on a routine call.",
            direction="Radio voice, low and bored. A routine call.",
            reads={
                "All units.",
                "All units...",
                "All, units.",
                "\"All units.\""
            }
        },
        suspect={
            gap=3, pick=0, why="One short dispatch with no pause to tease the identity.",
            direction="A routine description follows.",
            reads={
                "I've got a new suspect.",
                "I've got a new, suspect.",
                "I've got a new suspect..."
            }
        },
        shirt={
            gap=5, pick=0, why="Clear white and shirt, in the same register as units.",
            direction="Reading a description to the radio.",
            reads={
                "White shirt.",
                "White, shirt.",
                "White shirt...",
                "\"White shirt.\""
            }
        },
        pants={
            gap=4, pick=5, why="The sole clear plaid without an extra syllable or a pause.",
            direction="The next item on the list.",
            reads={
                "Plaid pants.",
                "Plaid, pants.",
                "Plaid pants...",
                "Plaid. Pants.",
                "Plad pants.",
                "Pladd pants.",
                "Plaid trousers."
            }
        },
        eyes={
            gap=5, pick=0, why="Same pitch as the shirt and no extra beat.",
            direction="Exactly as flat as the shirt and the pants.",
            reads={
                "Beautiful eyes.",
                "Beautiful, eyes.",
                "Beautiful eyes...",
                "Beautiful. Eyes."
            }
        },
        that={
            gap=4, pick=0, why="No hesitation in the compliment he disputes.",
            direction="A fair minded second opinion.",
            reads={
                "They're not that beautiful.",
                "They're not, that beautiful.",
                "They are not that beautiful.",
                "They're not that, beautiful."
            }
        },
        duty={
            gap=7, pick=0, why="The shortest clean echo of jury duty.",
            direction="The last item on the list. He heard every word tonight.",
            reads={
                "Great at jury duty.",
                "Great, at jury duty.",
                "Great at jury duty...",
                "Great at, jury duty."
            }
        },
        list={
            gap=16, pick=1, why="Agent Gus came through more distinctly than in the faster take in both orders.",
            direction="A clear order to dispatch. Give Gus his full title.",
            reads={
                "Put Agent Gus on the wanted list.",
                "Put Agent Gus, on the wanted list.",
                "Put agent Gus on the wanted list.",
                "Put Agent Gus on the wanted list..."
            }
        },
        charge={
            gap=4, pick=3, why="Only this reading kept the final sound of gooning in transcription.",
            direction="Reading the entire charge into the radio.",
            reads={
                "Ninety-nine counts of gooning.",
                "Ninety nine counts of gooning.",
                "Ninety-nine counts, of gooning.",
                "Ninety nine counts of gooning..."
            }
        },
        crimes={
            gap=24, pick=2, why="A short incredulous question with a smaller pitch swing on the name.",
            direction="He recognizes the charge as his partner's.",
            reads={
                "Those are your crimes, Marv.",
                "Those are your crimes Marv.",
                "Those are your crimes, Marv?",
                "Those are, your crimes, Marv."
            }
        },
        have={
            gap=6, pick=0, why="Give the whole line as one thought.",
            direction="A man giving away his father's watch, without the violins.",
            reads={
                "I want you to have them.",
                "I want you, to have them.",
                "I want you to have, them.",
                "I want you to have them..."
            }
        },
        framed={
            gap=6, pick=0, why="A little lift on poster in both listening orders. No pause after me.",
            direction="He slowly understands the trouble his friend has gone to.",
            reads={
                "You framed me just to get me a poster?",
                "You framed me, just to get me a poster?",
                "You framed me just to get me a poster.",
                "You framed me... just to get me a poster?"
            }
        },
        hank={
            gap=11, pick=0, why="Small inflection, with no hesitation about the name.",
            direction="The only thing about any of this that worries him.",
            reads={
                "What about Hank?",
                "What about, Hank?",
                "What about... Hank?",
                "What, about Hank?"
            }
        },
        who={
            gap=4, pick=0, why="Question inflection with an audible Who.",
            direction="A real question. He has already forgotten.",
            reads={
                "Who?",
                "Who...?",
                "\"Who?\"",
                "Who.",
                "Hoo?",
                "Whoo?"
            }
        },
        rhyme={
            gap=22, pick=5, why="The present tense keeps the double wanted idea with an audible run.",
            direction="Easy and unhurried. House rules for a race.",
            reads={
                "You wanted to be wanted, so you'd better run.",
                "You wanted to be wanted. So you'd better run.",
                "You wanted, to be wanted, so you'd better run.",
                "You wanted to be wanted, so you had better run.",
                "You wanted to be wanted, so, you'd better run.",
                "You want to be wanted, so you better run."
            }
        },
        done={
            gap=6, pick=1, why="Clear goon with eleven frames before the last promise.",
            direction="A plain order of business. Goon ends its sentence, with a small stop after it.",
            reads={
                "First I'm gonna goon. I'll chase you when I'm done.",
                "First, I'm gonna goon. I'll chase you when I'm done.",
                "First I'm gonna, goon. I'll chase you when I'm done.",
                "First I'm gonna goon, I'll chase you when I'm done.",
                "First I'm going to goon. I'll chase you when I'm done."
            }
        }
    }
}
