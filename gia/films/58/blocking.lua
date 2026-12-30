--- When everything happens, where everybody is and which hand has what.
local d = require("house.drawing")
local b = {}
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

--- From 0 to 1 at one steady speed, with `up` frames to start and `down` frames to stop.
local function glide(t,up,down,all)
    local top = 1/(all-up/2-down/2)
    if t<=0 then return 0
    elseif t<up then return top*t*t/(2*up)
    elseif t<all-down then return top*(t-up/2)
    elseif t<all then return 1-top*(all-t)^2/(2*down) end
    return 1
end

local function during(f,first,last)
    return f>=at(first) and (not last or f<at(last))
end
b.during = during

------------------------------------------------------------------ the joined hands

b.BAR = .030            -- how thick her hand is where he holds it

--- Two arms for one clasp. J is the middle of her hand, h is where her fingers point, `face` is the way his palm
--- faces and `to` is where his fingers point before they close round her hand.
function b.clasp(J,h,face,to,opt)
    opt = opt or {}
    J,h,face,to = vec(J),norm(vec(h)),norm(vec(face)),norm(vec(to))
    face = norm(face-h*dot(face,h))
    to = norm(to-h*(dot(to,h)-(opt.slant or .12))-face*dot(to,face))
    local hers = d.spec(J-h*.070,opt.her or {.5,-1,-.3},h,face*-1,"loose")
    local his = d.touching("R",J-face*(b.BAR+.012),opt.him or {-.5,-1,-.3},to,face,opt.shape or "hold","palm")
    return hers,his
end

--- Shots that share one place.
b.ORDER = {"xray","belt","out","three","gus1","hands","marv1","clerk","trio","clerk2","trio2","board","badge","look","choose","screen","plate2",
    "weight","sweat","goon","which","thisone","head","tug","tug2","cuff","bag","lost","ride","kerb"}
b.GROUP = {xray="plate",belt="chute",out="chute",three="seat",gus1="seat",hands="seat",marv1="seat",
    clerk="desk",trio="desk",clerk2="desk",trio2="desk",board="desk",badge="desk",look="desk",choose="desk",screen="desk",plate2="plate",
    weight="desk",sweat="desk",goon="desk",which="desk",thisone="desk",head="desk",
    tug="tug",tug2="tug",cuff="desk",bag="desk2",lost="desk2",ride="car",kerb="kerb"}

--- The shot on this frame, by name.
local function shot(f)
    for i=#b.ORDER,2,-1 do
        if f>=at("shot."..b.ORDER[i]..".start") then return b.ORDER[i] end
    end
    return b.ORDER[1]
end
b.shot = shot
local function group(f) return b.GROUP[shot(f)] end
b.group = group

--- J, h, face, to and the 2 elbow guides for each place. Both wrists share the bend, so neither has to fold.
local LOW = {J={.012,.885,.085},h={.52,-.84,.14},face={-.08,.10,-1},to={-.84,-.52,0},her={-.4,-1,-.4},him={.5,-1,-.4}}
local HIGH = {J={-.005,1.300,.326},h={.20,1,.46},face={-.56,.0,-.83},to={-.83,.10,.56},her={-.35,-1,.05},him={.75,-1,-.05}}
local BELT = {J={.012,.895,.050},h={.52,-.85,.06},face={-.05,.05,-1},to={-.85,-.52,0},her={-.3,-1,-.5},him={.3,-1,-.5}}
b.holds = {
    plate=BELT,
    chute=BELT,
    seat={J={0,.655,.270},h={.62,-.40,.67},face={.05,-.86,-.50},to={-.78,-.32,.53},her={-.3,-1,-.5},him={.3,-1,-.5}},
    desk=LOW
}

local function between(a,c,u)
    if u<=0 then return a elseif u>=1 then return c end
    local r = {}
    for k,v in pairs(a) do r[k] = mix(vec(v),vec(c[k]),u) end
    r.J = r.J+vec(0,0,.10)*sin(pi*u)
    return r
end

--- She still pulls while the cuffs go on. His hand gives a finger's width and no more.
local function struggle(f)
    local t = f-at("shot.cuff.start")
    local h = {}
    for k,v in pairs(HIGH) do h[k] = v end
    h.J = vec(HIGH.J)+vec(-.030-.016*sin(t*.55),-.012+.006*sin(t*.8+1),0)
    return h
end

--- He hears "let go" and holds on tighter.
function b.press(f)
    if shot(f)~="hands" then return 0 end
    return go(f,"word.letgo.go",0,6)-.35*go(f,"word.letgo.go",11,22)
end
local function tighter(h,u)
    local r = {}
    for k,v in pairs(h) do r[k] = v end
    r.J,r.slant = vec(h.J)+vec(.004,.009,.003)*u,.12+.16*u
    return r
end

--- Where the 2 hands are on this frame.
function b.hold(f)
    local g = group(f)
    if g=="seat" then return tighter(b.holds.seat,b.press(f)) end
    if shot(f)=="cuff" then return struggle(f) end
    if g=="desk" then return between(LOW,HIGH,go(f,"line.thisone.start",-9,3)) end
    if g=="desk2" then return LOW end
    if g=="tug" then return b.tugged(f) end
    return b.holds[g]
end

--- How hard she pulls. It starts with her head already pointing at the hands, and never lets up.
function b.pulling(f) return go(f,"shot.tug.start",2,10) end
local function strain(f)
    local t = f-at("shot.tug.start")
    return .5+.5*sin(t*.42+.5*sin(t*.42))*(.7+.3*sin(t*.17+1))
end

function b.tugged(f)
    local u,w = b.pulling(f),strain(f)
    local J = mix(vec(.06,1.02,-.16),vec(.05,1.118-.022*w,-.366-.046*w),u)
    return {J=J,h={.05,.10,1},face={.62,-.78,.05},to={-.78,-.62,.10},her={-.2,-1,-.1},him={.9,-.8,.3}}
end

------------------------------------------------------------------ small hooks for the arms

--- Her far arm carries the bag. The forearm stays bent like a shop dummy's.
local function carry(p)
    return d.spec(p.S+p.C*vec(-.165,-.425,.205),p.C*vec(-.9,-1,-.6),p.C*vec(.42,.05,.90),p.C*vec(.9,-.2,-.42),"rest")
end

--- A flat hand over her ear, so she doesn't hear it.
local function ear(f)
    local p = d.body("S",f)
    local spot = p.H+p.R.head*vec(.138,-.012,.030)
    return d.touching("L",spot,{.7,-1,.25},{-.18,.92,-.30},{-1,-.05,-.10},"cup","palm")
end

local function reach(p,side,a,w,goal,arc)
    if w>.97 then p.aim[side] = goal.wrist elseif w>.03 then p.aim[side] = nil end
    return d.blend(a,{w,goal,arc})
end

------------------------------------------------------------------ the spy

function b.spy(f)
    local g = group(f)
    if g=="kerb" then return b.apart("S",f) end
    local p
    if g=="tug" then p = b.puller(f)
    else p = d.body("S",f) end
    p.aim = {}
    p.squeeze,p.press = "L",b.press(f)
    local h = b.hold(f)
    local hers = b.clasp(h.J,h.h,h.face,h.to,h)
    p.aim.L = hers.wrist
    if g=="chute" then
        local C = p.S
        local R = d.spec({-.440,1.020,.226},{-.7,-.6,-.4},{.55,-.78,.05},{.12,.02,-1},"flat")
        local feet = {}
        for _,s in ipairs{1,-1} do feet[s==1 and "L" or "R"] = {vec(-.285+s*.085,.115,.02),ry(s*52)*rx(34),ry(s*8)} end
        d.repose(p,{L=hers,R=R},feet)
        p.bag = {pos=vec(-.500,1.085,.03),rot=ry(6),open=0}
    elseif g=="tug" then
        d.repose(p,{L=hers,R=b.second(p,f)},b.brace(p,f))
        -- The bag swings out from her elbow on our side of the skirt.
        local swing = strain(f)
        p.bag = {pos=mix(p.P["lowerarm01.R"],p.P["wrist.R"],.06)+vec(-.050,-.034,0),rot=ry(78)*rz(6*sin(f*.35))*rx(mix(14,46,go(f,"shot.tug.start",5,15))+5*swing),open=0}
    else
        d.repose(p,{L=hers,R=carry(p)})
        local e,w = p.P["lowerarm01.R"],p.P["wrist.R"]
        p.bag = {pos=mix(e,w,.34)+vec(0,-.030,0),rot=p.C*ry(-22),open=0}
        if g=="desk2" then p.bag = nil end
    end
    p.miss = {}
    for side,to in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-to) end
    return p
end

--- Leaning away with her whole weight. She faces him along +Z and falls back along -Z.
function b.puller(f)
    local u,w = b.pulling(f),strain(f)
    return d.perform({x=-.06,y=mix(.93,.742-.026*w,u),z=mix(-.42,-.800-.056*w,u),seat=0,hips=8,by=6,bx=mix(4,-25-8*w,u),bz=0,
        yaw=mix(20,-30,u),pitch=mix(12,2,u),roll=mix(0,-6,u),gazeX=0,gazeY=0,blink=0,brow=0,smile=0,jaw=0},f)
end

--- Both hands on his one hand.
function b.second(p,f)
    local h = b.tugged(f)
    local J = vec(h.J)
    p.aim.R = nil
    return d.touching("R",J+vec(-.052,.030,-.045),{-.6,-1,-.1},{.25,-.35,.9},{.92,-.25,-.1},"hold","palm")
end

--- One heel on his hip, the other foot on the floor.
function b.brace(p,f)
    local u = go(f,"shot.tug.start",8,17)
    local floor = {vec(.03,.105,mix(-.46,-.50,b.pulling(f))),ry(4)*rx(6*b.pulling(f)),ry(0)}
    local up = {mix(vec(-.17,.105,-.40),vec(-.03,.800,-.150),u)+vec(-.10,.10,-.05)*sin(pi*u),rx(-78*u)*ry(6),rx(-40*u)}
    return {L=floor,R=up}
end

------------------------------------------------------------------ Marv

function b.marv(f)
    local g = group(f)
    if g=="car" then return b.driver(f) end
    local p = d.body("M",f)
    p.aim = {}
    if shot(f)=="lost" then
        local o,R = b.folded(f)
        local arms = {}
        for _,s in ipairs{1,-1} do
            arms[s==1 and "L" or "R"] = d.touching(s==1 and "L" or "R",o+R*vec(s*.150,.004,.040),p.C*vec(s*.9,-1,-.2),p.C*vec(-s*.35,.25,1),p.C*vec(-s*.75,.55,.10),"hold","palm")
        end
        p.miss = {}
        return d.repose(p,arms)
    elseif shot(f)=="bag" then
        -- Only his left hand is in the picture. It takes the folder by its edge and keeps going.
        local o,R = b.folder(f)
        local t = f-at("shot.bag.start")
        local take = d.touching("L",o+R*vec(.100,.002,-.030),{.9,-.3,-.5},{-.72,-.46,.52},{-.30,-.90,-.25},"pinch","pinch")
        local wait = d.spec({.40,1.27,.40},{.9,-.6,-.5},{-.6,-.5,.6},{-.2,-1,-.2},"loose")
        d.repose(p,{L=d.blend(wait,{ease(t,1,b.TAKE),take,{0,.05,0}}),R=d.hang(p,-1)})
        p.miss = {L=length(p.P["wrist.L"]-take.wrist)}
        return p
    end
    local h = b.hold(f)
    local _,his = b.clasp(h.J,h.h,h.face,h.to,h)
    p.aim.R = his.wrist
    local L = d.hang(p,1)
    local feet
    if g=="chute" then
        L = d.spec({.545,.905,.045},{.4,-1,-.4},{-.05,-1,.05},{-1,0,0},"rest")
        L = reach(p,"L",L,go(f,"line.doll.end",-22,-6),ear(f),{.0,.10,.24})
        feet = {}
        for _,s in ipairs{1,-1} do feet[s==1 and "L" or "R"] = {vec(.285+s*.095,.100,.02),ry(s*38)*rx(16),ry(s*8)} end
    elseif g=="seat" then
        L = d.thigh(p,1)
    elseif g=="desk" then
        L = reach(p,"L",L,go(f,"shot.weight.start",-4,6)-go(f,"shot.goon.start",-4,10),ear(f),{.05,.10,.20})
    elseif g=="tug" then
        L = d.touching("L",{.10,1.075,.62},{.5,.1,1},{-.9,-.05,.10},{0,-1,0},"flat","palm")
    end
    d.repose(p,{L=L,R=his},feet)
    p.miss = {}
    for side,to in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-to) end
    return p
end

------------------------------------------------------------------ Gus, the clerk and the rest

function b.gus(f)
    local g = group(f)
    if g=="kerb" then return b.apart("G",f) end
    local p = d.body("G",f)
    p.aim,p.miss = {},{}
    if shot(f)=="cuff" then return b.cuffing(p,f) end
    local L,R = d.hang(p,1),d.hang(p,-1)
    local shot = shot(f)
    if shot=="choose" then
        local o,turn = b.badge(f)
        R = d.touching("R",o+turn*vec(-.050,0,.040),{-.7,-1,-.1},{.80,.42,.12},turn*vec(.10,.95,-.10),"pinch","pinch")
    elseif shot=="badge" or shot=="look" then
        local o = b.badge(f)
        R = reach(p,"R",R,1,d.touching("R",o+vec(-.030,.018,-.050),{-.6,-1,-.2},{.25,-.25,.95},{.1,-1,-.1},"flat","fingers"),{0,.05,.05})
    elseif shot=="screen" then
        local o,turn = b.screen(f)
        -- He pushes the near edge away and lets go. The screen swings the rest of the way by itself.
        local flat = o+vec(0,.52,0)+ry(turn)*vec(-.172,0,-.013)
        local push = d.touching("L",flat,{.4,-1,-.4},{.42,.86,.30},ry(turn)*vec(0,0,1),"flat","palm")
        L = d.blend(push,{go(f,"shot.screen.start",5,12),d.spec({-.70,1.02,.36},{.4,-1,-.4},{.2,-.4,1},{.6,-.6,0},"loose"),{-.10,.02,-.04}})
    end
    d.repose(p,{L=L,R=R})
    return p
end

--- It lies on the counter while he lies. By the time she asks, it is on its way back to his pocket, and it stops there.
b.BADGE = vec(-.600,1.048,.600)
function b.badge(f)
    if f>=at("shot.choose.start") then
        local up = go(f,"shot.choose.start",-3,4)
        return vec(-.610,mix(1.135,1.205,up),mix(.52,.46,up)),ry(12)*rx(mix(40,62,up))
    end
    local put = go(f,"shot.badge.start",0,11)
    return b.BADGE+vec(-.05,.16,-.16)*(1-put),ry(8)
end

--- The screen stands on the counter. Its picture faces the clerk until Gus turns it.
b.SCREEN = vec(-.080,1.043,.720)
b.DESK = vec(.090,1.043,.760)
function b.screen(f)
    if shot(f)~="screen" then return b.DESK,17 end
    return b.SCREEN,mix(14,180,glide(f-at("shot.screen.start")-1,4,15,21))
end

--- Her fingers never stop until they do. They start again while the doll pulls.
function b.STOP() return at("line.thisone.end")+1 end
function b.AGAIN() return at("shot.tug.start")+9 end
function b.speaking(events,f)
    for _,e in ipairs(events) do
        if f>=e.startSample/1600-1 and f<e.endSample/1600+1 then return true end
    end
    return false
end
--- The frame on which the car has left Gus and the bass comes in.
function b.CLEAR() return at("line.rhyme.end")+18 end

--- What she types: a key or the space bar every 3 frames, with a breath between words. She stops once.
local typing
function b.typed(f)
    if f>=b.STOP() and f<b.AGAIN() then return nil end
    if not typing then
        typing = {}
        local r,left,rest = rng(5801),5,0
        for k=0,620 do
            if rest>0 and (3*k<b.STOP()-40 or 3*k>=b.AGAIN()) then rest = rest-1
            else
                left = left-1
                typing[k] = left>0 and "key" or "space"
                if left<=0 then left,rest = math.floor(r:uniform(3,8.99)),math.floor(r:uniform(1,3.99)) end
            end
        end
    end
    return typing[math.floor(f/3)]
end

--- The left hand lands on even beats and the right hand on odd ones. A hand with nothing to type waits above the keys.
function b.clerk(f)
    local p = d.body("K",f)
    p.aim,p.miss = {},{}
    local function key(side)
        local s,late = side=="L" and 1 or -1,side=="L" and 0 or 3
        local k = math.floor((f+late)/6)
        local function on(n)
            local home = vec(.40-s*.075,1.066,.945)
            if not b.typed(math.max(0,6*n-late)) then return home+vec(0,.016,.004),0 end
            local r = rng(900+n*2+(s==1 and 1 or 0))
            return home+vec(r:uniform(-.055,.055),0,r:uniform(-.035,.035)),1
        end
        local u = ((f+late)%6)/6
        local from,hit = on(k)
        local to,next = on(k+1)
        local J = mix(from,to,ease(u,.12,.92))+vec(0,.021*sin(pi*u)*math.max(hit,next),0)
        return d.touching(side,J,p.C*vec(s*.8,-1,-.3),p.C*vec(-s*.15,-.30,1),{0,-1,-.1},"type","fingers")
    end
    d.repose(p,{L=key("L"),R=key("R")})
    return p
end

------------------------------------------------------------------ the coupe

b.CAR = {pos=vec(0,0,0),turn=-90}
--- He is already rolling when we see it from the side.
function b.drive(f)
    local t = f-at("line.rhyme.end")+3
    if t<=0 then return 0 end
    return .5*.0105*t*t
end
function b.car(f)
    local x = b.drive(f)
    return {pos=vec(-x,0,0),rot=ry(b.CAR.turn),controls={travel=x}}
end

--- Their hands lie low between the seats and come up over the dash on "this hand".
function b.ridden(f)
    local up = go(f,"word.rhyme.this",-7,5)
    local c = b.car(f)
    local function there(v) return c.rot*vec(v) end
    return {J=c.pos+there(mix(vec(.0,.80,.24),vec(.0,1.10,.225),up)),h=there(mix(vec(.05,.35,.95),vec(.06,1,.10),up)),
        face=there(mix(vec(0,-.9,.4),vec(.05,.05,-1),up)),to=there{-1,.06,0},slant=mix(.12,.85,up),her=there{-.4,-1,-.1},him=there{.7,-1,-.1}}
end

function b.driver(f)
    local c = b.car(f)
    local look = go(f,"word.rhyme.takes",-8,4)
    -- The words and the blinks come from his performance.
    local r = d.row("M",f)
    local p = d.ride(f,true,c.controls,c.pos,c.rot,{yaw=mix(-19,-12,look),pitch=mix(0,1,look),gazeX=mix(-24,-6,look),gazeY=0,smile=.10+.22*look,brow=.18,bx=-6,bz=11,
        jaw=r.jaw,fric=r.fric,round=r.round,wide=r.wide,blink=r.blink})
    p.aim,p.miss = {},{}
    local h = b.ridden(f)
    local _,his = b.clasp(h.J,h.h,h.face,h.to,h)
    p.aim.R = his.wrist
    d.repose(p,{R=his})
    p.miss.R = length(p.P["wrist.R"]-his.wrist)
    return p
end

--- Gail sits stiff and a little too light for the seat.
function b.gail(f)
    if group(f)=="desk2" then
        local p = d.body("D",f)
        p.aim,p.miss = {},{}
        if shot(f)=="bag" then p.flat = {pos=vec(0,1.0435,.648),rot=ry(3)}
        else local o,R = b.folded(f) p.flat = {pos=o,rot=R} end
        return p
    end
    local c = b.car(f)
    local p = d.ride(f,false,c.controls,c.pos+vec(0,.030+.004*sin(f*.21),0),c.rot,{yaw=0,pitch=-2,roll=5+1.2*sin(f*.09),gazeX=0,gazeY=0,blink=0,smile=0,brow=0,bx=-9,bz=-4})
    p.aim,p.miss = {},{}
    p.squeeze = "L"
    local h = b.ridden(f)
    local hers = b.clasp(h.J,h.h,h.face,h.to,h)
    p.aim.L = hers.wrist
    d.repose(p,{L=hers})
    p.miss.L = length(p.P["wrist.L"]-hers.wrist)
    return p
end

------------------------------------------------------------------ the cuffs

--- Where a cuff sits on a wrist. Its lock faces `out`.
function b.cuff_on(p,side,out)
    local el,w = p.P["lowerarm01."..side],p.P["wrist."..side]
    local along = norm(w-el)
    local x = vec(out or vec(-1,.7,0))
    x = norm(x-along*dot(x,along))
    return mix(el,w,side=="L" and .90 or .985),columns(x,along,cross(x,along))
end

--- Gus closes the first one on her wrist and the second on his own. We see it over his hands.
b.CLICK = {6,17}
b.OUT = {S=vec(-.5,-.1,1),G=vec(-.35,.6,1)}
function b.cuffing(p,f)
    local spy = b.pose("S",f)
    local on,A = b.cuff_on(spy,"L",b.OUT.S)
    local own = vec(.085,1.085,.475)
    local t = f-at("shot.cuff.start")
    local R = d.spec(own,{.6,-1,.5},{-.25,.55,-.75},{-.75,-.45,-.10},"loose")
    d.repose(p,{R=R})
    local mine,C = b.cuff_on(p,"R",b.OUT.G)
    local first = d.touching("L",on+A*vec(.050,0,0),{-.7,-1,.5},{.45,.45,-.80},{.55,-.62,-.25},"pinch","pinch")
    local second = d.touching("L",mine+C*vec(.054,0,0),{-.8,-1,.4},{.72,.10,-.62},{.35,-.85,.10},"pinch","pinch")
    p.aim.R = R.wrist
    d.repose(p,{L=d.blend(first,{ease(t,b.CLICK[1]+2,b.CLICK[2]-2),second,{-.02,.01,.09}}),R=R})
    p.miss.R = length(p.P["wrist.R"]-R.wrist)
    return p
end

------------------------------------------------------------------ what was in the bag

--- His fingers close on the folder this many frames into the shot.
b.TAKE = 12

--- The folder waits on top of Gail, then goes over to Gus.
function b.folder(f)
    local t = f-at("shot.bag.start")
    local go1 = ease(t,b.TAKE+1,b.TAKE+15)
    local at0 = vec(.004,1.140,.655)
    return at0+vec(-.44,.075,-.13)*go1+vec(0,.050,0)*sin(pi*go1),ry(-5-22*go1)*rz(9*sin(pi*go1))
end

--- He holds her in both hands, her face to him and to us.
function b.folded(f)
    local p = d.body("M",f)
    local lift = go(f,"shot.lost.start",-8,8)
    return p.S+p.C*vec(-.060,mix(-.28,-.175,lift),.335),p.C*rx(62)
end

------------------------------------------------------------------ the kerb

b.PAIR = {S=-.585,G=.315,z=-1.82}
b.LINK = vec(-.135,1.172,b.PAIR.z+.06)

--- Each of them leans as far from that hand as the chain will go. The feet stay, the hips and shoulders go.
function b.apart(k,f)
    local s = k=="G" and 1 or -1
    local sway = .6*sin(f*.075+(s==1 and 0 or 1.7))
    local p = d.perform({x=b.PAIR[k]+s*.165,y=1.045,z=b.PAIR.z,seat=0,hips=-s*4,by=-s*7,bx=-1,bz=-s*(18+sway),
        yaw=k=="G" and 8 or -7,pitch=k=="G" and 0 or 0,roll=s*(k=="G" and 11 or 9),gazeX=k=="G" and 8 or 0,gazeY=0,blink=k=="G" and b.lid(f) or 0,brow=k=="G" and -.06 or 0,smile=k=="G" and -.55 or 0,jaw=0},f)
    p.aim,p.miss = {},{}
    local feet = {}
    for _,q in ipairs{1,-1} do feet[q==1 and "L" or "R"] = {vec(b.PAIR[k]-s*.03+q*.105,.212,b.PAIR.z+.02),ry(q*9),ry(q*4)} end
    if k=="G" then
        local R = d.spec(b.LINK+vec(.190,.0,0),{.2,-1,-.3},{-1,.06,.10},{0,-1,.1},"loose")
        p.aim.R = R.wrist
        d.repose(p,{R=R,L=d.hang(p,1)},feet)
    else
        local L = d.spec(b.LINK+vec(-.190,.0,0),{-.2,-1,-.3},{1,.06,.10},{0,-1,.1},"loose")
        p.aim.L = L.wrist
        p.bare = true
        d.repose(p,{L=L,R=d.hang(p,-1)},feet)
        p.bag = nil
    end
    for side,to in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-to) end
    return p
end

--- Travellers with suitcases. Their own clocks run down as they pass, so they slow without sliding.
b.WALK = {{i=3,x=-2.90,z=-3.75,way=1,ink="d2543f",turn=-66},{i=6,x=3.45,z=-3.75,way=-1,ink="2f7f86",turn=40},{i=9,x=4.35,z=-2.95,way=-1,ink="e0a63c",turn=44}}
local PERIOD = 30
function b.passer(w,f)
    local t = f-at("shot.kerb.start")
    local slow = 8
    local clock = 40+(t<slow and t or slow+17*(1-math.exp(-(t-slow)/17))+.10*(t-slow))
    local size,stride = .935+.034*(w.i%5),1.14+.097*(w.i%4)
    local travel = size*stride*clock/PERIOD
    local start = size*stride*40/PERIOD
    local where = vec(w.x+w.way*(travel-start+.9),.12,w.z)
    local angle = w.way*90+w.turn*ease(t,8,34)
    return where-ry(angle)*vec(0,0,travel),angle,clock,where
end
function b.crowd(m,f)
    if group(f)~="kerb" then return end
    for _,w in ipairs(b.WALK) do
        local from,angle,clock,here = b.passer(w,f)
        m:walker(w.i,clock,from,angle,false,PERIOD)
        m:at(here+vec(-w.way*.50,0,.10),ry(0),function()
            m:box({0,.40,0},{.40,.60,.24},w.ink,"cloth",2)
            for i=-1,1 do m:box({i*.12,.40,.123},{.020,.58,.006},"2a2f35","cloth",1) end
            for _,x in ipairs{-.15,.15} do m:ball({x,.05,.08},{.045,.05,.03},"2a2f35","grain",10,.7) end
            m:tube({{w.way*.16,.70,0},{w.way*.30,.84,0},{w.way*.36,.86,0}},.011,"4b575e","metal",8,.6)
        end)
    end
end

--- One slow blink in the last second.
function b.lid(f) return pulse(f,at("line.rhyme.end")+49,3) end

function b.pose(k,f)
    if k=="S" then return b.spy(f) end
    if k=="M" then return b.marv(f) end
    if k=="G" then return b.gus(f) end
    if k=="K" then return b.clerk(f) end
    if k=="D" then return b.gail(f) end
end

--- The only thing that moves is her head, and it takes its time.
b.TURN = {6,46}
function b.turning(f) return go(f,"shot.head.start",b.TURN[1],b.TURN[2]) end

--- Posture on top of the marks.
function b.base(k,f)
    local g = group(f)
    if k=="S" and g=="desk" then
        local u = b.turning(f)
        return {yaw=46*u,pitch=31*u,roll=-7*u}
    end
    if g=="seat" and k=="G" then return {bx=26,by=20,bz=-7} end
    if g=="desk" and k=="M" then
        local lean = go(f,"shot.weight.start",-4,6)-go(f,"shot.goon.start",-4,10)
        return {by=-26*lean,bz=7*lean}
    end
    if g=="chute" and k=="M" then
        local lean = go(f,"line.doll.end",-24,-8)
        return {by=-34*lean,bz=8*lean,x=-.02*lean}
    end
    if shot(f)=="screen" and k=="G" then return {z=.42,bx=12} end
    if shot(f)=="bag" and k=="M" then
        local pass = go(f,"shot.bag.start",b.TAKE,b.TAKE+15)
        return {x=-.10-.06*pass,z=.13,bx=17,by=-16-12*pass}
    end
end

------------------------------------------------------------------ the belt

--- How far the machine has moved up the picture. The bodies stay where they are and everything else goes by.
function b.edge(f)
    return -.06+2.10*glide(f-at("shot.belt.start"),4,16,56)
end

--- How far the skeleton's jaw hangs open while he talks, from the way his real one moves.
function b.jaw(f)
    if group(f)~="plate" then return 0 end
    local p = d.body("M",f)
    return clip((p.talk or p.jaw or 0)*1.6,0,1)
end

return b
