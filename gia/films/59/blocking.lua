--- When everything happens, where the 2 men stand and which hand has what.
local d = require("house.drawing")
local prop = require("things")
local hall = require("hall")
local front = require("front")
local b = {}
local times = {}

--- Read a named moment once.
local function at(name)
    if not times[name] then times[name] = when(name) end
    return times[name]
end
b.at,front.at = at,at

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

--- Every shot in order. The cut is in scene.lua.
b.ORDER = {"probe","pair","why","clear","quit","hequit","ask","talk","rule","try","insult","key","cheat","slot","listen","aim","coin",
    "morning1","lower","morning2","good","thanks","become","goon","without","hear","wait","mom","wife","nine","type","ago","slide","vault","beat","next",
    "imhim","last","leaves","fling","returns"}

--- The name of the shot on this frame.
function b.shot(f)
    local id = b.ORDER[1]
    for _,name in ipairs(b.ORDER) do
        if at("shot."..name..".start")>f then break end
        id = name
    end
    return id
end

local function on(f,...)
    local id = b.shot(f)
    for _,name in ipairs{...} do if id==name then return true end end
    return false
end
b.on = on

local share = 1

--- Lay 1 or more moves over an arm and remember how much of the last one is in it.
local function blend(first,...)
    share = 0
    for _,row in ipairs{...} do share = math.max(share,row[1]) end
    return d.blend(first,...)
end

--- Build a rotation from the direction of its X axis and roughly where its Y axis should be.
local function frame(x,up)
    local a = norm(vec(x))
    local c = norm(cross(a,vec(up)))
    local y = cross(c,a)
    return mat{{a[1],y[1],c[1]},{a[2],y[2],c[2]},{a[3],y[3],c[3]}}
end
b.frame = frame

local function hip(p,v) return p.P.root+p.R.root*vec(v) end

------------------------------------------------------------------ where they are

--- Everybody's mark for each shot, as X, Z and heading. A seat height makes it a crouch or the bucket.
b.MARKS = {
    pair={M={-.17,.72,112},G={.50,1.70,8}},
    why={M={-.10,.78,38},G={.50,1.62,215}},
    slot={M={-.06,.80,158}},
    listen={M={.10,.98,176,.30},G={.45,1.04,186,.30}},
    aim={M={.12,.98,177},G={.72,1.86,212}},
    lower={M={.12,.98,177},G={.72,1.86,212}},
    good={M={-.60,1.10,150},G={.42,1.72,191}},
    thanks={M={.10,.76,42},G={.62,1.66,214}},
    become={M={.06,.86,46},G={.62,1.42,226}},
    hear={M={1.42,.00,345},G={.84,1.02,66}},
    wait={M={1.60,-.62,352},G={1.00,1.00,344,.40}},
    nine={G={1.00,1.00,236,.40}},
    type={M={-.20,.54,140}},
    slide={G={1.00,1.00,236,.40}},
    vault={M={-.86,1.36,184}},
    beat={M={-.20,.54,140},G={.60,1.40,222}},
    imhim={M={-.06,.70,60},G={.60,1.50,216}},
    morning={M={.293,1.00,186}},
    last={M={.293,1.00,186},G={-.13,2.14,175}},
    leaves={G={-1.42,.58,90}},
    returns={G={-.61,.58,90}}
}

--- The keypad's own camera. Both messages use exactly this lens.
b.LENS = {vec(.24,1.712,.100),vec(.205,1.665,1.0),44}

--- Our eye behind the slot while they listen.
b.PEEK = {vec(.27,.98,.07),vec(.27,1.175,1.0),62}

b.BUCKET = vec(1.00,0,1.00)

function b.sway(f)
    return .012*sin(f*.11)
end

--- The bullet drops off the keypad, hits the floor on its edge and lies down.
function b.coin(f)
    if not on(f,"coin") then return end
    local t = f-at("moment.land")
    local x = mix(.30,.36,ease(t,-6,16))
    if t<0 then return vec(x,.045*t*t*.9,.52),rx(40*t)*rz(70) end
    local hop = t<6 and .055*sin(pi*t/6) or t<10 and .016*sin(pi*(t-6)/4) or 0
    local lean = 62*exp(-.17*t)*(t<14 and 1 or 0.6)
    return vec(x,.001+hop+.018*abs(sin(lean*pi/180)),.52+.05*ease(t,0,12)),ry(46*t*exp(-.05*t))*rx(lean)
end

------------------------------------------------------------------ the flashlight

--- How high Marv has the flashlight. 1 is beside his ear.
function b.high(f)
    if on(f,"probe","aim","lower") then return 1 end
    if on(f,"pair") then return 1-.9*go(f,"line.me.start",0,14) end
    return 0
end

--- What the beam is on.
function b.spot(f)
    local pad = hall.PAD
    if on(f,"probe") then
        local t = at("line.hook.start")
        local x,y = keys(f-t,{{0,-.10,.16},{16,.06,.12},{33,.02,-.10},{41,.10,-.16},{50,.0,-.42},{60,.0,-.44},{70,.03,.06},{95,.04,.10}})
        return pad+vec(x,y,.09)
    end
    return pad+vec(0,.02,.09)
end

--- Lens, turn, middle of the fist and direction of the beam.
function b.torch(p,f)
    local high = b.high(f)
    local fist = p.S+p.C*mix(on(f,"hear") and vec(.205,-.43,.06) or vec(.225,-.30,.19),vec(.215,.035,.235),high)
    local low = p.C*vec(-.10,-.62,1)
    local way = norm(mix(norm(low),norm(b.spot(f)-fist),high))
    if on(f,"coin") then way = norm(vec(.35,0,.56)-fist) end
    return fist+way*.110,frame(way,vec(0,1,0)),fist,way,high
end

local function torch_arm(p,f)
    local _,_,fist,way,high = b.torch(p,f)
    local up = norm(vec(0,1,0)-way*way[2])
    local over = cross(way,up)
    local palm = norm(mix(p.C*vec(-1,.05,-.1),over,high))
    local fwd = norm(mix(p.C*vec(-.10,-.45,.9),up+p.C*vec(-.16,0,.14),high))
    return d.touching("L",fist-palm*.027,p.C*vec(.75,-1,-.25),fwd,palm,"hold","palm")
end

------------------------------------------------------------------ the pistol

function b.holster(p) return hip(p,{-.196,-.03,.135}),p.R.root*rz(-6) end

--- Straight at the keypad, close enough not to miss.
function b.aimed(p)
    local w = p.S+p.C*vec(-.115,-.015,.435)
    local to = hall.PAD+vec(.02,-.02,.09)
    local R = frame(to-(w+vec(0,.06,0)),vec(0,1,0))
    return w-R*vec(-.163,.055,.03),R
end

--- By his thigh with the muzzle at the floor.
function b.lowered(p)
    local w = p.S+p.C*vec(-.245,-.47,.10)
    local R = frame(p.C*vec(.02,-1,.16),p.C*vec(0,.16,1))
    return w-R*vec(-.163,.055,.03),R
end

--- Between them, muzzle down, the grip towards Gus.
function b.offered(p,f)
    local m,g = d.body("M",f),d.body("G",f)
    local mid = mix(m.S,g.S,.50)
    local o = vec(mid[1],1.375,mid[3])
    return o,frame(vec(0,-1,0),norm(vec(m.S[1]-g.S[1],0,m.S[3]-g.S[3])))
end

--- Tucked in Gus's belt.
function b.belted(p)
    local o = hip(p,{-.075,.130,.178})
    return o,p.R.root*rx(-8)*frame(vec(-.10,-1,0),vec(-1,0,0))
end

--- Where the pistol is and who has it.
function b.pistol(f)
    if on(f,"aim","lower","good","thanks","become") then
        if on(f,"aim") then
            local p = d.body("M",f)
            local lift = go(f,"moment.bang",-13,-4)
            local h,H = b.holster(p)
            local o0,R0 = h+H*vec(0,.022,-.114),H*rx(90)*ry(-90)
            local o1,R1 = b.aimed(p)
            local since = f-at("moment.bang")
            if since>=0 then
                local kick = exp(-.40*since)
                return o1-R1*vec(.030*kick,-.012*kick,0),R1*rz(7*kick),"M"
            end
            if lift>=1 then return o1,R1,"M" end
            return mix(o0,o1,lift)+p.C*vec(-.10,.03,-.02)*sin(pi*lift),slerp(R0,R1,lift),"M"
        end
        if on(f,"lower") then
            local p = d.body("M",f)
            local o1,R1 = b.aimed(p)
            local o2,R2 = b.lowered(p)
            local u = go(f,"line.put.end",0,11)
            return mix(o1,o2,u)+p.C*vec(-.09,0,.05)*sin(pi*u),slerp(R1,R2,u),"M"
        end
        if on(f,"become") then
            local o,R = b.offered(nil,f)
            local taken = go(f,"line.become.start",16,24)
            local home = go(f,"line.become.start",28,44)
            return o+d.body("G",f).C*vec(-.02,-.055,-.10)*home,R,home>0 and "G" or taken>0 and "both" or "M"
        end
        return b.lowered(d.body("M",f)),select(2,b.lowered(d.body("M",f))),"M"
    end
    if on(f,"goon","without","hear") then
        local g = d.body("G",f)
        local o,R = b.lowered(g)
        return o,R,"G"
    end
end

--- The trigger hand, for either man.
local function trigger(o,R,C)
    return d.spec(o+R*vec(-.163,.055,.03),C*vec(-.62,-1,-.1),R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

------------------------------------------------------------------ the key

--- The key's place, turn and holder. Nothing comes back while it is out of the story.
function b.key(f)
    if on(f,"key") then
        local g = d.body("G",f)
        local up = go(f,"line.insult.end",4,17)
        local pocket = hip(g,{-.205,-.02,.12})
        local show = g.S+g.C*vec(-.055,.045,.40)
        local u = ease(up,.12,1)
        return mix(pocket,show,u)+g.C*vec(-.05,0,.12)*sin(pi*u),slerp(frame(vec(0,-1,0),g.C*vec(1,0,0)),frame(vec(.04,1,.0),g.C*vec(-1,.0,.18)),u),"G",u
    end
    if on(f,"cheat") then
        local g,m = d.body("G",f),d.body("M",f)
        local out = g.S+g.C*vec(-.02,-.02,.47)
        local R = frame(vec(.0,1,.02),g.C*vec(-1,0,.1))
        local away = go(f,"moment.take",2,13)
        if away<=0 then return out,R,f>=at("moment.take") and "both" or "G",1 end
        local to = m.S+m.C*vec(-.28,-.16,.30)
        return mix(out,to,away)+vec(0,.03,0)*sin(pi*away),slerp(R,frame(m.C*vec(-.5,.5,.6),m.C*vec(.6,.4,.1)),away),"M",1
    end
    if on(f,"slot") then
        local mouth = hall.SLOT+prop.MOUTH
        local t = f-at("moment.drop")
        local near = mouth+vec(0,.030,.235)
        local flat = frame(vec(.02,-.16,-1),vec(1,0,0))
        if t<0 then
            local u = go(f,"moment.drop",-9,-1)
            return mix(near+vec(-.03,.10,.12),near,u),flat,"M",1
        end
        local u = ease(t,0,5)
        return near+vec(0,-.045*u,-.36*u*u),flat,t>4 and "gone" or "fall",1
    end
    if on(f,"slide") then
        local u = clip((f-at("moment.slide"))/16,0,1)
        if f<at("moment.slide") then return end
        local v = 1-(1-u)^2.2
        local stop = b.shoe(f)
        local q = mix(vec(-.72,.010,.10),stop,v)
        return q,ry(-30+340*(1-v))*rx(90),"floor",1
    end
    if on(f,"beat","imhim") then
        local g = d.body("G",f)
        return g.S+g.C*vec(-.10,-.13,.33),frame(vec(.05,1,0),g.C*vec(-1,0,.2)),"G",1
    end
    if on(f,"returns") then
        local g = d.body("G",f)
        local u = b.out(f)
        return g.S+g.C*mix(vec(-.21,-.44,.16),vec(-.07,.066,.415),u),frame(g.C*vec(-.04,.07,1),vec(0,1,0)),"G",1
    end
    if on(f,"last") then
        local g = d.body("G",f)
        local up = mix(.55,1,go(f,"word.rhyme.threw",-2,12))
        local low,high = vec(.012,1.18,1.72),vec(.054,1.655,1.72)
        return mix(low,high,up),frame(vec(-.03,1,0),vec(-1,0,.12)),"G",1
    end
end

--- How far he has it out. He doesn't look.
function b.out(f) return go(f,"moment.back",2,15) end

--- Where the key stops, against the toe of Gus's right shoe.
function b.shoe(f)
    return vec(.325,.010,.715)
end

--- A finger and thumb on the bow, from below.
local function pinch(side,o,R,guide,fwd,palm)
    return d.touching(side,o,guide,fwd,palm,"pinch","pinch")
end

------------------------------------------------------------------ what each hand does

local hands = {M={L={},R={}},G={L={},R={}}}

local function press(word)
    return hall.PAD+prop.button(word)
end

--- The 4 presses of a code. Each is down for half its time.
b.STEP = 8
function b.typing(f)
    local start,word
    if on(f,"type") then start,word = "moment.one","1234" elseif on(f,"next") then start,word = "moment.four","4321" else return end
    local t = f-at(start)
    local i = math.floor(t/b.STEP)
    return word,t,clip(i+1,0,4),i>=0 and i<4 and (t%b.STEP)<4 and word:sub(i+1,i+1) or nil
end

local function finger(p,f)
    local word,t = b.typing(f)
    local rows = {{-9,-.06,-.12,.20}}
    for i=1,4 do
        local q = prop.button(word:sub(i,i))
        local k = (i-1)*b.STEP
        rows[#rows+1] = {k-1.4,q[1],q[2]+.003,.022}
        rows[#rows+1] = {k,q[1],q[2],.002}
        rows[#rows+1] = {k+2,q[1],q[2],.002}
        rows[#rows+1] = {k+3.2,q[1]+.002,q[2]+.004,.026}
    end
    rows[#rows+1] = {4*b.STEP+8,-.08,-.18,.20}
    local x,y,z = keys(t,rows)
    local q = hall.PAD+vec(x,y,prop.PAD.d+.011+z)
    return d.touching("R",q,vec(-.30,-1,.30),vec(.20,.60,-.77),vec(.12,-.78,-.61),"point","index")
end

function hands.M.R.probe(p,f,a)
    local t = f-at("line.hook.start")
    local w = ease(t,26,38)-ease(t,58,72)
    local q = hall.PAD+vec(mix(-.10,.02,ease(t,34,52)),-.06,prop.PAD.d+.055)
    return blend(a,{w,d.touching("R",q,p.C*vec(-.7,-1,-.1),vec(.75,.22,-.62),vec(.1,-.9,-.42),"point","index"),p.C*vec(-.04,0,.06)})
end

function hands.M.R.cheat(p,f,a)
    local o,R = b.key(f)
    local q = o+R*vec(.105,0,0)
    local grab = d.touching("R",q,p.C*vec(-.8,-1,-.1),p.C*vec(.10,.42,1),p.C*vec(.85,-.1,.1),"pinch","pinch")
    return blend(a,{go(f,"moment.take",-11,0),grab,p.C*vec(-.10,.02,.05)})
end

function hands.M.R.slot(p,f,a)
    local o = b.key(f)
    local mouth = hall.SLOT+prop.MOUTH+vec(0,.030,.235)
    local out = go(f,"moment.drop",3,13)
    local q = f<at("moment.drop") and o or mouth
    q = q+vec(-.03,.07,.12)*out
    return d.touching("R",q+vec(0,.004,.004),vec(-.5,-.4,1),vec(.10,-.35,-1),vec(.72,-.62,.12),"pinch","pinch")
end

local function armed(p,f,a)
    local o,R,who = b.pistol(f)
    if who~="M" and who~="both" then return a end
    return trigger(o,R,p.C)
end
hands.M.R.aim,hands.M.R.lower,hands.M.R.good,hands.M.R.thanks = armed,armed,armed,armed

--- He offers the grip and keeps hold of the slide.
function hands.M.R.become(p,f,a)
    local o,R = b.offered(p,f)
    local hold = d.touching("R",o+R*vec(-.02,.106,0)+p.C*vec(-.026,0,-.004),p.C*vec(-.7,-1,-.2),p.C*vec(.12,.05,1),p.C*vec(1,-.05,.1),"hold","palm")
    return blend(a,{1-go(f,"line.become.start",23,38),hold,p.C*vec(-.05,0,-.05)})
end

--- An open hand, palm up. The grip lies along it and the muzzle hangs off the end towards the floor.
local function laid(p,o,R,low,shape)
    local q = o+R*vec(-.019+low,.012,0)
    return d.touching("R",q,p.C*vec(-.62,-1,-.10),p.C*vec(.42,.10,1),vec(0,1,0)+p.C*vec(.10,0,-.10),shape,"palm")
end

function hands.G.R.become(p,f,a)
    local o,R = b.pistol(f)
    return blend(a,{go(f,"line.become.start",-8,8),laid(p,o,R,.055,"rest"),p.C*vec(-.06,0,.06)},{go(f,"line.become.start",14,22),laid(p,o,R,0,"hold")})
end

function hands.G.R.hear(p,f,a)
    local o,R = b.pistol(f)
    return trigger(o,R,p.C)
end
hands.G.R.goon,hands.G.R.without = hands.G.R.hear,hands.G.R.hear

--- He has the inside knob and pulls the door shut in front of him.
function hands.M.R.hear(p,f,a)
    local open = b.closet(f)
    local q = hall.knob(open)
    local way = norm(q-(p.S+p.C*vec(-.17,-.05,0)))
    return d.touching("R",q,p.C*vec(-.8,-1,-.3),way+vec(0,.25,0),p.C*vec(.55,-.80,.10),"hold","fingers")
end

--- The wave is polite, small and over before he has thought about it.
function b.wave(p,f)
    local up = go(f,"line.hi.start",12,22)-go(f,"line.good.start",8,24)
    local t = f-at("line.hi.start")
    return up,24*sin((t-14)*.62)*ease(t,16,24)
end

local function wave(p,f,a)
    local up,tilt = b.wave(p,f)
    local w = p.S+p.C*vec(-.300,.055,.215)
    local turn = p.C*rz(tilt)
    return blend(a,{up,d.spec(w+p.C*vec(-.0011*tilt,0,0),p.C*vec(-.75,-1,-.15),turn*vec(0,1,.08),turn*vec(.05,-.08,1),"flat"),p.C*vec(-.04,0,.08)})
end
hands.G.R.good = wave

function hands.G.R.key(p,f,a)
    local o,R,_,u = b.key(f)
    local hold = pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.62,-1,-.15),p.C*vec(.28,.90,.34),p.C*vec(.90,-.22,-.30))
    return blend(a,{go(f,"line.insult.end",-3,6),hold,p.C*vec(-.05,0,.04)})
end

function hands.G.R.cheat(p,f,a)
    local g = p
    local o,R = p.S+p.C*vec(-.02,-.02,.47),frame(vec(.0,1,.02),p.C*vec(-1,0,.1))
    local hold = pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.62,-1,-.15),p.C*vec(.24,.62,.75),p.C*vec(.90,-.22,-.30))
    local open = pinch("R",o+R*vec(-.012,0,0)+p.C*vec(-.02,-.035,-.03),R,p.C*vec(-.62,-1,-.15),p.C*vec(.24,.62,.75),p.C*vec(.90,-.22,-.30))
    return blend(hold,{go(f,"moment.take",2,9),open})
end

local function keyhand(p,f,a)
    local o,R = b.key(f)
    return pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.70,-1,-.05),p.C*vec(.22,.92,.30),p.C*vec(.88,-.18,-.42))
end
hands.G.R.beat,hands.G.R.imhim,hands.G.R.last = keyhand,keyhand,keyhand

--- At the curb he offers it bow first in his fingers and shaft first to the street.
function hands.G.R.returns(p,f,a)
    local o,R = b.key(f)
    if not o then return a end
    return pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.65,-1,-.10),p.C*vec(.12,mix(-.8,.18,b.out(f)),1),p.C*vec(.92,-.32,-.10))
end

--- He knocks on the photo in passing.
function hands.M.R.wife(p,f,a)
    local q = hall.BOARD+prop.WIFE+vec(.035,-.030,.004)
    local t = f-at("moment.tap")
    local w = ease(t,-11,-1)-ease(t,5,16)
    local tap = .035*(1-pulse(f,at("moment.tap"),2.2)-pulse(f,at("moment.tap")+4,2.2))
    return blend(a,{w,d.touching("R",q+vec(0,0,math.max(0,tap)),p.C*vec(-.5,-1,-.3),vec(-.42,.62,-.66),vec(-.30,-.72,-.55),"two","two"),p.C*vec(-.04,.04,.04)})
end
hands.M.R.mom = hands.M.R.wife

function hands.M.R.type(p,f) return finger(p,f) end
hands.M.R.next = hands.M.R.type

--- No thank you. A flat hand to the bottle, as he would to a waiter.
function hands.M.R.vault(p,f,a)
    local up = go(f,"line.imgood.start",-7,5)-go(f,"line.imgood.end",-4,8)
    return blend(a,{up,d.spec(p.S+p.C*vec(-.165,-.115,.30),p.C*vec(-.75,-1,-.1),p.C*vec(.10,1,.12),p.C*vec(.06,-.10,1),"flat"),p.C*vec(-.05,0,.05)})
end

--- His other hand pushes the door by its edge as far as his arm goes.
function hands.M.L.vault(p,f,a)
    local q = hall.leaf(b.vault(f),{1.22,1.30,.112})
    local out = hall.leaf(b.vault(f),{0,0,1})-hall.leaf(b.vault(f),{0,0,0})
    local w = go(f,"line.imgood.end",-13,-3)-go(f,"line.imgood.end",4,9)
    return blend(a,{w,d.touching("L",q,p.C*vec(.9,-1,-.2),norm(vec(0,.85,0)-.5*out+p.C*vec(0,0,.35)),-out,"flat","palm"),p.C*vec(.05,0,.02)})
end

--- 2 taps on the temple. That is where he was thinking.
function hands.M.R.clear(p,f,a)
    local w = go(f,"word.clear.thinking",-9,1)
    local tap = pulse(f,at("word.clear.thinking")+7,2.4)+pulse(f,at("word.clear.thinking")+14,2.4)
    local q = p.H+p.R.head*vec(-.083-.020*tap,.052,.040)
    return blend(a,{w,d.touching("R",q,p.C*vec(-1,-.75,.05),p.C*vec(.74,.64,-.18),p.C*vec(.50,-.62,.46),"point","index"),p.C*vec(-.09,0,.08)})
end

--- His hand on his heart. He never quit anything.
function hands.M.R.hequit(p,f,a)
    local w = go(f,"line.hequit.end",-19,-9)
    return blend(a,{w,d.touching("R",p.S+p.C*vec(.035,-.150,.150),p.C*vec(-.85,-1,0),p.C*vec(.86,.46,-.16),p.C*vec(-.10,-.12,-1),"flat","palm"),p.C*vec(-.03,0,.07)})
end

--- An open hand. The man is a closed book.
function hands.M.R.talk(p,f,a)
    local w = go(f,"line.talk.start",-3,8)-go(f,"line.talk.start",18,30)
    return blend(a,{w,d.spec(p.S+p.C*vec(-.215,-.175,.215),p.C*vec(-.50,-1,-.20),p.C*vec(-.28,.45,.85),p.C*vec(.16,.89,-.42),"rest"),p.C*vec(-.05,0,.05)})
end

--- 1 finger, held up once.
function hands.M.R.insult(p,f,a)
    local w = go(f,"line.insult.start",-4,6)
    local wag = 9*sin((f-at("line.insult.start")-6)*.55)*ease(f-at("line.insult.start"),6,10)*(1-go(f,"line.insult.end",-10,-3))
    local turn = p.C*rz(wag)
    return blend(a,{w,d.spec(p.S+p.C*vec(-.215,.010,.175),p.C*vec(-.45,-1,-.05),turn*vec(.02,1,.06),turn*vec(.20,-.06,1),"point"),p.C*vec(-.05,0,.07)})
end

--- Gus's coat has been over his left arm since he said he was going home.
local function coat_arm(p,f)
    return d.spec(p.S+p.C*vec(.120,-.290,.235),p.C*vec(.62,-1,-.55),p.C*vec(-.45,.06,1),p.C*vec(-.55,.75,-.10),"hold")
end

local function lap(p)
    return d.thigh(p,-1)
end
hands.G.R.wait,hands.G.R.mom,hands.G.R.wife,hands.G.R.nine,hands.G.R.ago = lap,lap,lap,lap,lap

------------------------------------------------------------------ doors, clocks and screens

--- The closet door, in degrees.
function b.closet(f)
    if on(f,"hear") then return 46*(1-go(f,"moment.shut",-24,0)) end
    if on(f,"wait") then return 74*go(f,"moment.out",0,9) end
    if on(f,"mom","wife","nine","ago") then return 80 end
    return 0
end

--- The vault door and its wheel, in degrees.
function b.vault(f)
    if on(f,"ago") then
        local u = go(f,"moment.bolt",6,34)
        return 80*u,-150*go(f,"moment.bolt",-6,8)
    end
    if on(f,"slide") then return 80,-150 end
    if on(f,"vault") then return 80*(1-go(f,"line.imgood.end",-2,14)),-150 end
    return 0,0
end

function b.clock(f)
    if f<at("shot.wait.start") then return "eleven" end
    return f<at("shot.next.start") and "one" or "onefour"
end

--- What the little screen shows, with the button that is down and the 2 small lights.
function b.screen(f)
    if during(f,"moment.lit","line.thanks.end+3") then
        return {screen="tiny"..b.mouth(f),red=false,green=false}
    end
    local word,t,count,down = b.typing(f)
    if word=="1234" then
        if t>=4*b.STEP-3 then return {screen=t>=4*b.STEP+2 and "open" or "right",green=true} end
        return {screen=count>0 and "good"..count or "shut",lit=down}
    elseif word=="4321" then
        if t>=4*b.STEP+3 then return {screen="shut",red=true} end
        return {screen=count>0 and "next"..count or "blank",lit=down}
    end
    if on(f,"slide","vault") then return {screen="open",green=true} end
    if f>=at("shot.imhim.start") then return {screen="blank",red=on(f,"last")} end
    return {screen="shut"}
end

--- Which of the small photos matches the open mouth.
function b.mouth(f)
    local open = 0
    if during(f,"line.put.start","line.put.end") or during(f,"line.hi.start","line.hi.end") or during(f,"line.thanks.start","line.thanks.end") then
        open = d.row("M",f).jaw or 0
    end
    return open>.42 and 3 or open>.14 and 2 or 1
end

------------------------------------------------------------------ bodies

--- Marv at the wheel. His left hand takes the glasses off and lets go of them outside.
function b.drive(f)
    local car = front.car(f)
    local reverse = go(f,"moment.back",-11,-2)-go(f,"moment.back",front.BACK-2,front.BACK+8)
    local p = d.ride(f,true,car.controls,car.pos,car.rot,{yaw=-40*reverse,pitch=0,smile=0,brow=.05})
    local arm = go(f,"moment.fling",-15,-7)-go(f,"moment.fling",7,17)
    p.miss = {}
    if arm>0 then
        local t = f-at("moment.fling")
        local q,Q = front.glasses(p,math.min(f,at("moment.fling")))
        local temple = q+Q*vec(.088,.002,.055)
        local after = front.out(f,{.94,1.13,.12})
        local u = ease(t,0,6)
        local R = car.rot
        local hold = d.touching("L",mix(temple,after,u),R*vec(.7,-1,-.35),R*norm(mix(vec(-.25,.75,.60),vec(.50,.80,.30),ease(t,-6,0))),R*norm(mix(vec(-.90,-.10,-.40),vec(.80,-.50,.10),ease(t,-6,0))),t<0 and "pinch" or "loose",t<0 and "pinch" or "palm")
        local reach = blend(d.settled(p,"L"),{arm,hold,R*vec(.06,.02,.08)})
        d.repose(p,{L=reach})
        if share>.98 then p.miss.L = length(p.P["wrist.L"]-vec(reach.wrist)) end
    end
    return p
end

--- Leans and small steps added to the standing marks.
function b.base(k,f)
    if k=="M" then
        if on(f,"probe") then
            local t = f-at("line.hook.start")
            local up = ease(t,60,80)
            return {bx=13*(1-up)+2*up,x=.05*(1-up),z=-.03*(1-up)}
        elseif on(f,"pair") then return {bx=3}
        elseif on(f,"slot") then return {bx=24,z=-.05}
        elseif on(f,"aim","lower") then return {bx=2}
        elseif on(f,"morning1","morning2","last") then return {bx=9,z=-.03} end
    else
        if on(f,"nine") then return {bx=6,pitch=-11} end
        if on(f,"ago") then return {bx=8,pitch=-5} end
        if on(f,"wait","mom","wife") then return {bx=9,pitch=2} end
        if on(f,"last") then return {bx=1} end
        if on(f,"leaves","returns") then return {bx=3} end
    end
end

--- How far a wrist folds, in degrees, with the lines of the forearm and the hand.
function b.fold(p,side)
    local fore = norm(p.P["wrist."..side]-p.P["lowerarm01."..side])
    local hand = norm(p.P["finger3-1."..side]-p.P["wrist."..side])
    return deg(acos(clip(dot(fore,hand),-1,1))),fore,hand
end

local function spin(v,axis,angle)
    local c,s = cos(angle*pi/180),sin(angle*pi/180)
    return v*c+cross(axis,v)*s+axis*(dot(axis,v)*(1-c))
end

--- A hand on its way somewhere follows its forearm. A hand that has hold of something keeps its place.
local function follow(p,arms,held)
    local late = {}
    for side,a in pairs(arms) do
        local fold,fore,hand = b.fold(p,side)
        local most = 58+70*ease(held[side],.80,.98)
        if fold>most then
            local axis = norm(cross(hand,fore))
            a.fwd,a.palm = spin(a.fwd,axis,fold-most),spin(a.palm,axis,fold-most)
            late[side] = a
        end
    end
    if next(late) then d.repose(p,late) end
end

function b.pose(k,f)
    local shot = d.shot(f)
    if k=="M" and shot.set=="street" then return b.drive(f) end
    local p = d.crew(k,f)
    local arms,held = {},{}
    for _,side in ipairs{"L","R"} do
        local free = d.settled(p,side)
        share = 0
        if k=="G" and side=="L" then free,share = coat_arm(p,f),1 end
        if k=="M" and side=="L" and f<at("shot.wait.start") and not on(f,"morning1","morning2") then free,share = torch_arm(p,f),1 end
        local play = hands[k][side][shot.id]
        if play then share = 1 end
        arms[side] = play and play(p,f,free) or free
        held[side] = share
    end
    d.repose(p,arms)
    follow(p,arms,held)
    p.miss = {}
    for side,a in pairs(arms) do
        if held[side]>.98 then p.miss[side] = length(p.P["wrist."..side]-vec(a.wrist)) end
    end
    return p
end

return b
