local a=require("acting")
local checks={cast=ordered{"M","shirt","G","shirt","T",{adapter="formal",seed=7213,tie=false,band="8d2028",cuffs="932124",ring=false}},
 hidden={stake="Macro of Gus opening his hand over the brass tray.",phone="Only the black sleeve, hand and phone are in this insert.",reclaim="Marv picks up his phone in the same tight hand insert."}}
checks.match={0,37,69,151,243,353,452,535,597,724,817,992,1208,1245,1278,1354,1465,1573,1622}
checks.lands={{"foley","moment.ring"},{"foley","moment.crack"},{"foley","moment.rest"},{"foley","moment.lock"},{"foley","moment.bell"},{"foley","moment.hit"},{"foley","moment.lift"},{"foley","moment.skip"}}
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
    for f=1244,1302 do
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
    for f=1211,1360 do assert(length(o-a.phone(f))<.0001) end
    for _,f in ipairs{1191,1211,1360,1390,1571,1619} do
        local p=play.pose("M",f)
        assert(length(p.P["wrist.L"]-a.phone(f))<.158,"phone at "..f)
    end
    local events=play.events
    local done,nextLine=events[#events-1],events[#events]
    assert(done.speaker=="M" and nextLine.speaker=="M" and done.text:find("done%.$") and nextLine.text:find("one%.$"))
    assert(nextLine["end"]<when("moment.skip"))
    return "PASS the phone stands still for the bout and returns to the left hand before done and one."
end
return checks
