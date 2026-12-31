local a=require("acting")
local final=require("final")
local v=require("victory")
local delay=final.extra
local checks={cast=ordered{"M","shirt","G","shirt","T",{adapter="formal",seed=7213,tie=false,band="8d2028",cuffs="932124",ring=false}},
 hidden={stake="Macro of Gus opening his hand over the brass tray.",phone="Only the black sleeve, hand and phone are in this insert.",reclaim="Marv picks up his phone in the same tight hand insert."}}
checks.match={0,37,69,151,243,353,452,535,597,724,817,992,1208,1245,1278,
    final.pop,final.pop+2,final.award,final.land,final.land+10,1354+delay,1367+delay,1394+delay,1465+delay,1573+delay,1622+delay}
checks.lands={{"foley","moment.ring"},{"foley","moment.crack"},{"foley","moment.rest"},{"foley","moment.lock"},{"foley","moment.bell"},{"foley","moment.hit"},{"foley","moment.pop"},{"foley","moment.crown"},{"foley","moment.lift"},{"foley","moment.skip"}}
checks.silence={{"music","line.left.start","moment.hit"},{"dialogue","line.save.end+1","line.pin.start-1"},{"dialogue","line.next.end+1"}}
--- Given a wager on the right arm, when Gus doubles his bid, then both fans are up before the champion agrees only to a ride.
function checks.test_offers(play)
    local o=a.key(47)
    assert(o.y<1.14 and o.x<-.19)
    local first,second=play.pose("T",766),play.pose("T",774)
    assert(length(first.R.head*Z-second.R.head*Z)>.31)
    for _,entry in ipairs{{736,1},{824,2},{939,0}} do
        local total=0
        for _,s in ipairs{-1,1} do
            local _,_,lift=a.cash(entry[1],s)
            if lift>.95 then total=total+1 end
        end
        assert(total==entry[2])
    end
    assert((play.pose("T",992).R.head*Z).y < (play.pose("T",984).R.head*Z).y-.15)
    return "PASS the keys stay down, the bid goes from five to ten hundreds, then the nod after the ride request."
end
--- Given both elbows on their pads, when Marv rolls the clasp, then only the champion's left cuff lands on the near pad.
function checks.test_pin(play)
    local miss,wide=0,0
    for f=1244,final.salute-1 do
        assert(play.shot(f).id=="wrestle")
        for _,s in ipairs{-1,1} do
            local p=play.pose(s==1 and "M" or "T",f)
            local w,e=a.lock(f,s)
            miss=math.max(miss,length(p.P["wrist.L"]-w))
            wide=math.max(wide,length(p.P["lowerarm01.L"]-e))
        end
    end
    local t=play.pose("T",1278).P["wrist.L"]
    local m=play.pose("M",1278).P["wrist.L"]
    assert(t.z<-.2 and t.y<1.216 and m.y>t.y+.035)
    assert(miss<.002 and wide<.025,"wrist error "..miss.." elbow travel "..wide)
    return "PASS both left wrists on one arc through the bell and impact. Peak elbow error in mm "..math.floor(wide*1000+.5)
end
--- Given the phone in Marv's left hand, when the bell sounds, then the phone stays on the ledge until he picks it up to finish his rhyme.
function checks.test_shift(play)
    local o=a.phone(1211)
    for f=1211,1360+delay do assert(length(o-a.phone(f))<.0001) end
    for _,f in ipairs{1191,1211,1360+delay,1390+delay,1571+delay,1619+delay} do
        local p=play.pose("M",f)
        assert(length(p.P["wrist.L"]-a.phone(f))<.158,"phone at "..f)
    end
    local events=play.events
    local done,nextLine=events[#events-1],events[#events]
    assert(done.speaker=="M" and nextLine.speaker=="M" and done.text:find("done%.$") and nextLine.text:find("one%.$"))
    assert(nextLine["end"]<when("moment.skip"))
    return "PASS the phone stands still for the bout and returns to the left hand before done and one."
end
--- Given the pin, when the trophy fires upward alone, then only the unattended phone earns the crown.
function checks.test_victory(play)
    local pop,land=when("moment.pop"),when("moment.crown")
    assert(play.shot(when("moment.hit")).id=="wrestle" and when("moment.hit")<pop)
    for f=final.salute,land+17 do
        local shot=play.shot(f)
        assert(#shot.visible==0,"keep the two inserts clear of people")
        if f<final.award then
            local _,r=v.gun(f)
            assert(shot.set=="rostrum" and (r*X).y>.78)
        else
            assert(shot.id=="award")
        end
    end
    local o,r=v.gun(pop)
    local _,kick=v.gun(pop+2)
    assert(length((r-kick)*X)>.2 and length(v.prize(pop)-(o+r*vec(.108,.1197,0)))<.0001)
    assert(v.prize(pop+5).y>v.prize(pop).y+.08 and v.prize(land-1).y>v.prize(land).y+.02)
    for f=land,play.N-1 do
        local ph,rot=a.phone(f)
        local gap=length(v.prize(f)-(ph+rot*vec(0,.0835,0)))
        assert(gap<((f>land and f<land+5) and .01 or .0001),"crown slipped at "..f)
    end
    assert(when("line.pin.start")>land+17 and play.N<1800)
    return "PASS one upward discharge on the empty rostrum, recoil, crown seated and held clear of speech, then carried to the last frame."
end
return checks
