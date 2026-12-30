--- Start a scene from a house light. Colours are RGB fractions, sun is a direction and far is two distances in metres.
local lights = {
    day = {
        cool = {.58, .60, .69}, warm = {.70, .52, .32}, sun = {-.6, .68, .42},
        haze = {.82, .70, .60, .5}, far = {6, 55}, sky = {.55, .71, .87}, car = {1, 1, 1}, street = 0
    },
    street = {
        cool = {.58, .60, .69}, warm = {.70, .52, .32}, sun = {-.6, .68, .42},
        haze = {.82, .70, .60, .5}, far = {6, 55}, sky = {.55, .71, .87}, car = {1, 1, 1}, street = 1
    },
    evening = {
        cool = {.40, .39, .62}, warm = {.69, .44, .37}, sun = {.92, .38, -.55},
        haze = {.70, .40, .41, .6}, far = {4, 50}, sky = {.80, .47, .42}, car = {1.04, .93, .98}, street = 0
    },
    night = {
        cool = {.30, .32, .57}, warm = {.45, .36, .25}, sun = {-.5, 1, .32},
        haze = {.06, .083, .18, .6}, far = {5, 40}, sky = {.06, .083, .18}, car = {.87, .75, 1.02}, street = 0
    },
    inside = {
        cool = {.63, .565, .595}, warm = {.47, .42, .34}, sun = {-.6, .8, .38},
        haze = {0, 0, 0, 0}, far = {1, 2}, sky = {.21, .24, .35}, car = {1, 1, 1}, street = 0
    }
}
return lights
