local d = require("house.drawing")
local b = require("blocking")
local hall = require("hall")
local prop = require("things")

local checks = {
    cast = {M="shirt",G="shirt"},
    principal = {last="M",cheat="M"},
    hidden = {
        probe="He studies the keypad in profile and only turns to us at the end.",
        rule="Only the little screen is in the shot.",
        slot="Only his hand and the key are in the shot.",
        listen="We look out through the slot. The mask leaves a narrow strip for both faces.",
        aim="He aims in profile, with the keypad on the right.",
        lower="He lowers the pistol in profile, with the keypad on the right.",
        coin="Only the bullet is in the shot.",
        become="They face each other in profile over the pistol.",
        hear="Both men are small in the locked shot of the closet.",
        wait="Gus has his eyes shut and Marv is small in the doorway.",
        type="His hand is on the buttons and his face is out of the shot.",
        slide="Only the key and his shoes are in the shot.",
        next="His hand is on the buttons and his face is out of the shot.",
        leaves="He walks out in profile with his eyes on the ground.",
        fling="Marv looks up the street in profile.",
        returns="He is in profile and doesn't look up."
    },
    -- No song until the coupe, and none after the brake lights.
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
    assert(lines.put.speaker=="M" and lines.higus.text==lines.hi.text,"both messages greet Gus with the same words")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- The 2 messages are the same picture of the same man. Only the light and Gus are new.
function checks.test_messages_match(play)
    local first,last = b.at("line.hi.start")+8,b.at("line.higus.start")+8
    local e1,a1,v1 = play.lens(first)
    local worst = 0
    for _,f in ipairs{b.at("shot.morning1.start"),b.at("line.put.start")+10,last,b.at("line.rhyme.end")} do
        local e,a,v = play.lens(f)
        assert(length(e-e1)<1e-6 and length(a-a1)<1e-6 and abs(v-v1)<1e-6,"the same lens at "..f)
        local p,q = play.pose("M",first),play.pose("M",f)
        for _,joint in ipairs{"head","neck01"} do
            local x1,y1 = framed(play,first,p.P[joint])
            local x2,y2 = framed(play,f,q.P[joint])
            worst = math.max(worst,abs(x1-x2),abs(y1-y2))
        end
    end
    assert(worst<.045,string.format("his face is %.1f%% of the picture away from this morning",100*worst))
    return string.format("PASS 1 lens for both messages, his face within %.1f%% of the picture",100*worst)
end

--- The reading glasses belong to the man who can think.
function checks.test_glasses(play)
    local set = require("set")
    local clear = {morning1=true,morning2=true,wait=true,mom=true,wife=true,nine=true,type=true,ago=true,slide=true,vault=true,beat=true,next=true,imhim=true,last=true}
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

--- The key stands beside Marv's head when he says he threw it away.
function checks.test_key_behind_marv(play)
    local first,last = b.at("word.rhyme.threw")+13,b.at("line.rhyme.end")
    local tall,edge = 9,1
    for f=first,last,3 do
        local o,R = b.key(f)
        local _,top = framed(play,f,o+R*vec(.142,0,0))
        local x,low = framed(play,f,o-R*vec(.035,0,0))
        local head = framed(play,f,play.pose("M",f).P.head)
        tall = math.min(tall,low-top)
        edge = math.min(edge,x,1-x,top)
        assert(x-head>.25,string.format("the key is only %.0f%% of the picture from the middle of his head at %d",100*(x-head),f))
    end
    assert(tall>.10,string.format("the key is only %.0f%% of the picture tall",100*tall))
    assert(edge>.06,"the key comes too near the edge")
    assert(last-first>=45,"leave the key up for a second and a half, not "..(last-first).." frames")
    return string.format("PASS the key is up beside his head for %d frames, %.0f%% of the picture tall",last-first,100*tall)
end

--- 11 and 1 are the same still picture, and nobody can mix them up.
function checks.test_clock(play)
    local e1,a1,v1 = play.lens(b.at("shot.hear.start"))
    local e2,a2,v2 = play.lens(b.at("shot.wait.start"))
    assert(length(e1-e2)<1e-6 and length(a1-a2)<1e-6 and v1==v2,"1 locked shot on both sides of the cut")
    for f=0,play.N-1 do
        local want = f<b.at("shot.wait.start") and "eleven" or f<b.at("shot.next.start") and "one" or "onefour"
        assert(b.clock(f)==want,"the clock is wrong at "..f)
    end
    local before,after = b.at("shot.wait.start")-b.at("shot.hear.start"),b.at("shot.mom.start")-b.at("shot.wait.start")
    assert(after>=30,"let 1:00 stand for a second")
    return string.format("PASS 11:00 for %d frames, 1:00 for %d, 1 lens",before,after)
end

--- His finger is on the right button each time, 1 2 3 4 and then 4 3 2 1.
function checks.test_code(play)
    local far = 0
    for name,word in pairs{["moment.one"]="1234",["moment.four"]="4321"} do
        for i=1,4 do
            local f = b.at(name)+(i-1)*b.STEP+1
            local _,_,count,down = b.typing(f)
            assert(count==i and down==word:sub(i,i),"button "..word:sub(i,i).." at "..f)
            local tip = d.grip(play.pose("M",f),"R",{2})
            local q = hall.PAD+prop.button(down)+vec(0,0,.012)
            local miss = length(vec(tip[1]-q[1],tip[2]-q[2],0))
            assert(miss<.022,string.format("his finger is %.0f mm from %s at %d",1000*miss,down,f))
            far = math.max(far,miss)
        end
    end
    return string.format("PASS 8 buttons, his finger within %.0f mm of the middle of each",1000*far)
end

--- The key goes from Gus to Marv to the slot, comes back along the floor and never jumps inside a shot.
function checks.test_key(play)
    local seen,last,shot,fastest = {},nil,nil,0
    for f=0,play.N-1 do
        local o,_,who = b.key(f)
        local now = play.shot(f).id
        if o and who~=seen[#seen] then seen[#seen+1] = who end
        if o and last and shot==now and who~="gone" then
            local step = length(o-last)
            assert(step<.17,string.format("the key jumps %.0f mm at %d",1000*step,f))
            fastest = math.max(fastest,step)
        end
        last,shot = o,now
    end
    local way = table.concat(seen," ")
    assert(way=="G both M fall gone floor G","the key went "..way)
    return string.format("PASS the key went %s, fastest move %.0f mm a frame",way,1000*fastest)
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
    local mop = b.at("moment.mop")
    assert(s.db(s.slice(foley,mop*1600,(mop+8)*1600))>-34,"the mop is too quiet")
    local brake = b.at("moment.brake")
    assert(s.db(s.slice(music,(brake-20)*1600,(brake-2)*1600))>-30,"the song is too quiet to notice when it stops")
end

return checks
