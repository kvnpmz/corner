--- When everything happens, where the 2 men stand and which hand has what.
local d = require("house.drawing")
local prop = require("things")
local b = {PACK=vec(-.60,.944,1.04), PACK_TURN=62, HOME={M={-1.19,1.62,168},G={-1.24,.74,14}}}
local S = prop.SIZE
local NECK = .088*S
local times = {}

--- Read a named moment once.
local function at(name)
    if not times[name] then times[name] = when(name) end
    return times[name]
end
b.at = at

--- A smooth 0 to 1 between two offsets from a named moment.
local function go(f,name,from,to)
    local t = at(name)
    return ease(f,t+from,t+to)
end
b.go = go

local function during(f,first,last)
    return f>=at(first) and (not last or f<at(last))
end
b.during = during

--- The 4 cuts in the music and the 4 returns. Each cut is the first frame after the word.
b.OFF = {"line.when.end","line.promise.end","line.gooned.end+4","line.rhyme.end"}
b.ON = {"line.cure.end","line.bless.end","moment.count","moment.taken"}

--- Frames after the last word. Marv has the picture to himself, then we see Gus, his spine goes and his arm follows.
b.HOLD,b.TURN,b.SHOOT = 42,53,59

--- When we cut inside the car he has been leaning in for this many frames.
b.INTO = 6

--- Go from 0 to 1 in a few frames, run a little past it and settle.
local function snap(t,rise,past)
    if t<=0 then return 0 end
    if t<rise then return (1+past)*ease(t/rise) end
    return 1+past*exp(-.42*(t-rise))*cos(.8*(t-rise))
end

--- How straight each man stands. 0 is himself. Marv only stands up properly, Gus goes past 1 and rings.
function b.stiff(k,f)
    if k=="M" then
        return math.max(go(f,b.OFF[1],0,7)-go(f,b.ON[1],0,9), go(f,b.OFF[2],0,6)-go(f,b.ON[2],0,8),
            go(f,b.OFF[3],0,6)-go(f,"shot.count.start",0,4))
    end
    return snap(f-at(b.OFF[4])-b.TURN,4,.2)-.6*go(f,b.ON[4],6,24)
end

--- How much of Marv the fender is carrying. He stays off it while he is busy.
function b.lean(f)
    return 1-go(f,b.OFF[1],0,8)+go(f,"line.figure.start",24,48)-go(f,b.OFF[2],0,7)+go(f,"line.mind.start",26,50)
        -go(f,b.OFF[3],0,8)+go(f,"shot.count.start",0,4)
end

function b.pack(v) return b.PACK+ry(b.PACK_TURN)*(vec(v)*S) end
function b.slot(i) return b.PACK+ry(b.PACK_TURN)*prop.slot(i) end

local function hip(p,v) return p.P.root+p.R.root*vec(v) end

--- Wrap a hand round something upright. The palm stops at the surface.
local function clasp(side,centre,radius,guide,fwd,palm,shape)
    return d.touching(side,centre-norm(vec(palm))*(radius+.012),guide,fwd,palm,shape or "hold","palm")
end

--- Gus has a bottle by the neck, thumb up.
local function neck(o,R,guide,fwd,palm)
    return clasp("L",o+R*vec(0,NECK,0),.021*S,guide or {.9,-1,-.5},fwd or {.12,.06,1},palm or {-1,.05,.12},"fist")
end

--- Marv has a bottle by the base.
local function base(o,R,fwd,palm,guide)
    return clasp("R",o+R*vec(0,-.066*S,0),.037*S,guide or {1,-1,.2},fwd,palm,"hold")
end

------------------------------------------------------------------ the pistol

function b.holster(p) return hip(p,{-.196,-.03,.135}),p.R.root*rz(-6) end

--- Straight up beside the ear.
function b.ready(p)
    local w = p.S+p.C*vec(-.275,.135,.03)
    local R = p.C*ry(-90)*rz(90)
    return w-R*vec(-.163,.055,.03),R
end

--- Where the pistol is and who has it. The barrel turns away from Gus on its way up and stays
--- away from Marv on its way down.
function b.pistol(f)
    local lift = go(f,b.OFF[1],6,19)
    if f>=at("line.five.start") then return end
    local p = d.body("M",f)
    local h,H = b.holster(p)
    local o0 = h+H*vec(0,.022,-.114)
    if lift<=0 then return o0,H*rx(90)*ry(-90),"holster" end
    local o1,R1 = b.ready(p)
    if lift<1 then
        local turn = ease(lift,0,.55)
        return mix(o0,o1,lift)+p.C*vec(-.10,0,-.02)*sin(pi*lift),p.C*ry(-90)*rz(-90-180*turn),"M"
    end
    local out = go(f,"shot.disarm.start",4,12)
    local since = f-at("moment.bang")
    if since>=0 and since<9 then o1 = o1-R1*vec(.026*exp(-.45*since),0,0) end
    if out<=0 then return o1,R1,"M" end
    local g = d.body("G",f)
    local away = go(f,"shot.disarm.start",10,27)
    local back = g.P.root+g.C*vec(-.30,.10,-.14)
    -- Up out of the hand, over both heads and down behind his back.
    local top = o1+vec(.02,.165,-.05)*out
    local over = vec(-1.43,1.93,1.17)
    local o = mix(mix(top,over,ease(away,0,.55))+vec(0,.05,0)*sin(pi*ease(away,0,.55)),mix(over,back,ease(away,.45,1)),ease(away,.42,.62))
    return o,g.C*ry(-90)*rz(90+180*away),"G"
end

local function trigger(o,R,C)
    return d.spec(o+R*vec(-.163,.055,.03),C*vec(-.62,-1,-.1),R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

------------------------------------------------------------------ the bottles

--- Marv's raised hand closes on the base, so the word and the number stand clear of it.
local HIGH = .032
local function raised(p)
    local o,R = b.ready(p)
    return o+R*vec(-.078,.03,0)+vec(0,.062*S+HIGH,0),ry(84)
end

function b.pocket(p) return hip(p,{-.105,.030,-.068}),p.R.root*ry(180)*rx(5) end

--- How far Gus has it out by the time he says the word.
b.OFFER = vec(-.955,1.655,1.16)
b.HAND = vec(-.825,1.36,1.16)

--- Number 1 hangs by his side, and this is where his arm presents it.
b.LOW,b.SHOT = vec(-.925,.95,.89),vec(-.955,1.47,1.24)

--- Where he finds his own open hand once the bottle has gone.
b.EMPTY = {-.90,1.48,1.21}

--- Bottle, turn and holder. Nothing comes back while it is out of the story.
function b.bottle(i,f)
    if i==5 then
        local lift = go(f,"shot.disarm.start",3,19)
        if lift<=0 then return b.slot(5),ry(b.PACK_TURN),"pack" end
        local p = d.body("M",f)
        local o,R = raised(p)
        local seat = go(f,"shot.disarm.start",19,27)
        if seat<1 then
            local above = o+vec(.01,.045,-.105)
            local q = mix(mix(b.slot(5),above,lift)+vec(.02,.13,0)*sin(pi*lift),o,seat)
            return q,ry(mix(b.PACK_TURN,84,lift)),"G"
        end
        local h,H = b.holster(p)
        local down = go(f,"line.figure.start",6,26)
        local home,HR = h+H*vec(0,.028,.002),H*ry(90)
        if down>=1 then return home,HR,"holster" end
        local q = mix(o,home+vec(0,.17,0)*(1-ease(down,.72,1)),ease(down,0,.72))+p.C*vec(-.11,0,.05)*sin(pi*ease(down,0,.72))
        return q,mix(1,0,down)>.5 and R or p.R.root*ry(90),"M"
    elseif i==6 then
        local lift = go(f,b.OFF[2],-9,7)
        if lift<=0 then return b.slot(6),ry(b.PACK_TURN),"pack" end
        local take = go(f,"line.mind.start",6,12)
        local away = go(f,"line.mind.start",12,30)
        -- The number faces whoever is watching, on both sides of the cut.
        local turn = mix(b.PACK_TURN,during(f,"shot.mind.start") and 96 or 172,lift)
        -- It comes down on our side of his arm, which is still up at the collar.
        local down = go(f,"shot.mind.start",-3,9)
        local q = mix(b.slot(6),mix(b.OFFER,b.HAND,down)+vec(.09,0,0)*sin(pi*down),lift)+vec(0,.12,-.02)*sin(pi*lift)
        if away<=0 then return q,ry(turn),take>0 and "both" or "G" end
        local p = d.body("M",f)
        local o,R = b.pocket(p)
        if away>=1 then return o,R,"pocket" end
        return mix(q,o+vec(0,.10,0)*(1-ease(away,.75,1)),ease(away,0,.8))+vec(.16,.05,0)*sin(pi*ease(away,0,.8)),
            R*ry(110*(1-away)),"M"
    elseif i==1 then
        if during(f,"shot.count.start","shot.phone.start") then
            local v,V = prop.lying(1)
            local lift = go(f,"shot.count.start",34,50)
            return v+vec(-.075,.21,-.075)*lift,V*rx(-52*lift),lift>0 and "G" or "tray"
        end
        if during(f,"shot.flip.start") then
            local shoot = go(f,b.OFF[4],b.SHOOT,b.SHOOT+6)
            local since = f-at(b.OFF[4])-b.SHOOT-6
            local past = since>0 and .030*exp(-.40*since)*sin(.9*since) or 0
            local take = go(f,b.ON[4],-9,-3)
            local away = go(f,b.ON[4],-2,12)
            local q = mix(b.LOW,b.SHOT,shoot)+vec(-.3,.25,.9)*past
            if away<=0 then return q,ry(14),take>0 and "both" or "G" end
            local p = d.body("M",f)
            return mix(q,p.S+p.C*vec(-.045,-.035,.225),away),ry(14+168*ease(away,.1,1)),"M"
        end
        if during(f,"shot.phone.start","shot.clean.start") then
            local g = d.body("G",f)
            return g.S+g.C*vec(.17,-.20,.27),g.C*ry(-8),"G"
        elseif during(f,"shot.clean.start","shot.peel.start") then
            local g = d.body("G",f)
            return g.S+g.C*vec(.255,-.135,.25),ry(88),"G"
        end
    end
end

--- The holster is a tight fit. Number 5 narrows a little on its way in and keeps its height.
function b.squeeze(i,f)
    local k = i==5 and .13*go(f,"line.figure.start",18,26) or 0
    return (1-k)*identity()+.5*k*(identity()+ry(180))
end

------------------------------------------------------------------ the collar

--- The collar starts out of shape and gives a little more with every grab. What the first grab leaves
--- hanging he puts back up himself.
function b.slack(f)
    return .022+.007*go(f,b.OFF[2],4,12)+.010*(go(f,b.ON[2],2,9)-go(f,b.ON[2],11,20))+.008*go(f,b.OFF[3],46,54)
end

function b.pull(f)
    return go(f,b.OFF[2],2,11)-go(f,b.ON[2],2,9)+go(f,b.OFF[3],44,54)-go(f,"shot.count.start",0,1)
end

--- Where a fist has the edge of the collar, in Gus's chest space. Side is Marv's own hand.
function b.fist(side)
    return vec(side=="R" and .060 or -.070,.008,.204)
end

function b.grab(p,f)
    local pull = b.pull(f)
    if pull<=0 then return nil end
    return {pull=pull,angle=.62,L=b.fist("R"),R=b.fist("L")}
end

------------------------------------------------------------------ arms

local arms = {M={},G={}}

--- Move an arm some of the way to a target and remember what the hand is after.
local function reach(p,side,a,w,goal,arc)
    if w>.97 then p.aim[side] = goal.wrist elseif w>.03 then p.aim[side] = nil end
    return d.blend(a,{w,goal,arc})
end

--- One hand to one pad. His left one comes off first, and the pads go with the fingers.
local function plucked(p,f,side)
    local s = side=="L" and 1 or -1
    local t = f-at("shot.peel.start")-(side=="L" and 0 or 9)
    local i = side=="L" and 1 or 2
    local stuck = p.H+p.R.head*vec(.034*s-.002,.066,.099)
    return stuck+p.R.head*vec(s*.030,-.004,.014)*ease(t,6,9)+p.R.head*vec(s*.11,-.05,.05)*ease(t,9,20)+vec(0,-.55,0)*ease(t,20,36),t
end
b.plucked = plucked

function b.peel(p,f,side,a)
    local s = side=="L" and 1 or -1
    local goal,t = plucked(p,f,side)
    local pinch = d.touching(side,goal+p.R.head*vec(s*.004,-.002,.004),p.C*vec(s*.9,-1,.15),p.C*vec(-s*.62,.72,-.1),p.C*vec(-s*.30,-.45,-.84),"pinch","pinch")
    return reach(p,side,a,ease(t,-10,3)-ease(t,30,40),pinch,p.C*vec(s*.09,0,.05))
end

local function fist(side,f)
    local g = d.body("G",f)
    local s = side=="R" and 1 or -1
    return d.touching(side,g.S+g.C*b.fist(side),{s*.5,-1,.1},{-s*.35,.22,-1},{-s*.25,-1,-.25},"hold","fingers")
end

--- Flat hands run out along the band to both sides and put it back in shape. They never leave it for the shirt,
--- and his left one lifts straight off before it drops.
local function smooth(side,f)
    local g = d.body("G",f)
    local s = side=="R" and 1 or -1
    local t = f-at(b.ON[2])
    local pat = .012*math.abs(sin(pi*clip((t-9)/7,0,2)))
    local lift = side=="L" and .05*ease(t,21,31) or 0
    local spot,out = prop.band(s*mix(.35,1.0,ease(t,8,23)),b.slack(f),.4,b.grab(g,f))
    return d.touching(side,g.S+g.C*(spot+out*(.017+pat+lift)),{s*.7,-1,.1},g.C*vec(-s*.35,.35,-1),g.C*vec(-s*.25,-.9,-.5),"flat","fingers")
end

--- Both grabs. After the first one the fists open on the collar, put it straight and then let go.
local function collar(p,side,f,a,arc,off)
    if during(f,b.ON[2],"line.jogging.start") then
        return reach(p,side,a,1-off,d.blend(fist(side,f),{go(f,b.ON[2],2,9),smooth(side,f)}),vec(0,0,.10))
    end
    local pull = b.pull(f)
    return pull>0 and reach(p,side,a,pull,fist(side,f),arc) or a
end

function arms.M.R(p,f)
    local a = d.touching("R",{-.82,.935,1.50},p.C*vec(-.9,-.7,-.5),{.62,-.22,-.75},{.1,-1,0},"flat","palm")
    p.aim.R = a.wrist
    local o,R,who = b.pistol(f)
    if o and who~="holster" or during(f,b.OFF[1],"line.five.start") then
        local q,Q = b.ready(p)
        if who=="M" then q,Q = o,R end
        local h,H = b.holster(p)
        local grip = trigger(h+H*vec(0,.022,-.114),H*rx(90)*ry(-90),p.C)
        a = reach(p,"R",a,go(f,b.OFF[1],0,6),grip,p.C*vec(-.05,.02,.04))
        a = reach(p,"R",a,go(f,b.OFF[1],6,8),trigger(q,Q,p.C))
    end
    if during(f,"shot.disarm.start","line.please.end") then
        local v,V,has = b.bottle(5,f)
        local up,U = raised(p)
        if has=="M" or has=="holster" then up,U = v,V end
        local low = go(f,"line.figure.start",11,24)
        local hold = base(up+vec(0,mix(-HIGH,.03,low),0),U,p.C*mix(vec(.05,1,.1),vec(.25,.2,1),low),p.C*mix(vec(1,0,.18),vec(1,-.15,.1),low),
            p.C*mix(vec(-.62,-1,-.1),vec(-.8,-.8,-.5),low))
        a = reach(p,"R",a,go(f,"shot.disarm.start",12,22)-go(f,"line.figure.start",27,42),hold)
    end
    if during(f,"shot.second.start",b.ON[2]) then
        local oath = d.spec(p.S+p.C*vec(-.172,.035,.16),p.C*vec(-.62,-1,-.1),p.C*vec(.05,1,.04),p.C*vec(.18,0,1),"flat")
        a = reach(p,"R",a,go(f,"line.promise.start",-7,5),oath,p.C*vec(-.06,0,.04))
    end
    a = collar(p,"R",f,a,{0,-.20,-.05},go(f,"line.mind.start",0,8))
    if during(f,b.ON[2],"line.jogging.start") then
        local v,V = b.bottle(6,f)
        a = reach(p,"R",a,go(f,"line.mind.start",0,9)-go(f,"line.mind.start",33,48),base(v,V,p.C*vec(.15,.2,1),p.C*vec(1,.1,-.1),p.C*vec(-1,-.8,-.3)),{0,-.05,.05})
    end
    if during(f,"shot.peel.start","shot.rhyme.start") then a = b.peel(p,f,"R",a) end
    if during(f,"shot.flip.start") then
        local v,V = b.bottle(1,f)
        a = reach(p,"R",a,go(f,b.ON[4],-14,-4),base(v,V,p.C*vec(.28,.34,1),p.C*vec(1,.05,-.2),p.C*vec(-.9,-1,-.2)))
    end
    return a
end

function arms.M.L(p,f)
    local a = d.hang(p,1)
    a = collar(p,"L",f,a,{0,.05,0},go(f,b.ON[2],24,38))
    if during(f,"shot.peel.start","shot.rhyme.start") then a = b.peel(p,f,"L",a) end
    return a
end

function arms.G.L(p,f)
    local a = d.touching("L",b.pack{-.03,.252,0},{1,-.6,-.6},{.72,-.12,.66},{-.1,-1,.1},"hold","palm")
    p.aim.L = a.wrist
    local function carry(i,from,to,back)
        local v,V = b.bottle(i,f)
        if not v then return end
        local pick = clasp("L",v+V*vec(0,NECK,0),.021*S,{.9,-.4,-.6},{.55,-.75,.45},{-.6,-.4,.3},"hold")
        local out = i==6 and neck(v,V,{1.5,-.7,-.3},{-.55,.12,.85},{-.85,.05,-.52}) or neck(v,V)
        local w = go(f,from[1],from[2],from[3])
        a = reach(p,"L",a,w-go(f,back[1],back[2],back[3]),d.blend(pick,{go(f,to[1],to[2],to[3]),out}),{0,.04,0})
    end
    if during(f,"shot.first.start","line.please.end") then
        carry(5,{"shot.disarm.start",-9,2},{"shot.disarm.start",4,16},{"shot.disarm.start",29,43})
    end
    if during(f,"shot.second.start","line.jogging.start") then
        carry(6,{b.OFF[2],-18,-10},{b.OFF[2],-7,5},{"line.mind.start",13,28})
    end
    if during(f,"shot.empty.start","shot.slip.start") then
        local t = f-at(b.OFF[3])
        local cell = keys(t,{{0,.8},{46,.8},{51,.05},{62,.05},{67,-.95},{72,-.95},{77,.05},{81,.05},{86,.8},{140,.8}})
        local tap = math.abs(sin(t*.36))
        local goal = b.pack{cell*prop.SLOT/S,.040+.022*tap,.036}
        a = reach(p,"L",a,1,d.touching("L",goal,{1,-.2,-.7},{.10,-1,.12},{-.45,-.1,.9},"cup","fingers"),{0,.12,0})
    end
    if during(f,"shot.phone.start","shot.peel.start") then
        local v,V = b.bottle(1,f)
        a = clasp("L",v+V*vec(0,NECK,0),.021*S,p.C*vec(.8,-1,-.4),p.C*vec(-.1,-.2,1),p.C*vec(-1,.05,.05),"fist")
        p.aim.L = a.wrist
    end
    if during(f,"shot.peel.start") then a,p.aim.L = d.hang(p,1),nil end
    if during(f,"shot.flip.start") then
        local v,V,has = b.bottle(1,f)
        local out = neck(b.SHOT,ry(14))
        if has=="G" or has=="both" then out = neck(v,V) end
        local empty,sink = go(f,b.ON[4],-3,6),go(f,b.ON[4],6,24)
        local open = d.spec(out.wrist+vec(0,-.02,-.01)+vec(.035,-.105,-.02)*sink,{.9,-1,-.5},{-.15,.12,1},{-.25,1,-.1},"rest")
        a = reach(p,"L",a,1,d.blend(out,{empty,open}),{0,0,0})
    end
    return a
end

function arms.G.R(p,f)
    local a = d.hang(p,-1)
    if during(f,"shot.first.start","line.please.end") then
        local o,R,who = b.pistol(f)
        local t = f-at("shot.disarm.start")
        if o and who~="holster" then
            local slide = clasp("R",o+R*vec(-.005,.105,0),.016,p.C*vec(-.6,-1,-.6),mix(vec(.42,.42,.80),R*vec(-.2,1,0),ease(t,16,28)),mix(vec(.9,0,-.45),R*vec(0,0,-1),ease(t,16,28)),"hold")
            a = reach(p,"R",a,ease(t,-14,3),slide,{.15,-.17,-.20})
        end
    end
    if during(f,"shot.phone.start","shot.clean.start") then
        local o,R = b.phone(p,f)
        a = d.spec(o+R*vec(.035,-.076,-.042),p.C*vec(-.5,-1,.1),R*vec(-.76,.62,0),R*vec(0,0,1),"slab")
    end
    return a
end

------------------------------------------------------------------ small things

function b.phone(p,f)
    local up = go(f,"shot.phone.start",-6,8)
    local o = p.S+p.C*mix(vec(-.16,-.42,.18),vec(-.045,-.135,.31),up)
    return o,p.C*ry(180)*rx(-34)
end

--- 2 pads on the forehead, his left one first. They stay with him until he has peeled them off.
function b.pads(p,f)
    if f>=at("shot.rhyme.start") then return {} end
    local list = {}
    for i,s in ipairs{1,-1} do
        local spot = p.H+p.R.head*vec(.034*s-.002,.066,.099)
        if f>=at("shot.peel.start") then spot = plucked(p,f,s==1 and "L" or "R") end
        list[i] = {spot,p.R.head*rz(-16*s)*rx(66),s}
    end
    return list
end

------------------------------------------------------------------ bodies

--- Gus inside the window. The car is in the way of everything below his ribs.
function b.window(f)
    local t = f-at("shot.window.start")+b.INTO
    local lean = ease(t,-16,12)
    local reach = ease(t,5,17)
    local fall = ease(t,20,32)
    local inside = f>=at("shot.count.start") and 1 or 0
    local p = d.perform({x=-1.62+.215*lean+.325*inside,y=.90-.17*lean+.18*inside,z=.06+.09*inside,seat=0,hips=78,by=76,bx=22+50*lean+14*inside,bz=0,
        yaw=62-2*reach-98*inside,pitch=20-6*lean-60*inside,roll=0,gazeX=-15*reach+8*inside,gazeY=-13*reach,blink=0,brow=.12,smile=-.12},f)
    -- He starts it and lets go. The lid drops the rest of the way by itself.
    local goal = mix(vec(-.68,1.0,.16),prop.lid(math.min(fall,.2)),reach)
    local R = d.touching("R",goal,{-.4,.6,.9},{.9,-.32,.36},{.1,-.85,-.5},"cup","fingers")
    local L = d.touching("L",{-.80,1.0,-.22},{-1,.2,-1},{.8,-.1,.2},{0,-1,0},"flat","palm")
    if f>=at("shot.count.start") then
        -- The hand comes in over the caps, so nothing covers the numbers.
        local v,V = b.bottle(1,f)
        local far = 1-go(f,"shot.count.start",19,31)
        R = clasp("R",v+V*vec(0,.080*S,0)+vec(-.40,.10,.01)*far,.021*S,{-.4,1,-.45},{1,-.22,.10},{.08,-1,.05},"hold")
    end
    d.repose(p,{L=L,R=R})
    p.miss = {R=length(p.P["wrist.R"]-R.wrist)}
    return p
end

function b.pose(k,f)
    local shot = d.shot(f).id
    if k=="G" and (shot=="window" or shot=="count") then return b.window(f) end
    local p = d.body(k,f)
    p.aim = {}
    d.repose(p,{L=arms[k].L(p,f),R=arms[k].R(p,f)})
    p.miss = {}
    for side,at in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-at) end
    return p
end

--- Side lean and head tilt while the fender carries him.
b.EASE = {7,-5}

--- In the wide shots both of them open up a little toward us.
local function wide(f)
    return during(f,"shot.open.start","shot.first.start") or during(f,"shot.mind.start","shot.jog.start")
        or during(f,"shot.nod.start","shot.picture.start") or during(f,"shot.clean.start","shot.peel.start")
end

--- How much lower than usual he hangs while he takes in the rhyme, so his spine has somewhere to go.
b.SLOUCH = 1.9

--- Posture added to the standing figure.
function b.base(k,f)
    local s = b.stiff(k,f)
    local open = wide(f) and 16 or 0
    if k=="M" then
        if during(f,"shot.flip.start") then return {x=-.03,z=.04,bx=3} end
        local lean = b.lean(f)
        return {x=.03+.025*lean, z=-.13*(1-lean), by=-open, bz=b.EASE[1]*lean, roll=b.EASE[2]*lean, bx=-4.5*s+3*lean}
    end
    if during(f,"shot.phone.start","shot.clean.start") then
        return {x=-.17,z=-.12,hips=176,by=172,yaw=176,bx=4,pitch=7}
    end
    -- His right shoulder goes in for the pistol, then his left one brings the bottle.
    local step = go(f,"shot.disarm.start",-6,4)-go(f,"line.five.end",-4,12)
    local swap = go(f,"shot.disarm.start",13,21)
    local twist = 30*step*(1-swap)-24*step*swap
    local near = go(f,"line.word.start",-14,0)-go(f,"shot.second.start",-2,12)
    local low = during(f,"shot.rhyme.start","shot.flip.start") and 0 or go(f,"shot.clean.start",0,1)*(1-s)*(during(f,"shot.flip.start") and b.SLOUCH or 1)
    local dig = during(f,"shot.empty.start","shot.slip.start") and 1 or 0
    return {x=.13*dig, z=.215*step+.05*near+.05*dig, by=twist+open, bz=8*dig-6*low, bx=3*(1-s)-3*s+6*step+9*near+8*low, pitch=3*low, roll=8*low}
end

return b
