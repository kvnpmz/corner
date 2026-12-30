local d = require("house.drawing")
local b = require("blocking")

local checks = {
    cast = {M="shirt",G="shirt"},
    principal = {first="M",where="M",second="M",third="M",slip="M",phone="G",rhyme="M",flip="G"},
    hidden = {
        count="Only his arm is in the shot, coming in over the 4 bottles.",
        empty="He waits for it with his eyes shut.",
        eye="His face in profile, close enough to see one eye open."
    },
    -- The song is gone from the first frame after the word until somebody has the lotion.
    silence = {
        {"music","line.when.end","line.cure.end"},
        {"music","line.promise.end","line.bless.end"},
        {"music","line.gooned.end+4","moment.count"},
        {"music","line.rhyme.end","moment.taken"}
    }
}

--- How near a line comes to a point. The line starts at o and only runs forward.
local function past(o,way,q)
    local v = q-o
    return length(v-math.max(0,dot(v,way))*way)
end

local function off_neck(q,p)
    local a,c = p.P.neck01,p.P.neck03
    local v = c-a
    return length(q-(a+clip(dot(q-a,v)/dot(v,v),0,1)*v))
end

--- The word is the last one before every cut, the rhyme is the last thing said, and there is song left.
function checks.check(play)
    local lines = {}
    for _,e in ipairs(play.events) do
        assert(e.speaker=="M" or e.speaker=="G","only the partners speak, not "..e.speaker)
        lines[e.id] = e
    end
    for i,id in ipairs{"when","promise","gooned","rhyme"} do
        assert(string.find(lines[id].text,"goon"),id.." has to say it")
        if id~="gooned" then assert(string.match(lines[id].text,"goon%.$"),id.." has to end on it") end
        local late = b.at(b.OFF[i])-lines[id]["end"]
        assert(late>=0 and late<=4,"cut the radio right after "..id)
    end
    assert(play.events[#play.events].id=="rhyme","the rhyme is the last thing spoken")
    local song = b.at(b.OFF[1])
    for i=1,#b.ON do song = song+(b.OFF[i+1] and b.at(b.OFF[i+1]) or play.N)-b.at(b.ON[i]) end
    assert(song+25<56*30,"the track runs out")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- One shot for every change. Same height and same lens, also from the other side.
function checks.test_same_shot(play)
    local eye,_,angle = play.lens(b.at("shot.first.start"))
    for _,id in ipairs{"where","second","third","slip","rhyme","flip"} do
        local e,_,a = play.lens(b.at("shot."..id..".start"))
        assert(abs(e[2]-eye[2])<1e-6 and abs(a-angle)<1e-6,"same height and lens in "..id)
        if id~="flip" then assert(length(e-eye)<1e-6,"same place in "..id) end
    end
    return "PASS 7 shots of the change from one height with one lens"
end

--- The word lands and Marv stays as he is for more than a second. Neither hand and not his head goes anywhere.
function checks.test_nothing_happens_to_marv(play)
    local word,cut = b.at(b.OFF[4]),b.at("shot.flip.start")
    assert(cut-word>=40,"hold on Marv after the word, not "..(cut-word).." frames")
    assert(play.shot(word).id=="rhyme" and play.shot(cut-1).id=="rhyme","stay in Marv's shot for the whole hold")
    local start,far = play.pose("M",word),0
    for f=word+1,cut-1 do
        local p = play.pose("M",f)
        for _,joint in ipairs{"wrist.L","wrist.R","head","neck01"} do far = math.max(far,length(p.P[joint]-start.P[joint])) end
    end
    assert(far<.02,string.format("Marv moves %.0f mm after the word",1000*far))
    return string.format("PASS nothing moves on Marv by more than %.0f mm for %d frames after the word",1000*far,cut-word)
end

--- Where a point falls in the picture. Both run from 0 to 1, across from the left and down from the top.
local function framed(play,f,q)
    local eye,aim,angle = play.lens(f)
    local ahead = norm(aim-eye)
    local right = norm(cross(ahead,vec(0,1,0)))
    local up = cross(right,ahead)
    local v = q-eye
    local half = math.tan(angle*pi/360)*dot(v,ahead)
    return .5+.5*dot(v,right)/(half*9/16),.5-.5*dot(v,up)/half
end

--- We meet Gus as he always is, then he snaps straight, then his whole offer stands in the picture and waits.
function checks.test_whole_offer(play)
    local cut,turn = b.at("shot.flip.start"),b.at(b.OFF[4])+b.TURN
    local out,taken = b.at(b.OFF[4])+b.SHOOT+6,b.at(b.ON[4])
    assert(turn-cut>=6,"show Gus as he was before his spine goes")
    local slack,straight = play.pose("G",turn-1),play.pose("G",turn+8)
    local rise = 1000*(straight.P.head[2]-slack.P.head[2])
    assert(rise>25,string.format("his head comes up only %.0f mm",rise))
    local wait = taken-14-out
    assert(wait>=14,"let the offer stand before Marv reaches, not "..wait.." frames")
    local size,edge = require("things").SIZE,1
    for f=out,taken-4 do
        local o,R = b.bottle(1,f)
        local hand = play.pose("G",f).P["wrist.L"]
        for _,q in ipairs{o+R*vec(-.044*size,-.088*size,0),o+R*vec(.044*size,-.088*size,0),o+R*vec(0,.097*size,0),hand} do
            local x,y = framed(play,f,q)
            edge = math.min(edge,x,1-x,y,1-y)
        end
    end
    assert(edge>.04,string.format("the offer comes within %.0f%% of the edge of the picture",100*edge))
    return string.format("PASS Gus rises %.0f mm, then hand and bottle stand clear of the edge by %.0f%% for %d frames",rise,100*edge,taken-4-out)
end

--- Follow the barrel from the holster to Gus's waistband. It may never point at either of them.
function checks.test_line_of_fire(play)
    local first,last = b.at(b.OFF[1])+6,b.at("shot.disarm.start")+27
    local near,tilt,count = 9,0,0
    for f=first,last do
        local o,R,who = b.pistol(f)
        if o and who~="holster" then
            local way,muzzle = R*vec(1,0,0),o+R*d.muzzle()
            local M,G = play.pose("M",f),play.pose("G",f)
            local other = who=="M" and G or M
            for _,joint in ipairs{"root","spine01","neck01","head"} do
                local gap = past(muzzle,way,other.P[joint])
                assert(gap>.24,string.format("the barrel passes %.0f mm from the other man's %s at %d",1000*gap,joint,f))
                near = math.min(near,gap)
            end
            for _,p in ipairs{M,G} do
                local gap = past(muzzle,way,p.P.head)
                assert(gap>.17,string.format("the barrel passes %.0f mm from a head at %d",1000*gap,f))
                near = math.min(near,gap)
            end
            if f>=b.at(b.OFF[1])+19 and f<b.at("shot.disarm.start")+4 then
                tilt = math.max(tilt,deg(acos(clip(way[2],-1,1))))
            end
            count = count+1
        end
    end
    assert(tilt<8,string.format("straight up, not %.1f degrees off",tilt))
    local bang = b.at("moment.bang")
    assert(play.shot(bang).id=="where","the shot goes off in the shot of the change")
    return string.format("PASS barrel over %d frames, %.1f degrees from straight up at most, no body within %.0f mm of its line",count,tilt,1000*near)
end

--- Marv's fingers stay on the edge of the collar and off the throat, both times.
function checks.test_collar(play)
    local near,far,count = 9,0,0
    for _,span in ipairs{{b.at(b.OFF[2])+2,b.at(b.ON[2])+24},{b.at(b.OFF[3])+44,b.at("shot.window.start")-1}} do
        for f=span[1],span[2] do
            local M,G = play.pose("M",f),play.pose("G",f)
            for _,side in ipairs{"L","R"} do
                for finger=1,5 do
                    local tip = d.grip(M,side,{finger})
                    local gap = off_neck(tip,G)
                    assert(gap>.085,string.format("finger %d of %s is %.0f mm from the middle of the neck at %d",finger,side,1000*gap,f))
                    near = math.min(near,gap)
                end
                if b.pull(f)>.99 then
                    local miss = length(d.grip(M,side,{2,3})-(G.S+G.C*b.fist(side)))
                    assert(miss<.05,string.format("%s hand is %.0f mm from the collar at %d",side,1000*miss,f))
                    far = math.max(far,miss)
                end
            end
            count = count+1
        end
    end
    return string.format("PASS both hands on the collar over %d frames, fingers at least %.0f mm from the middle of the neck, %.0f mm from the edge they hold",count,1000*near,1000*far)
end

--- Marv never touches more than the collar. A finger may be on the band. Anywhere else it stays off the shirt.
local function only_collar(play,first,last)
    local prop = require("things")
    -- The front of the shirt as a net of spots, each with its way out from the chest.
    local shirt = {R={},L={}}
    for side,s in pairs{R=1,L=-1} do
        for i=0,5 do
            --- Past the end of the modelled cloth a spot has no way out of its own and takes the one above it.
            local out
            for k=0,5 do
                local a,down = s*(.1+.22*i),.006+.026*k
                local o,u,v = prop.shirt(a,.03,down),prop.shirt(a+.04,.03,down),prop.shirt(a,.03,down+.008)
                local across = cross(v-o,u-o)
                if length(across)>1e-9 then out = norm(across) end
                shirt[side][#shirt[side]+1] = {o,out[3]<0 and -out or out}
            end
        end
    end
    local close,where,count = 9,"no hand",0
    for f=first,last do
        local M,G = play.pose("M",f),play.pose("G",f)
        local X,Y,Z = G.C*vec(1,0,0),G.C*vec(0,1,0),G.C*vec(0,0,1)
        for side,s in pairs{L=-1,R=1} do
            local band = {}
            for i=0,5 do for k=0,2 do band[#band+1] = prop.band(s*(.1+.22*i),b.slack(f),k/2,b.grab(G,f)) end end
            for n=1,5 do
                for j=3,4 do
                    local q = (j==4 and d.grip(M,side,{n}) or d.drawn(M,side,M.P["finger"..n.."-"..j.."."..side]))-G.S
                    q = vec(dot(q,X),dot(q,Y),dot(q,Z))
                    local near,spot,collar = .10,nil,9
                    for _,c in ipairs(shirt[side]) do
                        local e = length(q-c[1])
                        if e<near then near,spot = e,c end
                    end
                    if spot then
                        for _,v in ipairs(band) do collar = math.min(collar,length(q-v)) end
                        if near<collar then
                            local off = dot(q-spot[1],spot[2])
                            count = count+1
                            if off<close then close,where = off,string.format("%s finger %d at %d",side,n,f) end
                        end
                    end
                end
            end
        end
    end
    return close,where,count
end

function checks.test_only_the_collar(play)
    local on = b.at(b.ON[2])
    local close,where,count = only_collar(play,on+2,on+38)
    assert(close>.012,string.format("his %s is %.0f mm off the shirt",where,1000*close))
    return string.format("PASS nothing but the collar, the nearest finger is %.0f mm off the shirt over %d spots",1000*close,count)
end

--- 5 to the holster, 6 to the back pocket, 1 from the glove box by way of Gus. None of them jumps.
local function travels(play,i,expect)
    local fastest,seen,last,shot = 0,{},nil,nil
    for f=0,play.N-1 do
        local o,_,who = b.bottle(i,f)
        local now = play.shot(f).id
        if o and seen[#seen]~=who then seen[#seen+1] = who end
        if o and last and shot==now then
            local step = length(o-last)
            assert(step<.16,string.format("number %d jumps %.0f mm at %d",i,1000*step,f))
            fastest = math.max(fastest,step)
        end
        last,shot = o,now
    end
    local way = table.concat(seen," ")
    assert(way==expect,"number "..i.." went "..way)
    return string.format("PASS number %d went %s, fastest move %.0f mm a frame",i,way,1000*fastest)
end

function checks.test_bottle_5(play) return travels(play,5,"pack G M holster") end
function checks.test_bottle_6(play) return travels(play,6,"pack G both M pocket") end
function checks.test_bottle_1(play) return travels(play,1,"tray G both M") end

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

function checks.test_reach_first(play) return reaches(play,0,play.N//2) end
function checks.test_reach_second(play) return reaches(play,play.N//2,play.N) end

--- How near 2 straight pieces come to each other. Each has a start and a way to go.
local function apart(p,u,q,v)
    local w = p-q
    local a,c,e = dot(u,u),dot(v,v),dot(u,v)
    local g,h = dot(u,w),dot(v,w)
    local det = a*c-e*e
    local s = det>1e-9 and clip((e*h-c*g)/det,0,1) or 0
    local t = clip((e*s+h)/c,0,1)
    s = clip((e*t-g)/a,0,1)
    return length(w+s*u-t*v)
end

--- No sleeve goes through a bottle. The hand that has it may touch it, the rest of that arm may not.
local function sleeves(play,i,first,stop)
    local S = require("things").SIZE
    local limit,near,count = .08,9,0
    local short,open = {},{}
    for f=first,stop-1 do
        local shot = play.shot(f)
        local o,R,has = b.bottle(i,f)
        if o and has~="pocket" and has~="pack" and has~="tray" then
            local at,way = o-R*vec(0,.088*S,0),R*vec(0,.185*S,0)
            for _,who in ipairs(shot.visible) do
                local p = play.pose(who,f)
                for _,side in ipairs{"L","R"} do
                    local shoulder,elbow,wrist = p.P["upperarm01."..side],p.P["lowerarm01."..side],p.P["wrist."..side]
                    -- A hand that is on the bottle, or just coming to it or off it, brings its own cuff along.
                    local holds = apart(wrist,vec(0,.001,0),at,way)<.15
                    local gap = math.min(apart(shoulder,elbow-shoulder,at,way),apart(elbow,(wrist-elbow)*(holds and .5 or 1),at,way))
                    near = math.min(near,gap)
                    if gap<limit then
                        local key = string.format("%s.%s through number %d %s",who,side,i,has)
                        local row = open[key]
                        if not row or f-row[2]>2 then row = {f,f,9} open[key] = row short[#short+1] = {key,row} end
                        row[2],row[3] = f,math.min(row[3],gap)
                    end
                end
            end
            count = count+1
        end
    end
    local list = {}
    for k,v in ipairs(short) do list[k] = string.format("%s %d to %d at %.0f mm",v[1],v[2][1],v[2][2],1000*v[2][3]) end
    assert(#list==0,table.concat(list,", "))
    return string.format("PASS number %d over %d frames, every sleeve at least %.0f mm from its middle",i,count,1000*near)
end

function checks.test_sleeves_5(play) return sleeves(play,5,b.at("shot.disarm.start"),b.at("shot.dry.start")) end
-- Number 6 goes behind his back at the end, where his own arm closes over it.
function checks.test_sleeves_6(play) return sleeves(play,6,b.at("shot.second.start"),b.at("line.mind.start")+24) end
function checks.test_sleeves_1(play) return sleeves(play,1,b.at("shot.phone.start"),play.N) end

--- The song is there on both sides of every gap, at one level, and the shot lands on its flash.
function checks.check_stems(events,s)
    local music,foley = s.stem("music"),s.stem("foley")
    local function level(first,count) return s.db(s.slice(music,first*1600,(first+count)*1600)) end
    local loud = {}
    for i=1,#b.OFF do
        loud[#loud+1] = level(b.at(b.OFF[i])-8,8)
        if b.ON[i] then loud[#loud+1] = level(b.at(b.ON[i]),12) end
    end
    for i,v in ipairs(loud) do assert(v>-37,string.format("the radio is only %.1f dB at change %d",v,i)) end
    local bang = b.at("moment.bang")
    assert(s.max(s.abs(s.slice(foley,bang*1600,(bang+2)*1600)))>4*s.max(s.abs(s.slice(foley,(bang-3)*1600,(bang-1)*1600))),
        "the shot belongs on its flash")
end

return checks
