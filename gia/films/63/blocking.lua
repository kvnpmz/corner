--- Where everybody is, what each hand is doing and where every loose thing lies.
local d = require("house.drawing")
local room = require("room")
local prop = require("things")
local night = require("night")

local b = {
    moments={
        snap="line.eat.end+9", bang="line.ten.end+49", up="line.lotion.end", land="moment.up+16",
        tick="shot.desk.start+22", slide="line.hobbies.start+3", away="word.hobbies.tell+7",
        glance="shot.car.start+11", engine="shot.car.start+28",
        cough="shot.dawn.start+11", again="shot.dawn.start+22", dead="shot.dawn.start+32"
    },
    BOX=vec(0,room.TOP,-.80), LAMP=vec(-.31,room.TOP,-.20), KEITH=vec(0,1.17,-1.36),
    MARV={-.86,.10,90}, GUS={.76,-.02,-90}, CHAIR={0,-1.42,0},
    STOP={-1.52,-.56}, NEAR={-1.52,-.32}, FELL=vec(-1.36,0,-.10), HAND=vec(-1.735,1.085,.175),
    GRIP=vec(-.163,.055,.03), MUZZLE=vec(.108,.1197,0)
}
local cache = {}

function b.at(name)
    if cache[name]==nil then cache[name] = when(name) end
    return cache[name]
end
local at = b.at

function b.during(f,first,last)
    return f>=at(first) and (not last or f<at(last))
end
local during = b.during

--- A smooth 0 to 1 between 2 offsets from a named moment.
function b.go(f,name,from,to)
    local t = at(name)
    return ease(f,t+from,t+to)
end
local go = b.go

function b.on(f,...)
    for _,name in ipairs{...} do
        if during(f,"shot."..name..".start","shot."..name..".end") then return true end
    end
    return false
end
local on = b.on

--- The drive is the same place at night and at sunrise.
function b.set(f)
    if f>=at("shot.noon.start") then return "desk" end
    if f>=at("shot.empty.start") then return "dash" end
    if f>=at("shot.idle.start") or on(f,"car") then return "drive" end
    return f>=at("shot.desk.start") and "desk" or "room"
end

--- Turn a thing so that its +Z looks at a point.
local function facing(from,to,roll)
    local z = norm(to-from)
    local x = norm(cross(vec(0,1,0),z))
    local y = cross(z,x)
    local R = mat({x[1],y[1],z[1]},{x[2],y[2],z[2]},{x[3],y[3],z[3]})
    return roll and R*rz(roll) or R
end
b.facing = facing

local function hip(p,v) return p.P.root+p.R.root*vec(v) end

--- 1 quick look under the lid. Keith does it before he answers and Marv does it the same way that night.
local function peek(f,start)
    return 15*(ease(f,start,start+5)-ease(f,start+12,start+17))
end

--- How far the lid is up, in degrees.
function b.lid(f)
    if b.set(f)=="desk" then return peek(f,at("shot.desk.start")+1) end
    if f>=at("shot.mirror.start") then return 0 end
    local long = 23*(go(f,"line.honest.end",3,9)-go(f,"line.yes.start",-15,-8))
    return peek(f,at("line.where.end")+3)+peek(f,at("line.about.end")+2)+long
end

--- How far the lid has flown open on the floor. It bangs once and settles.
function b.sprung(f)
    local t = f-at("moment.land")
    if t<0 then return 0 end
    if t<5 then return 188*(t/5)^1.3 end
    return 188-13*exp(-(t-5)/3.2)*math.abs(sin((t-5)*.9))
end

--- Under his left arm with the name to us and the catch on top.
b.TUCK = columns(vec(0,0,-1),vec(1,0,0),vec(0,-1,0))

--- Where the lunch box is, how it is turned, how far open it is and whether it is latched.
function b.box(f)
    local set = b.set(f)
    if set=="drive" or set=="dash" then return end
    if set=="desk" then
        local lift,over = go(f,"moment.away",0,8),go(f,"moment.away",6,20)
        local o = b.BOX+vec(.39*over,.102*lift-.61*go(f,"moment.away",15,24),-.37*go(f,"moment.away",4,16))
        return o,rz(-10*over),b.lid(f),{}
    end
    if f<at("shot.mirror.start") then return b.BOX,identity(),b.lid(f),{} end
    local fall = f-at("moment.up")-3
    if on(f,"inside") then
        local up = math.max(0,(at("moment.land")-f)/30)
        return b.FELL+vec(0,3.2*up,0),identity(),b.sprung(f),{}
    end
    if f>=at("moment.land") then return b.FELL,identity(),188,{} end
    local p = d.body("K",math.min(f,at("moment.up")+3))
    local o = p.S+p.C*vec(.150,-.245,.035)
    if fall<=0 then return o,p.C*b.TUCK,0,{latched=true} end
    local t = fall/30
    return o+vec(.10*t,-4.905*t*t,.05*t),p.C*b.TUCK*rx(70*t)*rz(-90*t),0,{latched=true}
end

--- Which way the head of the desk lamp points. It is a table lamp until Marv turns it.
function b.lamp(f)
    local o = b.LAMP+prop.NECK
    local down,up = norm(vec(-.30,-.90,.22)),norm(b.KEITH-o)
    local swing = go(f,"shot.where.start",-7,10)
    local over = sin(pi*swing)*.12
    local way = norm(mix(down,up,swing)+vec(0,over,0))
    return o,facing(o,o+way),way
end

--- In front of his chest to read and write, or turned round for us.
function b.clip(f)
    if b.set(f)~="room" or f>=at("shot.mirror.start") then return end
    local p = d.body("G",f)
    local o,R = p.S+p.C*vec(.045,-.270,.300),p.C*ry(180)*rx(-52)*rz(3)
    if on(f,"page") then
        local turn = go(f,"shot.page.start",-10,3)
        local shown = vec(.260,1.250,.000)
        local lens = d.lens(f)
        return mix(o,shown,turn),slerp(R,facing(shown,lens),turn),turn
    end
    local tired = go(f,"line.yes.end",10,24)
    return o-vec(0,.055*tired,0),R*rx(-14*tired),0
end

--- The blue line on the answer sheet ends under the tip of the pen.
local function mark(u)
    return vec(-.100+.185*u,.0668+.0036*sin(44*u*1.9),.0012)
end

--- The point of Gus's pen and the way the pen leans, in the page's own axes.
function b.pen(f)
    local o,R,turned = b.clip(f)
    if not o then return end
    local tail = norm(vec(.45,-.50,.74))
    if on(f,"page") then return end
    if on(f,"writes") then
        local u = b.written(f)
        return o+R*mark(u),R*norm(vec(.54,.45,.90)),R
    end
    if f>=at("shot.honest.start") then tail = norm(vec(.45,-.62,.62)) end
    return o+R*vec(-.004,.085,.066),R*tail,R
end

--- How much of a line Gus has written. It is the first time his pen has moved.
function b.written(f)
    return clip((f-at("shot.writes.start"))/15)
end

--- The desk lamp's old friend, the pistol. At rest it sits in the holster with its grip up.
function b.holster(p) return hip(p,{-.198,-.030,.120}),p.R.root*rz(-6) end

--- Straight back over his right shoulder, lying on its side, at a door handle he can't see.
function b.over(p)
    local w = p.S+p.C*vec(-.219,.366,.163)
    local target = room.HANDLE+vec(.055,0,0)
    local x,R = norm(target-w)
    local sky = p.C*vec(.82,1,0)
    for i=1,5 do
        local z = norm(sky-x*dot(x,sky))
        R = columns(x,cross(z,x),z)
        x = norm(target-w-R*vec(0,b.MUZZLE[2]-b.GRIP[2],-b.GRIP[3]))
    end
    return w-R*b.GRIP,R
end

--- The pistol, its turn and whether it is in his hand.
function b.pistol(f)
    if b.set(f)~="room" then return end
    local p = d.body("M",f)
    local h,H = b.holster(p)
    local o0,R0 = h+H*vec(0,.022,-.114),H*rx(90)*ry(-90)
    local out = go(f,"moment.bang",-15,-2)
    local back = go(f,"moment.bang",7,23)
    if out<=0 or back>=1 then return o0,R0,false end
    local u = f<at("moment.bang") and out or 1-back
    local o1,R1 = b.over(p)
    local mid = p.S+p.C*vec(-.345,.020,.230)
    local x,z = norm(vec(-.10,.985,.10)),vec(0,0,1)
    z = norm(z-x*dot(x,z))
    local M = p.C*columns(x,cross(z,x),z)
    local o,R
    if u<.5 then
        local v = ease(u,0,.5)
        local front = norm(vec(-.51,.10,1))
        local side = norm(cross(front,vec(0,1,0)))
        local lift = p.C*columns(front,cross(side,front),side)
        R = v<.44 and slerp(R0,lift,v/.44) or slerp(lift,M,(v-.44)/.56)
        o = mix(o0+R0*b.GRIP,mid,v)+p.C*vec(-.055,0,.084)*sin(pi*v)-R*b.GRIP
    else
        local v = ease(u,.5,1)
        o,R = mix(mid-M*b.GRIP,o1,v)+p.C*vec(-.05,.03,0)*sin(pi*v),slerp(M,R1,v)
    end
    local since = f-at("moment.bang")
    if since>=0 and since<10 then o = o-R*vec(.030*exp(-.40*since),0,0) end
    return o,R,true
end

--- The brass handle. It is on the door until the shot, then it falls, bounces once and rolls under the table.
function b.handle(f)
    local h = room.HANDLE
    local rest = vec(room.DOOR+.034,h[2],h[3])
    local t = (f-at("moment.bang"))/30
    if t<0 then return rest,ry(90) end
    local fall,low = .46,.049
    local x = rest[1]+.10+.34*math.min(t,fall)
    if t<fall then return vec(x,rest[2]-4.905*t*t*(rest[2]-low)/(4.905*fall*fall),rest[3]),ry(90)*rz(200*t)*rx(140*t) end
    local s = t-fall
    local hop = s<.18 and .10*sin(pi*s/.18) or 0
    local roll = 1.62*(1-exp(-s/.62))
    return vec(x+roll,low+hop,rest[3]-.02*roll),ry(8)*rz(-deg(roll/low))
end

--- The way anyone holds up a page for somebody else, with the fingers behind it and the thumb in front.
local function holding(p,o,R,side,x,y)
    local s = side=="L" and 1 or -1
    local grip = d.touching(side,o+R*vec(s*x,y,-.012),p.C*vec(s*.5,-1,-.3),p.C*vec(-s*.25,.42,.95),p.C*vec(-s,0,-.2),"cup","fingers")
    grip.curl[3],grip.curl[4] = vec(27,32,19),vec(23,28,17)
    return grip
end

--- Pin the pen between the thumb and two fingers, with the nib free of the fingers.
local function nib(point,tail,R,guide)
    local grip=d.touching("R",point+tail*.037+R*vec(.002,-.003,.003),guide,R*vec(-.64,.42,-.55),R*vec(-.52,-.72,-.81),"pinch","pinch")
    grip.thumb,grip.oppose=vec(11,28,19),41
    return grip
end

--- Fingers on a pen. The tail is the way the pen leans away from the paper.
local function writing(p,side,point,tail,R)
    local s = side=="L" and 1 or -1
    if on(p.frame,"writes") then return nib(point,tail,R,p.C*vec(-1,-1,-.15)) end
    if on(p.frame,"walk","after","tonight") then return nib(point,tail,R,p.C*vec(-1,.12,.8)) end
    return d.touching(side,point+tail*.040,p.C*vec(s*1.0,-1,-.15),R*vec(.50*s,.55,-.67),R*vec(.62*s,-.62,-.05),"pinch","pinch")
end

local function tucked(p,s) return d.thigh(p,s,"rest",.17,.118,.25,.12) end

local function trigger(p,o,R,u)
    local guide = p.C*mix(vec(-.62,-1,-.1),vec(.38,-.62,1),u)
    return d.spec(o+R*b.GRIP,guide,R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

--- Both hands of whoever owns the lunch box. The right one lifts the lid by its front edge.
local function lidhand(p,f)
    local o,R,open = b.box(f)
    local box = prop.BOX
    local edge = o+R*(vec(0,box.h+.0015,box.d/2)+rx(open)*vec(-.082,.024,-box.d-.006))
    local tilt = rx(open*.7)
    return d.touching("R",edge,p.C*vec(-1,-1,-.25),tilt*vec(.58,-.36,.75),tilt*vec(.18,-.89,-.46),"pinch","pinch")
end

local function steady(p,f,s)
    local o,R = b.box(f)
    return d.touching(s>0 and "L" or "R",o+R*vec(s*(prop.BOX.w/2+.005),.050,-.022),p.C*vec(s*.86,-1,-.1),p.C*vec(-.25*s,-.20,.94),p.C*vec(-.95*s,-.10,-.24),"flat","fingers")
end

local arms = {M={},G={},K={}}

--- He is at home here. 1 hand lies on the table until there is a lamp to turn.
function arms.M.L(p,f)
    if on(f,"noon") then return b.lecture(p,f,"L") end
    if b.set(f)=="desk" then return b.takes(p,f,"L") end
    local rest = d.touching("L",vec(-.350,room.TOP+.010,-.020),p.C*vec(.75,-1,-.2),vec(.93,-.06,-.24),vec(.02,-1,.04),"loose","fingers")
    if f>=at("shot.mirror.start") then return tucked(p,1) end
    if on(f,"where") then
        local o,R = b.lamp(f)
        local grip = d.touching("L",o+R*vec(.033,.058,.018),p.C*vec(.8,-1,-.1),R*vec(.31,.52,.85),R*vec(-.46,-.72,.52),"flat","palm")
        return d.blend(grip,{go(f,"shot.where.start",12,26),rest,vec(-.115,.065,.025)})
    end
    return rest
end

function arms.M.R(p,f)
    if on(f,"noon") then return b.lecture(p,f,"R") end
    if b.set(f)=="desk" then return b.takes(p,f,"R") end
    local o,R,held = b.pistol(f)
    if held then
        local u = f<at("moment.bang") and go(f,"moment.bang",-11,-2) or 1-go(f,"moment.bang",7,20)
        return trigger(p,o,R,u)
    end
    local a = tucked(p,-1)
    if on(f,"tomorrow") then
        local open = go(f,"word.tomorrow.tomorrow",-9,0)-go(f,"line.tomorrow.end",6,20)
        a = d.blend(a,{open,d.spec(p.S+p.C*vec(-.250,-.265,.270),p.C*vec(-.6,-1,-.2),p.C*vec(-.30,.10,.95),p.C*vec(.22,.95,-.10),"loose"),p.C*vec(-.04,0,.05)})
    end
    return a
end

--- At the mob's desk he handles the box just as Keith did, until question 2 makes it unnecessary.
function b.takes(p,f,side)
    local s = side=="L" and 1 or -1
    local a = steady(p,f,s)
    if s==1 then
        local release = go(f,"moment.away",23,33)
        if release>0 then return d.blend(a,{release,tucked(p,1),vec(.05,0,.04)}) end
    end
    if side=="R" then
        a = d.blend(a,{go(f,"shot.desk.start",-6,0)-go(f,"shot.desk.start",20,30),lidhand(p,f),vec(0,.05,-.02)})
    end
    if side=="R" then
        local gone = go(f,"moment.away",10,20)
        if gone>0 then a = d.blend(a,{gone,d.touching("R",vec(-.189,night.DESK.top+.015,-.846),p.C*vec(-1,-1,-.2),vec(.30,-.10,.95),vec(0,-1,-.1),"loose","fingers"),vec(0,.05,0)}) end
    end
    return a
end

--- His index finger keeps his place in the account while his free hand rests on the green leather.
function b.lecture(p,f,side)
    if side=="L" then
        return d.touching(side,vec(.171,night.DESK.top+.015,-.846),p.C*vec(1,-1,-.2),vec(-.37,-.13,.92),vec(0,-1,-.1),"loose","fingers")
    end
    local t = f-at("shot.noon.start")
    local beat,turn = keys(t,{{0,.76,0},{7,1,.1},{12,.64,.3},{18,.7,.38},{23,.55,.5},{29,1,.7},{34,.84,.85},{40,.94,.91},{46,.51,1},{55,.8,.92}})
    local home = p.S+p.C*vec(-.254+.048*turn,-.164+.194*beat,.32+.036*turn)
    local raised = d.spec(home,p.C*vec(-1,-.94,-.2),p.C*vec(.06+.19*turn,.58+.37*beat,.46),p.C*vec(.96,-.16,.02),"point")
    local open = d.spec(home,p.C*vec(-1,-.94,-.2),p.C*vec(.44,.12,.89),p.C*vec(.32,.88,-.28),"loose")
    return d.blend(raised,{ease(t,32,46),open})
end

function arms.G.L(p,f)
    local o,R,turned = b.clip(f)
    if o then
        local under = d.touching("L",o+R*vec(-.060,-.064,-.034),p.C*vec(.9,-1,-.15),R*vec(.64,.77,-.15),R*vec(.05,.04,1),"flat","palm")
        if turned>0 then return d.blend(under,{turned,holding(p,o,R,"L",.118,-.095)}) end
        return under
    end
    if on(f,"book") then return d.touching("L",vec(.250,room.TOP+.008,-1.02),p.C*vec(1,-.7,-.3),vec(-.12,-.10,.98),vec(-.05,-1,-.08),"flat","palm") end
    return d.hang(p,1)
end

--- Where Gus holds the little red book, under the whiteboard with the same words.
function b.redbook(f)
    if not on(f,"book") then return end
    local up = go(f,"shot.book.start",-8,5)
    local o = vec(-.083,1.682-.22*(1-up),-.650)
    return o,facing(o,(d.lens(f)),3)
end

function arms.G.R(p,f)
    local o,R = b.redbook(f)
    if o then return d.spec(o+R*vec(-.060,-.088,-.080),p.C*vec(-1,-1,-.1),R*vec(.18,.95,.20),R*vec(.26,-.22,.94),"hold") end
    local tip,tail,P = b.pen(f)
    if tip then return writing(p,"R",tip,tail,P) end
    if on(f,"page") then
        local q,Q = b.clip(f)
        return holding(p,q,Q,"R",.118,-.095)
    end
    return d.hang(p,-1)
end

function arms.K.L(p,f)
    if f<at("shot.mirror.start") then return steady(p,f,1) end
    local up = go(f,"moment.up",0,8)
    local hold = d.spec(p.S+p.C*vec(.262,-.372,.040),p.C*vec(.75,-1,-.75),p.C*vec(-.10,-.28,.95),p.C*vec(-.72,.66,.05),"cup")
    return d.blend(hold,{up,b.raised(p,1,f),p.C*vec(.10,0,.12)})
end

function arms.K.R(p,f)
    if f<at("shot.mirror.start") then
        local a = steady(p,f,-1)
        local lift = go(f,"line.where.start",14,30)-go(f,"line.yes.start",-4,8)
        if lift>0 then a = d.blend(a,{lift,lidhand(p,f),vec(-.02,.05,-.03)}) end
        local wave = go(f,"word.copy.keith",-2,9)-go(f,"line.copy.end",2,14)
        if wave>0 then
            a = d.blend(a,{wave,d.spec(p.S+p.C*vec(-.250,.085,.150),p.C*vec(-.8,-1,-.1),p.C*vec(-.10+.10*sin(f*.55),1,.08),p.C*vec(.05,-.08,1),"flat"),p.C*vec(-.04,0,.06)})
        end
        return a
    end
    local a = d.hang(p,-1)
    local reach = go(f,"moment.bang",-24,-7)*(1-go(f,"moment.bang",4,16))
    if reach>0 then
        local flinch = pulse(f,at("moment.bang")+4,4)
        local wrist = b.HAND+vec(.03,-.005,-.085)+vec(.06,.05,-.10)*flinch
        a = d.blend(a,{reach,d.spec(wrist,p.C*vec(-.9,-1,-.2),vec(-.22,-.02+.4*flinch,1),vec(-.35,-.80,0),"offer"),p.C*vec(-.04,0,.08)})
    end
    return d.blend(a,{go(f,"moment.up",0,8),b.raised(p,-1,f),p.C*vec(-.08,0,.12)})
end

--- Hands up, palms out, no higher than they need to be.
function b.raised(p,s)
    local a = d.spec(p.S+p.C*vec(s*.325,.215,.100),p.C*vec(s*.9,-1,.05),p.C*vec(-s*.10,1,.05),p.C*vec(-s*.12,-.04,1),"flat")
    for i,v in ipairs{-7,-2,3,8} do a.spread[i] = v end
    return a
end
arms.R = arms.K

--- Gus watches the rear mirror. By the second cough his chin is falling onto the steering wheel.
function b.drive(f)
    local car = b.car(f)
    local look = go(f,"moment.glance",0,6)
    local day = on(f,"dawn")
    local nod = day and go(f,"shot.dawn.start",5,34) or 0
    local slump = day and .56+.44*nod or 0
    local voice = d.row("G",f)
    return d.ride(f,true,car.controls,car.pos,car.rot,{
        yaw=mix(-3,-9,look)+5*slump,pitch=mix(2,-4,look)+32*slump,roll=-16*slump,
        gazeX=mix(0,-16,look),gazeY=mix(-1,9,look)-17*slump,
        jaw=voice.jaw,fric=voice.fric,round=voice.round,wide=voice.wide,
        smile=-.18,brow=mix(.05,.54,look)-.52*slump,blink=slump+.86*pulse(f,at("shot.car.start")+38,2.2)})
end

--- The coupe with the shiver of its engine.
function b.car(f)
    if b.set(f)~="drive" then return end
    local run = b.running(f)
    local shake = on(f,"car") and pulse(f,at("moment.engine")+5,5) or pulse(f,at("moment.cough")+1,3)+pulse(f,at("moment.again")+1,3)
    local y = (.0022*run+.013*shake)*sin(f*2.6)
    return {pos=vec(0,y,-1.00),rot=ry((.05*run+.41*shake)*sin(f*2.1+.6)),controls={},glass=.62}
end

--- 1 while the engine turns over. It coughs twice and gives up.
function b.running(f)
    if on(f,"car") then return go(f,"moment.engine",0,6) end
    if on(f,"idle","desk","answer") then return 1 end
    if not on(f,"dawn") then return 0 end
    return (1-.65*pulse(f,at("moment.cough")+2,2.4))*(1-.80*pulse(f,at("moment.again")+2,2.8))*(1-go(f,"moment.dead",0,5))
end

--- The headlights dip while the starter turns, then come up.
function b.beams(f)
    if on(f,"car") then
        local t = f-at("moment.engine")
        if t<0 then return 0 end
        return t<3 and .28 or t<5 and .12 or mix(.45,1,ease(t,5,9))
    end
    if on(f,"idle") then return 1 end
    return on(f,"dawn") and .75*b.running(f) or 0
end

--- Seen from the drive, his first small point has become another and another by midday.
function b.shade(f)
    local listening = on(f,"car")
    local t = f-at("shot.idle.start")
    local beat = .5+.5*sin(t*.25)
    local settle = listening and 0 or ease(t,-10,17)
    local p = d.perform({x=0,y=0,z=0,seat=1,bx=mix(7,-9,settle),bz=mix(-2,3,settle),by=0,pitch=listening and 7 or -4+4*beat,yaw=8*sin(.105*t),roll=2*settle},f)
    local rest = d.spec(p.S+p.C*vec(.23,-.37,.32),p.C*vec(1,-1,-.1),p.C*vec(-.2,-.40,.9),p.C*vec(0,-1,0),"loose")
    local behind = d.spec(p.H+p.R.head*vec(.080,.005,-.095),p.C*vec(1,.35,-.1),p.C*vec(-.8,.35,-.40),p.C*vec(0,-.1,1),"loose")
    local left = d.blend(rest,{settle,behind,p.C*vec(.29,.12,.14)})
    local point = d.spec(p.S+p.C*vec(-.328-.035*beat,.07+.13*beat,.15),p.C*vec(-1,-1,-.2),p.C*vec(.46*beat-.34,1,.14),p.C*vec(1,0,.10),"point")
    local right = listening and d.thigh(p,-1) or point
    d.repose(p,{L=left,R=right})
    return p
end

--- The man who asks the questions. We only ever see his hands.
function b.boss(f)
    local p = d.perform({x=.02,y=.52,z=.17,seat=1,hips=180,by=180,yaw=180,bx=28},f)
    local sheet = night.SHEET
    local slide = go(f,"moment.slide",0,13)
    local lap = vec(-.050,night.DESK.top+.036,-.325+.215*slide)
    if on(f,"noon") then lap = vec(-.147,night.DESK.top+.026,-.364) end
    local left = d.touching("L",lap,vec(-1,.15,.5),vec(.50,-.03,-.86),vec(0,-1,0),"flat","palm")
    for i,v in ipairs{-9,-3,3,9} do left.spread[i] = v end
    local tip,tail = b.ticks(f)
    local right = nib(tip,tail,rx(-90),vec(1,.10,.55))
    d.repose(p,{L=left,R=right})
    return p,tip,tail,slide,sheet
end

--- The path of the tick in the page's own axes.
b.TICK = {vec(.036,.062,0),vec(.058,.036,0),vec(.114,.104,0)}

--- The interviewer's pen draws the tick, then rests beside it.
function b.ticks(f)
    if on(f,"noon") then
        return night.note(f-at("shot.noon.start")),norm(vec(.54,.90,-.52))
    end
    local s = night.SHEET
    local t = f-at("moment.tick")
    local p = b.TICK
    local q = t<=3 and mix(p[1],p[2],clip(t/3)) or mix(p[2],p[3],clip((t-3)/5))
    local lift = .022*(1-ease(t,-5,0))+.030*ease(t,9,15)
    local away = vec(.030,0,.035)*ease(t,9,17)
    return vec(s[1]+q[1],s[2]+.002+lift,s[3]-q[2])+away+vec(.02,0,.02)*(1-ease(t,-9,0)),norm(vec(.54,.90,-.52))
end

local tilts = {
    M={where={bx=9},about={bx=3},honest={bx=5},mirror={bx=5},answer={bx=-3},noon={bx=2}},
    G={copy={bx=2},writes={bx=3,pitch=3},book={bx=17,pitch=-13}}
}

--- Posture on top of the figure.
function b.base(k,f)
    if k=="K" then
        if f<at("shot.mirror.start") then
            local open = b.lid(f)
            return {bx=4+.30*open}
        end
        if on(f,"mirror") then
            local pivot = go(f,"moment.up",-4,11)
            return {by=37*pivot,yaw=53*pivot,pitch=-15*pivot}
        end
        return
    end
    if k=="M" and on(f,"desk") then
        local reach = go(f,"moment.away",3,16)-go(f,"moment.away",24,38)
        return {bx=5+.28*b.lid(f)+4*reach,bz=-12*reach}
    end
    for id,values in pairs(tilts[k] or {}) do
        if on(f,id) then return values end
    end
end

--- The last shot is seen over the scratching of a pen, with no more audible words.
function b.speaking(f)
    return keys(f-at("shot.noon.start"),{{0,.68},{2,.3},{4,.08},{7,.86},{10,.49},{13,.73},{16,.16},{18,.2},{21,.65},{24,.1},{28,.95},{32,.33},{35,.63},{39,.1},{42,.17},{45,.84},{48,.67},{51,.28},{54,.63},{58,.12}})
end

function b.pose(k,f)
    if k=="G" and b.set(f)=="drive" then return b.drive(f) end
    local p = d.crew(k,f)
    if arms[k] then
        local jaw
        if k=="M" and on(f,"noon") then jaw=b.speaking(f) end
        d.repose(p,{L=arms[k].L(p,f),R=arms[k].R(p,f)},nil,jaw)
    end
    return p
end

--- Keith's tie over Marv's own shirt, in the chest's axes.
local function tie(m,p)
    local function on_shirt(x,y,lift)
        local t = x+.015
        return p.S+p.C*vec(x,y,.1535-(1.70+.25*ease(y,-.05,-.005))*t*t-.30*math.max(0,y)+lift)
    end
    local rows = {{.022,.011},{-.012,.014},{-.080,.020},{-.150,.026},{-.220,.031},{-.262,.033},{-.296,.001}}
    for i=1,#rows-1 do
        local u,v = rows[i],rows[i+1]
        m:quad({on_shirt(-v[2],v[1],.009),on_shirt(0,v[1],.013),on_shirt(0,u[1],.013),on_shirt(-u[2],u[1],.009)},"6d3f22","cloth",{.4,.4},nil,2)
        m:quad({on_shirt(0,v[1],.013),on_shirt(v[2],v[1],.009),on_shirt(u[2],u[1],.009),on_shirt(0,u[1],.013)},"6d3f22","cloth",{.4,.4},nil,2)
    end
    for j=0,2 do
        local y = -.055-.068*j
        local w = .017+.004*j
        m:quad({on_shirt(-w,y-.022,.0145),on_shirt(w,y,.0145),on_shirt(w,y+.011,.0145),on_shirt(-w,y-.011,.0145)},"a8763f","cloth",{.4,.4},nil,2)
    end
    m:ball(on_shirt(0,.026,.012),{.018,.017,.013},"6d3f22","cloth",12,.6,2)
    m:at(p.S,p.C,function()
        m:tube({{-.010,.040,.118},{-.058,.066,.070},{-.082,.082,.005},{-.060,.094,-.050},{0,.098,-.074},{.060,.094,-.050},{.082,.082,.005},{.058,.066,.070},{.010,.040,.118}},{.007,.008,.008,.008,.008,.008,.008,.008,.007},"6d3f22","cloth",9,.6,2)
    end)
end

function b.details(k,m,p)
    local f = p.frame
    if k~="M" then
        if k=="G" and b.set(f)=="drive" then
            local car = b.car(f)
            m:belt(p,1,car.pos,car.rot)
        end
        return
    end
    m:earpiece(p)
    if b.set(f)=="room" then
        local h,H = b.holster(p)
        m:at(h,H,function() prop.holster(m) end)
    else tie(m,p) end
end

--- Dark blue pictures on the backs of 2 working hands. There isn't a letter in any of them.
local function tattoos(m,p,side,dot)
    local s = side=="L" and 1 or -1
    local fwd,palm = d.hand_axes(p,side)
    local across = cross(fwd,palm)*s
    local w = p.P["wrist."..side]
    local ink = "28405e"
    local o = w+fwd*.052-palm*.0168
    local function star(at,r,n,k)
        for i=0,n-1 do
            local a,q = 2*pi*i/n,pi/n
            local function ray(t,l) return at+(fwd*cos(t)+across*sin(t))*l end
            m:quad({at-palm*.0012,ray(a-q,r*k),ray(a,r),ray(a+q,r*k)},ink,"grain",{.1,.1},nil,-1)
            m:quad({at-palm*.0012,ray(a+q,r*k),ray(a,r),ray(a-q,r*k)},ink,"grain",{.1,.1},nil,-1)
        end
    end
    star(o,.021,dot and 4 or 8,.42)
    for i=2,5 do
        local a,c = d.drawn(p,side,p.P["finger"..i.."-1."..side]),d.drawn(p,side,p.P["finger"..i.."-2."..side])
        m:tube({mix(a,c,.62),mix(a,c,.78)},.0104,ink,"grain",12,.4,-1)
    end
end

local function interviewer(m,f)
    local p,tip,tail,slide,s = b.boss(f)
    if on(f,"noon") then
        night.notes(m,f-at("shot.noon.start"))
    else
        m:at(s,rx(-90),function() prop.page(m,"wholepage") end)
        local t = f-at("moment.tick")
        if t>0 then
            local k = b.TICK
            local q = t<=3 and mix(k[1],k[2],clip(t/3)) or mix(k[2],k[3],clip((t-3)/5))
            m:at(s+vec(0,.0012,0),rx(-90),function()
                m:tube(t<=3 and {k[1],q} or {k[1],k[2],q},.0042,"1f7a3a","grain",6,.3,-1)
            end)
        end
        m:at(vec(s[1],night.DESK.top+.014,s[3]+.076+.215*slide),ry(-2-3*slide),function() prop.ledger(m) end)
    end
    m:at(vec(-.150,night.DESK.top,-.560),ry(35),function() prop.grenade(m) end)
    for side,s in pairs{L=1,R=-1} do
        local el,w = p.P["lowerarm01."..side],p.P["wrist."..side]
        m:hands("K",p,side)
        m:tube({mix(el,w,-.10),mix(el,w,.5),mix(el,w,.86)},{.060,.054,.045},"1d1b24","twill",18,.6,night.SLEEVE)
        m:tube({mix(el,w,.82),mix(el,w,.95)},{.040,.0385},"e9e4d6","cloth",18,.6,night.SLEEVE)
        tattoos(m,p,side,side=="R")
    end
    m:at(tip,facing(tip,tip-tail),function() prop.pen(m,true) end)
end

--- The men who came to hear about it. Each has a place on the blind, a hat, a lean and a nod.
b.MOB = {{-.79,.158,"brim",-9},{-.435,-.065,"cap",-6},{.43,-.07,"fur",6},{.78,.182,"big",10}}

local function shadows(m,f)
    local p = b.shade(f)
    night.cast(m,0,-.006,nil,function() night.shadow(m,p) end)
    if on(f,"dawn") then
        for i,v in ipairs(b.MOB) do
            night.cast(m,v[1],v[2],1.50,function() night.listener(m,v[3],v[4],6*sin(f*.21+i*1.9)) end)
        end
    end
end

--- The rear mirror we need is not in the car, so here it is.
local function mirror(m,car)
    m:at(car.pos,car.rot,function()
        m:at({0,1.235,.300},rx(-8),function()
            m:ball({0,0,0},{.092,.030,.016},"2a2430","metal",18,.5,prop.TIN)
            m:tube({{0,.018,.004},{0,.060,.016}},.0055,"8b98a4","metal",8,.5,prop.TIN)
        end)
    end)
end

function b.moving(m,f)
    local set = b.set(f)
    if set=="dash" then return night.needle(m,f-at("shot.empty.start")) end
    if set=="drive" then
        mirror(m,b.car(f))
        return shadows(m,f)
    end
    local o,R,open,options = b.box(f)
    if o and o[2]>-.02 then m:at(o,R,function() prop.lunchbox(m,open,options) end) end
    if set=="desk" then return interviewer(m,f) end
    m:at(vec(b.MARV[1],0,b.MARV[2]),ry(90),function() room.chair(m) end)
    local c = b.CHAIR
    if f<at("shot.mirror.start") then m:at(vec(c[1],0,c[2]),identity(),function() room.chair(m) end)
    else m:at(vec(.66,0,-1.92),ry(-50),function() room.chair(m) end) end
    m:at(b.LAMP,function() prop.lampstand(m) end)
    local head,H = b.lamp(f)
    m:at(head,H,function() prop.lamphead(m) end)
    local h,Q = b.handle(f)
    m:at(h,Q,function() prop.handle(m) end)
    if f>=at("moment.bang") then
        room.shot(m)
        local t = (f-at("moment.bang"))/30
        if t<.18 then
            local o=room.HANDLE+vec(.04,0,0)
            for i=1,7 do
                local v=vec(.55+.22*(i%3),sin(2.65*i),cos(2.65*i)*.72)
                local r=o+v*(t+.065)-vec(0,4.9*t*t,0)
                m:tube({r,r+v*(.06-.27*t)},{.0042-.02*t,.0007},"ffda73","flat",5,.3,-1)
            end
        end
    end
    local q,P = b.clip(f)
    if q then
        m:at(q,P,function()
            prop.clipboard(m)
            if f>at("shot.writes.start") and b.written(f)>.02 then
                local line = {}
                local u = b.written(f)
                for i=0,math.ceil(44*u)-1 do line[i+1] = mark(i/44) end
                line[#line+1] = mark(u)
                if #line>1 then m:tube(line,.0013,"23407e","flat",5,.3,-1) end
            end
        end)
    end
    local tip,tail = b.pen(f)
    if tip then m:at(tip,facing(tip,tip-tail),function() prop.pen(m) end) end
    if on(f,"writes") then
        local p = b.pose("G",f)
        local el,w = p.P["lowerarm01.R"],p.P["wrist.R"]
        m:hands("G",p,"R")
        m:tube({mix(el,w,-.05),mix(el,w,.45),mix(el,w,.86)},{.062,.055,.046},"e6dfd0","cloth",18,.6,prop.PAPER,{2,3})
        m:tube({mix(el,w,.80),mix(el,w,.97)},{.047,.043},"f2ecdf","rib",18,.6,prop.PAPER,{6,1})
    end
    if f>=at("shot.mirror.start") then
        m:at(vec(.13,room.TOP+.012,.36),ry(76)*rx(-90),function() prop.clipboard(m) end)
        m:at(vec(-.10,room.TOP+.007,.62),ry(-38),function() prop.pen(m) end)
    end
    local g,G = b.pistol(f)
    if g then m:at(g,G,function() d.pistol("moment.bang",1.32)(m,f) end) end
    local k,K = b.redbook(f)
    if k then m:at(k,K,function() prop.book(m) end) end
    if on(f,"inside") then
        local t = f-at("moment.land")
        local up = t<0 and 0 or math.max(0,1-((t-4.5)/4.5)^2)
        local shook = t>9 and .004*exp(-(t-9)/2.5)*math.abs(sin((t-9)*1.6)) or 0
        m:at(b.FELL+vec(.076,.010+.17*up+shook+math.max(0,-t)*.1,-.006),ry(14+30*up)*rx(40*up),function() prop.sandwich(m) end)
    end
end

--- What the paint needs to know.
function b.values(f)
    local set = b.set(f)
    local o,_,way = b.lamp(f)
    local t = f-at("moment.bang")
    local place = set=="desk" and 1 or set=="drive" and (on(f,"dawn") and 3 or 2) or set=="dash" and 4 or 0
    local turned = go(f,"shot.where.start",2,11)
    local bright = f>=at("shot.mirror.start") and .16 or mix(.30,.50,turned)
    return {
        place=place, noon=on(f,"noon") and 1 or 0, beams=b.beams(f), glow=place==2 and 1 or place==3 and .25 or 0, beamAt={0,.699,.936},
        lampAt={o[1],o[2],o[3],place==0 and bright or 0}, lampWay={way[1],way[2],way[3],.86},
        flash=t>=0 and t<3 and ({1,.5,.15})[t+1] or 0
    }
end

return b
