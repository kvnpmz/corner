--- Where everybody stands, how the lights move on the road and what each hand is doing.
local d = require("house.drawing")
local L = require("lookout")
local prop = require("things")
local b = {
    moments={
        off="line.door.end+16", bang="moment.off+31", zero="moment.bang+64",
        first="shot.turn.start+10",
        knock="line.rhyme.end+24", answer="line.rhyme.end+70", on="moment.answer+36"
    },
    marks={}
}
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

--- From one named moment up to another.
local function during(f,first,last)
    return f>=at(first) and (not last or f<at(last))
end
b.during = during

------------------------------------------------------------------ the lights on the road

--- Cars stand this far apart in two lanes, creep this far in a frame and stop with the first one here.
b.PITCH,b.CREEP,b.FRONT = 1.42,.011,10

--- How far a car still has to go before it stops. The shot stops the first one and the rest close up behind it.
function b.ahead(f,home)
    local stop = at("moment.bang")+9+.10*(home-b.FRONT)
    return f<stop and b.CREEP*(stop-f) or -b.CREEP*3*(1-exp(-(f-stop)/3))
end

--- When a car turns round. The first one goes alone. The others see it and follow, all the way to the horizon.
function b.turns(home)
    if home==b.FRONT then return at("moment.first") end
    return at("moment.first")+17+(home-b.FRONT)*b.WAVE
end
b.WAVE = .24

--- How far the red has run and where the first car is, as distances into the picture.
function b.red(f)
    local s = b.FRONT+(f-at("moment.first")-21)/b.WAVE
    return s<=b.FRONT and 0 or s>=L.LENGTH-1 and 200 or L.road(s)[3]
end

function b.values(f)
    local t = f-at("moment.bang")
    L.road(0)
    return {
        night=d.shot(f).set=="night" and 1 or 0,
        bang=t>=0 and t<3 and ({1,.5,.15})[t+1] or 0,
        turned=b.red(f), headed=L.road(b.FRONT+b.ahead(f,b.FRONT))[3]
    }
end

--- One car, small enough for the valley. It drives along +Z.
local paints = {"4a3a52","2f4a57","54474a","3a3f5c","5a5348","3f3548"}
local function little(c)
    return function(m)
        m:box({0,.125,0},{.52,.13,.90},c,"cloth",1,64)
        m:quad({{-.25,.19,.44},{.25,.19,.44},{.23,.225,.12},{-.23,.225,.12}},c,"cloth",{1,1},nil,64)
        m:rings({
            {{-.23,.19,.16},{.23,.19,.16},{.23,.19,-.36},{-.23,.19,-.36}},
            {{-.185,.315,.02},{.185,.315,.02},{.185,.315,-.27},{-.185,.315,-.27}},
            {{0,.318,-.12},{0,.318,-.12},{0,.318,-.12},{0,.318,-.12}}},"171b2b","cloth",.2,64)
        m:box({0,.318,-.125},{.37,.012,.29},c,"cloth",1,64)
        for _,s in ipairs{-1,1} do for _,z in ipairs{-.29,.29} do m:box({s*.24,.065,z},{.06,.13,.17},"14151f","cloth",1,64) end end
    end
end

--- What its lamps look like from the front, with the road lit ahead of it, and from behind.
local lamps = {
    white=function(m)
        for _,s in ipairs{-1,1} do m:ball({s*.185,.165,.455},{.088,.080,.05},{2.6,2.35,1.85},"grain",8,.8,-1) end
        for i,c in ipairs{{1.0,.87,.60},{.84,.73,.53},{.66,.58,.47}} do
            local a,b = .46+.17*(i-1),.46+.17*i
            m:quad({{-.24-.17*(a-.46),.012,a},{.24+.17*(a-.46),.012,a},{.24+.17*(b-.46),.012,b},{-.24-.17*(b-.46),.012,b}},c,"grain",{1,1},nil,-1)
        end
    end,
    red=function(m)
        for _,s in ipairs{-1,1} do m:ball({s*.190,.175,-.450},{.096,.078,.05},{2.6,.36,.25},"grain",8,.8,-1) end
        for i,c in ipairs{{1.10,.17,.12},{.78,.13,.11}} do
            m:quad({{.24+.03*i,.012,-.28-.18*i},{-.24-.03*i,.012,-.28-.18*i},{-.27-.03*i,.012,-.46-.18*i},{.27+.03*i,.012,-.46-.18*i}},c,"grain",{1,1},nil,-1)
        end
    end
}

local function road(m,f)
    L.road(0)
    for i=0,math.floor((L.LENGTH-b.FRONT)/b.PITCH) do
        for _,lane in ipairs{-1,1} do
            local home = b.FRONT+i*b.PITCH+(lane==1 and .63 or 0)
            local s = home+b.ahead(f,home)
            if s<L.LENGTH-.5 and not (i==0 and lane==1) then
                local turn = b.turns(home)
                local swing = i==0 and 13 or home>40 and 5 or 9
                local u = ease(f,turn,turn+swing)
                local p,away = L.road(math.min(L.LENGTH-.5,s+math.max(0,f-turn-swing)*b.CREEP*1.5))
                local side = norm(cross(away,vec(0,1,0)))
                local R = ry(deg(math.atan(-away[1],-away[3]))+180*u*lane)
                local front = cos(pi*u)
                m:at(p+side*lane*(.45+.10*sin(pi*u))+vec(0,.02,0),R,function(m)
                    if s<46 then m:part("little"..i%6+1,little(paints[i%6+1])) end
                    if front>.05 then m:at(vec(0,0,0),math.min(1,front*1.6)*identity(),function(m) m:part("white",lamps.white) end) end
                    if front<-.05 then m:at(vec(0,0,0),math.min(1,-front*1.6)*identity(),function(m) m:part("red",lamps.red) end) end
                end)
            end
        end
    end
end

------------------------------------------------------------------ things in hands

local function hip(p,v) return p.P.root+p.R.root*vec(v) end

--- Turn a thing so that it looks at a point.
local function facing(from,to,roll)
    local z = norm(to-from)
    local x = norm(cross(vec(0,1,0),z))
    local y = cross(z,x)
    local R = mat({x[1],y[1],z[1]},{x[2],y[2],z[2]},{x[3],y[3],z[3]})
    return roll and R*rz(roll) or R
end
b.facing = facing

--- Lying in an open palm on his thigh with the window up and the button away from him.
b.UP = mat({-1,0,0},{0,0,1},{0,1,0})

--- The clicker held out to us in the first shot, and where his chest is while he does it.
b.SHOWN,b.CHEST = vec(2.084,1.368,3.886),vec(1.69,1.30,3.50)

--- How far the clicker is up out of his lap, for "the only 1" and for "1 click".
local function shown(f)
    return math.max(go(f,"word.math.only",-7,4)-go(f,"line.math.end",2,16),go(f,"word.backed.1",-8,2)-go(f,"word.backed.click",9,24))
end

--- Where the clicker is, how it is turned, how far the 1 has rolled and how far the knob has been wound.
function b.clicker(f)
    if f>=at("shot.night.start") then return end
    local p = d.body("M",f)
    local S,C = p.S,p.C
    local lap,Lap = hip(p,{.180,.140,.320}),p.R.root*b.UP*rx(-8)
    local shot = d.shot(f).id
    if f<at("shot.using.start") then
        local o = b.SHOWN+(S-b.CHEST)*.6
        return o,facing(o,(d.lens(f)),-6)*rx(24),0,0
    end
    if during(f,"shot.pistol.start","shot.reset.start") then
        return p.P.root+vec(.30,-.10,.05),identity(),0,0
    end
    if f>=at("shot.reset.start") then
        local wound = go(f,"moment.zero",-13,1)
        if shot=="question" then return S+C*vec(.115,-.085,.320),C*ry(10)*rx(10),wound,-150*wound end
        -- lower once he speaks, clear of Gus's hand on the megaphone
        return S+C*(shot=="mega" and vec(.070,-.215,.285) or vec(.075,-.140,.300)),C*ry(18),wound,-150*wound
    end
    local show = shown(f)
    local o = S+C*mix(vec(.150,.085,.330),vec(.165,.005,.335),f<at("shot.backed.start") and 0 or 1)
    return mix(lap,o,show)+C*vec(.05,0,.05)*sin(pi*show),slerp(Lap,C*rx(-6),show),0,0
end

--- How far the hand is rolled behind the clicker and where the elbow points, so that the wrist follows the forearm into the cuff.
local rolled = {reset=46,mega=46,question=12,backed=8}
local tucked = {open=vec(0,-1,.1),question=vec(.15,-1,-.35)}

--- The hand behind the clicker, with the window left clear.
local function counting(p,o,R)
    local shot = d.shot(p.frame).id
    local roll = rolled[shot] or 0
    if during(p.frame,"shot.using.start","shot.pistol.start") then roll = mix(-40,roll,shown(p.frame)) end
    local H = R*rz(roll)
    local grip = d.spec(o+H*vec(.050,-.090,-.045),p.C*(tucked[shot] or vec(.9,-1,-.25)),H*vec(-.40,.91,.02),H*vec(-.16,-.05,.98),"flat")
    grip.curl[3],grip.curl[4] = vec(9,13,8),vec(20,26,15)
    grip.thumb = vec(-2,26,20)
    return grip
end

--- Marv's holster sits on his right hip.
function b.holster(p) return hip(p,{-.198,-.030,.120}),p.R.root*rz(-6) end

--- Straight up over his shoulder.
function b.ready(p)
    local w = p.S+p.C*vec(-.215,.300,.205)
    local R = p.C*ry(-90)*rz(90)
    return w-R*vec(-.163,.055,.03),R
end

--- Pistol, turn and whether it is in his hand.
function b.pistol(f)
    if f>=at("shot.night.start") then return end
    local p = d.body("M",f)
    local h,H = b.holster(p)
    local o0,R0 = h+H*vec(0,.022,-.114),H*rx(90)*ry(-90)
    if not during(f,"shot.pistol.start","shot.reset.start") then return o0,R0,false end
    local o1,R1 = b.ready(p)
    if d.shot(f).id=="pistol" then
        local up = go(f,"shot.pistol.start",-5,9)
        local since = f-at("moment.bang")
        if since>=0 and since<12 then o1 = o1-R1*vec(.032*exp(-.36*since),0,0) end
        return o1-vec(0,.34*(1-up),0)+p.C*vec(-.05,0,.05)*(1-up),R1*rz(-18*(1-up)),true
    end
    local down = go(f,"shot.holster.start",-3,14)
    if down>=1 then return o0,R0,false end
    local turn = ease(down,.1,.70)
    local over = o0+vec(0,.20,0)+p.C*vec(-.03,0,.05)
    local o = down<.72 and mix(o1,over,ease(down,0,.72)) or mix(over,o0,ease(down,.72,1))
    return o+p.C*vec(-.10,0,.06)*sin(pi*ease(down,0,.8)),p.C*ry(-90)*rz(90-180*turn),true
end

local function trigger(o,R,C)
    return d.spec(o+R*vec(-.163,.055,.03),C*vec(-.62,-1,-.1),R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

--- What the 2 knocks on the far side do to things that hang on the tree.
function b.shaken(f)
    local sum = 0
    for _,t in ipairs{at("moment.answer"),at("moment.answer")+18} do
        if f>=t then sum = sum+exp(-(f-t)/9)*sin((f-t)*.75+.6) end
    end
    return sum
end

--- The megaphone waits on its hook, goes to Marv's mouth in Gus's hand and is back on the hook at night.
function b.megaphone(f)
    if during(f,"shot.reset.start","shot.night.start") then
        local g = d.body("G",f)
        if during(f,"shot.mega.start","shot.question.start") or d.shot(f).id=="reset" then
            -- once he has said it the megaphone eases back and stays there while the word goes round the valley
            local p = d.body("M",math.min(f,at("line.zero.end")))
            local mouth = p.H+p.R.head*vec(0,-.076,.104)
            local R = ry(-90-3)*rz(-11)
            local clear = go(f,"line.zero.end",2,13)
            return mouth+R*vec(.026+.070*clear,.004,0)-R*prop.MOUTH-vec(0,.030*clear,0),R,true
        end
        local R = g.C*ry(-90)*rz(-74)
        return g.S+g.C*vec(-.290,-.510,.090)-R*vec(-.163,.055,.03),R,true
    end
    -- by its trigger guard, bell down, with the rim against the bark
    local R = rx(-15)*ry(-22)*rz(-98+15*b.shaken(f))
    return L.HOOK-R*vec(-.056,.094,0),R,false
end

--- The front page faces us, then him, then hangs from one hand.
function b.paper(f)
    local shot = d.shot(f).id
    local g = d.body("G",f)
    if shot=="paper" then
        local eye = d.lens(f)
        local o = g.S+g.C*vec(-.005,-.075,.370)
        local rise = 1-go(f,"shot.paper.start",-9,9)
        return o-vec(0,.30*rise,0),facing(o,eye),"both"
    elseif shot=="again" then
        local o = g.S+g.C*vec(-.090,-.060,.400)
        local turn = go(f,"shot.again.start",-13,12)
        return o,g.C*ry(180)*ry(-14)*rx(-12)*ry(150*(1-turn)),"both"
    elseif shot=="knocking" then
        return g.S+g.C*vec(.06,-.42,.30),g.C*ry(180)*rx(-40),"both"
    end
end

------------------------------------------------------------------ arms

local arms = {M={},G={}}

--- Marv's left hand has the clicker until it says 0.
function arms.M.L(p,f)
    if f>=at("shot.night.start") then return b.folded(p,"L",1) end
    if during(f,"shot.pistol.start","shot.reset.start") then return d.hang(p,1) end
    local o,R = b.clicker(f)
    return counting(p,o,R)
end

local function on_hood(p)
    return d.touching("R",{1.345,.760,3.190},p.C*vec(-1,-.3,-.7),{-.30,-.10,-.75},{-.12,-1,-.10},"flat","palm")
end

function arms.M.R(p,f)
    local shot = d.shot(f).id
    if f>=at("shot.night.start") then return b.folded(p,"R",1) end
    if shot=="radio" then return b.dialling(p,f,"R") end
    if during(f,"shot.pistol.start","shot.reset.start") then
        local o,R,held = b.pistol(f)
        if held then return trigger(o,R,p.C) end
        return d.hang(p,-1)
    end
    if during(f,"shot.reset.start","shot.question.start") then
        local o,R,_,twist = b.clicker(f)
        local K = o+R*prop.KNOB
        local X = R*rx(twist*.35+26)
        return d.touching("R",K+R*vec(-.012,0,0),p.C*vec(-1,-1,-.2),X*vec(.86,.42,-.30),X*vec(.30,-.55,-.78),"pinch","pinch")
    end
    if shot=="question" then return d.hang(p,-1) end
    local a = on_hood(p)
    local thumb = go(f,"word.using.that",-9,0)-go(f,"word.using.goon",2,16)
    if thumb>0 then
        local back = d.spec(p.S+p.C*vec(-.262,.030,.135),p.C*vec(-1,-.8,.25),p.C*vec(-.311,.739,.606),p.C*vec(.80,.55,-.26),"fist")
        back.thumb = vec(-38,-10,-24)
        back.oppose = 0
        a = d.blend(a,{thumb,back,p.C*vec(-.10,.02,.10)})
    end
    local palm = go(f,"word.backed.backed",-7,3)-go(f,"line.backed.end",4,20)
    if palm>0 then
        local slow = go(f,"word.backed.backed",0,34)
        a = d.blend(a,{palm,d.spec(p.S+p.C*vec(-.200,-.045,.360-.12*slow),p.C*vec(-1,-1,-.1),p.C*vec(.05,1,.14),p.C*vec(.08,-.12,1),"flat"),p.C*vec(-.06,0,.06)})
    end
    return a
end

--- One hand over the other wrist, the way doormen stand.
function b.folded(p,side,w)
    local c = p.P.root+p.C*vec(0,.055,.205)
    if side=="L" then return d.spec(c+p.C*vec(.085,.010,-.030),p.C*vec(1,-.3,-.35),p.C*vec(-.92,-.34,.10),p.C*vec(0,-.15,-1),"loose") end
    return d.spec(c+p.C*vec(-.072,.020,.030),p.C*vec(-1,-.3,-.35),p.C*vec(.90,-.36,.06),p.C*vec(.05,-.20,-1),"hold")
end

--- A finger and thumb turn the knob, seen from above through the window.
function b.dialling(p,f,side)
    local K = L.CAR+vec(-.088,.744,.419)
    local s = side=="L" and 1 or -1
    local first = side=="R" and at("moment.off") or at("moment.on")
    local wind = ease(f,first-9,first)
    local gone = side=="R" and go(f,"moment.off",4,13) or 0
    local X = rz((side=="R" and 34 or -34)*(wind-.5))
    local a = d.touching(side,K+vec(-.004,.002,-.026)+vec(-.16,.05,-.10)*gone,{-.6,-1,-.6},X*vec(.62,-.34,.70),X*vec(.25,-.86,.30),"pinch","pinch")
    return a
end

function arms.G.L(p,f)
    local shot = d.shot(f).id
    if shot=="knob" then return b.dialling(p,f,"L") end
    if f>=at("shot.night.start") then
        local fold = f>=at("shot.guard.start") and 1 or 0
        return fold>0 and b.folded(p,"L",1) or d.hang(p,1)
    end
    local o,R,who = b.paper(f)
    if who then return b.holding(p,o,R,"L") end
    return d.hang(p,1)
end

--- The way anyone holds up a newspaper, with the fingers round the edge onto the far side and the thumb on his own.
--- apart is 1 while this hand is still on its way to the edge.
function b.holding(p,o,R,side,apart)
    local s = side=="L" and 1 or -1
    -- 1 while the front page faces away from him, -1 while he reads it
    local away = dot(R*vec(1,0,0),p.C*vec(1,0,0))>0 and 1 or -1
    local x = prop.PAGE[1]/2-.030
    local tips = o+R*vec(s*away*x,-.115,prop.bend(x)+away*.012)+p.C*vec(s*.09,-.02,-.05)*(apart or 0)
    local grip = d.touching(side,tips,p.C*vec(s*.5,-1,-.3),p.C*vec(-s*(.10+.15*away),.24+.18*away,.95),p.C*vec(-s,0,-.2),"cup","fingers")
    -- the short finger would dip through the page with the curl of the others
    grip.curl[3],grip.curl[4] = vec(27,32,19),vec(23,28,17)
    return grip
end

function arms.G.R(p,f)
    local shot = d.shot(f).id
    if f>=at("shot.guard.start") then return b.folded(p,"R",1) end
    if f>=at("shot.night.start") then return b.knocking(p,f) end
    local o,R,who = b.paper(f)
    -- the left hand swings the page round and the right one takes the other edge when it gets there
    if who then return b.holding(p,o,R,"R",shot=="again" and 1-go(f,"shot.again.start",1,9) or 0) end
    if shot=="road" then
        local out = go(f,"word.crowd.put",-12,0)
        local tap = .012*pulse(f,at("word.crowd.100000")+3,4)
        return d.spec(vec(.352,1.405+.02*out-tap,4.300),{-.4,-1,-.2},{-.70,-.06,.71},{.55,-.66,.51},"pinch")
    end
    if shot=="question" then
        local q,Q = b.megaphone(f)
        local a = trigger(q,Q,p.C)
        return a
    end
    if during(f,"shot.reset.start","shot.night.start") then
        local q,Q = b.megaphone(f)
        local grip = q+Q*vec(-.074,.045,0)
        return d.touching("R",grip-Q*vec(.024,0,0),p.C*vec(.15,-.30,1),Q*vec(.12,.02,1),Q*vec(1,.05,-.12),"hold","palm")
    end
    local a = d.hang(p,-1)
    if f<at("shot.road.start") then
        a = d.spec(p.S+p.C*vec(-.130,-.235,.285),p.C*vec(-.8,-1,-.2),p.C*vec(.42,.30,.86),p.C*vec(.75,-.55,-.1),"pinch")
    end
    return a
end

--- Knuckles over the shoulder, back of the hand to the bark. The hand passes his chest on the way up and on the way down.
function b.knocking(p,f)
    local a = d.hang(p,-1)
    local by = go(f,"moment.knock",-16,-8)-go(f,"moment.knock",21,33)
    if by<=0 then return a end
    local past = d.spec(p.S+p.C*vec(-.215,-.090,.290),p.C*vec(-.8,-1,-.1),p.C*vec(.12,.95,.28),p.C*vec(.70,.10,-.70),"loose")
    local up = go(f,"moment.knock",-11,-3)-go(f,"moment.knock",12,24)
    local beat = 0
    for _,t in ipairs{at("moment.knock"),at("moment.knock")+7} do beat = math.max(beat,1-math.abs(clip((f-t)/3.2,-1,1))) end
    local w = vec(.265,1.615,1.030)+vec(-.048,.066,.105)*(1-beat)
    a = d.blend(a,{by,past,p.C*vec(-.05,0,.10)})
    return d.blend(a,{up,d.spec(w,p.C*vec(-.88,-.22,1),{-.10,.55,-.62+-.2*beat},{.10,.66,.70},"fist"),p.C*vec(0,.02,.10)})
end

------------------------------------------------------------------ the needles

local tau = 2*pi
local sprigs

--- Every needle that comes down, with where it starts, when it lets go and how it turns.
local function shower()
    if sprigs then return sprigs end
    local random = rng(6130)
    sprigs = {}
    for i=1,150 do
        local late = i>84 and 18 or 0
        sprigs[i] = {
            at=vec(random:uniform(-.95,1.25),random:uniform(3.05,3.62),random:uniform(1.14,1.95)),
            go=late+random:uniform(-6,6), speed=random:uniform(.044,.078), phase=random:uniform(0,tau),
            drift=vec(random:uniform(-.0022,.0022),0,random:uniform(-.0005,.0022)), size=random:uniform(.75,1.25), kind=i%3
        }
    end
    -- the first to go were lying along the top of the board
    for i=1,30 do
        local late = i>19 and 18 or 0
        sprigs[#sprigs+1] = {
            at=vec(random:uniform(-.44,.80),L.BOARD[2]+.31,random:uniform(1.10,1.16)),
            go=late+random:uniform(-1,3), speed=random:uniform(.050,.072), phase=random:uniform(0,tau),
            drift=vec(random:uniform(-.0015,.0015),0,random:uniform(.004,.012)), size=random:uniform(.8,1.2), kind=i%3
        }
    end
    return sprigs
end

--- One needle, a pair that grew together, or the tip of a twig.
local function sprig(kind)
    local function blade(m,z,a,long)
        m:at({0,0,z},ry(a),function(m)
            m:quad({{-.0046,0,0},{.0046,0,0},{.0020,0,long},{-.0020,0,long}},{.70,1.24,.46},"cloth",{1,1},nil,62)
            m:quad({{.0046,-.001,0},{-.0046,-.001,0},{-.0020,-.001,long},{.0020,-.001,long}},{.54,1.00,.42},"cloth",{1,1},nil,62)
        end)
    end
    return function(m)
        if kind==0 then return blade(m,-.034,0,.076) end
        if kind==1 then blade(m,-.034,-6,.076) return blade(m,-.034,6,.076) end
        m:tube({{0,0,-.055},{0,.002,.030}},.0032,{.80,.62,.40},"bark",5,.4,62)
        for i=0,4 do for _,s in ipairs{-1,1} do blade(m,-.042+.018*i,s*(52-5*i),.050-.003*i) end end
        blade(m,.028,0,.040)
    end
end

local function needle(m,at,turn,kind,size)
    m:at(at,turn*(size*identity()),function(m) m:part("sprig"..kind,sprig(kind)) end)
end

--- Both knocks bring some down past their faces.
local function falling(m,f)
    local start = at("moment.answer")
    for _,n in ipairs(shower()) do
        local t = f-start-n.go
        if f>=start and t>0 then
            local fall = n.speed*(t-4*(1-exp(-t/4)))
            local p = n.at+n.drift*t+vec(.030*sin(.21*t+n.phase)-.030*sin(n.phase),-fall,0)
            if p[2]>.02 then needle(m,p,ry(deg(n.phase)+7*t)*rx(52+30*sin(.27*t+n.phase))*rz(40*sin(.19*t+2*n.phase)),n.kind,n.size) end
        end
    end
end

--- A few stay where they land. Each has a frame after the first knock, a place on him, a turn and which of the 3 it is.
local landed = {
    M={{23,"H",{.034,.126,.052},{-16,62,-8},2},{31,"H",{-.050,.122,.026},{-10,130,12},1},{27,"C",{.165,.052,.030},{4,70,-14}},{38,"C",{-.150,.050,.045},{8,20,12}},{44,"C",{.120,.058,.050},{12,160,-8}}},
    G={{21,"H",{-.026,.176,.060},{-22,68,6},2},{33,"H",{.052,.150,.044},{-14,150,-18},1},{25,"C",{-.160,.052,.030},{6,110,14}},{36,"C",{.150,.052,.040},{6,30,-12}},{41,"C",{.115,.060,.055},{10,85,-8}},{47,"C",{-.115,.060,.050},{12,140,8}}}
}

local function resting(k,m,p,f)
    local start = at("moment.answer")
    for i,n in ipairs(landed[k]) do
        local t = f-start-n[1]
        if t>-24 then
            local home = n[2]=="H" and p.H+p.R.head*vec(n[3]) or p.S+p.C*vec(n[3])
            local R = (n[2]=="H" and p.R.head or p.C)*rx(n[4][1])*rz(n[4][3])*ry(n[4][2])
            local up = math.max(0,-t)
            local q = home+vec(.028*sin(.22*up)*(i%2==0 and 1 or -1),.040*up,.004*up)
            needle(m,q,up>0 and R*ry(6*up)*rx(34*sin(.26*up)) or R,n[5] or i%3,1.05)
        end
    end
end

------------------------------------------------------------------ bodies

--- Each knock from the far side goes through the wood and into their backs.
local function jolt(f)
    return pulse(f,at("moment.answer")+2,3)+pulse(f,at("moment.answer")+20,3)
end

--- Posture on top of the figure.
function b.base(k,f)
    if k=="M" then
        if f>=at("shot.night.start") then return {bx=1.1*jolt(f)} end
        if during(f,"shot.open.start","shot.radio.start") then
            local slow = go(f,"word.backed.backed",0,34)-go(f,"line.backed.end",6,24)
            return {bx=-7-7*slow}
        end
        return nil
    end
    -- Nothing answers and his shoulders come down. Then something does.
    if f>=at("shot.night.start") then
        local up = go(f,"moment.knock",-18,-4)-go(f,"moment.knock",15,31)
        local low = go(f,"moment.knock",17,33)-go(f,"moment.answer",2,8)
        local start = go(f,"moment.answer",1,6)
        return {bx=-3-2*up+6.5*low-1.5*start+1.1*jolt(f),y=-.010*low,pitch=2.5*low-1.5*start}
    end
    return nil
end

--- An arm through the car window for the 2 close-ups of the radio. The rest of him is behind the lens.
local function window(k,f)
    local x,z,turn = 1.78,1.10,62
    if k=="G" then x,z,turn = 1.82,1.16,-34 end
    return d.perform({x=x,y=.62,z=z,seat=0,hips=turn,by=turn,yaw=turn,bx=10,bz=0,pitch=6,roll=0,gazeX=0,gazeY=0,blink=0,brow=0,smile=0},f)
end

function b.pose(k,f)
    local shot = d.shot(f).id
    local p = (shot=="radio" and k=="M" or shot=="knob" and k=="G") and window(k,f) or d.body(k,f)
    d.repose(p,{L=arms[k].L(p,f),R=arms[k].R(p,f)})
    return p
end

function b.details(k,m,p)
    local f = p.frame
    if k=="M" then
        m:earpiece(p)
        if f<at("shot.night.start") then
            local h,H = b.holster(p)
            m:at(h,H,function() prop.holster(m) end)
        end
    end
    if f>=at("moment.answer") then resting(k,m,p,f) end
    if k=="G" and f<at("shot.paper.start") then
        local q = d.grip(p,"R")
        local fwd,palm = d.hand_axes(p,"R")
        local z = d.shot(f).id=="road" and norm(vec(-.80,.02,.60)) or norm(fwd*.9-vec(0,.18,0))
        m:at(q+z*.030,facing(q,q+z),function() prop.pen(m) end)
    end
end

function b.moving(m,f)
    local shot = d.shot(f).id
    if d.shot(f).set=="dusk" then road(m,f) end
    if d.shot(f).set=="night" then L.board(m,2.3*b.shaken(f)) end
    if f>=at("moment.answer") and shot~="knob" then falling(m,f) end
    local o,R,roll,twist = b.clicker(f)
    if o and shot~="radio" then m:at(o,R,function() prop.clicker(m,roll,twist) end) end
    o,R = b.pistol(f)
    if o then m:at(o,R,function() d.pistol("moment.bang",1)(m,f) end) end
    o,R = b.megaphone(f)
    if o then m:at(o,R,function() prop.megaphone(m) end) end
    o,R = b.paper(f)
    if o then m:at(o,R,function() prop.paper(m) end) end
    m:at(L.CAR,function() prop.dial(m,not during(f,"moment.off","moment.on")) end)
end

return b
