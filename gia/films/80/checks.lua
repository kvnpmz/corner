local b=require("business")
local t=require("target")
local y=require("yard")
local checks={sights={{"M",{-.545,1.49,9.5},{938,1048},6},{"G",{-.35,1.707,.11},{151,316,435,658},6}},
    silence={{"music",0,"shot.motor.start"}},
    cast={M="shirt",G="shirt"},
    hidden={name="The insert follows Gus's fingertip into the signature box.",muzzle="Only the two hands and pistol are in frame.",arm="Side profile with the full reach and sight line visible."}}
function checks.floor(k,f,info)
    return f>=1370 and info.car or 0
end
function checks.test_lane(play)
    local f=when("moment.bang")
    local o,dir=b.aim(f)
    local miss=length(cross(t.at-o,dir))
    assert(dot(t.at-o,dir)>8 and miss<.001,"Pistol misses centre at the flash")
    for i=f-8,f+2 do
        assert(#play.shot(i).visible==1 and play.shot(i).visible[1]=="M","Another agent in the lane")
        local wrist=play.pose("M",i).P["wrist.R"]
        local pos,rot=b.gun(i)
        assert(length(wrist-pos-rot*vec(-.163,.055,.03))<.008,"Lost grip on frame "..i)
    end
    assert(t.lift(f)==0 and t.lift(f+25)>.99,"Unmask the target only after the shot")
    return "PASS both agents behind the empty lane, Marv alone on screen at discharge, button centered"
end
function checks.test_evidence(play)
    local error=0
    for f=527,545 do
        local o,r=b.board(f)
        local q=r.T*(require("house.drawing").grip(play.pose("G",f),"R",{2})-o)
        error=math.max(error,length(q-vec(-.04,-.082,.023)))
    end
    assert(error<.012,"Gus must be able to point at the M, gap "..error)
    assert(when("line.none.end")<when("line.all.start") and when("line.sounds.end")<when("moment.bang") and when("moment.bang")<when("line.score.start"),"Work rule, long walk, shot, result")
    return string.format("PASS time sheet signed before the loophole, fingertip error %.2f mm",1000*error)
end
function checks.test_seats(play)
    local last=play.events[#play.events]
    assert(last.id=="side" and last.speaker=="M" and last.text=="I goon on the passenger side.","Marv has the last word")
    local f=when("shot.both.start")
    assert(play.pose("G",f).H.x>.2 and play.pose("M",f).H.x<-.2,"Keep the agent on the correct side")
    assert(y.shade(when("line.side.end"))<.001 and y.shade(play.N-1)>.99,"Wait for the rhyme before giving him privacy")
    return "PASS Gus driving, passenger shade after Marv says side"
end
return checks
