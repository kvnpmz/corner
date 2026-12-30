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
    audible={{"music",1584*1600},{"foley","moment.first","moment.first+16"},{"foley","moment.second","moment.second+16"},{"foley","moment.back","moment.back+16"},{"foley","moment.print","moment.print+8"},{"foley","moment.bang","moment.bang+8"}},
    match={0,45,304,337,638,686,834,842,974,1006,1067,1167,1260,1333,1347,1488,1556,1687,1714,1746,1789},
    blue={"eyes"}
}
function checks.floor(k,f,info)
    if k=="M" and f>=1578 then return info.car end
    return 0
end
function checks.test_muzzles(play)
    local low=0
    for f=730,1144 do
        if b.gun("G",f,play.pose("G",f)) then
            local muzzle,dir=b.muzzle("G",play.pose("G",f),f)
            assert(dir.y<-.999 and muzzle.y>.08,"Keep Gus pointing to the floor at "..f)
            low=low+1
        end
    end
    assert(low==415,"Gus keeps his pistol low throughout the search")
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
            if f>=1656 and f<1736 then
                assert(p.P["wrist."..s].y>p.S.y+.12,"Both hands up when the coupe passes at "..f)
            end
        end
        assert(planted<.002,"A planted foot as Hank tucks the other under him at "..f)
    end
    return string.format("PASS Hank's collar, waist, sleeves and shoes over %d frames, sole range %.2f to %.2f mm. Both hands up for Marv.",play.N-1578,1000*low,1000*high)
end
--- Follow the gripping fingers through the narrowest view of each page.
function checks.test_turns(play)
    local d=require("house.drawing")
    local log={}
    local maxgap=0
    for _,v in ipairs{{"first","M","R",b.wall},{"second","M","R",b.wall},{"back","M","R",b.wall}} do
        local worst,at=0,0
        local start=when("moment."..v[1])
        for f=start,start+18 do
            local _,_,grip=v[4](f)
            local gap=length(d.grip(play.pose(v[2],f),v[3])-grip)
            if gap>worst then worst,at=gap,f end
        end
        maxgap=math.max(maxgap,worst)
        log[#log+1]=string.format("%s %.1f mm on %d",v[1],worst*1000,at)
    end
    assert(maxgap<=.012,table.concat(log,", "))
    return "PASS poster pinches, "..table.concat(log,", ")
end
function checks.test_framed(play)
    local order={{"bed","G"},{"partner","G"},{"picture","G"},{"rule","M"},{"notwanted","M"},{"duty","M"},{"list","M"},{"charge","M"},{"crimes","G"},{"have","M"},{"framed","G"},{"hank","G"},{"who","M"},{"rhyme","M"},{"done","M"}}
    local n=1
    for _,e in ipairs(play.events) do
        if order[n] and e.id==order[n][1] then
            assert(e.speaker==order[n][2],"Wrong speaker for "..e.id)
            n=n+1
        end
    end
    assert(n>#order,"Keep the rule, accusation and realization in order")
    local at=when("moment.sweep")
    assert(play.shot(at).id=="found" and when("line.list.start")-at>=15,"The light lands before the order")
    for f=when("line.list.start"),when("line.charge.end")-1 do
        assert(b.tx(f).y>1.21,"Keep the radio raised through the charge on "..f)
    end
    assert(play.shot(when("word.list.gus")).id=="accuse","Show Marv naming Gus")
    local hit=when("moment.print")
    assert(when("line.list.end")<hit and when("shot.bill.end")-hit>=33,"Show the completed notice after the order")
    assert(play.shot(when("word.framed.poster")).id=="realize","See the realization")
    assert(play.row("G",when("word.framed.poster")).smile>.35,"Let Gus enjoy it")
    return "PASS Marv gives the order with the radio up, the print settles, Gus identifies the crimes and smiles at the frame up"
end
function checks.test_straighten(play)
    local d=require("house.drawing")
    local worst=0
    for _,v in ipairs{{"M",36,56},{"G",1342,1357}} do
        local actor,a,z=table.unpack(v)
        local _,r=b.wall(a)
        assert(math.abs((r*vec(1,0,0)).y)>.09,"Start crooked")
        for f=a,z do
            local o,r=b.wall(f)
            local gap=length(d.grip(play.pose(actor,f),"R",{2})-(o+r*vec(.231,-.371,.004)))
            worst=math.max(worst,gap)
            assert(gap<.016,actor.." index off corner on "..f.." by "..gap)
        end
        local _,r=b.wall(z+4)
        assert(math.abs((r*vec(1,0,0)).y)<.005,"Finish level")
    end
    return string.format("PASS both index fingers straighten their prints, worst gap %.1f mm",worst*1000)
end
function checks.test_chase(play)
    local curb=require("curb")
    local pass=when("moment.pass")
    assert(play.shot(pass).id=="pass" and math.abs(curb.car(pass).pos.x-play.row("H",pass).x)<.1,"Cross under Hank")
    local a,z=when("shot.pursuit.start"),when("shot.pursuit.end")
    local first,last
    for f=a,z-1 do
        local g,h,car=play.row("G",f),play.row("H",f),curb.car(f)
        assert(g.x<car.pos.x and car.pos.x<h.x and car.pos.z-g.z>1.2,"Keep Marv behind Gus in his own lane at "..f)
        local gap=car.pos.x-g.x
        first=first or gap
        last=gap
    end
    assert(z-a>=30 and last<first-.5,"See Marv gaining on Gus")
    local p=play.pose("H",play.N-1)
    for _,s in ipairs{"L","R"} do
        assert(p.P["wrist."..s].y<p.S.y-.2,"Hank gives up")
    end
    assert(play.row("H",play.N-1).pitch>15,"End on the hurt look")
    return string.format("PASS coupe passes Hank and closes from %.2f m to %.2f m on Gus. Hank lowers both hands.",first,last)
end
function checks.test_wrists(play)
    local function bend(k,first,last,limit)
        local worst=0
        for f=first,last do
            local p=play.pose(k,f).P
            local arm=norm(p["wrist.L"]-p["lowerarm01.L"])
            local hand=norm(p["finger3-1.L"]-p["wrist.L"])
            local angle=deg(acos(clip(dot(arm,hand),-1,1)))
            assert(angle<limit,string.format("%s left wrist bent %.1f degrees on %d",k,angle,f))
            worst=math.max(worst,angle)
        end
        return worst
    end
    local reach=bend("M",674,684,60)
    local lift=bend("M",685,707,40)
    local surrender=bend("H",1630,1655,35)
    local drop=bend("H",1735,1758,35)
    return string.format("PASS left wrist bends in degrees. Marv reaches %.1f and lifts %.1f. Hank surrenders %.1f and lowers his hand %.1f.",reach,lift,surrender,drop)
end
return checks
