local fair=require("fair")
local after=fair.after
local bird=require("mallard")
local b=require("bureau")
local c={
    cast=ordered{"M",{module="pencil"},"G","shirt","R",{adapter="women",seed=1806}},
    principal={business="G"},
    match={0,66,120,254,281,397,486,517,825,950,1036,1152,1194,1217,1226,1248,1295,after(1171),after(1264),after(1362),after(1533),after(1583),after(1603)},
    lands={{"foley",273*1600},{"foley",493*1600},{"foley","moment.bang"},{"foley","moment.firstHit"},{"foley","moment.secondHit"},{"foley",after(1343)*1600},{"foley",after(1581)*1600}},
    silence={{"music",0,"shot.lodgings.start"},{"music","shot.spin.start"},{"dialogue","shot.fairground.start","shot.trophy.end"},{"dialogue","line.price.end+1"}},
    audible={{"music",232*1600,272*1600},{"foley",471*1600,495*1600},{"foley","moment.bang","moment.bang+3"}}
}
--- Given a witness without a bed, when Marv rejects the house, then the cost of delay is clear before the first ten seconds.
function c.test_tour(play)
    local lines={}
    for _,e in ipairs(play.events) do lines[e.id]=e end
    assert(lines.wood.speaker=="G" and lines.wood.text:find("goon") and lines.witness["end"]<300)
    assert(play.shot(when("word.witness.car")).id=="lodgings")
    assert(lines.tomorrow["end"]<lines.agent.start and lines.bald["end"]<lines.twice.start)
    assert(lines.same.start<when("shot.first.start") and when("shot.third.end")<lines.yours.start)
    assert(lines.partner["end"]<lines.supper.start and lines.supper["end"]<lines.house.start and lines.house["end"]<lines.sold.start)
    return "PASS the car lands in the first ten seconds, the three earlier listings precede recognition, dinner and sale."
end
--- Given the decoy, when the realtor turns and shuts him away, then his keyhole stays visible until Marv calls it.
function c.test_decoy(play)
    assert(b.spin(273)<23 and b.spin(302)>180)
    assert(play.shot(when("word.mirror.mirror")).id=="reflection")
    assert(b.slide(471)>.4 and b.slide(493)<.002)
    assert(play.shot(when("line.keyhole.start")).id=="watchful")
    assert(b.slide(1343)>.4 and play.shot(after(1353)).id=="releaseBird")
    return "PASS turned before the reflection, shut for Keyhole, open for the return."
end
--- Given an unblinking witness, when the price is paid, then only a silent wink follows the rhyme.
function c.test_wink(play)
    local n=#play.events
    local cost=play.events[n]
    assert(cost.speaker=="M" and cost.text=="I bought a duck for $2.99.")
    assert(play.events[n-1].text:find("wine") and cost["end"]<after(1570))
    for f=0,after(1577) do assert(bird.shut(fair.home(f))==0) end
    assert(play.shot(after(1581)).id=="wink" and bird.shut(fair.home(after(1581)))==1 and bird.shut(fair.home(play.N-1))==0)
    return "PASS wine, two ninety nine, then the eyelid closes and reopens without more dialogue."
end
--- Given Marv alone at the gallery, when the flash fires, then only the wooden rack is downrange.
function c.test_carnival(play)
    assert(when("line.partner.end")<=fair.start and fair.after(fair.start)<when("line.supper.start"))
    local bang=when("moment.bang")
    local o,r=fair.prop(bang)
    local nozzle=o+r*vec(.108,.1197,0)
    for _,x in ipairs{-fair.width,0,fair.width} do
        local gap=fair.target(x,0,0)-nozzle
        assert(dot(gap,r*X)>1.5 and length(cross(gap,r*X))<.001,"miss at "..x)
    end
    local wrist,prize=0,0
    for f=fair.start,fair.after(fair.start)-1 do
        local shot=play.shot(f)
        if shot.set=="range" then
            assert(#shot.visible==0)
        else
            assert(#shot.visible==1 and shot.visible[1]=="M")
            local p=play.pose("M",f)
            if shot.id=="cork" then
                local a,b=fair.prop(f)
                for side,pos in pairs{R={-.163,.055,.03},L={-.134,-.001,-.08}} do
                    wrist=math.max(wrist,length(a+b*pos-p.P["wrist."..side]))
                end
                assert(p.H.z<nozzle.z)
            else
                local a,b=fair.base(f)
                for _,s in ipairs{-1,1} do
                    local side=s<0 and "R" or "L"
                    local hand=p.P["wrist."..side]+p.R["wrist."..side]*require("house.drawing").reach_of(side,"cup","palm")
                    prize=math.max(prize,length(a+b*vec(-s*.148,-.11,-.065)-hand))
                end
            end
        end
    end
    assert(wrist<.002 and prize<.002,string.format("grip gaps %.2f mm and %.2f mm",wrist*1000,prize*1000))
    return string.format("PASS empty lane on frame %d, wrists and prize within %.2f mm and %.2f mm.",bang,wrist*1000,prize*1000)
end
--- Given two hinged targets, when the dart passes, then only the duck is left standing and Marv receives it.
function c.test_duck(play)
    for _,t in ipairs{fair.left,fair.right} do
        assert(fair.fall(t-8,t)==0 and fair.fall(t+12,t)<-80)
    end
    local low=0
    for f=fair.left,fair.right do
        local a,r=fair.dodge(f)
        local head=a+r*vec(.094,.19,0)
        if math.abs(fair.dart(f)-head.x)<.105 then
            assert(head.y+.062<-.043,"duck needs to clear the cork on "..f)
            low=low+1
        end
    end
    local a,r=fair.dodge(fair.prize-1)
    assert(low>4 and (a+r*vec(.094,.19,0)).y>-.022)
    assert(play.shot(fair.prize).id=="trophy" and play.shot(after(fair.start)).id=="terms")
    return "PASS both hinges down, duck clear of the dart and back up for the prize before the dinner invitation."
end
return c
