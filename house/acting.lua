--- Set how the eyes lead the turn, how feelings change the face and how much each body moves at rest.
local acting = {
    manners = ordered{
        "turn", ordered{"eyes", 4, "lag", 3, "head", 15, "share", 0.78, "free", 4, "body", 0.14, "twist", 14, "dip", 1.5},
        "eyes", ordered{"eyes", 4, "lag", 0, "head", 8, "share", 0, "free", 0, "body", 0, "twist", 0, "dip", 0},
        "snap", ordered{"eyes", 3, "lag", 1, "head", 8, "share", 0.88, "free", 2, "body", 0.1, "twist", 8, "dip", 0},
        "slow", ordered{"eyes", 7, "lag", 6, "head", 28, "share", 0.85, "free", 2, "body", 0.22, "twist", 22, "dip", 2},
        "whole", ordered{"eyes", 4, "lag", 3, "head", 18, "share", 0.86, "free", 0, "body", 0.45, "twist", 50, "dip", 2},
        "sidelong", ordered{"eyes", 5, "lag", 3, "head", 14, "share", 0.34, "free", 0, "body", 0, "twist", 0, "dip", 0},
    },
    moods = ordered{
        "neutral", ordered{"smile", 0},
        "warm", ordered{"smile", 0.95, "brow", 0.52},
        "amused", ordered{"smile", 0.62, "brow", 0.24, "tilt", 3},
        "grin", ordered{"smile", 0.95, "brow", 0.12, "tilt", -3.4},
        "proud", ordered{"smile", 0.92, "brow", 0.44, "tilt", 4, "pitch", -3, "bx", -4},
        "cold", ordered{"smile", -0.9, "brow", -0.9},
        "glare", ordered{"smile", -0.42, "brow", -0.62, "pitch", 3, "bx", 4},
        "affront", ordered{"smile", -0.52, "brow", 0.6, "tilt", 6, "pitch", -3},
        "hurt", ordered{"smile", -1.05, "brow", -0.85, "pitch", 4},
        "worry", ordered{"smile", -0.36, "brow", 0.41},
        "alarm", ordered{"smile", -0.43, "brow", 0.83, "pitch", -2, "bx", -2},
        "doubt", ordered{"smile", -0.12, "brow", 0.62, "tilt", -6, "bx", -4},
        "quizzical", ordered{"brow", 0.95, "tilt", 10},
        "strain", ordered{"smile", -0.52, "brow", -0.7},
    },
    idles = ordered{
        "calm", ordered{"breath", 0.85, "period", 3.8, "sway", 0.5, "drift", 1.1, "blink", 3.6, "nod", 0.7},
        "still", ordered{"breath", 0.5, "period", 4.6, "sway", 0.2, "drift", 0.4, "blink", 5.6, "nod", 0.3},
        "tense", ordered{"breath", 1.0, "period", 2.7, "sway", 0.3, "drift", 0.5, "blink", 2.3, "nod", 0.4},
        "lively", ordered{"breath", 1.0, "period", 3.2, "sway", 0.9, "drift", 2.2, "blink", 3.0, "nod", 1.2},
    },
}
return acting
