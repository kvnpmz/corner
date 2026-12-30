local d = require("house.drawing")
local b = require("blocking")

local checks = {
    cast = {M="shirt",G="shirt"},
    principal = {
        open="G",first="M",disarm="M",whisper="G",second="M",mind="M",nod="M",third="M",empty="G",slip="M",
        eye="G",phone="G",clean="G",rhyme="M",flip="G",again="M"
    },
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
        {"music","line.rhyme.end","moment.taken"},
        {"music","moment.again"}
    }
}

--- Turn a dry reading into the killer. Slower and lower, with the liveliness pressed out of it.
function checks.repair(id,name,raw)
    local a = require("house.audio")
    local up,down = 9,8
    if name == "colder" then up,down = 6,5 end
    local x = a.resample(raw,up,down)
    local loud = a.gaussian(a.peak(a.abs(x),1441),480)
    local ceiling = .55*a.max(loud)
    local even = x*a.minimum(1,ceiling/a.maximum(loud,.0001))
    return even+.35*a.filt(even,85,230)
end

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
    for i=1,#b.ON do song = song+b.at(b.OFF[i+1])-b.at(b.ON[i]) end
    assert(song+25<56*30,"the track runs out")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
end

--- One shot for every change. Same height and same lens, also from the other side.
function checks.test_same_shot(play)
    local eye,_,angle = play.lens(b.at("shot.first.start"))
    for _,id in ipairs{"second","third","slip","rhyme","again","flip"} do
        local e,_,a = play.lens(b.at("shot."..id..".start"))
        assert(abs(e[2]-eye[2])<1e-6 and abs(a-angle)<1e-6,"same height and lens in "..id)
        if id~="flip" then assert(length(e-eye)<1e-6,"same place in "..id) end
    end
    return "PASS 7 shots of the change from one height with one lens"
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
    assert(play.shot(bang).id=="first","the shot goes off in the shot of the change")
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
