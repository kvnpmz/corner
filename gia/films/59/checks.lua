local d = require("house.drawing")
local b = require("blocking")
local hall = require("hall")
local prop = require("things")

local checks = {
    cast = {M="shirt",G="shirt"},
    hidden = {
        probe="The first flashlight shot is a profile.",
        play="Only the keypad and its screen.",
        contents="The pin and sealed bottle fill the frame.",
        aim="He aims in profile, with the keypad on the right.",
        lower="He lowers the pistol in profile, with the keypad on the right.",
        coin="Only the bullet is in the shot.",
        give="They face each other in profile over the pistol.",
        shut="Both men are small in the locked shot of the closet.",
        wait="Gus has his eyes shut and Marv is small in the doorway.",
        type="His hand is on the buttons and his face is out of the shot.",
        unlock="The key drops off the pin.",
        slide="Only the key and his shoes are in the shot.",
        open="A clear look into the strongroom as the door finishes opening.",
        bottle="An insert of the untouched bottle on its shelf.",
        leaves="He walks out in profile with his eyes on the ground.",
        fling="Marv looks up the street in profile.",
        returns="He is in profile and doesn't look up."
    },

    silence = {{"music",0,"shot.leaves.start"},{"music","moment.brake"},{"dialogue","line.rhyme.end"}},
    audible = {{"music","shot.leaves.start","moment.brake"}},
    lands = {{"foley","moment.bang"}}
}

--- How near a line comes to a point. The line starts at o and only runs forward.
local function past(o,way,q)
    local v = q-o
    return length(v-math.max(0,dot(v,way))*way)
end

--- Where a point falls in the picture. Both run from 0 to 1, across from the left and down from the top. The last is how far ahead it is.
local function framed(play,f,q)
    local eye,aim,angle = play.lens(f)
    local ahead = norm(aim-eye)
    local right = norm(cross(ahead,vec(0,1,0)))
    local up = cross(right,ahead)
    local v = q-eye
    local half = math.tan(angle*pi/360)*dot(v,ahead)
    return .5+.5*dot(v,right)/(half*9/16),.5-.5*dot(v,up)/half,dot(v,ahead)
end

--- Only the partners speak, the rhyme comes last and the film is as long as it should be.
function checks.check(play)
    local lines = {}
    for _,e in ipairs(play.events) do
        assert(e.speaker=="M" or e.speaker=="G","only the partners speak, not "..e.speaker)
        lines[e.id] = e
    end
    assert(play.events[#play.events].id=="rhyme","the rhyme is the last thing spoken")
    assert(lines.spare.speaker=="M" and lines.put.speaker=="M" and lines.message.text:find("myself"),"Marv makes his own message")
    assert(lines.rhyme.speaker=="M" and lines.rhyme.text:match("door when I don't need my lotion anymore%.$"),"Marv rhymes door with anymore")
    assert(lines.refuse.text=="What for? I just gooned.","Keep the refusal intact")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- One playback, in the same light and frame on both sides of the failed shot.
function checks.test_recording(play)
    local start,stop = b.at("line.spare.start"),b.at("line.put.end")
    local e1,a1,v1 = play.lens(start)
    local worst = 0
    for _,f in ipairs{start,start+12,stop-14,stop-1} do
        local e,a,v = play.lens(f)
        assert(play.shot(f).set=="morning" and length(e-e1)<1e-6 and length(a-a1)<1e-6 and v==v1,"match the playback framing at "..f)
        for _,joint in ipairs{"head","neck01"} do
            local x,y = framed(play,start,play.pose("M",start).P[joint])
            local u,w = framed(play,f,play.pose("M",f).P[joint])
            worst = math.max(worst,abs(u-x),abs(w-y))
        end
    end
    assert(worst<.045,"his face moves between messages")
    assert(start<b.at("moment.bang") and b.at("moment.land")<b.at("line.put.start"),"the warning must anticipate the shot")
    for f=0,play.N-1 do
        local s = b.screen(f).screen
        if f>=b.at("moment.lit") and f<b.at("moment.dark") then
            assert(s:sub(1,4)=="tiny","keep playback active at "..f)
        else
            assert(s:sub(1,4)~="tiny","no second message at "..f)
        end
    end
    assert(b.screen(b.at("line.thanks.start")).screen=="blank","leave the screen dark for the reply")
    return string.format("PASS 1 recording, his face within %.1f%% of its start, off before the compliment",100*worst)
end

--- Keep the cause, the catch and the resolution in spoken order.
function checks.test_story(play)
    local cues = {
        {"M","hook","I quit gooning this morning"},{"M","help","break into the evidence vault"},
        {"M","lotion","My lotion"},{"G","who","Who locked it up"},{"M","message","I did. I left myself a message"},
        {"M","spare","I locked the spare key in there too"},{"M","put","Put it away, Marv"},
        {"G","good","You're good"},{"M","thanks","Thank you"},{"G","code","the code"},
        {"M","clarity","Right after I goon, I get about a minute of perfect clarity"},
        {"M","only","the only time I remember the code"},{"G","try","Try 1 2 3 4"},
        {"M","genius","I was a genius"},{"G","goon","to get your lotion back, you have to goon"},
        {"M","without","Without lotion"},{"M","digits","1 2 3 4"},{"G","ago","I said that 2 hours ago"},
        {"M","knew","I knew I'd never try it"},{"G","take","Take your lotion"},
        {"M","refuse","What for? I just gooned."},{"G","again","You're quitting again?"},
        {"M","forever","For good."},{"M","rhyme","door when I don't need my lotion anymore."}
    }
    local i = 1
    for _,line in ipairs(play.events) do
        local cue = cues[i]
        if cue and line.id==cue[2] then
            assert(line.speaker==cue[1] and line.text:find(cue[3],1,true),"the premise needs "..cue[3])
            i=i+1
        end
    end
    assert(i==#cues+1,"missing spoken beat "..i)
    assert(b.at("line.rhyme.start")-b.at("line.forever.end")>=10,"leave a beat after for good")
    assert(b.at("word.rhyme.when")-b.at("word.rhyme.door")>=15,"let door land")
    assert(play.N-b.at("line.rhyme.end")>=150,"leave 5 seconds for the reversal")
    return "PASS "..#cues.." story cues in order, the last word belongs to Marv"
end

--- The reading glasses belong to the man who can think.
function checks.test_glasses(play)
    local set = require("set")
    local clear = {morning=true,put=true,wait=true,out=true,type=true,ago=true,knew=true,unlock=true,slide=true,open=true,bottle=true,vault=true,again=true,last=true}
    local on = 0
    for f=0,play.N-1 do
        local id = play.shot(f).id
        local want = clear[id] or false
        if id=="leaves" or id=="fling" or id=="returns" then want = f<b.at("moment.fling") end
        assert(set.reads(f)==want,(want and "glasses missing in " or "no glasses in ")..id.." at "..f)
        if want then on = on+1 end
    end
    return "PASS glasses on the clear headed Marv for "..on.." frames and nobody else"
end

--- The 1 shot goes into the keypad. The barrel never points at either man.
function checks.test_line_of_fire(play)
    local near,count = 9,0
    for f=b.at("shot.aim.start")+6,b.at("shot.wait.start")-1,2 do
        local o,R,who = b.pistol(f)
        if o and play.shot(f).set=="hall" then
            local way,muzzle = R*vec(1,0,0),o+R*d.muzzle()
            local M,G = play.pose("M",f),play.pose("G",f)
            for name,p in pairs{M=M,G=G} do
                for _,joint in ipairs{"root","spine01","neck01","head"} do
                    local gap = past(muzzle,way,p.P[joint])
                    assert(gap>.15,string.format("the barrel passes %.0f mm from %s's %s at %d",1000*gap,name,joint,f))
                    near = math.min(near,gap)
                end
            end
            count = count+1
        end
    end
    local bang = b.at("moment.bang")
    local o,R = b.pistol(bang-1)
    local miss = past(o+R*d.muzzle(),R*vec(1,0,0),hall.PAD+vec(0,0,.09))
    assert(miss<.14,string.format("the shot misses the middle of the keypad by %.0f mm",1000*miss))
    local G = play.pose("G",bang)
    assert(G.P.root[3]>play.pose("M",bang).P.root[3]+.4,"Gus stands behind Marv when it goes off")
    return string.format("PASS barrel over %d frames, nobody within %.0f mm of its line, the shot %.0f mm from the middle of the keypad",count,1000*near,1000*miss)
end

--- The same bottle in the morning, at the invitation, through the refusal and locked inside again.
function checks.test_bottle(play)
    local start,offer,answer,close = b.at("shot.bottle.start"),b.at("word.take.take"),b.at("line.refuse.start"),b.at("moment.lock")
    local wide = b.at("shot.open.start")
    assert(offer-wide>=30 and answer-start>=65,"let us expect him to take the bottle")
    assert(b.at("shot.vault.start")-start>=30 and start-wide>=18,"show the room, then the label")
    assert(b.vault(wide)>65 and b.vault(start)>79,"swing open to reveal the shelf")
    assert(b.at("shot.again.start")-close>=6 and close-b.at("line.refuse.end")>=14,"give the latch a beat")
    local small = 1
    for f=start,b.at("shot.again.start")-1 do
        local angle = b.vault(f)
        if f<=b.at("line.refuse.end") then assert(angle>=79,"the door starts shutting during the answer at "..f) end
        if f>=close then assert(angle==0,"the vault must be shut at "..f) end
        local x,y = framed(play,f,b.BOTTLE)
        local _,top = framed(play,f,b.BOTTLE+vec(0,.097,0))
        local _,base = framed(play,f,b.BOTTLE-vec(0,.088,0))
        assert(x>.2 and x<.8 and y>.3 and y<.73,"keep the label clear at "..f)
        small = math.min(small,base-top)
        if f>=answer and f<close then
            local p = play.pose("M",f)
            for _,side in ipairs{"R","L"} do assert(length(d.grip(p,side)-b.BOTTLE)>.20,"he must leave the lotion behind") end
        end
    end
    assert(small>.235,"the bottle is too small")
    local e,a,v = play.lens(answer)
    local e2,a2,v2 = play.lens(close)
    assert(length(e2-e)<1e-6 and length(a2-a)<1e-6 and v==v2,"hold the lens through the click")
    return string.format("PASS %d frames of the bottle before the answer, at least %.0f%% tall, sealed behind the door",answer-start,small*100)
end

--- 11 and 1 are the same still picture, and nobody can mix them up.
function checks.test_clock(play)
    local e1,a1,v1 = play.lens(b.at("shot.shut.start"))
    local e2,a2,v2 = play.lens(b.at("shot.wait.start"))
    assert(length(e1-e2)<1e-6 and length(a1-a2)<1e-6 and v1==v2,"1 locked shot on both sides of the cut")
    for f=0,play.N-1 do
        local want = f<b.at("shot.wait.start") and "eleven" or "one"
        assert(b.clock(f)==want,"the clock is wrong at "..f)
    end
    local before,after = b.at("shot.wait.start")-b.at("shot.shut.start"),b.at("shot.out.start")-b.at("shot.wait.start")
    assert(after>=30,"let 1:00 stand for a second")
    return string.format("PASS 11:00 for %d frames, 1:00 for %d, 1 lens",before,after)
end

--- The digits he dismissed are the only digits entered. His finger and the screen agree with his voice.
function checks.test_code(play)
    local far,count = 0,0
    local spoken = {0,15,25,35}
    for i=1,4 do
        local f = b.at("moment.one")+b.TAPS[i]+1
        local _,_,n,down = b.typing(f)
        assert(n==i and down==tostring(i) and b.screen(f).screen=="good"..i,"button "..i.." at "..f)
        assert(abs(f-1-b.at("line.digits.start")-spoken[i])<=4,"the sound and the finger part company at "..f)
        local tip = d.grip(play.pose("M",f),"R",{2})
        local q = hall.PAD+prop.button(down)+vec(0,0,.012)
        local miss = length(vec(tip[1]-q[1],tip[2]-q[2],0))
        assert(miss<.022,string.format("his finger is %.0f mm from %s at %d",1000*miss,down,f))
        far = math.max(far,miss)
    end
    local last
    for f=0,play.N-1 do
        local s = b.screen(f)
        if s.lit and not last then count=count+1 end
        last=s.lit
        if f>=b.at("line.digits.end") and f<b.at("moment.lock") then assert(s.green,"lost the green light at "..f) end
        if f>=b.at("moment.lock") then assert(s.screen=="shut","leave it locked at "..f) end
    end
    assert(count==4,"one code only")
    return string.format("PASS 4 buttons once, his finger within %.0f mm of the middle of each",1000*far)
end

--- The pin is visible beside the bottle in both views and the key drops free of the same hole.
function checks.test_pin(play)
    local first,last = b.at("shot.contents.start"),b.at("moment.drop")-5
    local a = b.key(first)
    assert(length(a-b.key(last))<.001 and b.pin(last)==1 and b.pin(last+7)==0,"release the same key")
    for _,f in ipairs{first,last} do
        local k,R = b.key(f)
        local x,y = framed(play,f,k)
        local _,z = framed(play,f,k+R*vec(.15,0,0))
        local bottle,label = framed(play,f,b.BOTTLE)
        assert(x>.1 and bottle<.85 and bottle-x>.34 and y>.20 and z-y>.17 and label<.64,"give both objects room")
    end
    assert(b.at("shot.aim.start")-first>=26,"hold the evidence together")
    return "PASS same pin beside the bottle, release on unlock"
end

--- The key falls and slides to the shoe, then stays with Gus.
function checks.test_key(play)
    local seen,last,shot,fastest = {},nil,nil,0
    local shoe = b.at("moment.slide")+21
    for f=0,play.N-1 do
        local o,R,who = b.key(f)
        local now = play.shot(f).id
        if o and who~=seen[#seen] then seen[#seen+1] = who end
        if o and last and shot==now then
            local step = length(o-last)
            assert(step<.17,string.format("the key jumps %.0f mm at %d",1000*step,f))
            fastest = math.max(fastest,step)
        end
        if now=="slide" and f>=b.at("moment.slide")-2 then
            for _,x in ipairs{-.03,.145} do
                local u,v = framed(play,f,o+R*vec(x,0,0))
                assert(u>.02 and u<.98 and v>.02 and v<.98,string.format("key leaves the frame at %d (%.2f, %.2f)",f,u,v))
            end
        end
        if f>=shoe and now=="slide" then assert(length(o-b.shoe(f))<.0001,"keep the key against the toe") end
        last,shot = o,now
    end
    local way = table.concat(seen," ")
    assert(way=="Marv pin fall floor Gus","the key went "..way)
    assert(b.at("shot.open.start")-shoe>=6,"let it settle against the shoe")
    return string.format("PASS the key went %s, fastest move %.0f mm a frame",way,1000*fastest)
end

--- Gus has it in the question and holds it out at the curb for long enough to read.
function checks.test_key_in_hand(play)
    local count = 0
    for _,range in ipairs{{b.at("shot.again.start"),b.at("shot.last.start")},{b.at("moment.back")+15,play.N}} do
        for f=range[1],range[2]-1 do
            local o,R,owner = b.key(f)
            local x,y = framed(play,f,o)
            local u,v = framed(play,f,o+R*vec(.15,0,0))
            local size = math.sqrt(((u-x)*.5625)^2+(v-y)^2)
            assert(owner=="Gus" and size>.082 and math.min(x,y,u,v,1-x,1-y,1-u,1-v)>.05,"show the key in Gus's hand at "..f)
            if play.shot(f).id=="again" then
                local _,bottom = framed(play,f,o-R*vec(.044,0,0))
                assert(x>.13 and bottom<.92 and size>.18,"frame the whole key beside Gus at "..f)
                if f>=b.at("line.again.start") then assert(bottom<.76,"the key must clear the question at "..f) end
            end
            local miss=length(d.grip(play.pose("G",f),"R",{1,2})-o)
            assert(miss<.046,string.format("Gus is %.0f mm from the key at %d",miss*1000,f))
            count=count+1
        end
    end
    assert(play.N-b.at("moment.back")-15>=45,"leave the key up for a second and a half")
    return "PASS Gus shows the key for "..count.." frames across both shots"
end

--- Given a closed door, keep both feet inside. At the car the sleeve clears the sill while the glasses come off.
function checks.test_doors(play)
    local shut = b.at("moment.shut")
    for f=shut-4,b.at("shot.wait.start")-1 do
        local p = play.pose("M",f)
        for _,side in ipairs{"L","R"} do
            assert(p.P["foot."..side][3]<-.24,"back the shoe away from the door at "..f)
        end
    end
    for f=b.at("moment.fling")-7,b.at("moment.fling")+8 do
        local elbow = play.pose("M",f).P["lowerarm01.L"]
        assert(elbow[2]>1.00,"lift his sleeve clear of the coupe at "..f)
    end
    return "PASS both feet clear of the closet door, elbow above the window sill"
end

--- The coupe comes back no faster than it left and stops where it started.
function checks.test_coupe(play)
    local front = require("front")
    local out,back = 0,0
    for f=b.at("shot.leaves.start"),play.N-2 do
        local step = front.travel(f+1)-front.travel(f)
        out,back = math.max(out,step),math.max(back,-step)
    end
    assert(back<=out,"it comes back faster than it left")
    assert(abs(front.travel(play.N-1))<.02,"it stops at the door before the end")
    local brake,fling,reverse = b.at("moment.brake"),b.at("moment.fling"),b.at("moment.back")
    assert(front.travel(brake)>.85*front.FAR and brake<fling and fling<reverse,"brake, glasses, then reverse")
    local stop = front.lights(brake)
    local _,white = front.lights(reverse)
    assert(stop==1 and white==1,"the tail lights tell the story")
    for _,v in ipairs{{-8,"on"},{-4,"hand"},{2,"air"}} do
        local f = fling+v[1]
        local _,_,state = front.glasses(play.pose("M",f),f)
        assert(play.shot(f).id=="fling" and state==v[2],"show the glasses "..v[2])
    end
    local still = 0
    for f=play.N-1,1,-1 do
        if abs(front.travel(f)-front.travel(f-1))>.004 then break end
        still = still+1
    end
    assert(still>=10,"hold the last picture for a third of a second, not "..still.." frames")
    return string.format("PASS away at %.0f km/h at most, back at %.0f, then still for %d frames",out*108,back*108,still)
end

--- Every hand gets to what it reaches for. A failure names each stretch where one falls short.
local function reaches(play,first,stop)
    local limit,worst,count = .05,0,0
    local short,open = {},{}
    for f=first,stop-1,2 do
        for _,who in ipairs(play.shot(f).visible) do
            local p = play.pose(who,f)
            for side,miss in pairs(p.miss) do
                local key = who.."."..side
                worst = math.max(worst,miss)
                local row = open[key]
                if miss>limit then
                    if not row or f-row[2]>4 then row = {f,f,0} open[key] = row short[#short+1] = {key,row} end
                    row[2],row[3] = f,math.max(row[3],miss)
                end
            end
            count = count+1
        end
    end
    local list = {}
    for i,v in ipairs(short) do list[i] = string.format("%s %d to %d by %.0f mm",v[1],v[2][1],v[2][2],1000*v[2][3]) end
    assert(#list==0,"a hand falls short, "..table.concat(list,", "))
    return string.format("PASS %d poses, hands within %.0f mm of what they reach for",count,1000*worst)
end

--- No wrist folds further than a wrist can while we can see it.
local function wrists(play,first,stop)
    local most,where,count = 0,"",0
    for f=first,stop-1,2 do
        local shot = play.shot(f)
        for _,who in ipairs(shot.visible) do
            if who=="G" or shot.set~="street" then
                local p = play.pose(who,f)
                for _,side in ipairs{"L","R"} do
                    local x,y,ahead = framed(play,f,p.P["wrist."..side])
                    if ahead>0 and x>0 and x<1 and y>0 and y<1 then
                        local fold = b.fold(p,side)
                        count = count+1
                        if fold>most then most,where = fold,who.."."..side.." at "..f end
                    end
                end
            end
        end
    end
    local found = string.format("the most a wrist folds is %.0f degrees, %s, over %d hands in the picture",most,where,count)
    assert(most<=80,found)
    return "PASS "..found
end

function checks.test_wrists_first(play) return wrists(play,0,play.N//2) end
function checks.test_wrists_second(play) return wrists(play,play.N//2,play.N) end

function checks.test_reach_first(play) return reaches(play,0,play.N//2) end
function checks.test_reach_second(play) return reaches(play,play.N//2,play.N) end

--- The shot lands on its flash, the mop can be heard and the song stops dead.
function checks.check_stems(events,s)
    local music,foley = s.stem("music"),s.stem("foley")
    local bang = b.at("moment.bang")
    assert(s.max(s.abs(s.slice(foley,bang*1600,(bang+2)*1600)))>4*s.max(s.abs(s.slice(foley,(bang-3)*1600,(bang-1)*1600))),
        "the shot belongs on its flash")
    local punchline = b.at("line.knew.end")
    assert(s.max(s.abs(s.slice(foley,(punchline-8)*1600,punchline*1600)))<.001,"keep the bolt off the end of try it")
    local mop = b.at("moment.mop")
    assert(s.db(s.slice(foley,mop*1600,(mop+8)*1600))>-34,"the mop is too quiet")
    local brake = b.at("moment.brake")
    assert(s.db(s.slice(music,(brake-20)*1600,(brake-2)*1600))>-30,"the song is too quiet to notice when it stops")
end

return checks
