return ordered{
  "voices", {},
  "lines", ordered{
    "locked", ordered{
      "at", 4,
      "direction", "Starting a damage report",
      "reads", {"Every computer in the Pentagon is locked, Marv.", "Every computer in the Pentagon is locked. Marv."},
      "pick", 0,
      "why", "Lock arrives before he addresses Marv",
    },
    "ad", ordered{
      "gap", 8,
      "direction", "Reads the charge off the report",
      "reads", {"You clicked on \"Hot singles in your area\"?", "You clicked on hot singles in your area."},
      "pick", 1,
      "why", "He can barely bring himself to read it aloud in one breath",
    },
    "miles", ordered{
      "gap", 12,
      "direction", "A good reason",
      "reads", {
        "She's four miles away, Gus.",
        "She's four miles away. Gus.",
        ordered{
          "tag", "miles-3",
          "delivery", "She's four miles away, gus.",
        },
      },
      "pick", 2,
      "why", "The number and Gus stay on the same level, with just enough space to hear his name.",
    },
    "virus", ordered{
      "at", 238,
      "direction", "A fact that should end it",
      "reads", {"It's a Russian virus.", "It's a Russian virus!"},
      "pick", 0,
      "why", "Brief and final",
    },
    "move", ordered{
      "gap", 11,
      "direction", "A flat, everyday observation, with no push on move.",
      "reads", {
        "People move.",
        "People, move.",
        ordered{
          "tag", "move-6",
          "delivery", "People... move.",
        },
        ordered{
          "tag", "move-11",
          "delivery", "“People move”.",
        },
      },
      "pick", 3,
      "why", "Two quick, low words. They run together like an observation. The other pauses made it sound like an order.",
    },
    "password", ordered{
      "at", 348,
      "direction", "That can't be right",
      "reads", {"You gave it your password?", "You gave it your password."},
      "pick", 0,
      "why", "Clearer attack on you",
    },
    "trust", ordered{
      "gap", 7,
      "direction", "A patient lesson in relationships",
      "reads", {"It's called trust, Gus.", "It's called trust. Gus.", "It's called trust Gus.", "It's called trust, gus."},
      "pick", 3,
      "why", "Gentle and even through trust, with Gus clear in the same breath.",
    },
    "meet", ordered{
      "at", 450,
      "direction", "Picks out the one detail that bothers him",
      "reads", {"You clicked meet now eleven times.", "You clicked 'meet now'... eleven times."},
      "pick", 0,
      "why", "All in one thought as his finger runs down the list",
    },
    "now", ordered{
      "gap", 10,
      "direction", "Dry and matter of fact. Let still now go by without emphasis.",
      "reads", {
        "It was still now.",
        ordered{
          "tag", "now-2",
          "delivery", "It was still \"now\".",
        },
        ordered{
          "tag", "now-5",
          "delivery", "It was still, now.",
        },
        ordered{
          "tag", "now-6",
          "delivery", "It was Still now.",
        },
      },
      "pick", 3,
      "why", "Still and now settle down together without a bounce or a pause for emphasis.",
    },
    "close", ordered{
      "at", 575,
      "direction", "Looks for one redeeming click",
      "reads", {"Did you even try to close it?", "Did you even try to close it."},
      "pick", 0,
      "why", "A quick question before we see the answer",
    },
    "twice", ordered{
      "gap", 118,
      "direction", "A low, plain count.",
      "reads", {
        "Twice.",
        ordered{
          "tag", "twice-2",
          "delivery", "\"Twice.\"",
        },
      },
      "pick", 0,
      "why", "Quiet and level, like a count. The other reading gives the word extra weight.",
    },
    "goon", ordered{
      "at", 777,
      "direction", "Reads the room for the first time",
      "reads", {"You were gooning in the war room.", "You were gooning. In the war room.", "You were gooning in the war room?"},
      "pick", 0,
      "why", "A statement of the charge in one breath",
    },
    "screen", ordered{
      "gap", 8,
      "direction", "No sarcasm, it was a practical choice",
      "reads", {
        "Where else am I gonna get a sixty foot screen.",
        ordered{
          "tag", "screen-12",
          "delivery", "Where else am I gonna get a Sixty foot screen.",
        },
        ordered{
          "tag", "screen-13",
          "delivery", "Where else am I gonna get a sixtyfoot screen.",
        },
      },
      "pick", 2,
      "why", "Sixty foot is clear, with an easy low fall on screen instead of a questioning lift.",
    },
    "doors", ordered{
      "at", 938,
      "direction", "Reporting a developing situation",
      "reads", {"It just unlocked every door in the building.", "It just unlocked every door... in the building."},
      "pick", 0,
      "why", "No break before in the building",
    },
    "badge", ordered{
      "gap", 10,
      "direction", "A quiet Good, then the simple explanation.",
      "reads", {
        "Good. She doesn't have a badge.",
        ordered{
          "tag", "badge-2",
          "delivery", "Good. she doesn't have a badge.",
        },
        ordered{
          "tag", "badge-3",
          "delivery", "Good... she doesn't have a badge.",
        },
      },
      "pick", 0,
      "why", "A short beat after Good, then the explanation drops away naturally.",
    },
    "nobody", ordered{
      "at", 1077,
      "direction", "Finally laying down the law",
      "reads", {"There are no hot singles in your area, Marv.", "There are no hot singles in your area. Marv."},
      "pick", 0,
      "why", "One firm denial, no extra wait on Marv",
    },
    "hacker", ordered{
      "gap", 94,
      "direction", "A terrible recognition",
      "reads", {"That's the hacker.", "That's the hacker!"},
      "pick", 0,
      "why", "Shorter, quieter recognition",
    },
    "fate", ordered{
      "gap", 7,
      "direction", "A plain statement of fact, low and level through fate and into the next line.",
      "reads", {
        ordered{
          "tag", "fate-90",
          "delivery", "You call her a hacker; I call it \"Fate\".",
        },
        ordered{
          "tag", "fate-11",
          "delivery", "You call her a hacker. i call it fate.",
        },
        ordered{
          "tag", "fate-13",
          "delivery", "You call her a hacker, i call it fate.",
        },
        ordered{
          "tag", "fate-24",
          "delivery", "You call her a hacker. i call it Fate.",
        },
      },
      "pick", 2,
      "why", "He runs the two clauses together, low and casual. The second half stays as matter of fact as the screen and badge lines.",
    },
    "date", ordered{
      "at", 1353,
      "direction", "The same casual tone as fate, all in one breath.",
      "reads", {
        "First time gooning ever got me a date.",
        ordered{
          "tag", "date-9",
          "delivery", "First time gooning ever got me a date .",
        },
        ordered{
          "tag", "date-20",
          "delivery", "“First time gooning ever got me a date”.",
        },
      },
      "pick", 1,
      "why", "Loose and level through gooning with a soft fall on date. Keeps the first caption on for the word gooning.",
    },
  },
}
