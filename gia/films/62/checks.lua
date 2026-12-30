local d = require("house.drawing")
local b = require("blocking")
local crowd = require("crowd")
local prop = require("things")

local checks = {
    cast=ordered{ "M","shirt","G","shirt","D",{module="director"} },
    principal={open="G",offered="M",last="M"},
    sights={{"D","G",{1640,1666,1686},3}},
    hidden={
        bang="Both men are small behind the car window and Gus looks away from us.",
        night="Marv's head is turned to his own window, Gus has the binoculars up and both are small in the picture that comes 3 times.",
        radio="Only Gus's hand is in the shot.",
        dark="We sit behind both men.",
        reveal="We sit behind both men.",
        member="Only the card and the fingers around it are in focus.",
        crowd="The Director is the only featured face here and has brown eyes."
    },

    silence={{"music","moment.off+1"},{"dialogue","line.rhyme.end+2"}},
    audible={{"music",0,"moment.off-1"},{"foley","moment.beams"}},
    lands={{"foley","moment.bang-1"},{"foley","moment.off"},{"foley","moment.first"},{"foley","moment.buzz"}}
}


--- The holders' fingers against the actual edges, the glasses at Gus's eyes and both bodies in every two shot.
function checks.crossings(f,people)
    local list = {}
    local M,G = people.M,people.G
    local shot = d.shot(f).id
    if M and G then list[#list+1] = {"Marv",M.mesh,"Gus",G.shapes.bare,.010} end
    local function drawn(at,R,draw) return d.shape(function(m) m:at(at,R,function() draw(m) end) end) end
    if G then
        local o,R = b.glasses(d.pose("G",f),f)
        if o then
            local shape,hands = drawn(o,R,prop.binoculars),d.hand_shapes("G")
            list[#list+1] = {"Gus's left hand",hands.L,"binoculars",shape,.009}
            if shot=="bang" then list[#list+1] = {"Gus's right hand",hands.R,"binoculars",shape,.009} end
        end
    end
    if M then
        local o,R = b.card(f)
        if o then
            local shape = drawn(o,R,prop.card)
            list[#list+1] = {"Marv's fingers",d.hand_shapes("M").L,"membership card",shape,.004}
            list[#list+1] = {"Marv",M.mesh,"membership card",shape,.006}
        end
    end
    if people.D then
        local o,R = b.prize(f)
        local shape = drawn(o,R,prop.certificate)
        list[#list+1] = {"Director's fingers",d.hand_shapes("D").R,"award",shape,.004}
        list[#list+1] = {"Director",people.D.mesh,"award",shape,.006}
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
    local required = {
        {"G","mail","mailed the Director my 6 year award"},
        {"M","congrats","Congratulations, Gus"},
        {"G","never","never been in there"},
        {"G","signed","signed up under my name"},
        {"M","anonymous","supposed to be anonymous, Gus"},
        {"G","form","name off the form. No picture"},
        {"G","hugs","at work keeps hugging me"},
        {"M","manners","good manners"},
        {"G","tonight","getting a picture"},
        {"G","lamp","last streetlight, Marv"},
        {"M","gentleman","A gentleman looks the other way"},
        {"G","joined","Marv, your phone just joined their WiFi"},
        {"G","years","6 years, and you haven't quit"},
        {"M","quit","I quit every night, Gus. Right after"},
        {"G","why","Then why go"},
        {"M","claps","I say I'm a gooner, and everybody claps"},
        {"G","name","What name did you put on the form"},
        {"M","rhyme","A gentleman goons without any fuss. Out here I'm Marv. In there I'm Gus."}
    }
    assert(#play.events==#required,"Only the stakeout and its payoff")
    for i,item in ipairs(required) do
        local e = play.events[i]
        assert(e.speaker==item[1] and e.id==item[2] and string.find(e.text,item[3],1,true),"Missing story beat "..item[2])
    end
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
    local last = b.at("shot.last.start")
    assert(abs(turned(last))<.35 and abs(turned(last+18))<.35,"Marv watches the party until Gus starts looking for help")
    assert((play.pose("G",last+21).R.head*vec(0,0,1))[1]<-.1,"Gus turns first")
    for _,f in ipairs{lines.gentleman.start,lines.gentleman["end"]-1,last+40,play.N-1} do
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

--- The first shoe stays on the runner until the other sole meets the stone step.
function checks.test_doorway(play)
    local man = require("man")
    local steps = man.falls(b.walk(b.at("shot.opens.end")-1))
    assert(#steps==2,"See the member take a step before we go to the binoculars")
    for f=b.at("shot.opens.start"),b.at("shot.opens.end")-1 do
        local t = b.walk(f)
        local inside = t<steps[2]
        local k = inside and 2 or 1
        local foot,R = man.foot(t,k)
        local base = man.foot(inside and steps[1] or steps[2],k)
        assert(length(foot-base)<.001,"The planted foot slides at "..f)
        local sole = foot+R*vec(0,-.093,0)
        assert(abs(sole[2]-(inside and .325 or .220))<.001,"The shoe misses the ground at "..f)
        assert(inside and sole[1]>6.90 or not inside and sole[1]>6.30 and sole[1]<6.49,"The shoe misses the tread at "..f)
    end
    return "PASS Given the open door, the member steps down from the runner and plants his shoe on the lower tread"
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

--- Every corner of the printed face stays inside the frame and the name is large enough to read.
local function paper(play,f,at,T,size,minimum,base)
    local low,high = 1,0
    for _,sx in ipairs{-1,1} do
        for _,sy in ipairs{-1,1} do
            local x,y,z = framed(play,f,at+T*vec(size[1]*sx*.5,size[2]*sy*.5,0))
            assert(z>0 and x>.012 and x<.988 and y>.035 and y<base,string.format("Paper at %d (%.3f, %.3f)",f,x,y))
            low,high = math.min(low,x),math.max(high,x)
        end
    end
    assert(high-low>=minimum,string.format("Paper only %.2f wide at %d",high-low,f))
    local eye = play.lens(f)
    assert(dot(T*vec(0,0,1),norm(eye-at))>.85,"Back to camera at "..f)
end

--- A grip must reach the paper as well as stay clear of its face.
local function held(play,f,key,side,at,T,size,edge,height)
    local contact = at+T*vec(edge*(size[1]*.5-.006),height,0)
    local gap = length(d.grip(play.pose(key,f),side)-contact)
    assert(gap<.005,string.format("%s misses the paper by %.1f mm at %d",key,gap*1000,f))
end

function checks.test_registration(play)
    assert(prop.NAME=="GUS" and prop.TERM=="6 YEARS","The same name and term")
    for _,id in ipairs{"award","print","member","compare","crowd"} do
        local start,finish = b.at("shot."..id..".start"),b.at("shot."..id..".end")
        assert(finish-start>=({award=65,print=50,member=26,compare=27,crowd=39})[id],"Too brief to read "..id)
        for f=start,finish-1 do
            if id=="crowd" then
                local at,T = b.prize(f)
                paper(play,f,at,T,prop.AWARD,.35,.92)
            elseif id=="member" then
                local at,T = b.card(f)
                paper(play,f,at,T,prop.ID,.60,.80)
            else
                paper(play,f,b.COPY,b.SLOPE,prop.COPY,id=="compare" and .32 or .60,.69)
            end
        end
    end
    assert(b.at("word.rhyme.gus")>b.at("word.rhyme.marv"),"Last word gives away the name")
    for f=b.at("moment.beams"),b.at("shot.last.start")-1 do
        local at,T = b.prize(f)
        held(play,f,"D","R",at,T,prop.AWARD,-1,-.053)
    end
    for f=0,play.N-1 do
        local at,T = b.card(f)
        if at then
            held(play,f,"M","L",at,T,prop.ID,1,-.022)
            local id = play.shot(f).id
            assert(id=="answer" or id=="member","Marv alone shows the ID")
            if f<=b.at("word.rhyme.gus")-4 then
                local _,y = framed(play,f,at+T*vec(0,.05,0))
                assert(y>.86,"The name is visible early at "..f.." y="..y)
            end
            if f<b.at("word.rhyme.gus") then
                local _,y = framed(play,f,at+T*vec(.020,0,.00155))
                assert(y>1,"The name is in the picture before Marv says it at "..f)
            end
        end
    end
    return "PASS Given a named award, when Marv answers then only he shows the matching ID and the Director holds up the original"
end

function checks.test_connection(play)
    local buzz = b.at("moment.buzz")
    local anniversary = b.at("moment.anniversary")
    assert(b.display(buzz-1)=="sleep" and buzz>b.at("line.gentleman.end"),"The phone waits for the dark")
    assert(b.at("shot.caught.start")-buzz>=44 and b.display(buzz)=="wifi","Read WiFi before his face")
    assert(anniversary-b.at("shot.caught.start")>=35 and anniversary>b.at("line.joined.end"),"See Marv after the connection")
    assert(b.at("shot.years.start")-anniversary>=39 and b.display(anniversary)=="happy","See the anniversary before the accusation")
    assert(b.at("moment.off")>b.at("line.claps.end") and b.at("moment.off")<b.at("line.name.start"),"Switch off for the question")
    assert(b.display(b.at("shot.compare.start"))=="happy","His anniversary is beside the award")
    return "PASS Given the blackout, when the phone joins WiFi then we see Marv before his anniversary, both dates before the answer"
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

--- The open arm and the award line up on the driver's side of the coupe.
function checks.test_agency(play)
    local f = b.at("moment.beams")+26
    local D = play.pose("D",f).P
    local x1 = framed(play,f,D["wrist.L"])
    local x2 = framed(play,f,D["wrist.R"])
    local x3 = framed(play,f,D.head)
    local x4 = framed(play,f,vec(1.525,2.95,8.35))
    local x5 = framed(play,f,vec(-1.525,2.95,8.35))
    for _,x in ipairs{x1,x2,x3,x4,x5} do assert(x>.01 and x<.99,"Banner or hug cropped at "..x) end
    local gus = framed(play,f,play.pose("G",f).P.head)
    local marv = framed(play,f,play.pose("M",f).P.head)
    assert(gus<x3 and x3<.5 and marv>.5 and abs(D.head[1]-.345)<.14,"The Director faces the driver")
    assert(length(D["wrist.L"]-D["wrist.R"])>1,"Room for a hug")
    local seen = 0
    for _,p in ipairs(crowd.staff) do
        local x,y,z = framed(play,f,vec(p.at[1],1.6+(p.lift or 0),p.at[2]))
        if x>0 and x<1 and y>0 and y<1 and z>0 then seen = seen+1 end
    end
    assert(seen>=12,"Only "..seen.." staff at the surprise")
    assert(b.at("shot.reads.start")<b.at("moment.first")-18 and b.at("shot.last.start")<=play.N-52,"Room for both reactions")
    assert((play.pose("G",play.N-1).R.head*vec(0,0,1))[1]<-.40,"Gus turns to Marv for help")
    return string.format("PASS Given %d staff under HI GUS, when the lights come up then the Director faces Gus and Gus looks to Marv",seen)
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
    local worst = 0
    for _,span in ipairs{{"shot.offered.start","shot.offered.end"},{"moment.first-2","shot.dark.start"}} do
        for frame=b.at(span[1]),b.at(span[2])-1 do
            local hand = play.pose("G",frame)
            local along = norm(hand.P["wrist.R"]-hand.P["lowerarm01.R"])
            local forward = d.hand_axes(hand,"R")
            local bend = deg(acos(clip(dot(along,forward),-1,1)))
            assert(bend<50,string.format("Gus folds his wrist %.1f degrees at %d",bend,frame))
            worst = math.max(worst,bend)
        end
    end
    return string.format("PASS Given a hand to shake, Marv stays %.0f mm away and Gus bends his wrist at most %.1f degrees in both holds",1000*gap,worst)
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
    assert(part("foley",#voice//1600-6,#voice//1600)>-40,"Applause through the last frame")
    local clap = part("foley",first,first+3)
    assert(clap-quiet>14,string.format("the first clap is only %.1f dB over the quiet",clap-quiet))
end

return checks
