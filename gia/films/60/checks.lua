local d = require("house.drawing")
local b = require("blocking")
local chair = require("chair")
local giant = require("barbara")
local prop = require("things")

local checks = {
    cast = {B={module="barbara"},W={module="granny"}},
    principal = {lie="M",ear="B",deliver="B",teach="M"},
    hidden = {
        tuck="Only Gus's hand and the slot in the chair are in the picture while the tracker goes in.",
        car="Both men are small and turned away while the black car comes between us and them.",
        finger="Only his finger on the worn arm is in the picture.",
        inspect="All 3 faces of this picture are in profile across the chair.",
        gold="Only the pistol coming out of his coat is in the picture.",
        oneeye="Gus opens 1 eye and keeps the other one shut.",
        villa="We are behind the coupe as it rolls up.",
        free="Both men stand far behind the missile so that the sign is read first.",
        roof="Gus turns to the coupe and we see him from the side.",
        away="The coupe drives away from us."
    },
    unaudited = {B="test_barbara",W="She is only ever a photograph on Marv's phone."},
    silence = {{"music","moment.bang","shot.away.start"},{"dialogue","line.teach.end",nil}},
    audible = {{"music",0,"moment.bang"},{"music","shot.away.start"}},
    lands = {{"foley","moment.bang"}}
}

--- The road is a curb lower than the sidewalk, and in the coupe their feet are on its floor.
function checks.floor(k,f,info)
    local shot = b.shot(f)
    if shot=="villa" or shot=="dot" or shot=="neither" or shot=="away" then
        local car = b.coupe(f)
        return math.min((car.pos+car.rot*vec(0,info.car,.5))[2],(car.pos+car.rot*vec(0,info.car,.9))[2])
    end
    if shot=="pov" then return k=="B" and b.ROAD or -.25 end
    return 0
end

local EYE = {M=.02937,B=.02937,G=.030399,W=.030399}

--- The house measurements of a face. Barbara's are moved to where his bigger head is drawn.
function checks.landmarks(key,f,p)
    local R = p.R.head
    local centre = p.H+R*(1.055*vec(0,-.0014,.0701))
    local across = 1.052*1.055*(EYE[key] or .03)
    local marks = {
        centre=centre,ray=R*ry(p.gaze)*rx(-p.look)*vec(0,0,1),
        eyes={centre+R*vec(-across,0,.015),centre+R*vec(across,0,.015)},
        mouth=p.H+R*vec(0,-.076,.101),talk=p.talk,blink=p.blink
    }
    if key=="B" then
        marks.centre,marks.mouth = giant.big(p,marks.centre),giant.big(p,marks.mouth)
        for i=1,2 do marks.eyes[i] = giant.big(p,marks.eyes[i]) end
    end
    return marks
end

--- The words, the order and the length the film stands on.
function checks.check(play)
    local lines = {}
    for _,e in ipairs(play.events) do lines[e.id] = e end
    assert(string.find(lines.wanted.text,"goon"),"the first line has to say goon")
    assert(lines.wanted.start<=6,"open on the first word")
    local last = play.events[#play.events]
    assert(last.id=="teach" and last.speaker=="M" and string.find(last.text,"goon"),"Marv's rhyme is the last thing spoken")
    assert(lines.no.start-lines.righthere["end"]<=2,"No. comes right on top of the question")
    assert(play.N>=1500 and play.N<=1800,"50 to 60 seconds, not "..play.N/30)
    assert(b.at("shot.free.start")+28<=lines.give.start,"read FREE before Marv speaks")
end

--- How near a straight line from the muzzle comes to a man made of a few upright points.
local function near(o,way,q)
    local v = q-o
    return length(v-math.max(0,dot(v,way))*way)
end

local JOINTS = {"head","neck01","root","upperleg01.L","upperleg01.R","lowerleg01.L","lowerleg01.R","foot.L","foot.R","wrist.L","wrist.R"}

--- The barrel looks at the asphalt or at the black car's front tire on every frame, and never near anybody.
function checks.test_muzzle(play)
    local closest,who,frame = 9,"",0
    local out = 0
    for f=b.at("shot.gold.start"),b.at("shot.deliver.start")-1 do
        local p = play.pose("B",f)
        if p.barrel then
            out = out+1
            local way = vec(p.barrel)
            local o,R = prop.hold(p.P["wrist.R"],way)
            local tip = giant.big(p,o+R*prop.MUZZLE)
            assert(way[2]<-.20,"the barrel comes up past the tire at "..f)
            assert(tip[1]>1.16,"the pistol leaves the side of his own car at "..f)
            local reach = (b.ROAD-tip[2])/way[2]
            local hit = tip+way*reach
            assert(hit[1]>1.16 and reach<2.2,"the barrel looks past his own car at "..f)
            for _,k in ipairs{"M","G"} do
                local q = play.pose(k,f)
                for _,j in ipairs(JOINTS) do
                    local gap = near(tip,way,q.P[j])
                    if gap<closest then closest,who,frame = gap,k,f end
                end
            end
        end
    end
    assert(closest>.30,string.format("the barrel passes %.2f m from %s at %d",closest,who,frame))
    assert(out>150,"the pistol is out for the whole whisper")
    return string.format("PASS %d frames, never nearer than %.2f m to Marv or Gus",out,closest)
end

--- And not at his own shoes.
function checks.test_own_feet(play)
    local closest,frame = 9,0
    for f=b.at("shot.gold.start"),b.at("shot.deliver.start")-1 do
        local p = play.pose("B",f)
        if p.barrel then
            local way = vec(p.barrel)
            local o,R = prop.hold(p.P["wrist.R"],way)
            local tip = giant.big(p,o+R*prop.MUZZLE)
            for _,j in ipairs{"foot.L","foot.R","lowerleg01.L","lowerleg01.R"} do
                local gap = near(tip,way,giant.big(p,p.P[j]))
                if gap<closest then closest,frame = gap,f end
            end
        end
    end
    assert(closest>.16,string.format("the barrel passes %.2f m from his own leg at %d",closest,frame))
    return string.format("PASS the barrel stays %.2f m clear of his own legs",closest)
end

--- Only his eyebrows move while he listens. The barrel already looks at his own tire and hangs still until it goes off.
function checks.test_brows_only(play)
    local a,c,bang = b.at("moment.first"),b.at("moment.second"),b.at("moment.bang")
    assert(b.brows(a+9)-b.brows(a)>.7 and b.brows(c+10)-b.brows(c)>.5,"2 clear steps in his eyebrows")
    local function pistol(f)
        local p = play.pose("B",f)
        local way = vec(p.barrel)
        local o,R = prop.hold(p.P["wrist.R"],way)
        return giant.big(p,o+R*prop.MUZZLE),way
    end
    local home,way = pistol(a)
    local far,turn = 0,0
    for f=a,bang-1 do
        local tip,dir = pistol(f)
        far,turn = math.max(far,length(tip-home)),math.max(turn,deg(math.acos(clip(dot(dir,way),-1,1))))
    end
    assert(far<.010 and turn<1,string.format("the pistol moves %.0f mm and %.1f degrees while he listens",1000*far,turn))
    local tip,dir = pistol(bang)
    local miss = near(tip,dir,b.HOLE)
    assert(miss<.12,string.format("the shot passes %.2f m from the hole in the tire",miss))
    assert(b.sink(bang)==0 and b.sink(bang+74)>.13,"the car goes down after the shot")
    return string.format("PASS the barrel hangs still within %.0f mm and %.1f degrees, then %.2f m from the hole in the tire",1000*far,turn,miss)
end

--- Marv only asks him down with 1 finger. After that neither hand goes anywhere until he has finished.
function checks.test_marvs_hands(play)
    local first,last = b.at("moment.first"),b.at("line.happens.end")
    local home,far = play.pose("M",first),0
    for f=first,last do
        local p = play.pose("M",f)
        for _,j in ipairs{"wrist.L","wrist.R"} do far = math.max(far,length(p.P[j]-home.P[j])) end
    end
    assert(far<.10,string.format("a hand of Marv's moves %.0f mm in the whisper",1000*far))
    return string.format("PASS both hands hang still within %.0f mm for %d frames",1000*far,last-first)
end

--- Nobody jumps when it goes off.
function checks.test_no_flinch(play)
    local bang,far = b.at("moment.bang"),0
    for _,k in ipairs{"M","G","B"} do
        local before,after = play.pose(k,bang-1),play.pose(k,bang+6)
        for _,j in ipairs{"head","neck01","root"} do far = math.max(far,length(after.P[j]-before.P[j])) end
    end
    assert(far<.03,string.format("somebody jumps %.0f mm",1000*far))
    return string.format("PASS nobody moves more than %.0f mm on the shot",1000*far)
end

--- He is drawn a third larger about the ground he stands on. His soles stay on it and he looks down on everybody.
function checks.test_barbara(play)
    local low,high = 9,0
    for f=0,play.N-1,3 do
        local seen = false
        for _,k in ipairs(play.shot(f).visible) do seen = seen or k=="B" end
        if seen then
            local p = play.pose("B",f)
            local ground = b.place("B",f).floor or 0
            for _,s in ipairs{"L","R"} do
                local sole = giant.big(p,p.P["foot."..s])[2]-ground-.092*giant.SCALE
                if b.shot(f)~="pov" then
                    assert(math.abs(sole)<.02,string.format("his %s sole is %.0f mm off the ground at %d",s,1000*sole,f))
                end
            end
            low = math.min(low,giant.big(p,p.H)[2]-ground)
            high = math.max(high,giant.big(p,p.H)[2]-ground)
        end
    end
    local man = play.pose("M",b.at("shot.whisper.start")).H[2]
    assert(high-man>.40,string.format("he is only %.2f m taller than Marv",high-man))
    return string.format("PASS soles on the ground and eyes up to %.2f m above Marv's",high-man)
end

--- Whoever holds something really reaches it.
function checks.test_reach(play)
    local worst,where,short = 0,0,{}
    for f=0,play.N-1,2 do
        for _,k in ipairs{"M","G","B"} do
            local shown = k=="M" and b.shot(f)=="pov" or k=="G" and b.shot(f)=="dot" or k=="B" and b.shot(f)=="eyes"
            for _,v in ipairs(play.shot(f).visible) do shown = shown or v==k end
            if shown then
                local p = play.pose(k,f)
                for _,gap in pairs(p.miss or {}) do
                    if gap>worst then worst,where = gap,f end
                    if gap>.012 then short[b.shot(f)] = math.max(short[b.shot(f)] or 0,math.floor(1000*gap)) end
                end
            end
        end
    end
    local list = ""
    for id,gap in pairs(short) do list = list.." "..id.." "..gap end
    assert(worst<.012,string.format("a hand stops %.0f mm short at %d. In mm,%s",1000*worst,where,list))
    return string.format("PASS every hand within %.0f mm of what it holds",1000*worst)
end

--- The price stays on the chair until 1 million dollars takes its place.
function checks.test_price(play)
    assert(b.sign(b.at("line.million.end")) and not b.sign(b.at("shot.righthere.start")),"the $80 sign comes down after the offer")
    return "PASS $80, then 1 million dollars, then FREE"
end

return checks
