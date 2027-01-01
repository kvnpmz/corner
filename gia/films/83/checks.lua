local B=require("brass")
local H=require("business")
local audio=require("house.audio")
local d=require("house.drawing")
local checks={
    cast=ordered{"M","shirt","G","shirt"},
    hidden={clean="The frame isolates the print and wiping hand below Gus's chin.",flash="Marv's right sleeve, hand and pistol above the mound fill this insert.",proof="Over the shoulder we see the message and hand. Gus reads his father's accusation off camera."},
    lands={{"foley","moment.shutter"},{"foley","moment.bang"},{"foley","moment.brass"},{"foley","moment.ring"},{"foley","moment.last"}},
    silence={{"music",0,"shot.skyline.start"},{"music","shot.works.start"},{"dialogue","line.clue.end+1","line.bag.start"},{"dialogue","line.time.end+1"}},
    audible={{"music","shot.skyline.start+2","shot.deaf.end-2"},{"foley","moment.bang","moment.bang+6"},{"foley","moment.brass","moment.brass+6"}},
    match={0,110,189,212,380,417,641,650,654,672,687,780,1020,1220,1275,1502,1565,1625}
}
--- Given the whole rehearsal, when Marv finishes "inside", cut in the silence before his next sentence.
function checks.repair(id,name,raw)
    assert(id=="inside" and name=="firstsentence")
    return audio.slice(raw,0,48*audio.spf)
end
--- Given a vacant work site, when Marv fires, then only the dirt is downrange and the casing falls into the bag behind the muzzle.
function checks.test_catch(play)
    local f=when("moment.bang")
    local q=play.shot(f)
    assert(q.id=="flash" and q.set=="lot" and #q.visible==1 and q.visible[1]=="M")
    local o,r,w=B.gun(0)
    local muzzle=o+r*vec(.108,.12,0)
    local target=B.impact()
    assert(target[2]<muzzle[2] and target[1]>muzzle[1] and muzzle[1]>w[1])
    assert(dot(norm(target-muzzle),r*X)>.999)
    assert(B.lip[3]-muzzle[3]>.59 and B.lip[1]<muzzle[1])
    assert(B.shell(22)[2]>B.lip[2] and length(B.shell(23)-B.lip)<.001 and B.shell(24)[2]<B.lip[2])
    assert(play.shot(when("moment.brass")).id=="drop")
    return "PASS muzzle down and away, mound in line, brass crosses bag opening in the drop insert."
end
--- Given the incriminating wipe, when Dad's message arrives, then the same rag returns before Gus reads the charge.
function checks.test_exhibit(play)
    local a=H.wipe(177)
    local b=H.wipe(201)
    assert(a[1]<-.435 and b[1]>-.275 and math.abs(a[3]-b[3])<.001)
    assert(play.shot(when("moment.shutter")).id=="snap")
    assert(when("moment.ring")>when("line.calls.end"))
    assert(play.shot(when("line.photo.start")).id=="proof")
    assert(when("line.charge.start")<when("shot.proof.end"))
    local last=play.events[#play.events]
    assert(last.speaker=="M" and last.id=="time" and last.text=="I do the crime. You get quality time.")
    assert(last["end"]<when("moment.last"))
    return "PASS rag crosses palm, shutter before phone, photo through charge, rhyme before the second shutter."
end
function checks.crossings(f,people)
    if people.M and people.G then return {{"Gus",people.G.mesh,"Marv",people.M.mesh,.002}} end
    if people.G and f>=1166 and f<1524 then
        local where,r=H.phone(f)
        local glass=d.shape(function(m) m:at(where,r,H.glass) end)
        local body=d.shape(function(m) m:at(where,r,H.back) end)
        local hand=d.hand_shapes("G").R
        return {{"Gus's hand",hand,"phone glass",glass,0},{"Gus's hand",hand,"phone case",body,.003}}
    end
    return {}
end
return checks
