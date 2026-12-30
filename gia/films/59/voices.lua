return {
    lines={
        hook={
            at=2, direction="Reports a personal milestone as a fact.",
            reads={"Gus. I quit gooning this morning.",
                "Gus, I quit gooning this morning."},
            pick=1, why="The comma keeps Gus distinct and gooning comes through."
        },
        congrats={
            gap=4, direction="Courteous. About to go home.",
            reads={"Congratulations.",
                "Congratulations."},
            pick=0, why="Both have the same unhurried length. Give Gus the full beat."
        },
        help={
            gap=4, direction="The second sentence is the real reason he called him over.",
            reads={"Thanks. Help me break into the evidence vault.",
                "Thanks, help me break into the evidence vault.",
                "Thanks... Help me break into the evidence vault.","Thanks. Help me break into the evidence vault...","“Thanks.” Help me break into the evidence vault."},
            pick=2, why="A short pause after Thanks separates the favor from the congratulations."
        },
        inside={
            gap=3, direction="Wants to know what he is staying for.",
            reads={"What's in there?",
                "What's in there."},
            pick=0, why="A clean short question before the reveal."
        },
        lotion={
            gap=7, direction="An entirely legitimate item of evidence.",
            reads={"My lotion.",
                "My lotion."},
            pick=0, why="Both give the word the same short, plain reading."
        },
        who={
            gap=10, direction="One practical question.",
            reads={"Who locked it up?",
                "Who locked it up."},
            pick=0, why="The brighter question separates this from his first one."
        },
        message={
            gap=4, direction="Proud of his foresight.",
            reads={"I did. I left myself a message.",
                "I did, I left myself a message."},
            pick=0, why="I did comes to a stop before the explanation."
        },
        spare={
            gap=13, direction="Morning Marv, pleased he thought of everything.",
            reads={"I locked the spare key in there too.",
                "I locked the spare key in there, too."},
            pick=0, why="The slight space before too lets us look at the key."
        },
        put={
            gap=51, direction="This morning's Marv, through a small speaker. Knows exactly what he'd do.",
            reads={"Put it away, Marv.","Put it away. Marv.","Put it away Marv.",{tag="put-b",delivery="Put it away, Marv."}},
            pick=0, why="Calm. He knew exactly where this would go."
        },
        good={
            gap=17, direction="Genuine professional respect.",
            reads={"You're good.",
                "You're good.",
                "You're good...", "You're good!"},
            pick=2, why="Lower peak than the first and a little more time for the nod."
        },
        thanks={
            gap=4, direction="Accepts the compliment. It was for him.",
            reads={"Thank you.","Thank you...",{tag="thanks-b",delivery="Thank you."},"\"Thank you.\""},
            pick=0, why="He takes the compliment in two low notes and moves on."
        },
        code={
            gap=7, direction="On his way home.",
            reads={"What's the code?","What's the code.",{tag="code-b",delivery="What's the code?"}},
            pick=0, why="Practical. He wants to go home."
        },
        clarity={
            gap=6, direction="A precise observation. Let the time and clarity register.",
            reads={"Right after I goon, I get about a minute of perfect clarity.",
                "Right after I goon. I get about a minute of perfect clarity.",
                "Right after I goon I get about a minute of perfect clarity.",
                "Right after I goon... I get about a minute of perfect clarity.","Right after I goon, I get about a minute of perfect clarity...",
                {tag="clarity-3",delivery="Right after I goon... I get about a minute of perfect clarity.",shorten={37,69}}},
            pick=5, why="Both listening orders preferred the break after goon. There is time to catch the rule."
        },
        andthen={
            gap=5, direction="Wants the relevant part.",
            reads={"And?",
                "And.",
                "And...", "And?"},
            pick=1, why="Shortest interruption with the least pitch movement."
        },
        only={
            gap=6, direction="Stress only, as if that settles it.",
            reads={"That's the only time I remember the code.",
                "That's the only time, I remember the code.",
                "That's the only time I remember the code."},
            pick=0, why="Keeps the article before code and puts only up front."
        },
        try={
            gap=6, direction="The first thing anybody would try.",
            reads={"Try one two three four.","Try, one two three four.",{tag="try-b",delivery="Try one two three four."}},
            pick=0, why="2 seconds, with 4 clear numbers."
        },
        genius={
            gap=5, direction="A quiet correction, proud of his earlier self.",
            reads={"Gus, I was a genius.",
                "Gus. I was a genius."},
            pick=1, why="A brief stop after Gus, then a low level correction."
        },
        goon={
            gap=14, direction="Connect the two halves of the problem, then let him finish.",
            reads={"So to get your lotion back, you have to goon.",
                "So, to get your lotion back, you have to goon.",
                {tag="goon-0",delivery="So to get your lotion back, you have to goon.",shorten={44,60}}},
            pick=2, why="One thinking pause after back. Half a second is enough to see him work it out."
        },
        without={
            gap=9, direction="The full weight of it.",
            reads={"Without lotion.","Without... lotion.",{tag="without-b",delivery="Without lotion."}},
            pick=0, why="Falls on lotion."
        },
        digits={
            gap=115, direction="Of course. The four digits in order, with no hesitation.",
            reads={"One two three four.",
                "One, two, three, four.",
                "One two, three four."},
            pick=1, why="Four distinct, evenly paced numbers. Both comparisons picked it."
        },
        ago={
            gap=13, direction="No anger left. Just the time.",
            reads={"I said that two hours ago.","I said that... two hours ago.",{tag="ago-b",delivery="I said that two hours ago."}},
            pick=0, why="No anger, just the time."
        },
        knew={
            gap=5, direction="The security worked exactly as designed.",
            reads={"I knew I'd never try it.",
                "I knew I'd never try it."},
            pick=0, why="One second without an extra beat to explain himself."
        },
        take={
            gap=51, direction="He would like to go home now.",
            reads={"Well? Take your lotion.",
                "Well, take your lotion.",
                {tag="take-0",delivery="Well? Take your lotion.",shorten={22,36}}},
            pick=2, why="A beat after Well to take in the bottle and expect a hand."
        },
        refuse={
            gap=12, direction="Genuinely cannot think of a use for it. A full stop after the question.",
            reads={"What for? I just gooned.",
                "What for. I just gooned.",
                "What for? I just gooned."},
            pick=0, why="The question has a little more lift before the flat explanation."
        },
        again={
            gap=29, direction="Checks that he heard right.",
            reads={"You're quitting again?",
                "You're quitting again."},
            pick=0, why="Low except for the question. His partner has made up his mind again."
        },
        forever={
            gap=7, direction="As easy as the first time.",
            reads={"For good.",
                "For good.",
                "For good...","For, good.","\"For good.\"","For good"},
            pick=4, why="Both listening orders heard a flatter, clearer For good."
        },
        rhyme={
            gap=12, direction="A matter of policy. Breathe on door and fall onto anymore.",
            reads={"I only know the code to that door, when I don't need my lotion anymore.",
                "I only know the code to that door. When I don't need my lotion anymore.",
                "I only know the code to that door... when I don't need my lotion anymore.",
                "I only know the code to that door when I don't need my lotion anymore.",
                {tag="rhyme-1",delivery="I only know the code to that door. When I don't need my lotion anymore.",shorten={48,68}},
                "I only know the code to that door. When I don't need my lotion anymore...",
                "I only know the code to that door, when I don't need my lotion anymore...",
                {tag="rhyme-5",delivery="I only know the code to that door. When I don't need my lotion anymore...",shorten={49,69}}},
            pick=7, why="A beat on door and four more frames for the last word to trail off."
        }
    }
}
