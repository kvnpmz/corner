local d = require("house.drawing")
local a = require("house.audio")
local L = require("lookout")
local b = require("blocking")
local prop = require("things")

local checks = {
    cast={M="shirt",G="shirt"},
    principal={open="M",backed="M",door="M"},
    hidden={
        road="He has his back to us and points his pen down at the road.",
        paper="His mouth is behind the front page he holds up.",
        again="We read the page over his shoulder.",
        radio="Only Marv's hand comes in through the window.",
        reset="The clicker fills the picture. Only Marv's hands are in it.",
        knob="Only Gus's hand comes in through the window."
    },

    silence={{"music","moment.off+1","moment.on-1"}},
    audible={{"music",0,"moment.off-2"},{"music","moment.on+4"}},
    lands={{"foley","moment.bang-1"},{"foley","moment.knock"},{"foley","moment.answer"}}
}

--- Close up the two long stops in Gus's opening. Frames count from the trimmed reading.
function checks.repair(id,name,raw)
    assert(id=="onejob" and name=="brisk",id)
    return a.shorten(a.shorten(raw,130,167),56,97)
end

--- What touches what in every shot where a hand has something.
function checks.crossings(f,people)
    local list = {}
    local M,G = people.M,people.G
    local shot = d.shot(f).id
    if M and G then list[#list+1] = {"Marv",M.mesh,"Gus",G.mesh,.002} end
    local function drawn(at,R,draw) return d.shape(function(m) m:at(at,R,function() draw(m) end) end) end
    if M and shot~="radio" then
        local o,R,roll,twist = b.clicker(f)
        if o and not b.during(f,"shot.pistol.start","shot.reset.start") then
            local shape = drawn(o,R,function(m) prop.clicker(m,roll,twist) end)
            local hands = d.hand_shapes("M")
            list[#list+1] = {"Marv's left hand",hands.L,"clicker",shape,.009}
            if shot=="reset" or shot=="mega" then list[#list+1] = {"Marv's right hand",hands.R,"clicker",shape,.009} end
        end
    end
    if shot=="paper" or shot=="again" then
        local o,R = b.paper(f)
        local page = drawn(o,R,prop.paper)
        local hands = d.hand_shapes("G")
        list[#list+1] = {"Gus's left hand",hands.L,"front page",page,.004}
        list[#list+1] = {"Gus's right hand",hands.R,"front page",page,.004}
    end
    if shot=="mega" then
        local o,R = b.megaphone(f)
        local shape = drawn(o,R,prop.megaphone)
        list[#list+1] = {"Marv",M.mesh,"megaphone",shape,.006}
        list[#list+1] = {"Gus's right hand",d.hand_shapes("G").R,"megaphone",shape,.012}
    end
    return list
end

--- The last word is the rhyme, the opening has the word in it, and the film is as long as it should be.
function checks.check(play)
    local lines = {}
    for _,e in ipairs(play.events) do
        assert(e.speaker=="M" or e.speaker=="G","only the partners speak, not "..e.speaker)
        lines[e.id] = e
    end
    assert(play.events[#play.events].id=="rhyme","the rhyme is the last thing spoken")
    assert(string.find(lines.using.text,"goon"),"Marv says it in his first answer")
    assert(string.match(lines.zero.text,"gooning%.$"),"gooning has to be the last word through the megaphone")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- The clicker never leaves Marv's left hand and shows the 1 until he turns the knob.
function checks.test_count(play)
    local far,seen = 0,0
    local zero = b.at("moment.zero")
    for f=0,b.at("shot.question.start")-1,3 do
        local shot = play.shot(f)
        local here = false
        for _,k in ipairs(shot.visible) do here = here or k=="M" end
        if here and shot.id~="radio" and not b.during(f,"shot.pistol.start","shot.reset.start") then
            local o,_,roll = b.clicker(f)
            local gap = length(d.drawn(play.pose("M",f),"L",o)-o)
            assert(gap<.030,string.format("clicker %.0f mm from the left hand at %d",1000*gap,f))
            far,seen = math.max(far,gap),seen+1
            assert(f>zero-13 or roll==0,"the 1 has to stay until he turns the knob, frame "..f)
            assert(f<zero+1 or roll==1,"the 0 has to stay, frame "..f)
        end
    end
    return string.format("PASS clicker within %.0f mm of the left hand in %d poses, 1 before the knob and 0 after",1000*far,seen)
end


--- Wherever the hand with the clicker is held up or resting in view, its wrist follows the forearm into the cuff. Beside the megaphone that goes for the hand on the knob as well.
function checks.test_wrist(play)
    local seen = {open=true,backed=true,door=true,reset=true,mega=true,question=true}
    local worst,where = 0,0
    for f=0,play.N-1,2 do
        local shot = play.shot(f).id
        if seen[shot] or shot=="kind" and f>=b.at("word.math.only")+4 then
            local p = play.pose("M",f).P
            for _,side in ipairs(shot=="mega" and {".L",".R"} or {".L"}) do
                local bend = deg(acos(clip(dot(norm(p["wrist"..side]-p["lowerarm01"..side]),norm(p["finger3-1"..side]-p["wrist"..side])),-1,1)))
                if bend>worst then worst,where = bend,f end
            end
        end
    end
    local said = string.format("Marv's wrists bend %.0f degrees at most, in frame %d",worst,where)
    assert(worst<=60,said)
    return "PASS "..said
end

--- Straight up when it goes off, never across a man, and away before that hand does anything else.
function checks.test_pistol(play)
    local bang = b.at("moment.bang")
    local tilt = 0
    for f=bang-4,bang+6 do
        local o,R,held = b.pistol(f)
        assert(held,"in his hand at "..f)
        tilt = math.max(tilt,deg(acos(clip((R*vec(1,0,0))[2],-1,1))))
    end
    assert(tilt<6,string.format("%.1f degrees from straight up",tilt))
    local near = 9
    for f=b.at("shot.pistol.start"),b.at("shot.reset.start")-1 do
        local o,R,held = b.pistol(f)
        if held then
            local way,muzzle = R*vec(1,0,0),o+R*d.muzzle()
            local head = play.pose("M",f).P.head
            local v = head-muzzle
            near = math.min(near,length(v-math.max(0,dot(v,way))*way))
        end
    end
    assert(near>.16,string.format("the barrel passes %.0f mm from his head",1000*near))
    local _,_,held = b.pistol(b.at("shot.reset.start"))
    assert(not held,"holster it before the hand goes to the knob")
    return string.format("PASS %.1f degrees from straight up, %.0f mm clear of his head, holstered before the clicker",tilt,1000*near)
end

--- The shot stops every car, nothing moves until 1 pair turns, and then the red gets to the horizon.
function checks.test_road(play)
    L.road(0)
    local first,cut = b.at("moment.first"),b.at("shot.turn.end")
    local last = b.FRONT+math.floor((L.LENGTH-b.FRONT)/b.PITCH)*b.PITCH
    assert(length(L.road(b.FRONT+b.ahead(first-20,b.FRONT))-L.road(b.FRONT+b.ahead(first,b.FRONT)))<.002,"the first car stands still before it turns")
    assert(b.at("shot.turn.start")<first-6,"hold still first")
    assert(b.turns(b.FRONT+.63)-first>=16,"1 pair has to be red alone for half a second")
    assert(b.turns(last)+5<cut,string.format("the last car turns at %.0f and the shot ends at %d",b.turns(last),cut))
    return string.format("PASS 1 pair turns %d frames before the next and the last one %.0f frames before the cut",math.floor(b.turns(b.FRONT+.63)-first),cut-b.turns(last)-5)
end

--- The mouthpiece stays at his lips for every word, eases back afterwards and both of them wait until the valley has finished.
function checks.test_megaphone(play)
    local far = 0
    for f=b.at("shot.mega.start"),b.at("line.zero.end"),2 do
        local p = play.pose("M",f)
        local o,R = b.megaphone(f)
        local gap = length(o+R*prop.MOUTH-(p.H+p.R.head*vec(0,-.076,.104)))
        far = math.max(far,gap)
    end
    assert(far<.05,string.format("mouthpiece %.0f mm from his mouth",1000*far))
    local spoken = require("sound").AGAIN
    local quiet = b.at("shot.turn.start")-b.at("line.zero.end")-spoken[3][1]
    assert(quiet>=12,"let the third echo finish before the road")
    return string.format("PASS mouthpiece within %.0f mm of his mouth, the cut waits %d frames after the third echo starts",1000*far,quiet)
end

--- The same camera before and after the radio, 2 light knocks, a long nothing and a slow answer.
function checks.test_occupied(play)
    local e1,t1,v1 = play.lens(b.at("shot.night.start"))
    for _,f in ipairs{b.at("shot.night.end")-1,b.at("shot.guard.start"),play.N-1} do
        local e2,t2,v2 = play.lens(f)
        assert(length(e1-e2)+length(t1-t2)+abs(v1-v2)<1e-9,"one locked frame, frame "..f)
    end
    local rhyme,knock,answer = b.at("line.rhyme.end"),b.at("moment.knock"),b.at("moment.answer")
    assert(knock-rhyme>=18,"let the crickets stop first")
    assert(answer-knock-7>=30,"a full second of nothing after his second knock")
    assert(play.shot(knock).id=="night" and play.shot(answer+18).id=="night","both knocks in the locked frame")
    local reach = 9
    for f=knock,knock+8 do
        local w = d.drawn(play.pose("G",f),"R",vec(.25,1.62,.90))
        reach = math.min(reach,length(vec(w[1],0,w[3]))-L.trunk(math.atan(w[1],w[3]),w[2]))
    end
    assert(reach<.045,string.format("his knuckles stop %.0f mm from the bark",1000*reach))
    return string.format("PASS locked frame, knuckles within %.0f mm of the bark, %d frames of nothing, then the answer",1000*math.max(0,reach),answer-knock-7)
end

--- Gus knocks high and light, the tree answers low and heavy, and there is nothing in between to take for a knock.
function checks.check_stems(events,s)
    local foley = s.stem("foley")
    local function part(first,last) return a.slice(foley,math.floor(first*1600),math.floor(last*1600)) end
    local knock,answer = b.at("moment.knock"),b.at("moment.answer")
    local function low(x) return a.db(a.filt(x,60,420))-a.db(a.filt(x,520,5000)) end
    local his,theirs = part(knock,knock+4),part(answer,answer+10)
    assert(low(his)<-3,string.format("Gus's knock is too low, %.1f dB",low(his)))
    assert(low(theirs)>9,string.format("the answer is too light, %.1f dB",low(theirs)))
    local gap = a.db(part(knock+12,answer-1))
    assert(gap<-44,string.format("something at %.1f dB between the knocks",gap))
    local hush = a.db(part(b.at("line.rhyme.end")+2,knock-1))
    assert(hush<-44,string.format("something at %.1f dB before his knock",hush))
end

return checks
