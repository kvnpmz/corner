local night=require("night")
local b=require("blocking")
local room=require("room")
local checks={
    cast=ordered{"M","shirt","G","shirt","K",{module="keith"},"R",{module="keith"},"I",{module="keith"}},
    hidden={
        writes="Only Gus's pen hand and his page are in the picture.",
        inside="The open lunch box fills the frame.",
        open="Profiles at opposite edges of the table, with Keith small at the far end.",
        copy="Wide view down the table so we see Keith put up his hand between them.",
        car="Gus is seen through the tinted windshield, below Marv's shadow.",
        idle="The mirrored night and day views keep Gus behind the windshield.",
        empty="The coupe's fuel gauge and clock fill the picture.",
        dawn="The locked view through the glass now includes the audience above the car."
    },
    principal={mirror="M"},
    silence={{"music",0,"shot.car.start"},{"music","shot.dawn.start"},{"dialogue","line.rhyme.end"}},
    audible={{"music","shot.car.start","shot.dawn.start"},{"foley","shot.noon.start","shot.noon.start+45"}},
    lands={{"foley","moment.bang"}},
    match={0,641,1123,1256,1458,1500,1576,1655,1688,1729,1772}
}

function checks.floor(k,f,info)
    if k=="G" and b.set(f)=="drive" then return info.car+b.car(f).pos[2] end
    return 0
end

--- Given the latched lunch box, when he guesses, then leave the door untouched until the single shot.
function checks.test_handle(play)
    local bang=when("moment.bang")
    local o,R=b.pistol(bang)
    local muzzle,way=o+R*b.MUZZLE,R*vec(1,0,0)
    local function clear(q)
        local v=q-muzzle
        return length(v-way*math.max(0,dot(v,way)))
    end
    local miss=clear(room.HANDLE+vec(.055,0,0))
    assert(miss<.025,"Barrel misses the brass by "..miss)
    local gap,behind=3,3
    for _,key in ipairs{"M","K"} do
        local p=play.pose(key,bang).P
        for _,joint in ipairs{"head","neck01","spine01","root","wrist.L","wrist.R","lowerarm01.L","lowerarm01.R","upperarm01.L","upperarm01.R","finger2-3.L"} do
            gap=math.min(gap,clear(p[joint]))
        end
        for i=2,5 do
            local q=p["finger"..i.."-3.R"]
            if key=="K" then gap=math.min(gap,clear(q))
            else behind=math.min(behind,dot(muzzle-q,way)) end
        end
    end
    assert(behind>.080,"Fingers on the grip must stay behind the muzzle, distance "..behind)
    assert(gap>.15,"Shot too close to somebody at "..gap)
    assert(bang-when("line.ten.end")>=36,"Allow time for 10 minutes to pass without comment")
    return string.format("PASS shot within %.1f mm of the handle and %.0f mm clear of both men, trigger hand fingers %.0f mm behind muzzle at frame %d",1000*miss,1000*gap,1000*behind,bang)
end

--- Given Keith's routine, when Marv reaches the mob desk, then his lid copies Keith's gesture before the check mark.
function checks.test_copy(play)
    local start=when("shot.desk.start")
    for t=0,17 do
        local keith=b.lid(when("line.where.end")+3+t)
        assert(keith==b.lid(start+1+t),"Marv misses Keith's timing")
        if t==8 then assert(keith>=15,"Neither man checked the box") end
    end
    for f=when("line.long.start"),when("moment.bang") do
        local _,_,open,o=b.box(f)
        assert(o.latched and open==0,"Keith can look up his last answer")
    end
    assert(when("moment.tick")>=start+18 and when("moment.tick")+8<when("moment.slide"),"The pen must tick question 1 before uncovering 2")
    assert(when("moment.slide")+13<when("word.hobbies.tell") and when("moment.away")+24<when("line.answer.start"),"Read the question and set down the box before replying")
    return "PASS identical peeks, Keith guesses with the lid latched, the tick precedes the slide and Marv answers unaided"
end

--- Given the faces under the lid, when it springs open, then name both the informant and the crime before the interview.
function checks.test_reveal(play)
    local a=when("line.spy.start")
    local k=when("word.spy.he")
    assert(play.shot(a).id=="inside" and b.sprung(a)>177 and k-a>=32,"Hold the open lid through the identification")
    assert(play.shot(k).id=="book" and when("line.spy.end")<when("shot.car.start"),"Show Gus explaining before the change of scene")
    local spy=play.events[#play.events-6]
    assert(spy.id=="spy" and spy.speaker=="G" and spy.text=="Keith's the spy. He gave the mob our agents' names.","Gus must identify Keith and name the leak")
    return "PASS the portraits precede the spoken identification and Gus gives the explanation on screen"
end

--- Given the first question cleared, when the interviewer asks the next, then the last two lines belong to Marv alone.
function checks.test_rhyme(play)
    local e=play.events
    local pass,ask,answer,rhyme=e[#e-3],e[#e-2],e[#e-1],e[#e]
    assert(pass.speaker=="I" and pass.id=="pass" and ask.speaker=="I" and ask.text=="Question 2. Tell me about your hobbies.","Hear the interviewer pass Marv and ask about hobbies")
    assert(play.shot(pass.start).id=="desk" and play.shot(ask.start).id=="desk","The questions must come from the real desk")
    assert(answer.speaker=="M" and answer.text=="I goon." and rhyme.speaker=="M" and rhyme.id=="rhyme" and rhyme.text:match("tomorrow at noon%.$"),"Keep Marv's couplet together")
    assert(play.shot(answer.start).id=="answer" and play.shot(rhyme.start).id=="answer" and rhyme.start-answer["end"]<=12,"Keep the couplet in one thought in the interview")
    return "PASS the interviewer asks question 2 and Marv closes with goon and noon"
end

--- Given Gus leaves the car running, when tomorrow comes, then the coupe dies before the interview ends.
function checks.test_tomorrow(play)
    local day,dead,last=when("shot.dawn.start"),when("moment.dead"),when("shot.noon.start")
    assert(day-when("line.rhyme.end")<=6 and day>when("line.rhyme.end"),"Daylight must answer the last word")
    assert(b.running(day-1)==1 and b.beams(day)>0 and b.beams(dead+6)==0 and b.running(dead+6)==0,"Match the running car and stop it in daylight")
    assert(night.fuel(31)>51 and play.shot(dead+6).id=="dawn" and play.shot(play.N-1).id=="noon","Show the empty tank and return to the desk")
    assert(play.N-last>=48 and #b.MOB>=4,"Leave time for the audience and another point")
    local high,low,travel=0,1,0
    for f=last,play.N-1 do
        local jaw=play.pose("M",f).talk
        high,low=math.max(high,jaw),math.min(low,jaw)
        if f>last then travel=travel+length(night.note(f-last)-night.note(f-last-1)) end
    end
    assert(high-low>.6 and travel>.35,"Marv must still be talking and the pen still moving")
    return "PASS matched coupe, engine out, empty gauge and another "..(play.N-last).." frames of conversation"
end

return checks
