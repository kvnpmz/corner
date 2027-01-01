local signals=require("signals")
local press=require("press")
local d=require("house.drawing")
local c={cast=ordered{"M","shirt","G","shirt","E",{adapter="formal",seed=7807}},
 hidden={power="Only the engineer's throttle hand is in this insert."},
 match={0,54,105,145,331,461,563,641,746,856,916,926,929,954,981,1018,1045,1090,1224,1463,1538,1595},
 silence={{"music","shot.arrival.start","shot.empty.start"},{"dialogue","line.cap.end+1","line.train.start"},{"dialogue","line.freight.end+1"}},
 audible={{"music",1600*130,1600*275},{"foley","moment.bang","moment.bang+9"},{"foley","moment.pearl","moment.pearl+6"}},
 lands={{"foley","moment.bang"},{"foley","moment.brake"},{"foley","moment.pearl"}}}
--- Given a line held for a break, when Gus counts the cost, then the operation and the customer's complaint belong to the same agent.
function c.test_priority(play)
    local words={}
    for _,e in ipairs(play.events) do words[e.id]=e end
    assert(play.shot(0).id=="red" and words.closed.start==1 and words.closed.text:find("goon break"))
    assert(words.cost["end"]<300 and words.cost.text:find("$1 million",1,true))
    assert(words.inches.text:find("3 inches") and words.over.text:find("4") and words.cap["end"]<signals.bang)
    local last=play.events[#play.events]
    assert(last.id=="freight" and last.speaker=="M" and last.text:find("holding up the freight"))
    assert(words.eight.text:find("by 8") and words.eight.speaker==last.speaker)
    assert(play.shot(play.N-1).id=="delivery" and play.N-last["end"]>54)
    return "PASS the shutdown costs a million before ten seconds, with the eight and freight complaint last over Marv's delivery."
end
--- Given the starter on the outside, when the report sounds, then the bore points up beyond the people and the engineer responds after the shot.
function c.test_starter(play)
    local at=signals.bang
    for t=at,at+4 do
        local o,R,W=signals.pistol(t)
        local q=o+R*signals.muzzle
        local p=play.pose("M",t)
        assert(play.shot(t).id=="starter" and #play.shot(t).visible==1)
        assert(q.x<-.71 and q.y>1.84 and (R*X).y>.95 and (R*X).x<0)
        assert(length(p.P["wrist.R"]-W)<.008,"Starter grip at "..t)
    end
    local err=0
    for t=944,964 do
        local contact=d.grip(play.pose("E",t),"R")
        err=math.max(err,length(contact-signals.lever(t)))
    end
    assert(err<.052,"Throttle hand drift "..err)
    assert(signals.lever(944).z+.15<signals.lever(957).z and press.distance(955)==0)
    return string.format("PASS the only shot points into open sky. The engineer advances the handle after the flash with at most %.1f mm to his grip centre.",err*1000)
end
--- Given the short stop, when the wheel rolls, then the foil collapses, the hinged top stays clear and one bead swells after the brakes.
function c.test_wheel(play)
    assert(play.shot(1022).id=="halt" and play.shot(1023).id=="pinch")
    for f=0,1022,1 do assert(play.shot(f).set~="rail") end
    local last=0
    for t=950,1120 do
        local v=press.distance(t)
        assert(v>=last and v<=.07621)
        last=v
    end
    assert(math.abs(last-3*.0254)<.000001)
    assert(press.height(1056,.056)<.65*press.height(1023,.056))
    local cap=vec(.016,0,.033)+ry(-39)*vec(press.cap,.0086,0)
    assert(cap.z-.01>.061)
    assert(press.bead(1050)==0 and press.bead(1088)>.98 and press.bead(1211)==1)
    return "PASS full three inches toward the intact open lid. The fist comes before the rail angle. The drop appears at the stop and remains on the spout."
end
return c
