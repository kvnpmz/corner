local berlin=require("berlin")
local t=require("threshold")
local toast=require("toast")
local d=require("house.drawing")
local checks={
 cast=ordered{"M","shirt","G","shirt"},
 hidden={shut="The door shuts on Gus in profile.",wood="Gus in profile facing the wood.",waiting="He speaks to the shut door in profile.",shot="Gus aims out of the driver's window.",lowered="The barrel drops below the pink window frame.",horn="The close view is on Gus pressing the centre of the wheel.",lean="The roof cuts across the driver in the coupe.",minute="We see Marv only as the prison van door opens and closes."},
 silence={{"music",0,"shot.lock.start"},{"music","shot.swap.start"},{"dialogue","line.step.end+1","line.curfew.start"},{"dialogue","line.curfew.end+1","line.mine.start"},{"dialogue","line.night.end+1"}},
 audible={{"music","shot.lock.start+1","shot.swap.start-1"},{"foley","moment.beep","moment.beep+17"}},
 lands={{"foley","moment.beep"},{"foley","moment.bang"},{"foley","moment.honk"},{"foley","moment.cheers"},{"foley","moment.click"}},
 match={0,344,724,871,1116,1213,1255,1415,1545,1595,1715,1799}
}
function checks.floor(k,f,info)
    if f>=1184 and f<1338 and k=="G" then return info.car end
    return 0
end
--- Hold the toast clear of both the opposite hand and the opposite sleeve.
function checks.crossings(f,people)
    if f<1529 or f>=1615 or not people.G or not people.M then return {} end
    local g,m=d.hand_shapes("G"),d.hand_shapes("M")
    return {
        {"Gus's hand",g.L,"Marv's hand",m.R,0},
        {"Gus",people.G.mesh,"Marv",people.M.mesh,.002}
    }
end
--- Given the two shut doors, when Gus loses patience, then each wait lasts exactly three seconds.
function checks.test_three(play)
    assert(when("moment.opens")-when("moment.shut")==90)
    assert(when("moment.honk")-when("moment.bang")==90)
    assert(play.shot(when("moment.opens")).id=="returning")
    assert(play.shot(when("moment.shut")).id=="shut")
    assert(berlin.press(1303)>.99 and berlin.press(1307)<.9 and berlin.press(1312)>.99)
    assert(when("shot.swap.start")-when("shot.lock.start")==154)
    return "PASS 90 frames from latch to return, 90 from shot to horn, two distinct presses, 154 frames in Berlin."
end
--- Given one curfew, when the box turns, then Gus identifies it and Marv explains who owes the time and why.
function checks.test_sentence(play)
    local events={}
    local arrests=0
    for _,e in ipairs(play.events) do
        local line=e.text:lower()
        events[e.id]=e
        if line:find("house arrest",1,true) then arrests=arrests+1 end
        assert(not (line:find("april") or line:find("march") or line:find("good behavior") or line:find("trial")),e.id)
    end
    local function says(id,k,words)
        assert(events[id].speaker==k and events[id].text:lower():find(words,1,true),id)
    end
    says("date","G","10 years before we can go out for a beer")
    says("curfew","M","can't go out after 6")
    says("mine","G","my ankle monitor")
    says("arrest","G","got me out of house arrest")
    says("serving","M","i'm doing your time")
    says("whole","G","all 10 years")
    says("rescuevan","M","you got 10 years for breaking me out of that prison van in berlin")
    says("keep","M","i'm keeping it")
    assert(events.offer["end"]<events.keep.start and events.keep["end"]<events.here.start)
    assert(arrests==1 and events.mine.start-events.curfew["end"]>=52)
    assert(play.shot(events.mine.start).id=="turn" and events.serving["end"]<events.whole.start)
    assert(when("shot.turn.end")-850>=38 and t.turn(850)==1 and t.cuffs(850)==1)
    assert(when("shot.freefeet.end")-when("shot.freefeet.start")>=39)
    assert(when("word.rescuevan.van")>=when("shot.lock.start") and when("word.rescuevan.berlin")<when("shot.shot.start"))
    return "PASS one house arrest, Gus's name on Marv's ankle, explicit substitution and cause, van in view on Berlin."
end
--- Given an outboard padlock, when Gus fires, then the barrel points at the lock and down before the door moves.
function checks.test_berlin(play)
    local bang=when("moment.bang")
    local o,r=berlin.pistol(bang)
    local q=berlin.target-(o+r*berlin.muzzle)
    assert(dot(q,r*X)>1 and length(cross(q,r*X))<.005)
    for f=bang,bang+17 do assert(berlin.angle(f)==0) end
    local at,down=berlin.pistol(bang+17)
    assert((down*X).y<-.85 and play.shot(bang).id=="shot" and play.shot(bang+1).id=="breaks")
    return "PASS the shot clears the van and the gun lowers before Marv appears."
end
--- Given a hidden monitor, when the black shoe crosses after six, then it trips the alarm exactly once.
function checks.test_sill(play)
    local on=false
    local count,red=0,0
    for f=when("moment.shut"),when("shot.lock.start")-1 do
        local a,r=t.foot(f)
        local out=(a+r*vec(0,.034,.21)).x<0
        if out and not on then count=count+1 end
        on=out
        if t.warning(f)>0 then
            red=red+1
            assert(out and play.shot(f).id=="alarm" and f==when("moment.beep")+red-1,"warning at "..f)
        end
        if f<784 then assert(t.cuffs(f)==0) end
    end
    assert(count==1 and not on and red==18)
    local denim,plaid=t.cuffs(1369)
    assert(denim==1 and plaid==1)
    denim,plaid=t.cuffs(1423)
    assert(denim==1 and plaid==0 and t.turn(1423)==1)
    return "PASS one crossing, 18 frames of red over the alarm, the shoe comes back and only the plaid rolls down."
end
--- Given the refusal, when they sit down, then their bottles stay in hand and meet over the brass before the pen changes hands.
function checks.test_tonight(play)
    local contact,closest=0,1
    local worst=0
    for f=when("shot.together.start"),when("shot.cheers.end")-1 do
        local rim={}
        for _,k in ipairs{"G","M"} do
            local o,r=toast.bottle(k,f)
            local side=k=="G" and "L" or "R"
            local p=play.pose(k,f)
            local grip=r.T*(d.grip(p,side)-o)
            local miss=length(vec(grip.x,0,grip.z))
            worst=math.max(worst,miss)
            assert(grip.y>.05 and grip.y<.165 and miss<.055,k.." beer grip at "..f.." gap "..miss)
            rim[k]=o+r*vec(0,.228,0)
        end
        local gap=length(rim.M-rim.G)
        assert(gap>=.0319 and rim.M.x>0 and rim.G.x<0)
        if gap<closest then closest,contact=gap,f end
    end
    assert(closest<.0321 and contact==when("moment.cheers") and contact>when("line.night.end"))
    assert(when("shot.unhook.start")-contact>=20 and when("shot.tomorrow.start")>when("moment.click"))
    local n=#play.events
    assert(play.events[n-1].speaker=="M" and play.events[n-1].text:match("right%.$"))
    assert(play.events[n].speaker=="M" and play.events[n].text:match("night%.$") and play.events[n].id=="night")
    assert(when("line.offer.start")<when("shot.cuff.start") and when("line.here.end")<when("line.right.start"))
    assert(play.N==1800 and play.N-when("shot.tomorrow.start")>=60)
    return string.format("PASS Marv closes, glass meets over brass on %d with grip centres within %.1f mm of bottle axes, two seconds on tomorrow.",contact,worst*1000)
end
return checks
