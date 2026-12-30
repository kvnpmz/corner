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
b.ORDER = {"probe","pair","help","inside","lotion","who","message","play","morning","contents","aim","coin","put","lower","good","thanks","ask","clarity","andthen","only","try","genius","give","goon","without","shut","wait","out","type","ago","knew","unlock","slide","open","bottle","vault","again","last","leaves","fling","returns"}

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

--- Everybody's mark for each shot, as X, Z and heading. A seat height makes it a crouch or the bucket.
b.MARKS = {
    pair={M={-.17,.72,112},G={.50,1.70,8}},
    face={M={-.10,.78,38},G={.50,1.62,215}},
    aim={M={.12,.98,177},G={.72,1.86,212}},
    lower={M={.12,.98,177},G={.72,1.86,212}},
    good={M={-.60,1.10,150},G={.42,1.72,191}},
    thanks={M={.10,.76,42},G={.62,1.66,214}},
    give={M={.06,.86,46},G={.62,1.42,226}},
    shut={M={1.42,-.06,345},G={.84,1.02,66}},
    wait={M={1.60,-.62,352},G={1.00,1.00,344,.40}},
    seat={G={1.00,1.00,236,.40}},
    type={M={-.20,.54,140}},
    slide={G={1.00,1.00,236,.40}},
    vault={M={-.86,1.36,184}},
    again={M={-.86,1.36,184},G={.60,1.40,222}},
    last={M={-.25,.83,42},G={.60,1.50,216}},
    morning={M={.293,1.00,186}},
    leaves={G={-1.42,.58,90}},
    returns={G={-.61,.58,90}}
}

--- The morning recording, then the same lock and bottle as the bolt releases.
b.LENS = {vec(.24,1.712,.100),vec(.358,1.69,1.0),50}
b.PROOF = {vec(-.855,1.265,-3.20),vec(-.855,1.26,.40),14.4}
b.BOTTLE = hall.SHELF+vec(0,.088,.02)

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

--- How high Marv has the flashlight. 1 is beside his ear.
function b.high(f)
    if on(f,"probe","aim","lower") then return 1 end
    if on(f,"pair") then return 1-.9*go(f,"line.congrats.start",0,14) end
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
    local fist = p.S+p.C*mix(on(f,"shut") and vec(.205,-.43,.06) or vec(.225,-.30,.19),vec(.215,.035,.235),high)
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
    if on(f,"aim","lower","good","thanks","ask","clarity","andthen","only","try","genius","give") then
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
        if on(f,"give") then
            local o,R = b.offered(nil,f)
            local taken = go(f,"moment.give",16,24)
            local home = go(f,"moment.give",28,44)
            return o+d.body("G",f).C*vec(-.02,-.055,-.10)*home,R,home>0 and "G" or taken>0 and "both" or "M"
        end
        return b.lowered(d.body("M",f)),select(2,b.lowered(d.body("M",f))),"M"
    end
    if on(f,"goon","without","shut") then
        local g = d.body("G",f)
        local o,R = b.lowered(g)
        return o,R,"G"
    end
end

--- The trigger hand, for either man.
local function trigger(o,R,C)
    return d.spec(o+R*vec(-.163,.055,.03),C*vec(-.62,-1,-.1),R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

--- A small retracting pin on the inside of the door holds the spare by its bow.
function b.pin(f)
    return 1-go(f,"moment.drop",-4,1)
end

local function hanging()
    return hall.HINGE+hall.CATCH-vec(0,.021,0),frame({0,-1,0},{1,0,0})
end

--- Follow one key from the recording to the pin, then the tile, Gus's hand and the curb.
function b.key(f)
    if on(f,"morning") then
        local m = d.body("M",f)
        local high = go(f,"line.spare.start",-10,9)
        return m.S+m.C*vec(-.111,.034+.079*high,.290),frame({.01,1,.01},{1,0,.12}),"Marv"
    end
    if on(f,"contents") or during(f,"shot.aim.start","moment.drop") then
        local o,R = hanging()
        return o,R,"pin"
    end
    if on(f,"unlock","slide") then
        local t = f-at("moment.drop")
        local start,Q = hanging()
        local tile = vec(-.745,.033,-.12)
        local flat = ry(48)*rx(90)
        if t<16 then
            local u = ease(t,10,16)
            return mix(start,tile,(t/16)^2),slerp(Q,flat,u),"fall"
        end
        local u = clip((t-16)/21,0,1)
        local v = 1-(1-u)^1.75
        local q = mix(tile,b.shoe(f),v)+vec(0,.026*sin(pi*clip(u*5,0,1)),.28*sin(pi*v))
        return q,ry(48+282*v)*rx(90),"floor"
    end
    if on(f,"open","bottle","vault") then return b.shoe(f),ry(-30)*rx(90),"floor" end
    if on(f,"again","last") then
        local g = d.body("G",f)
        local lift = go(f,"shot.again.start",-5,12)
        return g.S+g.C*mix(vec(-.18,-.21,.26),vec(-.147,-.012,.339),lift),frame(vec(.04,1,0),g.C*vec(-1,0,.18)),"Gus"
    end
    if on(f,"returns","leaves","fling") then
        local g = d.body("G",f)
        local u = b.out(f)
        return g.S+g.C*mix(vec(-.21,-.44,.16),vec(-.07,.066,.415),u),frame(g.C*vec(-.04,.07,1),vec(0,1,0)),"Gus"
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

local hands = {M={L={},R={}},G={L={},R={}}}

--- Use the spacing of the spoken digits to place each press.
b.TAPS = {0,13,24,35}
function b.typing(f)
    if not on(f,"type") then return end
    local t = f-at("moment.one")
    local count,down = 0,nil
    for i,k in ipairs(b.TAPS) do
        if t>=k then count=i end
        if t>=k and t<k+4 then down=tostring(i) end
    end
    return "1234",t,count,down
end

local function finger(p,f)
    local word,t = b.typing(f)
    local rows = {{-9,-.06,-.12,.20}}
    for i=1,4 do
        local q = prop.button(word:sub(i,i))
        local k = b.TAPS[i]
        rows[#rows+1] = {k-1.4,q[1],q[2]+.003,.022}
        rows[#rows+1] = {k,q[1],q[2],.002}
        rows[#rows+1] = {k+2,q[1],q[2],.002}
        rows[#rows+1] = {k+3.2,q[1]+.002,q[2]+.004,.026}
    end
    rows[#rows+1] = {b.TAPS[4]+11,-.08,-.18,.20}
    local x,y,z = keys(t,rows)
    local q = hall.PAD+vec(x,y,prop.PAD.d+.011+z)
    return d.touching("R",q,vec(-.30,-1,.30),vec(.20,.60,-.77),vec(.12,-.78,-.61),"point","index")
end

function hands.M.R.probe(p,f,a)
    local t = f-at("line.hook.start")
    local w = ease(t,13,23)-ease(t,31,43)
    local q = hall.PAD+vec(mix(-.10,.02,ease(t,34,52)),-.06,prop.PAD.d+.055)
    return blend(a,{w,d.touching("R",q,p.C*vec(-.7,-1,-.1),vec(.75,.22,-.62),vec(.1,-.9,-.42),"point","index"),p.C*vec(-.04,0,.06)})
end

function hands.M.R.morning(p,f)
    local o,R = b.key(f)
    return pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.68,-1,-.10),p.C*vec(.28,.90,.34),p.C*vec(.90,-.22,-.30))
end

local function armed(p,f,a)
    local o,R,who = b.pistol(f)
    if who~="M" and who~="both" then return a end
    return trigger(o,R,p.C)
end
for _,id in ipairs{"aim","lower","good","thanks","ask","clarity","andthen","only","try","genius"} do hands.M.R[id] = armed end

--- He offers the grip and keeps hold of the slide.
function hands.M.R.give(p,f,a)
    local o,R = b.offered(p,f)
    local hold = d.touching("R",o+R*vec(-.02,.106,0)+p.C*vec(-.026,0,-.004),p.C*vec(-.7,-1,-.2),p.C*vec(.12,.05,1),p.C*vec(1,-.05,.1),"hold","palm")
    return blend(a,{1-go(f,"moment.give",23,38),hold,p.C*vec(-.05,0,-.05)})
end

--- An open hand, palm up. The grip lies along it and the muzzle hangs off the end towards the floor.
local function laid(p,o,R,low,shape)
    local q = o+R*vec(-.019+low,.012,0)
    return d.touching("R",q,p.C*vec(-.62,-1,-.10),p.C*vec(.42,.10,1),vec(0,1,0)+p.C*vec(.10,0,-.10),shape,"palm")
end

function hands.G.R.give(p,f,a)
    local o,R = b.pistol(f)
    return blend(a,{go(f,"moment.give",-8,8),laid(p,o,R,.055,"rest"),p.C*vec(-.06,0,.06)},{go(f,"moment.give",14,22),laid(p,o,R,0,"hold")})
end

function hands.G.R.shut(p,f,a)
    local o,R = b.pistol(f)
    return trigger(o,R,p.C)
end
hands.G.R.goon,hands.G.R.without = hands.G.R.shut,hands.G.R.shut

--- He has the inside knob and pulls the door shut in front of him.
function hands.M.R.shut(p,f,a)
    local open = b.closet(f)
    local q = hall.knob(open)
    local way = norm(q-(p.S+p.C*vec(-.17,-.05,0)))
    return d.touching("R",q,p.C*vec(-.8,-1,-.3),way+vec(0,.25,0),p.C*vec(.55,-.80,.10),"hold","fingers")
end

local function keyhand(p,f,a)
    local o,R = b.key(f)
    return pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.70,-1,-.05),p.C*vec(.22,.92,.30),p.C*vec(.88,-.18,-.42))
end
hands.G.R.again,hands.G.R.last = keyhand,keyhand

--- At the curb he offers it bow first in his fingers and shaft first to the street.
function hands.G.R.returns(p,f,a)
    local o,R = b.key(f)
    if not o then return a end
    return pinch("R",o+R*vec(-.012,0,0),R,p.C*vec(-.65,-1,-.10),p.C*vec(.12,mix(-.8,.18,b.out(f)),1),p.C*vec(.92,-.32,-.10))
end

hands.G.R.leaves = hands.G.R.returns

function hands.M.R.type(p,f) return finger(p,f) end

--- No thank you. A flat hand to the bottle, as he would to a waiter.
function hands.M.R.vault(p,f,a)
    local up = go(f,"line.refuse.start",-3,9)-go(f,"line.refuse.end",-16,-4)
    return blend(a,{up,d.spec(p.S+p.C*vec(-.165,-.115,.30),p.C*vec(-.75,-1,-.1),p.C*vec(.10,1,.12),p.C*vec(.06,-.10,1),"flat"),p.C*vec(-.05,0,.05)})
end

--- His other hand pushes the door by its edge as far as his arm goes.
function hands.M.L.vault(p,f,a)
    local q = hall.leaf(b.vault(f),{1.22,1.30,.112})
    local out = hall.leaf(b.vault(f),{0,0,1})-hall.leaf(b.vault(f),{0,0,0})
    local w = go(f,"line.refuse.end",-13,-3)-go(f,"line.refuse.end",4,9)
    return blend(a,{w,d.touching("L",q,p.C*vec(.9,-1,-.2),norm(vec(0,.85,0)-.5*out+p.C*vec(0,0,.35)),-out,"flat","palm"),p.C*vec(.05,0,.02)})
end

--- He accepts responsibility without a hint of regret.
function hands.M.R.message(p,f,a)
    local w = go(f,"line.message.start",-4,7)-go(f,"word.message.myself",3,16)
    return blend(a,{w,d.touching("R",p.S+p.C*vec(.035,-.150,.150),p.C*vec(-.85,-1,0),p.C*vec(.86,.46,-.16),p.C*vec(-.10,-.12,-1),"flat","palm"),p.C*vec(-.03,0,.07)})
end

--- One finger on the word only. The pistol stays low in his other hand.
function hands.M.L.only(p,f,a)
    local w = go(f,"line.only.start",-4,7)-go(f,"line.only.end",-13,-2)
    return blend(a,{w,d.spec(p.S+p.C*vec(.154,.010,.205),p.C*vec(.45,-1,-.05),p.C*vec(-.02,1,.06),p.C*vec(-.20,-.06,1),"point"),p.C*vec(.05,0,.07)})
end

--- A small open palm towards the door on the way to the rhyme.
function hands.M.R.last(p,f,a)
    local w = go(f,"word.rhyme.door",-18,-3)-go(f,"word.rhyme.when",1,19)
    return blend(a,{w,d.spec(p.S+p.C*vec(-.232,-.11,.205),p.C*vec(-.60,-1,-.2),p.C*vec(-.32,.52,.78),p.C*vec(.26,.82,-.40),"rest"),p.C*vec(-.05,0,.05)})
end

--- Gus's coat has been over his left arm since he said he was going home.
local function coat_arm(p,f)
    return d.spec(p.S+p.C*vec(.120,-.290,.235),p.C*vec(.62,-1,-.55),p.C*vec(-.45,.06,1),p.C*vec(-.55,.75,-.10),"hold")
end

local function lap(p)
    return d.thigh(p,-1)
end
hands.G.R.wait,hands.G.R.out,hands.G.R.ago = lap,lap,lap

--- The closet door, in degrees.
function b.closet(f)
    if on(f,"shut") then return 43*(1-go(f,"moment.shut",-24,0)) end
    if on(f,"wait","out") then return 74*go(f,"moment.out",0,9) end
    if during(f,"shot.type.start") then return 74 end
    return 0
end

--- The bolt releases the key, the door swings, then Marv pushes it closed again.
function b.vault(f)
    local turn = go(f,"moment.bolt",-6,8)
    local swing = .85*go(f,"moment.drop",-1,17)+.15*go(f,"moment.slide",15,44)
    local close = go(f,"moment.lock",-17,0)
    return 80*(swing-close),-150*(turn-go(f,"moment.lock",0,7)),b.pin(f)
end

function b.clock(f)
    return f<at("shot.wait.start") and "eleven" or "one"
end

function b.torchOn(f)
    return f<at("shot.clarity.start") and not on(f,"morning","contents","put")
end

--- The little screen goes dark before the real Marv speaks.
function b.screen(f)
    if during(f,"moment.lit","moment.dark") then
        local jaw = f>=at("line.spare.start") and d.row("M",f).jaw or 0
        return {screen="tiny"..(jaw>.42 and 3 or jaw>.14 and 2 or 1)}
    end
    if during(f,"moment.dark","shot.ask.start") then return {screen="blank"} end
    local word,t,count,down = b.typing(f)
    if word then
        if t>=b.TAPS[4]+5 then return {screen="right",green=true} end
        return {screen=count>0 and "good"..count or "shut",lit=down}
    end
    if during(f,"shot.ago.start","moment.lock") then return {screen="open",green=true} end
    return {screen="shut"}
end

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
        local after = front.out(f,{.91,1.16,.10})
        local u = ease(t,0,6)
        local R = car.rot
        local guide = R*vec(.24,-.19+.41*ease(t,-4,5),-1)
        local hold = d.touching("L",mix(temple,after,u),guide,R*norm(mix(vec(-.25,.75,.60),vec(.50,.80,.30),ease(t,-6,0))),R*norm(mix(vec(-.90,-.10,-.40),vec(.80,-.50,.10),ease(t,-6,0))),t<0 and "pinch" or "loose",t<0 and "pinch" or "palm")
        local fwd,palm = d.hand_axes(p,"L")
        local wheel = d.spec(p.P["wrist.L"],R*vec(.2,-1,-.3),fwd,palm,"wheel")
        local reach = blend(wheel,{arm,hold,R*vec(.01,.045,.02)})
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
            local up = ease(t,30,46)
            return {bx=13*(1-up)+2*up,x=.05*(1-up),z=-.03*(1-up)}
        elseif on(f,"pair") then return {bx=3}
        elseif on(f,"shut") then return {bx=13*(1-go(f,"moment.shut",-19,-3))}
        elseif on(f,"aim","lower") then return {bx=2}
        elseif on(f,"morning","put") then return {bx=9,z=-.03} end
    else
        if on(f,"ago") then return {bx=8,pitch=-5} end
        if on(f,"wait","out") then return {bx=9,pitch=2} end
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
        if k=="M" and side=="L" and b.torchOn(f) then free,share = torch_arm(p,f),1 end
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
