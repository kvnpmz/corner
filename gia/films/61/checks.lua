local d = require("house.drawing")
local a = require("house.audio")
local L = require("lookout")
local b = require("blocking")
local prop = require("things")

local checks = {
    cast={M="shirt",G="shirt"},
    principal={map="M",door="M"},
    hidden={
        road="We see the headlights over his shoulder.",
        chat="We read the message in Gus’s hand.",
        paper="His mouth is behind the front page he holds up.",
        again="We read the page over his shoulder.",
        radio="Only Marv's hand comes in through the window.",
        knob="Only Gus's hand comes in through the window."
    },

    silence={{"music","moment.off+1","moment.on-1"}},
    audible={{"music",0,"moment.off-2"},{"music","moment.on+4"}},
    lands={{"foley","moment.bang-1"},{"foley","moment.knock"},{"foley","moment.answer"}}
}

--- What touches what in every shot where a hand has something.
function checks.crossings(f,people)
    local list = {}
    local M,G = people.M,people.G
    local shot = d.shot(f).id
    if M and G then list[#list+1] = {"Marv",M.mesh,"Gus",G.mesh,.002} end
    local function drawn(at,R,draw) return d.shape(function(m) m:at(at,R,function() draw(m) end) end) end
    if G then
        local o,R = b.phone(f)
        if o then
            local phone = drawn(o,R,prop.phone)
            list[#list+1] = {"Gus's right hand",d.hand_shapes("G").R,"phone",phone,.0045}
            if M then list[#list+1] = {"Marv",M.mesh,"phone",phone,.002} end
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
    assert(string.match(lines.alarm.text,"gooning%.$"),"gooning has to be the last word through the megaphone")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- Given a private warning, when Gus shows the destination, then the headlights must answer Marv.
function checks.test_warning(play)
    local lines = {}
    for _,e in ipairs(play.events) do
        lines[e.id]=e
        assert(not e.text:lower():find("count") and not e.text:lower():find("click"),"old premise in "..e.id)
    end
    assert(lines.map.speaker=="G" and lines.map.text:find("send me a map"),"Gus got the map")
    assert(lines.warn.speaker=="M" and lines.warn.text:find("you wouldn't walk in on him"),"the map was to protect his privacy")
    assert(lines.town.speaker=="G" and lines.town.text:find("Wrong chat") and lines.town.text:find("the whole town"),"Gus spots the mistake")
    assert(lines.away.text=="Good. They'll stay away." and lines.away.speaker=="M","Marv welcomes the news")
    assert(prop.CHAT[1]=="TOWN GROUP CHAT" and prop.CHAT[2]=="MARV" and prop.CHAT[3]=="BIGFOOT HERE." and prop.CHAT[4]=="KEEP OUT.","show the sender, the destination and the warning")
    assert(b.at("line.real.start")-b.at("line.math.end")>=22,"let Gus do the math")
    local reveal,road=b.at("shot.chat.start"),b.at("shot.road.start")
    assert(reveal>b.at("line.warn.end") and reveal<b.at("word.town.you"),"we see the chat as Gus names the audience")
    assert(play.shot(b.at("word.town.town")).id=="chat" and b.at("shot.chat.end")-reveal>=66,"give the screen time")
    assert(b.at("line.town.end")<b.at("line.away.start") and road>=b.at("line.away.end")+5,"let the headlights answer him")
    assert(b.at("shot.road.end")-road>=45 and b.at("line.sixty.start")>b.at("shot.road.end"),"let the road play without dialogue")
    assert(lines.door.text:find("man with no door") and lines.alarm.text:find("Bigfoot was just me"),"the reason and the cover story")
    assert(b.at("moment.first")>b.at("line.alarm.end")+60,"the confession reaches them first")
    return string.format("PASS chat for %d frames, road %d frames after town and %d after away",b.at("shot.chat.end")-reveal,road-b.at("word.town.town"),road-b.at("line.away.end"))
end

--- When we see the phone it stays in Gus's grip and the pin stays above the subtitle.
function checks.test_phone(play)
    local worst,first,width,low,high=0,0,720,0,1280
    for f=0,b.at("shot.paper.start")-1 do
        local here=false
        for _,id in ipairs(play.shot(f).visible) do here=here or id=="G" end
        if here then
            local o,R=b.phone(f)
            local p=play.pose("G",f)
            local grip=R.T*(d.grip(p,"R",{1})-o)
            local edge=vec(clip(grip[1],-.044,.044),clip(grip[2],-.088,.088),clip(grip[3],-.007,.007))
            local gap=length(grip-edge)
            if gap>worst then worst,first=gap,f end
            if play.shot(f).id=="chat" then
                local eye,aim,F=play.lens(f)
                local z=norm(aim-eye)
                local x=norm(cross(z,vec(0,1,0)))
                local y=cross(x,z)
                local function project(u,v)
                    local q=o+R*vec((u-.5)*prop.SCREEN[1],(.5-v)*prop.SCREEN[2],.0076)-eye
                    local k=640/(math.tan(F*pi/360)*dot(q,z))
                    return 360+k*dot(q,x),640-k*dot(q,y)
                end
                local x1,y1=project(0,0)
                local x2,y2=project(1,0)
                local _,pin=project(.525,.55)
                width,low,high=math.min(width,x2-x1),math.max(low,pin),math.min(high,y1,y2)
                assert(x1>18 and x2<702,"keep both edges of the group name in frame "..f)
            end
        end
    end
    local result=string.format("thumb within %.1f mm at %d, screen %.0f px, top %.0f, pin %.0f",worst*1000,first,width,high,low)
    assert(worst<.014 and width>440 and high>28 and low<870,result)
    for f=b.at("shot.paper.start"),play.N-1 do assert(not b.phone(f),"phone returned at "..f) end
    return "PASS "..result
end

--- The wrists on the replaced gestures follow the forearms into the cuffs.
function checks.test_wrist(play)
    local seen = {map=true,door=true,mega=true,question=true,kind=true}
    local worst,where,which = 0,0,""
    local function bend(k,f,sides)
        local p = play.pose(k,f).P
        for _,side in ipairs(sides) do
            local angle = deg(acos(clip(dot(norm(p["wrist"..side]-p["lowerarm01"..side]),norm(p["finger3-1"..side]-p["wrist"..side])),-1,1)))
            if angle>worst then worst,where,which = angle,f,k..side end
        end
    end
    for f=0,play.N-1 do
        local shot=play.shot(f)
        if seen[shot.id] then bend("M",f,(shot.id=="mega" or shot.id=="map") and {".L",".R"} or {".L"}) end
        if f<b.at("shot.paper.start") then
            for _,id in ipairs(shot.visible) do if id=="G" then bend("G",f,{".R"}) end end
        end
    end
    local said = string.format("wrists bend %.0f degrees at most, %s in frame %d",worst,which,where)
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
    for f=b.at("shot.pistol.start"),b.at("shot.mega.start")-1 do
        local o,R,held = b.pistol(f)
        if held then
            local way,muzzle = R*vec(1,0,0),o+R*d.muzzle()
            local head = play.pose("M",f).P.head
            local v = head-muzzle
            near = math.min(near,length(v-math.max(0,dot(v,way))*way))
        end
    end
    assert(near>.16,string.format("the barrel passes %.0f mm from his head",1000*near))
    local _,_,held = b.pistol(b.at("shot.mega.start"))
    assert(not held,"holster it before taking the floor")
    return string.format("PASS %.1f degrees from straight up, %.0f mm clear of his head, holstered before the announcement",tilt,1000*near)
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
    local function distance(f)
        local p = play.pose("M",f)
        local o,R = b.megaphone(f)
        return length(o+R*prop.MOUTH-(p.H+p.R.head*vec(0,-.076,.104)))
    end
    assert(distance(b.at("shot.mega.start"))>.08,"give Gus room to bring it in")
    for f=b.at("line.alarm.start")-1,b.at("line.alarm.end") do
        far = math.max(far,distance(f))
    end
    assert(far<.05,string.format("mouthpiece %.0f mm from his mouth",1000*far))
    local spoken = require("sound").AGAIN
    local quiet = b.at("shot.turn.start")-b.at("line.alarm.end")-spoken[3][1]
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
    local road = b.at("shot.road.start")
    local function level(stem,from,to)
        return a.db(a.slice(s.stem(stem),(road+from)*1600,(road+to)*1600))
    end
    for _,span in ipairs{{3,16},{22,26},{31,40}} do
        local lead = level("atmosphere",span[1],span[2])-level("music",span[1],span[2])
        assert(lead>8,string.format("horn only %.1f dB above the radio at %d",lead,road+span[1]))
    end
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
