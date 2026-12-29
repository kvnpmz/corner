return {
    floor=function(who,f,info)
        if f>=1562 then return info.car end
        return 0
    end,
    hidden={
        clink="Close on the fork and glass.",
        release="Close on the grip. The barrel stays in frame.",
        bolt="Only the guard's hand and brass are in the shot.",
        wheel="Only the two hands and napkin matter at the wheel.",
        putaway="The phone and pocket are below his belt.",
        dial="The passenger's finger and driver's cloth take turns at the knob.",
        present="The second transfer is in the hands below the faces.",
        returnphone="Watch the phone and the two cuffs as it changes hands."
    },
    cast=ordered{
        "M","shirt","G","shirt","B",{adapter="formal",seed=5402,tie="bow",ring=true,locks_tint={2.4,3,3.2}},
        "H",{adapter="formal",seed=5404,tie=false,locks_tint={.7,.76,.85}},"S",{adapter="formal",seed=5406,tie=false,locks_tint={1.32,1.5,1.47}},"D",{adapter="formal",seed=5408,tie=false,locks_tint={.55,.6,.6}}
    }
}
