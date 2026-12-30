--- When everything happens, where the 3 men stand and which hand has what.
local d = require("house.drawing")
local chair = require("chair")
local limo = require("limo")
local giant = require("barbara")
local prop = require("things")
local b = {CHAIR=vec(0,0,0), TURN=184, ROAD=-.10}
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

b.SHOTS = {"open","tuck","car","lie","pov","finger","inspect","eyes","bottle","lotion","respect","offer","righthere","gold","whisper","ear","rise","deliver","oneeye","villa","dot","neither","free","give","teach","roof","away"}

--- The shots at Barbara's place, a month later.
local later = {villa=true,dot=true,neither=true,free=true,give=true,teach=true,roof=true,away=true}
function b.later(f) return later[b.shot(f)] or false end

--- One low shot of the whisper, with his face from near by in the middle of it.
local low = {whisper=true,ear=true,rise=true}

--- The name of the shot on a frame. Also works while the edit is being solved.
function b.shot(f)
    for i=#b.SHOTS,1,-1 do
        if f>=at("shot."..b.SHOTS[i]..".start") then return b.SHOTS[i] end
    end
    return b.SHOTS[1]
end

--- A point in the chair's own space, out in the street.
function b.chair(x,y,z) return b.CHAIR+ry(b.TURN)*vec(x,y,z) end
local function way(x,y,z) return ry(b.TURN)*vec(x,y,z) end

--- Barbara's car once it is parked. Its nose points back at us and the curb is on its +X side.
b.PARKED = vec(2.62,b.ROAD,1.02)
function b.car(v) return b.PARKED+ry(180)*vec(v) end
b.TIRE = b.car(limo.TIRE)
b.HOLE = b.TIRE+ry(180)*limo.HOLE

--- Where the black car is. It slides in behind the lens while Gus says what happens if it goes wrong.
function b.limo(f)
    local shot = b.shot(f)
    if shot=="open" or shot=="tuck" then return end
    if shot=="car" then
        local u = (f-at("shot.car.start"))/(at("shot.car.end")-at("shot.car.start"))
        return b.PARKED+vec(0,0,4.3-6.4*u+.6*u*u)
    end
    if shot=="pov" then return b.PARKED+vec(0,0,-1.25) end
    return b.PARKED
end

--- Where it stops at the villa, and how long it rolls before it does.
b.SPOT = vec(1.30,b.ROAD,1.55)
local ROLL = 34

--- The coupe in every shot. At the villa it rolls in past us and stops. At the end it drives away.
function b.coupe(f)
    local shot = b.shot(f)
    if not later[shot] then return {pos=vec(-1.45,0,3.55),rot=ry(190),controls={},omit={"glass_L","glass_R"},glass=.84} end
    if shot=="away" then
        local t = (f-at("shot.away.start"))/30
        local gone = 1.9*t+.95*t*t
        return {pos=vec(3.42,b.ROAD+.006*sin(gone*3.1),-1.35+gone),rot=rx(.35*sin(gone*2.3)-.5*exp(-1.6*t)),controls={travel=gone},omit={"glass_L","glass_R"}}
    end
    local t = f-at("shot.villa.start")
    local left = math.max(0,ROLL-t)/ROLL
    local short = 2.35*left*left
    local dip = t<ROLL and 1.1*ease(t,0,18)*(1-.2*left) or 1.1*exp(-(t-ROLL)/5)*cos((t-ROLL)*.45)
    return {pos=b.SPOT-vec(0,0,short),rot=rx(.8*dip),controls={travel=-short},omit=shot~="villa" and {"glass_L","glass_R","glass_front"} or {"glass_L","glass_R"}}
end

--- A point and a rotation in the coupe's own space, out in the street.
function b.aboard(f,v,R)
    local c = b.coupe(f)
    return c.pos+c.rot*vec(v),c.rot*(R or identity())
end

--- The screen that goes with the tracker, in Gus's right hand.
function b.screen(f)
    if b.shot(f)=="dot" then return b.aboard(f,{-.315,1.112,.455},ry(178)*rx(-6)*rz(-2)) end
    return b.aboard(f,{-.330,.930,.290},ry(170)*rx(-44)*rz(4))
end

--- The missile lies across the sidewalk with its nose on a trash can. Later it is tied to the roof.
b.TAIL,b.NOSE = vec(.35,.345,-8.75),vec(-1.86,1.02,-11.72)
function b.missile(f)
    if b.shot(f)=="away" then
        local o,R = b.aboard(f,{0,1.560,-.32},rx(-1.4))
        return o,R
    end
    local way = norm(b.NOSE-b.TAIL)
    local side = norm(cross(vec(0,1,0),way))
    local R = columns(side,cross(way,side),way)
    return b.TAIL+way*1.80,R
end

--- The can under the nose, a full one beside it, and the sign.
b.CANS = {vec(-1.72,0,-11.50),vec(-2.34,0,-10.98)}
function b.free(f)
    if b.shot(f)=="away" then return b.aboard(f,{0,1.130,-2.310},ry(180)*rx(-4)*rz(1.5)) end
    return vec(-.70,.640,-11.02),ry(180)*rx(-9)*rz(-2)
end

--- When the light in the tracker comes on. It starts afresh in each place so that we see it at once.
function b.blips()
    local list = {}
    for _,v in ipairs{{at("line.tracker.start")-3,at("shot.car.start")},{at("shot.dot.start")+2,at("shot.free.start")}} do
        for f=v[1],v[2]-1,30 do list[#list+1] = f end
    end
    return list
end

function b.blink(f)
    for _,v in ipairs(b.blips()) do if f>=v and f<v+13 then return true end end
    return false
end

--- 7 pigeons leave when the pistol goes off. Nobody else moves.
function b.birds(f)
    local list,random = {},rng(6070)
    local since = f-at("moment.bang")
    for i=1,7 do
        local x,z,side = random:uniform(-1.2,6.2),random:uniform(5.5,10.5),random:choice{-1,1}
        local across,up,late = side*random:uniform(.8,2.4),random:uniform(4.4,6.0),2+.8*i
        local t = (since-late)/30
        if t>0 and t<1.9 then
            list[#list+1] = {at=vec(x+across*t,.1+up*t+.9*t*t,z+1.1*t),turn=ry(deg(math.atan(across,1.1)))*rx(-34),flap=sin(2*pi*(since+1.7*i)/5.2)}
        end
    end
    return list
end

local lying = {x=0,z=0,h=b.TURN,y=.600-.96,seat=1,bx=-55,pitch=-16}

local function spot(x,z,h,more)
    local s = {x=x,z=z,h=h}
    for k,v in pairs(more or {}) do s[k] = v end
    return s
end

--- One place for each man in each shot. H is the heading.
b.PLACES = {
    open={M=lying,G=spot(-.80,.02,168)},
    tuck={M=lying,G=spot(-.86,.04,98,{bx=54,pitch=30,y=-.10})},
    car={M=lying,G=spot(-.84,.10,96)},
    lie={M=lying,G=spot(-.72,-.04,116,{bx=30,pitch=24})},
    pov={M=spot(.148,.152,118,{y=-.25}),B=spot(3.86,-.92,-73,{floor=b.ROAD})},
    finger={B=spot(.99,.10,-101)},
    inspect={B=spot(1.06,.02,-106),M=spot(-.68,.02,96)},
    eyes={B=spot(1.06,.02,-98),G=spot(-.70,-.06,90)},
    bottle={B=spot(1.34,-.02,-112)},
    lotion={M=spot(-.68,-.42,84),G=spot(-.64,.12,92)},
    respect={B=spot(1.06,.02,-98),M=spot(-.72,-.445,82)},
    offer={B=spot(1.06,.02,-106),M=spot(-.74,.44,112)},
    righthere={M=spot(-.66,-.36,88),G=spot(-.72,.20,94)},
    gold={B=spot(1.14,-.92,180),M=spot(.70,-1.53,90),G=spot(.49,-.90,184)},
    whisper={B=spot(1.14,-.92,180),M=spot(.70,-1.53,90),G=spot(.49,-.90,184)},
    ear={B=spot(1.14,-.92,180),M=spot(.70,-1.53,90),G=spot(.49,-.90,184)},
    rise={B=spot(1.14,-.92,180),M=spot(.70,-1.53,90),G=spot(.49,-.90,184)},
    deliver={B=spot(1.10,-.50,-118),M=spot(.20,-1.30,52)},
    oneeye={G=spot(.49,-.90,184)},
    free={M=spot(-.42,-9.05,186),G=spot(-1.12,-9.45,190)},
    give={M=spot(-.42,-9.05,186),G=spot(-1.12,-9.45,190)},
    teach={M=spot(-.42,-9.05,186),G=spot(-1.12,-9.45,190)},
    roof={M=spot(-.42,-9.05,186),G=spot(-1.12,-9.45,190)}
}

function b.place(k,f)
    local row = b.PLACES[b.shot(f)]
    return row and row[k] or spot(0,0,180)
end

--- How far he has come down to Marv.
function b.lean(f)
    if b.shot(f)=="gold" then return 0 end
    return go(f,"shot.whisper.start",10,38)-go(f,"line.happens.end",4,30)
end

--- How high his eyebrows are. 2 clear steps and then the last of it.
function b.brows(f)
    local calm = -.8
    return calm+.95*go(f,"moment.first",0,8)+.65*go(f,"moment.second",0,9)+.35*go(f,"moment.bang",-24,-4)-1.3*go(f,"moment.bang",10,44)
end

--- How far the gold barrel has come round from the asphalt to the front tire. It gets there as he leans down and hangs still.
--- It looks at the asphalt again before the pistol goes back in the coat.
function b.aim(f) return go(f,"shot.whisper.start",10,38)-go(f,"line.happens.start",12,28) end

--- The pistol jumps in his hand when it goes off. 1 is the top of it.
function b.kick(f)
    local u = (f-at("moment.bang")+.6)/1.6
    return u>0 and u*exp(1-u) or 0
end

--- How far the front axle has come down.
function b.sink(f)
    local since = f-at("moment.bang")
    if since<=0 then return 0 end
    return .145*(1-(1-ease(since/74))^1.4)
end

--- Offsets from a man standing at the origin and facing +Z.
function b.base(k,f)
    local s = b.place(k,f)
    local o = {x=s.x,z=s.z,hips=s.h,by=s.h,yaw=s.h,y=(s.y or 0)+(s.floor or 0),seat=s.seat or 0,bx=s.bx or 0,pitch=s.pitch or 0,bz=s.bz or 0,roll=s.roll or 0}
    local shot = b.shot(f)
    if shot=="pov" and k=="B" then
        local down = 1-go(f,"shot.pov.start",5,29)
        o.y,o.bx = o.y-.62*down,26*down
        o.pitch = 7+15*down+15*(go(f,"line.barbara.end",3,8)-go(f,"line.barbara.end",9,16))
    end
    if k=="B" and shot=="finger" then
        o.y,o.bx,o.pitch = -.20,46,34
        o.yaw = s.h-6
    elseif k=="B" and shot=="inspect" then
        local up = go(f,"shot.inspect.start",0,20)
        o.y,o.bx = -.20*(1-up),46-40*up
        o.pitch = 34-12*up
    elseif k=="B" and shot=="bottle" then
        local down = go(f,"line.bottle.start",-18,2)
        o.y,o.bx = -.50*down,4+66*down
        o.pitch,o.yaw = 24+8*down,s.h-44*down
    elseif k=="B" and shot=="respect" then
        local arm,man = go(f,"shot.respect.start",10,17),go(f,"line.million.start",-7,2)
        o.bx = 6
        o.yaw = s.h-13+20*arm-8*man
        o.pitch = 24+6*arm-26*man
        o.gazeX,o.gazeY = -6+12*arm-6*man,-7*(1-man)
        o.brow = -.5+.45*arm+.5*man
    end
    if shot=="open" then
        if k=="G" then
            local told = go(f,"word.wanted.goon",-10,0)-go(f,"line.hands.start",8,20)
            o.yaw,o.pitch = s.h+13*go(f,"line.wanted.start",30,44)-13*go(f,"word.wanted.goon",-10,0)-50*told,2+13*told
            o.gazeX = -10*told
        else o.blink = .34*(1-go(f,"line.hands.start",-8,-3)) end
    elseif k=="M" and shot=="lie" then
        local up = go(f,"line.solie.start",6,15)
        o.yaw,o.gazeX,o.gazeY,o.blink = s.h+11*up,15*up,6*up,.16*(1-up)
        o.brow = .5*go(f,"line.mychair.start",-3,5)
    end
    if k=="M" and shot=="offer" then
        local back = go(f,"shot.offer.start",20,36)
        o.hips,o.by,o.yaw = 74+34*back,60+44*back,56+50*back
        o.bx = 6*(1-back)
    elseif k=="M" and shot=="righthere" then
        local seat = go(f,"line.righthere.start",-4,3)-go(f,"line.righthere.start",10,17)
        o.yaw,o.pitch = s.h-26*seat,2+26*seat
    elseif k=="B" and shot=="deliver" then
        local t = f-at("shot.deliver.start")
        local yaw,pitch = -84,30
        for _,v in ipairs{{9,-112,40},{20,-176,4},{25,-58,2},{at("line.deliver.start")-at("shot.deliver.start")-5,-136,24}} do
            local u = ease(t,v[1],v[1]+5)
            yaw,pitch = mix(yaw,v[2],u),mix(pitch,v[3],u)
        end
        local near = go(f,"line.deliver.start",-8,4)
        o.yaw,o.pitch,o.bx,o.by = yaw,pitch,5+16*near,s.h-10*near
        o.brow = -.2+.5*go(f,"line.deliver.start",-3,5)
    elseif k=="G" and shot=="oneeye" then
        o.blink = 1-go(f,"shot.oneeye.start",7,11)
    end
    if k=="G" and shot=="tuck" then
        local down = b.deep(f)-go(f,"line.tracker.start",20,33)
        o.x,o.y,o.bx = o.x+.07*down,o.y-.075*down,o.bx+7*down
    end
    if k=="G" and shot=="roof" then b.considering(f,o) end
    if k=="G" and shot=="lotion" then
        local out = go(f,"line.onhands.start",-9,1)-go(f,"line.goes.start",12,26)
        o.bx,o.pitch = 14*out,8*out
    end
    if shot=="gold" or low[shot] then
        if k=="B" then
            local w = b.lean(f)
            o.y,o.z = -.115*w,s.z+.13*w
            o.bx,o.bz,o.by = 64*w,-8*w,s.h+6*w
            local more = go(f,"moment.first",11,16)-go(f,"moment.first",17,24)
            o.pitch,o.yaw,o.roll = 26*w+6*more,s.h-12*w,-8*w
            o.brow = b.brows(f)
            local at_it = go(f,"moment.bang",13,25)-go(f,"line.happens.start",10,24)
            local at_him = go(f,"line.happens.start",12,28)
            o.yaw,o.pitch = o.yaw-26*at_it+16*at_him,o.pitch+9*at_it
            o.gazeX,o.gazeY = -13*(go(f,"moment.bang",9,13)-go(f,"line.happens.start",7,12))+9*at_him,-7*at_it
        elseif k=="M" and low[shot] then
            local w = go(f,"shot.whisper.start",20,40)-go(f,"line.happens.start",-14,2)
            o.y,o.bx,o.pitch = .030,9*w,-3*w
        elseif k=="G" and low[shot] then
            o.blink = go(f,"shot.whisper.start",26,31)
        end
    end
    return o
end

local hands = {}

local function reach(p,side,a,w,goal,arc)
    if w>.997 then p.aim[side] = goal.wrist elseif w>.003 then p.aim[side] = nil end
    return d.blend(a,{w,goal,arc})
end

--- The right forearm lies along the worn arm of the chair, where it has always been.
local function worn(p)
    local a = d.touching("R",b.chair(-chair.ARM+.004,chair.ROLL+chair.R+.012,.010),way(-.6,-.5,-1),way(.02,-.06,1),way(0,-1,-.04),"rest","palm")
    p.aim.R = a.wrist
    return a
end

--- The other hand is behind his head.
local function pillow(p)
    local H,R = p.H,p.R.head
    return d.touching("L",H+R*vec(.054,-.026,-.150),p.C*vec(1,.35,-.1),R*vec(-1,.15,-.12),R*vec(-.05,.05,1),"rest","palm")
end

for _,shot in ipairs{"open","tuck","car","lie"} do hands[shot] = {MR=worn,ML=pillow} end

--- The slot between the seat and the new arm, and how deep the tracker is in it.
b.SLOT = b.chair(.330,.600,.060)
function b.deep(f) return go(f,"line.tracker.start",5,18) end

--- Where the tracker is and how it lies. It goes in on edge with its light toward us.
function b.tracker(f)
    local u = b.deep(f)
    local o = b.SLOT+vec(-.012,.105,-.020)*(1-u)+vec(0,-.085,0)*ease(u,.55,1)
    return o,ry(b.TURN)*ry(-28+20*u)*rx(66)
end

--- Gus pushes it down with 2 fingers and comes out with nothing.
hands.tuck.GR = function(p,f)
    local o,u = b.tracker(f),b.deep(f)
    local out = go(f,"line.tracker.start",20,33)
    local fwd = vec(.55-.34*u+.30*out,-1,-.10)
    local push = d.touching("R",o+vec(-.002,.026,.004)+vec(-.10,.17,.05)*out,vec(-.5,.7,.3),fwd,vec(-1,-.05,-.30),"pinch","pinch")
    p.aim.R = push.wrist
    return push
end

--- What Marv sees. His phone is up on the left, at arm's length.
b.EYE = vec(.02,1.30,.22)
local LOOK = 117.2
b.PHONE = b.EYE+.555*vec(sin(rad(LOOK)),-.012,cos(rad(LOOK)))
b.PHONE_TURN = ry(LOOK+180)*rx(-7)*rz(3)

hands.pov = {ML=function(p,f)
    local R = b.PHONE_TURN
    local a = d.spec(b.PHONE+R*vec(-.046,-.150,-.040),vec(-.3,-1,.3),R*vec(.42,.90,.02),R*vec(.05,.02,1),"slab")
    p.aim.L = a.wrist
    return a
end}

--- A real place in the street, in the space the big man is built in.
local function own(p,v) return giant.small(vec(p.ground),v) end

--- His coat is so wide that his arms have to hang beside it.
local function aside(p,s)
    return d.spec(p.S+p.C*vec(s*.322,-.520,.050),p.C*vec(s*.8,.1,-1),vec(0,-1,0)+p.C*vec(s*.05,0,.20),p.C*vec(-s,0,.15),"rest")
end

--- His finger goes along the worn arm toward us, slowly, and comes up.
function b.rub(f)
    local u = go(f,"shot.finger.start",2,50)
    return b.chair(-chair.ARM+.010,chair.ROLL+chair.R+.010,-.13+.41*u),go(f,"shot.finger.start",50,62)
end

--- The fingertip he looks at afterwards, a hand's length from his nose.
local function held(p)
    return p.H+p.R.head*vec(-.075,-.040,.330)
end

hands.finger = {BR=function(p,f)
    local o,up = b.rub(f)
    local a = d.touching("R",own(p,o+vec(0,.10*up,-.03*up)),vec(.5,.8,-.6),vec(-.62,-.62,-.42),vec(-.50,-.78,.36),"point","index")
    p.aim.R = a.wrist
    return a
end}

local function looking(p,f)
    return d.touching("R",held(p),p.C*vec(-1,-.8,-.1),vec(0,1,0)+p.C*vec(.12,0,.08),p.C*vec(.10,0,-1),"point","index")
end

hands.inspect = {BR=function(p,f)
    local o = own(p,b.chair(-chair.ARM+.010,chair.ROLL+chair.R+.120,.28))
    local a = d.touching("R",o,vec(.5,.8,-.6),vec(-.62,-.62,-.42),vec(-.50,-.78,.36),"point","index")
    return reach(p,"R",a,go(f,"shot.inspect.start",4,28),looking(p,f),{0,.05,0})
end,ML=function(p,f)
    return d.touching("L",b.chair(.30,1.335,-.600),vec(-.4,-.2,-1),vec(1,-.10,.25),vec(.1,-1,.1),"rest","palm")
end}

--- Through his own eyes the finger stands up between us and Gus.
hands.eyes = {BR=function(p,f)
    return d.touching("R",own(p,vec(.47,1.892,-.082)),vec(.2,-1,-.7),vec(.10,1,.02),vec(1,-.05,.12),"point","index")
end}

--- He wipes the finger down the front of his coat, then goes down to the bottle with both hands behind it.
hands.bottle = {BR=function(p,f)
    local wipe = go(f,"shot.bottle.start",1,17)
    local a = d.touching("R",p.S+p.C*vec(-.030,-.22-.15*wipe,.238),p.C*vec(-1,-.7,-.15),p.C*vec(.80,-.50,.04),p.C*vec(.16,.02,-1),"point","index")
    return d.blend(a,{go(f,"shot.bottle.start",17,30),d.hang(p,-1)})
end}

--- Gus keeps him back with a flat hand between him and the bottle.
hands.lotion = {GL=function(p,f)
    local out = go(f,"line.onhands.start",-9,1)-go(f,"line.goes.start",12,26)
    local stop = d.touching("L",vec(-.13,1.49,-.13),vec(-.2,-1,-.2),vec(.30,1,-.04),vec(1,-.28,.02),"flat","palm")
    return reach(p,"L",d.hang(p,1),out,stop,{.03,.05,0})
end}

--- The pistol hangs from his right hand and never looks at anything but the asphalt and his own front tire.
--- It comes out of the coat pointing at the ground and goes back the same way.
local function armed(p,f)
    local out = go(f,"shot.gold.start",0,20)-go(f,"line.happens.end",2,20)
    local hang = mix(vec(1.55,1.245,-1.20),vec(1.545,.93,-1.25),b.lean(f))
    local inside = mix(vec(1.20,1.42,-1.10),vec(1.22,1.26,-1.36),b.lean(f))
    local w = own(p,mix(inside,hang,out)+vec(0,0,-.26)*sin(pi*out)+vec(0,.045,0)*b.kick(f))
    local mark = own(p,b.HOLE)
    local dir = norm(mix(vec(0,-1,0),norm(mark-w),b.aim(f)))
    local _,R = prop.hold(w,dir)
    if out>.03 then p.barrel = {dir[1],dir[2],dir[3]} end
    p.aim.R = w
    return d.spec(w,vec(.35,.1,1),R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

--- Where the muzzle is in the street.
function b.muzzle(f)
    local p = d.pose("B",f)
    local o,R = prop.hold(p.P["wrist.R"],p.barrel)
    return giant.big(p,o+R*prop.MUZZLE)
end

--- Marv asks him down with 1 finger, twice. Then that hand hangs still too.
local function beckon(p,f)
    local up = go(f,"shot.whisper.start",-2,7)-go(f,"shot.whisper.start",27,40)
    if up<=0 then return d.hang(p,1) end
    local t = f-at("shot.whisper.start")-6
    local k = t>0 and t<20 and .5-.5*cos(2*pi*t/10) or 0
    local o,guide,fwd,palm = vec(.97,1.43,-1.72),vec(.1,-1,-.5),vec(.62,.78,.05),vec(-.78,.60,-.10)
    local hook = d.blend(d.spec(o,guide,fwd,palm,"point"),{k,d.spec(o-vec(.03,0,0)*k,guide,fwd+vec(-.35,0,0)*k,palm,"hold")})
    return d.blend(d.hang(p,1),{up,hook,{.05,.03,-.04}})
end

hands.gold = {BR=armed}
for _,shot in ipairs{"whisper","ear","rise"} do hands[shot] = {BR=armed,ML=beckon} end

--- He looks at his own right hand as if it had been somewhere else all these years.
--- The hand turns over at his belt on the way up and on the way down.
hands.deliver = {BR=function(p,f)
    local up,open = go(f,"shot.deliver.start",7,13)-go(f,"shot.deliver.start",28,36),go(f,"shot.deliver.start",11,18)-go(f,"shot.deliver.start",23,31)
    local elbow = p.C*vec(-1,-.55,-.75)
    local belt = d.touching("R",p.S+p.C*vec(-.205,-.360,.300),elbow,p.C*vec(.42,.05,1),p.C*vec(1,.30,-.3),"rest","palm")
    local palm = d.touching("R",p.S+p.C*vec(-.148,-.290,.325),elbow,p.C*vec(.58,.20,1),p.C*vec(.40,.72,-.36),"cup","palm")
    local a = d.blend(d.blend(aside(p,-1),{up,belt,{-.03,0,.05}}),{open,palm})
    if open>.997 then p.aim.R = palm.wrist end
    return a
end}

--- Where the $80 sign is. Marv takes it off the chair and puts it down behind him. After that it is gone.
function b.sign(f)
    local s = chair.SIGN
    local o,R = b.CHAIR+ry(b.TURN)*s.at,ry(b.TURN)*rx(s.tilt)
    if f<at("shot.offer.start") then return o,R end
    if b.shot(f)~="offer" then return end
    local lift,over = go(f,"shot.offer.start",3,10),go(f,"shot.offer.start",8,30)
    return mix(o,vec(-.98,.86,.86),over)+vec(0,.07*lift*(1-over)+.08*sin(pi*over),0),ry(b.TURN)*rx(s.tilt*(1-over))*rz(-7*over)
end

local function edge(side,y)
    return function(p,f)
        local o,R = b.sign(f)
        local s = side=="R" and 1 or -1
        local a = d.touching(side,o+R*vec(.520,y,-.012*s),vec(-.3,-1,.2),R*vec(-1,.12,0),R*vec(0,0,s),"hold","fingers")
        if side=="L" then return d.blend(a,{go(f,"shot.offer.start",26,38),d.hang(p,1)}) end
        return a
    end
end
hands.offer = {MR=edge("R",.10),ML=edge("L",-.24)}

--- Gus has the screen in his right hand with his thumb beside the picture.
local function reading(p,f)
    local o,R = b.screen(f)
    local a = d.spec(o+R*vec(.040,-.136,-.040),vec(-.6,-1,-.2),R*vec(-.40,.92,.02),R*vec(-.05,.02,1),"slab")
    p.aim.R = a.wrist
    return a
end
hands.dot = {GR=reading}
hands.neither = {GR=reading}

local beside = {pov=true,inspect=true,respect=true,offer=true,deliver=true}

local function arm(k,side,p,f)
    local shot = hands[b.shot(f)]
    local fn = shot and shot[k..side]
    if fn then return fn(p,f) end
    if k=="B" and beside[b.shot(f)] then return aside(p,side=="L" and 1 or -1) end
    return d.hang(p,side=="L" and 1 or -1)
end

--- Heels on the footrest, toes up, knees a little bent.
local function feet_up()
    local feet = {}
    for _,s in ipairs{-1,1} do
        feet[s==1 and "L" or "R"] = {b.chair(s*.105,.566,.835),ry(b.TURN+s*9)*rx(-66),ry(b.TURN)*rx(-90)}
    end
    return feet
end

--- Both feet stay where they are while the rest of him comes down.
local function planted(p,s)
    local feet = {}
    for _,i in ipairs{-1,1} do
        local side = i==1 and "L" or "R"
        feet[side] = {vec(s.x,.092+(s.floor or 0),s.z)+ry(s.h)*vec(i*.15,0,.03),ry(s.h+i*12),ry(s.h+i*12)}
    end
    return feet
end

--- Both of them in the coupe. Marv drives.
local function seated(k,f)
    local c,shot = b.coupe(f),b.shot(f)
    local look = {}
    if shot=="neither" then
        local up = go(f,"line.neither.start",4,12)
        if k=="M" then look = {yaw=-9,pitch=3,gazeX=-2,gazeY=0,brow=.05} else look = {yaw=-6+8*up,pitch=17-15*up,gazeX=0,gazeY=-5*(1-up),brow=0} end
    end
    local near = shot=="dot" and vec(0,.02,.26) or vec(0,0,0)
    local p = d.ride(f,k=="M",c.controls,c.pos+near,c.rot,look)
    p.aim = {}
    local fn = hands[shot] and hands[shot][k.."R"]
    if fn then d.repose(p,{R=fn(p,f)}) end
    p.miss = {}
    for side,goal in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-goal) end
    p.aim = nil
    return p
end

--- He looks down at the missile, then round at the roof of the coupe. His shoulders follow a little.
local function considering(f,o)
    local down = go(f,"shot.roof.start",1,7)
    local round = go(f,"shot.roof.start",13,22)
    o.pitch = 20*down-19*round
    o.yaw = o.yaw-16*down-62*round
    o.by = o.by-26*go(f,"shot.roof.start",15,26)
    o.gazeX,o.gazeY = -8*down-22*go(f,"shot.roof.start",10,14)+8*go(f,"shot.roof.start",18,24),-6*down*(1-round)
end
b.considering = considering

--- Marv's lips while he whispers. Nobody hears a word of it.
local function murmur(k,f)
    if k~="M" or not low[b.shot(f)] then return end
    local w = go(f,"shot.whisper.start",36,40)-go(f,"moment.bang",-8,-4)
    if w<=0 then return end
    return w*(.045+.20*math.max(0,sin(.95*f)*(.62+.38*sin(.31*f+1))))
end

local riding = {villa=true,dot=true,neither=true,away=true}

function b.pose(k,f)
    if riding[b.shot(f)] and k~="W" then return seated(k,f) end
    local p = d.body(k,f)
    local s = b.place(k,f)
    p.aim = {}
    if k=="B" then p.ground = {s.x,s.floor or 0,s.z} end
    local feet
    if k=="M" and p.sit>.5 then feet = feet_up() elseif k=="B" or b.shot(f)=="tuck" then feet = planted(p,s) end
    d.repose(p,{L=arm(k,"L",p,f),R=arm(k,"R",p,f)},feet,murmur(k,f))
    p.miss = {}
    for side,goal in pairs(p.aim) do p.miss[side] = length(p.P["wrist."..side]-goal) end
    p.aim = nil
    if p.barrel then p.since = f-at("moment.bang") end
    if k=="B" then
        p.chest,p.S = p.S,giant.big(p,p.S)
        p.rise,p.brow = p.brow,p.brow*(p.brow>0 and 1.9 or 1)
    end
    return p
end

return b
