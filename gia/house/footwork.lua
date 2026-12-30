--- Choose a gait. Speed is metres per second, step is metres between footfalls and lean is degrees forward.
local footwork = {
    gaits = ordered {
        "walk", ordered {"speed", 1.2, "step", 0.62, "lift", 0.07, "bob", 0.016, "sway", 0.016, "swing", 0.17, "lean", 2.5, "crouch", 0.018},
        "stroll", ordered {"speed", 0.8, "step", 0.52, "lift", 0.055, "bob", 0.012, "sway", 0.02, "swing", 0.11, "lean", 1.0, "crouch", 0.012},
        "hurry", ordered {"speed", 1.8, "step", 0.74, "lift", 0.09, "bob", 0.024, "sway", 0.012, "swing", 0.25, "lean", 7.0, "crouch", 0.035},
        "creep", ordered {"speed", 0.45, "step", 0.36, "lift", 0.11, "bob", 0.008, "sway", 0.028, "swing", 0.04, "lean", 12.0, "crouch", 0.08}
    }
}
return footwork
