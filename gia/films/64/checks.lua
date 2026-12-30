local b=require("blocking")
local checks={
    cast=ordered{"M","shirt","G","shirt","H",{module="hank"}},
    unaudited={H="test_hank covers the custom head, jumpsuit and shoes."},
    hidden={
        small="Gus turns his back to the room before I'm fine.",
        nightstand="Only the choice of radio over lotion, at hand height.",
        back="The camera is behind the white shirt.",
        plaid="We look at the pattern on his trousers.",
        adjust="A finger comes in from the edge of the poster.",
        sky="The foreground hand and the raised barrel against the night sky.",
        alone="Hank has tiny dark eyes and turns his profile from the road to the poster."
    },
    silence={{"music",0,1581*1600},{"dialogue","line.done.end+2"}},
    audible={{"music",1584*1600},{"foley","moment.first","moment.first+16"},{"foley","moment.second","moment.second+16"},{"foley","moment.third","moment.third+16"}},
    match={31,431,700,953,1094,1128,1488,1556,1687,1780},
    blue={"eyes"}
}
function checks.floor(k,f,info)
    if k=="M" and f>=1578 then return info.car end
    return 0
end
function checks.test_muzzles(play)
    local low=0
    for f=812,1226 do
        if play.shot(f).id~="recall" and play.shot(f).id~="bill" then
            local muzzle,dir=b.muzzle("G",play.pose("G",f),f)
            assert(dir.y<-.999 and muzzle.y>.08,"Keep Gus pointing to the floor at "..f)
            low=low+1
        end
    end
    local f=when("moment.bang")
    local m,v=b.muzzle("M",play.pose("M",f),f)
    assert(v.y>.999 and m.z<-.5 and m.x>.33 and m.x<1.52,"Marv starts the race straight up outside at "..f)
    return "PASS Gus low in "..low.." pictures and Marv fires vertically outside on "..f
end
function checks.test_privacy(play)
    local at=when("moment.sweep")
    assert(at==when("line.duty.end"),"The light waits for the last word")
    assert(when("line.fine.start")-when("line.run.end")>=26 and when("line.units.start")-when("line.fine.end")>=36,"Quiet for Gus")
    assert(play.events[#play.events].id=="done" and play.events[#play.events].speaker=="M","Marv closes")
    return "PASS room on both sides of I'm fine, jury duty before the light and Marv has the last word"
end
--- The prison uniform has a continuous chest and a separate throat instead of a suit collar.
function checks.test_hank(play)
    local low,high=9,-9
    for f=1578,play.N-1 do
        local p=play.pose("H",f)
        local top=p.H-p.C*vec(0,.060,0)
        local close=p.R.head.T*(top-p.H)
        assert(length(close)<.112 and length(top-p.S)<.32,"Hank's throat leaves his head or shirt at "..f)
        local planted=9
        local chest=p.S+p.C*vec(0,-.25,.032)
        assert(length(chest-p.P.root)<.35,"jumpsuit seam at "..f)
        for _,s in ipairs{"L","R"} do
            local y=p.P["foot."..s].y-.092
            low=math.min(y,low)
            high=math.max(y,high)
            planted=math.min(planted,math.abs(y))
            local step=f>=1615 and f<=1621
            assert(y>-.002 and y<(step and .012 or .002),"Hank's "..s.." sole at "..f)
            local forearm=length(p.P["lowerarm01."..s]-p.P["wrist."..s])
            assert(forearm>.17 and forearm<.39,"Hank's cuff at "..f)
            if f>=1656 and f<1719 then
                assert(p.P["wrist."..s].y>p.S.y+.12,"Both hands up when the coupe passes at "..f)
            end
        end
        assert(planted<.002,"A planted foot as Hank tucks the other under him at "..f)
    end
    return string.format("PASS Hank's collar, waist, sleeves and shoes over %d frames, sole range %.2f to %.2f mm. Both hands up for Marv.",play.N-1578,1000*low,1000*high)
end
return checks
