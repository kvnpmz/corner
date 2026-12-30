return {
    lines={
        hook={
            at=1, direction="A detective giving a profile at a crime scene. Flat, sure of every item.",
            reads={
                "Whoever locked up my lotion is right handed, lives alone and had just gooned.",
                "Whoever locked up my lotion is right handed, lives alone, and had just gooned.",
                "Whoever locked up my lotion, is right handed, lives alone and had just gooned.",
                {tag="hook-b",delivery="Whoever locked up my lotion is right handed, lives alone, and had just gooned."},
                {tag="hook-c",delivery="Whoever locked up my lotion is right handed, lives alone and had just gooned."}
            },
            pick=1, why="Heard word for word. The commas land like items on a list."
        },
        tell={
            gap=3, direction="Not turning around. Polite interest at most.",
            reads={"How can you tell?","How can you tell.","\"How can you tell?\""},
            pick=0, why="Flat and polite. He doesn't need to know."
        },
        me={
            gap=5, direction="The simplest fact in the world.",
            reads={"It was me. This morning.","It was me... this morning.","It was me, this morning.",
                {tag="me-b",delivery="It was me. This morning."}},
            pick=0, why="The stop after me lets the fact sit there."
        },
        why={
            gap=10, direction="Flat. Wants the shortest answer there is.",
            reads={"Why?","Why.","\"Why?\""},
            pick=0, why="One flat word."
        },
        clear={
            gap=4, direction="Respect for the state he was in.",
            reads={"I had just gooned. I was thinking clearly.","I had just gooned... I was thinking clearly.",
                {tag="clear-b",delivery="I had just gooned. I was thinking clearly."},
                "I had just gooned, I was thinking clearly."},
            pick=0, why="The d in had just is clear and he sounds sure."
        },
        quit={
            gap=5, direction="Working it out for him.",
            reads={"So you quit.","So, you quit.",{tag="quit-b",delivery="So you quit."}},
            pick=0, why="No drama at the end."
        },
        hequit={
            gap=4, direction="A correction. 2 different men.",
            reads={"He quit. I didn't.","He quit... I didn't.",{tag="hequit-b",delivery="He quit. I didn't."},"He quit, I didn't."},
            pick=3, why="He quit is heard right and the 2 men stay apart."
        },
        code={
            gap=7, direction="On his way home.",
            reads={"What's the code?","What's the code.",{tag="code-b",delivery="What's the code?"}},
            pick=0, why="Practical. He wants to go home."
        },
        talk={
            gap=4, direction="He has questioned the man for hours and respects him for it.",
            reads={
                "No idea. He won't talk. One wrong code and he calls Mom.",
                "No idea, he won't talk. One wrong code and he calls Mom.",
                "No idea. He won't talk. One wrong code, and he calls Mom.",
                {tag="talk-b",delivery="No idea. He won't talk. One wrong code and he calls Mom."}
            },
            pick=1, why="Keeps moving and still lands on Mom."
        },
        try={
            gap=5, direction="The first thing anybody would try.",
            reads={"Try one two three four.","Try, one two three four.",{tag="try-b",delivery="Try one two three four."}},
            pick=0, why="2 seconds, with 4 clear numbers."
        },
        insult={
            gap=5, direction="Quietly offended on the man's behalf.",
            reads={"Don't insult him.","Don't... insult him.",{tag="insult-b",delivery="Don't insult him."}},
            pick=0, why="Quiet and short."
        },
        key={
            gap=12, direction="He could have said so earlier. Nobody asked.",
            reads={"I've got a key.","I've got... a key.",{tag="key-b",delivery="I've got a key."}},
            pick=0, why="No pride in it."
        },
        cheat={
            gap=3, direction="A man with standards.",
            reads={"That's cheating.","That's... cheating.",{tag="cheat-b",delivery="That's cheating."}},
            pick=0, why="Quick, like a rule everybody knows."
        },
        put={
            gap=84, direction="This morning's Marv, through a small speaker. Knows exactly what he'd do.",
            reads={"Put it away, Marv.","Put it away. Marv.","Put it away Marv.",{tag="put-b",delivery="Put it away, Marv."}},
            pick=0, why="Calm. He knew exactly where this would go."
        },
        hi={
            gap=14, direction="The same man, friendlier.",
            reads={{tag="eve-0",delivery="Evening, Gus."},{tag="eve-1",delivery="Evening Gus."},{tag="eve-2",delivery="Evening, Gus..."},{tag="eve-3",delivery="Evening, Gus!"}},
            pick=0, why="Friendly and heard right."
        },
        good={
            gap=14, direction="Professional admiration.",
            reads={"He's good.","He's... good.",{tag="good-b",delivery="He's good."}},
            pick=0, why="Dry admiration."
        },
        thanks={
            gap=4, direction="Accepts the compliment. It was for him.",
            reads={"Thank you.","Thank you...",{tag="thanks-b",delivery="Thank you."},"\"Thank you.\""},
            pick=1, why="Long enough to hear 2 of him."
        },
        become={
            gap=12, direction="Grave. A man going under cover.",
            reads={"To beat him, I have to become him.","To beat him... I have to become him.",
                {tag="become-b",delivery="To beat him, I have to become him."},"To beat him I have to become him."},
            pick=0, why="Grave, and every word is clear in the mix. The flatter last reading can be heard as be coming."
        },
        goon={
            gap=5, direction="States the procedure.",
            reads={"You'd have to goon.","You'd have to... goon.",{tag="goon-b",delivery="You'd have to goon."}},
            pick=0, why="States it like a form to fill in."
        },
        without={
            gap=5, direction="The full weight of it.",
            reads={"Without lotion.","Without... lotion.",{tag="without-b",delivery="Without lotion."}},
            pick=0, why="Falls on lotion."
        },
        hear={
            gap=12, direction="Last orders before a dangerous job.",
            reads={"Whatever you hear, don't open this door.","Whatever you hear... don't open this door.",
                {tag="hear-b",delivery="Whatever you hear, don't open this door."}},
            pick=0, why="An order in 1 breath."
        },
        wasnt={
            gap=4, direction="Means it more than anything he has said tonight.",
            reads={"I wasn't going to.","I wasn't... going to.",{tag="wasnt-b",delivery="I wasn't going to."}},
            pick=0, why="Tired and sincere."
        },
        mom={
            gap=50, direction="A clear head and a son's conscience.",
            reads={"I should call Mom.","I should call mom.",{tag="mom-b",delivery="I should call Mom."}},
            pick=0, why="Said in passing. Nothing left to prove."
        },
        wife={
            gap=6, direction="In passing. It's obvious.",
            reads={"It was the wife.","It was, the wife.",{tag="wife-b",delivery="It was the wife."}},
            pick=0, why="Obvious to him."
        },
        ago={
            gap=60, direction="No anger left. Just the time.",
            reads={"I said that two hours ago.","I said that... two hours ago.",{tag="ago-b",delivery="I said that two hours ago."}},
            pick=0, why="No anger, just the time."
        },
        imgood={
            gap=34, direction="Declines, the way he'd turn down a biscuit.",
            reads={"I'm good.","I'm... good.",{tag="imgood-b",delivery="I'm good."}},
            pick=0, why="Turns it down the way he'd turn down a biscuit."
        },
        beat={
            gap=12, direction="Mild protest. He was so close.",
            reads={"You had him beat.","You had him... beat.",{tag="beat-b",delivery="You had him beat."}},
            pick=0, why="Mild protest."
        },
        imhim={
            gap=5, direction="No pride in it. Just how things are now.",
            reads={"I'm him.","I'm... him.",{tag="imhim-b",delivery="I'm him."}},
            pick=0, why="No pride in it."
        },
        higus={
            gap=13, direction="The same recording as this morning's message, without the speaker.",
            reads={{tag="eve-0",delivery="Evening, Gus."},{tag="eve-1",delivery="Evening Gus."},{tag="eve-2",delivery="Evening, Gus..."},{tag="eve-3",delivery="Evening, Gus!"}},
            pick=0, why="The same recording as this morning's message."
        },
        rhyme={
            gap=10, direction="For the record, straight into the camera. A beat after key. Proud of the last word and hides it.",
            reads={
                "I locked up my lotion and threw away the key. The only man alive who beats me is me.",
                "I locked up my lotion, and threw away the key. The only man alive who beats me, is me.",
                "I locked up my lotion and threw away the key... The only man alive who beats me is me.",
                {tag="rhyme-b",delivery="I locked up my lotion and threw away the key. The only man alive who beats me is me."},
                "I locked up my lotion and threw away the key. The only man alive, who beats me, is me.",
                {tag="rhyme-2",delivery="I locked up my lotion and threw away the key... The only man alive who beats me is me.",shorten={62,88}}
            },
            pick=5, why="The beat after key leaves time to find it in Gus's hand."
        }
    }
}
