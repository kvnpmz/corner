--- Set each gesture’s peak values and the frames it takes to reach them and come back.
local gestures = {
    gestures = ordered{
        "glance", ordered{"controls", ordered{"gazeX", 12, "gazeY", 0}, "rise", 3, "fall", 5, "allowed", {"gazeX", "gazeY"}},
        "blink", ordered{"controls", ordered{"blink", 1}, "rise", 8, "fall", 9, "width", 2.1},
        "turn", ordered{"controls", ordered{"yaw", 18}, "rise", 10, "fall", 13, "allowed", {"pitch", "roll", "yaw"}},
        "nod", ordered{"controls", ordered{"pitch", 6}, "rise", 5, "fall", 8},
        "expression", ordered{"controls", ordered{"brow", 0.4, "smile", 0.15}, "rise", 6, "fall", 10, "allowed", {"brow", "smile"}},
        "lean", ordered{"controls", ordered{"bx", 4}, "rise", 11, "fall", 14, "allowed", {"bx", "by", "bz"}},
        "bend", ordered{"controls", ordered{"bx", 38, "y", -0.1}, "rise", 20, "fall", 20, "allowed", {"bx", "by", "bz", "x", "y", "z"}},
        "settle", ordered{"controls", ordered{"bx", -3}, "rise", 16, "fall", 0, "allowed", {"brow", "bx", "by", "bz", "gazeX", "gazeY", "pitch", "roll", "smile", "yaw"}},
        "almost", ordered{"controls", ordered{"silent", 1.02}, "rise", 9, "fall", 14, "width", 6.1},
    },
}
return gestures
