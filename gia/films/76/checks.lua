local r=require("rites")
local v=require("volley")
local brass=require("brass")
local c={
    cast=ordered{"M","shirt","G","shirt"},
    principal={service="M"},
    match={0,143,325,692,784,973,1014,1053,1161,1255,1392,1454,1482,1510,1541,1575},
    silence={{"music",0},{"dialogue","line.brass.end+1"}},
    lands={{"foley","moment.returning"},{"foley","moment.first"},{"foley","moment.second"},{"foley","moment.third"}},
    audible={{"foley","moment.spring","moment.spring+8"}}
}
--- Given a refusal, when the witness supplies the service record, then Gus delivers the eulogy to the family before Marv calls the shots.
function c.test_service(play)
    local t={}
    for _,e in ipairs(play.events) do t[e.id]=e end
    assert(#play.shots==1 and play.shot(0).id==play.shot(play.N-1).id)
    assert(t.honors.start<=1 and t.country["end"]<300 and t.family.text:find("kids"))
    assert(t.honors.text:find("goon lotion") and t.honors.text:find("gun salute"))
    assert(t.repairs["end"]<t.quiet.start and t.dallas.start-t.quiet["end"]>=24)
    assert(t.miss["end"]<t.rest.start and t.bullet.text:find("stopped the bullet"))
    assert(t.saved.start>t.bullet["end"] and t.kids.speaker=="G" and t.kids.start>t.saved["end"])
    assert(t.kids.text:find("dad") and t.squeak.text:find("miss that squeak"))
    local last=play.events[#play.events]
    assert(last.id=="brass" and last.speaker=="M" and last.text=="He saved your ass. Now rain some brass.")
    assert(r.shots[1]-last["end"]>=15)
    return "PASS one locked service. Refusal and test before 10 seconds. The bullet earns the eulogy. Ass and brass precede every report."
end
--- Given a covered wound, when Marv lifts the pump, then its reverse faces the lens and the same base returns to the flag.
function c.test_reveal(play)
    local eye=vec(0,1.59,2.53)
    local j=ry(116)*Z
    local worst=0
    for f=0,play.N-1,4 do
        local p,R=r.pump(f)
        local front=norm(eye-p)
        assert(p.y>=1.0259)
        if f<976 then assert(dot(front,R*Z)>.9 and dot(front,R*j)<0) end
        if f>=1044 and f<=1120 then assert(dot(front,R*j)>.94 and p.y>1.176) end
        if f>1161 then assert(length(p-r.base)<.001 and dot(front,R*j)>.94) end
        if f>=980 and f<=1160 then
            local g=require("house.drawing").grip(play.pose("M",f),"R")
            worst=math.max(worst,length(g-(p+R*vec(0,.223,0))))
        end
    end
    assert(worst<.065,"Hand slipped from the dispenser by "..worst)
    return string.format("PASS the labeled side faces us until Dallas. Marv holds the neck within %.1f mm, shows the slug and sets it back on the cloth.",worst*1000)
end
--- Given the salute, when each round fires, then the muzzle is above the heads, the cases fall on the bier and the last one depresses the spring.
function c.test_salute(play)
    for i,f in ipairs(r.shots) do
        local o,R=r.pistol(f)
        local muzzle=o+R*r.muzzle
        assert(muzzle.x<-.316 and muzzle.y>1.819 and (R*X).y>.965)
        local peak=v.flight(f+7,i)
        local hit=v.flight(v.lands[i],i)
        assert(peak.y>muzzle.y and math.abs(hit.x)<.106)
        if i<3 then assert(math.abs(hit.y-1.038)<.001) else
            local a,B=r.pump(v.lands[i])
            assert(length(hit-(a+B*vec(0,.314,0)))<.012)
            assert(brass.press(v.lands[i])==0 and brass.press(1541)>.99 and brass.press(1560)<.001)
        end
    end
    return "PASS three bores up and clear, three case landings, one pump stroke after the last case reaches it."
end
return c
