local d = require("house.drawing")
local b = require("blocking")
local crowd = require("crowd")
local prop = require("things")

local checks = {
    cast=ordered{ "M","shirt","G","shirt","D",{module="director"} },
    principal={open="G",offered="M",call="G",pat="G",last="M"},
    hidden={
        bang="Both men are small behind the car window and Gus looks away from us.",
        night="Marv's head is turned to his own window, Gus has the binoculars up and both are small in the picture that comes 3 times.",
        radio="Only Gus's hand is in the shot.",
        dark="We sit behind both men.",
        reveal="We sit behind both men.",
        crowd="The Director is a small figure among the whole agency and has ordinary brown eyes."
    },

    silence={{"music","moment.off+1"},{"dialogue","line.rhyme.end+2"}},
    audible={{"music",0,"moment.off-1"},{"foley","moment.beams"}},
    lands={{"foley","moment.bang-1"},{"foley","moment.off"},{"foley","moment.first"}}
}


--- Everything a hand holds, and every hand that goes near the other man. Their sleeves touch on the seat, and their hands brush past each other while the handset goes from one to the other.
function checks.crossings(f,people)
    local list = {}
    local M,G = people.M,people.G
    local shot = d.shot(f).id
    local pass = b.during(f,"shot.call.start","shot.call.start+16") and .014 or .010
    if M and G then list[#list+1] = {"Marv",M.mesh,"Gus",G.shapes.bare,pass} end
    local function drawn(at,R,draw) return d.shape(function(m) m:at(at,R,function() draw(m) end) end) end
    if G then
        local o,R = b.glasses(d.pose("G",f),f)
        if o then
            local shape,hands = drawn(o,R,prop.binoculars),d.hand_shapes("G")
            list[#list+1] = {"Gus's left hand",hands.L,"binoculars",shape,.009}
            if shot=="bang" then list[#list+1] = {"Gus's right hand",hands.R,"binoculars",shape,.009} end
        end
        if shot=="call" then
            local q,Q,who = b.handset(f)
            local shape = drawn(q,Q,prop.handset)
            list[#list+1] = {"Gus",G.shapes.bare,"handset",shape,pass}
            if M and who=="M" then list[#list+1] = {"Marv",M.mesh,"handset",shape,pass} end
        end
    end
    return list
end

local function spoken(play)
    local lines = {}
    for _,e in ipairs(play.events) do lines[e.id] = e end
    return lines
end

--- Where a point falls in the picture. Both run from 0 to 1, across from the left and down from the top.
local function framed(play,f,q)
    local eye,aim,angle = play.lens(f)
    local ahead = norm(aim-eye)
    local right = norm(cross(ahead,vec(0,1,0)))
    local up = cross(right,ahead)
    local v = q-eye
    local half = math.tan(angle*pi/360)*dot(v,ahead)
    return .5+.5*dot(v,right)/(half*9/16),.5-.5*dot(v,up)/half,dot(v,ahead)
end

--- The words that must stay, who says them and how long it all takes.
function checks.check(play)
    local lines,named = spoken(play),0
    for _,e in ipairs(play.events) do
        assert(e.speaker=="M" or e.speaker=="G","only the partners speak, not "..e.speaker)
        if e.speaker=="M" and e.id~="rhyme" and string.find(e.text,"Gus") then named = named+1 end
    end
    assert(string.find(play.events[1].text,"^Gooners Anonymous"),"the name of the meeting comes first")
    assert(play.events[1].start<=6,"Gus starts almost at once")
    assert(string.find(lines.claps.text,"everybody claps"),"everybody claps")
    assert(string.find(lines.hugs.text,"Nobody will shake my hand"),"nobody will shake his hand")
    assert(string.find(lines.director.text,"ready to give him a name"),"he is ready to give him a name")
    assert(named>=2,"Marv has to say Gus twice before the rhyme, not "..named)
    assert(play.events[#play.events].id=="rhyme" and string.find(lines.rhyme.text,"I'm Gus%.$"),"the rhyme is the last thing spoken and Gus is its last word")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- 1 camera for the first frame, the gentleman and the last frame. In the last 2 his head is turned to his own window.
function checks.test_same_picture(play)
    local lines = spoken(play)
    local e1,a1,v1 = play.lens(0)
    local least = 1
    local function turned(f) return (play.pose("M",f).R.head*vec(0,0,1))[1] end
    assert(abs(turned(0))<.35,"he looks at nothing in particular in the first frame")
    for _,f in ipairs{lines.gentleman.start,lines.gentleman["end"]-1,b.at("shot.last.start"),play.N-1} do
        local e,a,v = play.lens(f)
        assert(length(e-e1)+length(a-a1)+abs(v-v1)<1e-9,"the same camera at "..f)
        local shot,seen = play.shot(f),{}
        for _,k in ipairs(shot.visible) do seen[k] = true end
        assert(seen.M and seen.G,"both men at "..f)
        assert(turned(f)<-.55,string.format("Marv's head has to be turned to his own window at %d, not %.2f",f,turned(f)))
        least = math.min(least,-turned(f))
    end
    return string.format("PASS 1 camera for 3 pictures, his head at least %.0f degrees away from us in the last 2",deg(math.asin(least)))
end

--- Straight up, right under the lamp, outside the car, with nobody on that side, and gone before a word is said.
function checks.test_pistol(play)
    local street = require("street")
    local bang,tilt,near,count = b.at("moment.bang"),0,9,0
    for f=b.at("shot.bang.start"),b.at("shot.night.start")-1 do
        local o,R = b.gun(f)
        if o then
            local way,muzzle = R*vec(1,0,0),o+R*b.MUZZLE
            tilt = math.max(tilt,deg(acos(clip(way[2],-1,1))))
            assert(muzzle[1]<-.72 or f>=bang+9,"the muzzle is outside the car at "..f)
            for _,k in ipairs{"M","G"} do
                local v = play.pose(k,f).P.head-muzzle
                near = math.min(near,length(v-math.max(0,dot(v,way))*way))
            end
            count = count+1
        end
    end
    assert(tilt<3,string.format("%.1f degrees from straight up",tilt))
    assert(near>.22,string.format("the barrel is %.0f mm from a head",1000*near))
    local o,R = b.gun(bang)
    local v = o+R*b.MUZZLE-street.LANTERN
    assert(length(vec(v[1],0,v[3]))<.05,"the lamp hangs right over the muzzle")
    for f=0,play.N-1 do
        if f<b.at("shot.bang.start") or f>=b.at("shot.night.start") then assert(b.gun(f)==nil,"no pistol at "..f) end
    end
    assert(b.at("shot.night.start")<=b.at("line.lamp.start"),"holster it before anybody speaks")
    return string.format("PASS straight up within %.1f degrees over %d frames, %.0f mm clear of both heads, holstered %d frames before a word",tilt,count,1000*near,b.at("line.lamp.start")-b.at("shot.night.start"))
end

--- We see the back of the sticker until the last word. Then his name is over the print on one shirt and later on the other.
function checks.test_sticker(play)
    local lines = spoken(play)
    local stick = b.at("moment.stick")
    for f=b.at("shot.peel.start"),stick-12 do
        local p = play.pose("M",f)
        local at,T = b.tag(p,f)
        local eye = play.lens(f)
        assert(dot(T*vec(0,0,1),norm(eye-at))<0,"we can read the sticker at "..f)
    end
    assert(stick>=lines.rhyme["end"]-20 and stick<lines.rhyme["end"],"it goes on with the last word")
    local clear = b.at("shot.reads.start")-lines.rhyme["end"]-8
    assert(clear>=18,"we need time to read it, not "..clear.." frames")
    local least = 9
    for _,v in ipairs{{"M",b.at("shot.reads.start")-2},{"M",b.at("shot.chest.start")+2},{"G",play.N-1}} do
        local p = play.pose(v[1],v[2])
        local x,y = framed(play,v[2],p.S+p.C*(b.BADGE+vec(0,0,b.front(b.BADGE[1],0))))
        assert(x>.08 and x<.92 and y>.1 and y<.72,string.format("the sticker is out of the way at %d (%.2f, %.2f)",v[2],x,y))
        least = math.min(least,.72-y)
    end
    return string.format("PASS its back to us until the last word, then %d frames to read it",clear)
end

--- About a second of nothing, 1 pair of hands, then more, and the headlights only when nearly everybody is clapping.
function checks.test_applause(play)
    local rhyme,first,beams = b.at("line.rhyme.end"),b.at("moment.first"),b.at("moment.beams")
    assert(first-rhyme>=30 and first-rhyme<=60,"about a second of nothing, not "..(first-rhyme).." frames")
    local starts,hands = {},0
    for i=1,#crowd.staff do
        starts[i] = crowd.beat(i)
        if starts[i]<=beams then hands = hands+1 end
    end
    table.sort(starts)
    assert(starts[1]==first and starts[2]-first>=18,"1 pair has to be alone for a while")
    assert(hands>=12,"only "..hands.." of them clap when the light goes on")
    local spread = {}
    for i=1,#crowd.staff do
        local start,period = crowd.beat(i)
        spread[#spread+1] = ((beams+30-start)/period)%1
    end
    table.sort(spread)
    local together = 0
    for i=2,#spread do if spread[i]-spread[i-1]<.02 then together = together+1 end end
    assert(together<=5,"too many of them clap in step")
    return string.format("PASS %d frames of nothing, 1 pair alone for %d frames, %d people clapping out of step at the headlights",first-rhyme,starts[2]-first,hands)
end

--- The Director, his open arms, the suitcase, the hat and the banner in 1 picture, with a dozen people or more.
function checks.test_agency(play)
    local rows = {}
    for _,id in ipairs{"reveal","crowd"} do
        local f = b.at("shot."..id..".start")+20
        local D = play.pose("D",f).P
        local c = crowd.traveller.at
        local x1,y1 = framed(play,f,D["wrist.L"])
        local x2,y2 = framed(play,f,D["wrist.R"])
        local x3,y3 = framed(play,f,vec(c[1],1.0,c[2]-.26))
        local x4 = framed(play,f,vec(1.525,2.95,8.35))
        local x5 = framed(play,f,vec(-1.525,2.95,8.35))
        for _,v in ipairs{x1,x2,x3,x4,x5} do assert(v>.01 and v<.99,string.format("%s: something is cut off, %.2f %.2f %.2f %.2f %.2f",id,x1,x2,x3,x4,x5)) end
        assert(length(D["wrist.L"]-D["wrist.R"])>1.0,"his arms are wide open")
        local seen = 0
        for _,p in ipairs(crowd.staff) do
            local x,y,z = framed(play,f,vec(p.at[1],1.6+(p.lift or 0),p.at[2]))
            if x>0 and x<1 and y>0 and y<1 and z>0 then seen = seen+1 end
        end
        assert(seen>=12,"only "..seen.." faces in "..id)
        rows[#rows+1] = seen
    end
    return string.format("PASS the Director, the suitcase and the banner in the same picture, with %d and %d others",rows[1],rows[2])
end

--- His hand is out to Marv with the thumb up. Marv looks at it and keeps his own hands to himself.
function checks.test_offer(play)
    local f = b.at("shot.offered.start")+8
    local p,q = play.pose("G",f),play.pose("M",f)
    local fwd,palm = d.hand_axes(p,"R")
    assert(fwd[1]<-.9,"his fingers point at Marv")
    assert(palm[3]>.8,"his thumb is up")
    local gap = length(p.P["wrist.R"]-q.P["wrist.L"])
    for f=b.at("shot.offered.start"),b.at("shot.offered.end")-1,3 do
        gap = math.min(gap,length(play.pose("G",f).P["wrist.R"]-play.pose("M",f).P["wrist.L"]))
    end
    assert(gap>.3,string.format("Marv's hand is %.0f mm away",1000*gap))
    return string.format("PASS a hand to shake, and Marv's stays %.0f mm away from it",1000*gap)
end

--- The quiet between the last word and the first clap, and the song that never comes back.
function checks.check_stems(events,s)
    local a = require("house.audio")
    local function part(name,first,last) return a.db(a.slice(s.stem(name),math.floor(first*1600),math.floor(last*1600))) end
    local rhyme,first = b.at("line.rhyme.end"),b.at("moment.first")
    local quiet = math.max(part("foley",rhyme+1,first-1),part("atmosphere",rhyme+2,first-1))
    assert(quiet<-46,string.format("something at %.1f dB between the last word and the first clap",quiet))
    local at,voice = {},s.stem("dialogue")
    for _,e in ipairs(events) do at[e.id] = e.startSample end
    local function word(id) return a.slice(voice,at[id],at[id]+4300) end
    assert(a.db(word("rhyme")-word("gentleman"))<-70 and a.db(word("rhyme"))>-32,"the rhyme starts with the clear A")
    local clap = part("foley",first,first+3)
    assert(clap-quiet>14,string.format("the first clap is only %.1f dB over the quiet",clap-quiet))
end

return checks
