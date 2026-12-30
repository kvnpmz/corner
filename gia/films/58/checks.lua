local b = require("blocking")
local d = require("house.drawing")

local checks = {
    cast = {M="shirt", G="shirt", K={module="clerk"}, S={module="gail"}, D={module="gail"}},
    hidden = {
        belt="He finishes his answer inside the machine while only their shoes are out.",
        hands="An insert of the 2 joined hands.",
        screen="Only Gus's arm and the clerk's shoulder are in the picture while he turns the screen.",
        sweat="Gail's eyes are printed on the vinyl. She can't blink or look.",
        cuff="We look over Gus's hands at theirs. No face is in the picture.",
        bag="Only the bag, the folder and Marv's hand are in the picture."
    },
    principal = {marv1="M",weight="M",goon="M",thisone="M",tug2="M",badge="G",ride="M"},
    unaudited = {S="test_doll",D="test_passenger",K="She stands behind the counter in a jacket drawn for this film. Her legs and feet never show."},
    silence = {{"music",0,"shot.ride.start"}},
    audible = {{"music","shot.ride.start"}}
}

--- The road and the pavement outside, the hall floor everywhere else. On the moving belt they lie down and we look from above.
function checks.floor(k,f,info)
    if b.group(f)=="chute" then return -.2 end
    if b.group(f)=="kerb" then return .12 end
    if b.group(f)=="car" then return info.car end
    return 0
end

local at = b.at

local function frames(first,last,visit)
    for f=first,last-1 do visit(f) end
end

--- From the counter to "This one." only the arm he lifts may move. No blink, no breath, no look.
function checks.test_doll(play)
    local first,last = at("shot.clerk.start"),at("shot.head.start")+b.TURN[1]
    local base = play.pose("S",first)
    local moved = 0
    for f=first,last-1,3 do
        if b.group(f)=="desk" then
            local p = play.pose("S",f)
            moved = math.max(moved,length(p.H-base.H),length(p.S-base.S),length(p.R.head*vec(0,0,1)-base.R.head*vec(0,0,1)))
            assert(p.blink==0,"she blinked on frame "..f)
        end
    end
    assert(moved<.0005,"she moved "..moved.." m before This one.")
    local p = play.pose("S",at("shot.head.start")+b.TURN[2])
    local look = p.R.head*vec(0,0,1)
    local want = norm(vec(b.hold(at("shot.head.start")+b.TURN[2]).J)-p.H)
    local off = math.deg(math.acos(clip(dot(look,want),-1,1)))
    assert(off<24,"her smile ends "..off.." degrees away from the hands")
    return string.format("PASS she stands still for %d frames, then turns to within %.0f degrees of the hands",last-first,off)
end

--- The same 2 hands stay together from the belt to the cuffs, and again in the car.
local function joined(play,her,first,last,step)
    local worst,where = 0,first
    for f=first,last-1,step do
        local shot = b.shot(f)
        if b.group(f)~="plate" and shot~="bag" and shot~="lost" then
            local p,q = play.pose(her,f),play.pose("M",f)
            for _,v in ipairs{p.miss.L or 1,q.miss.R or 1} do
                if v>worst then worst,where = v,f end
            end
        end
    end
    assert(worst<.012,string.format("a hand misses the other by %.1f mm on frame %d",worst*1000,where))
    return worst
end

function checks.test_hands(play)
    local a = joined(play,"S",at("shot.belt.start"),at("shot.tug.start"),3)
    local c = joined(play,"S",at("shot.tug.start"),at("shot.bag.start"),1)
    return string.format("PASS the 2 hands never part, worst reach %.1f mm standing and %.1f mm in the pull",a*1000,c*1000)
end

function checks.test_passenger(play)
    local a = joined(play,"D",at("shot.ride.start"),at("shot.kerb.start"),2)
    assert(not play.pose("D",at("shot.ride.start")+20).bare,"Gail has lost her hat")
    assert(play.pose("S",at("shot.kerb.start")+20).bare,"the spy still wears the hat")
    return string.format("PASS Gail rides with her hat on and her hand in his, worst reach %.1f mm",a*1000)
end

--- Gail on the left and Marv on the right in every picture they share.
function checks.test_sides(play)
    local count = 0
    for f=at("shot.belt.start"),at("shot.kerb.start")-1,9 do
        local shot = play.shot(f)
        local seen = {}
        for _,k in ipairs(shot.visible) do seen[k] = true end
        local her = seen.S and "S" or seen.D and "D"
        if her and seen.M and shot.id~="bag" and shot.id~="lost" then
            local eye,aim = play.lens(f)
            eye,aim = vec(eye),vec(aim)
            local right = norm(cross(norm(aim-eye),vec(0,1,0)))
            local gap = dot(play.pose("M",f).H-play.pose(her,f).H,right)
            assert(gap>.1,string.format("Marv is %.2f m to her right on frame %d",gap,f))
            count = count+1
        end
    end
    return "PASS Gail stays left of Marv in "..count.." pictures"
end

--- The promise is made and kept in the same words.
function checks.test_promise(play)
    local words = {}
    for _,e in ipairs(play.events) do words[e.id] = e.text end
    assert(words.told==words.wouldnt and words.told=="I told her I wouldn't.","the promise changed")
    local last = play.events[#play.events]
    assert(last.id=="rhyme" and last.speaker=="M","Marv's rhyme must be the last line")
    return "PASS the promise comes twice, word for word, and the rhyme is last"
end

--- His fingers are on the folder from the moment it moves until it has left the picture.
function checks.test_folder(play)
    local first,last = at("shot.bag.start")+b.TAKE,at("shot.bag.start")+b.TAKE+10
    local worst,where = 0,first
    for f=first,last do
        local miss = play.pose("M",f).miss.L
        if miss>worst then worst,where = miss,f end
    end
    assert(worst<.012,string.format("his hand is %.0f mm from the folder on frame %d",worst*1000,where))
    return string.format("PASS he carries the folder for %d frames, worst reach %.1f mm",last-first,worst*1000)
end

--- Both lean away and the chain between them is all that is left.
function checks.test_apart(play)
    local f = at("shot.kerb.start")+30
    local s,g = play.pose("S",f),play.pose("G",f)
    assert(s.S[1]<b.PAIR.S-.15 and g.S[1]>b.PAIR.G+.15,"they are not leaning away")
    local gap = length(b.cuff_on(s,"L",vec(0,.2,1))-b.cuff_on(g,"R",vec(0,.2,1)))
    assert(gap>.18 and gap<.42,"the chain would have to be "..gap.." m long")
    assert(s.miss.L<.012 and g.miss.R<.012,"an arm falls short of the chain")
    return string.format("PASS they lean apart on %.0f cm of chain",gap*100)
end

--- The keys run through "I goon." and are gone after "This one."
function checks.check_stems(events,s)
    local foley = s.stem("foley")
    local function level(first,last) return s.db(s.slice(foley,first*1600,last*1600)) end
    local typing = level(at("line.goon.end")+4,at("line.well.start")-12)
    local nothing = level(b.STOP()+3,at("shot.head.start")+6)
    assert(typing>-52,"the typing can't be heard after I goon, "..typing.." dB")
    assert(nothing<typing-18,"something is still ticking after This one, "..nothing.." dB")
end

return checks
