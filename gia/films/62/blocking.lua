--- When things happen in the street and the car, and which hand has what.
local d = require("house.drawing")
local street = require("street")
local prop = require("things")
local crowd = require("crowd")
local man = require("man")

local b = {
    PHONE=vec(0,1.012,.700), TILT=24, KNOB=vec(.088,.744,.419),
    MUZZLE=vec(.108,.1197,0), GRIP=vec(-.163,.055,.03), UP=ry(-90)*rz(90), CLOSE={-13,-4.5,4.5,13}, BORE=vec(-.94,1.53,-.165)
}

local cache = {}
function b.at(name)
    if cache[name]==nil then cache[name] = when(name) end
    return cache[name]
end

function b.during(f,first,last)
    return f>=b.at(first) and f<b.at(last)
end

--- A smooth 0 to 1 between two offsets from a named moment.
function b.go(f,name,from,to)
    local t = b.at(name)
    return ease(f,t+from,t+to)
end

------------------------------------------------------------------ the street

--- How long the man has been walking. He is already in the hall when we cut to the door.
function b.walk(f) return f-b.at("moment.door")+2 end

--- How far the black door stands open, in degrees.
function b.door(f)
    if f<b.at("line.poor.start") or f>=b.at("shot.night.start") then return 0 end
    return 84*ease(b.walk(f),-9,12)
end

--- Where the binoculars point. Gus follows the man's hat and his hands are not quite still.
function b.aim(f)
    local x,z = man.path(b.walk(f))
    return vec(x,1.66,z)+vec(0,.026*sin(.31*f)+.012*sin(.83*f),.034*sin(.23*f+1))
end

--- The streetlight, the flash, the phone, the radio, the open door and the headlights on this frame.
function b.light(f)
    local bang = b.at("moment.bang")
    local buzz,off,beams = b.at("moment.buzz"),b.at("moment.off"),b.at("moment.beams")
    local lamp = 1-ease(f,bang,bang+4)
    local screen = .62
    if f>=bang then screen = .62-.22*ease(f,bang,bang+6) end
    if f>=buzz then screen = .40+.72*ease(f,buzz,buzz+3)-.12*ease(f,buzz+12,buzz+40) end
    if f>=off+40 then screen = 1.0-.08*ease(f,off+40,off+70) end
    return {
        lamp=lamp, flash=f>=bang and f<bang+5 and .78*(1-(f-bang)/5) or 0,
        screen=screen, dial=f<off and 1 or 0, beams=f>=beams and 1 or 0, open=b.door(f)/84,
        scope=d.shot(f).id=="scope" and 1 or 0, scopeAim=b.aim(f)
    }
end

--- Seen from the back seat, only the dash and the wheel of the coupe stay in the way.
local inside = {
    "body","door_L","door_R","glass_L","glass_R","boot","glass_boot","glass_fixed","headliner","shelf",
    "seat_L","seat_R","card_L","card_R"
}

local behind = {dark=true,reveal=true}
local outside = {door=true,opens=true,scope=true}

function b.car(f)
    local id = d.shot(f).id
    if outside[id] then return nil end
    if behind[id] then return {pos={0,0,0},controls={},omit=inside,glass=false} end
    return {pos={0,0,0},controls={},omit={"glass_R"},glass=.90}
end

------------------------------------------------------------------ what the hands hold

--- The pistol points straight up all the time it is out of the window. The shot pushes it down a little.
--- Then it goes down behind his shoulder, so that it never passes in front of his face.
function b.gun(f)
    if not b.during(f,"shot.bang.start","shot.night.start") then return end
    local t = f-b.at("moment.bang")
    local low = 1-b.go(f,"shot.bang.start",-7,6)
    local kick = t>=0 and .034*exp(-.34*t)*cos(.55*t) or 0
    local away = b.go(f,"moment.bang",7,20)
    local tip = b.BORE+vec(.02,-.13,.01)*low-vec(0,kick,0)+vec(.03,-.25,-.19)*away
    return tip-b.UP*b.MUZZLE,b.UP
end

--- The binoculars, at his eyes until he has said what he saw and then in his lap.
function b.glasses(p,f)
    if not b.during(f,"shot.bang.start","moment.buzz") then return end
    local down = b.go(f,"line.lamp.end",0,17)
    local eyes = p.H+p.R.head*vec(0,.012,.112)
    local low = p.S+p.C*vec(.02,-.30,.25)
    return mix(eyes,low,down)+vec(0,0,.05)*sin(math.pi*down),slerp(p.R.head,p.C*rx(52),down)
end

--- How the car telephone lies against the right side of a head.
local function against(p)
    local H = p.R.head
    local y = norm(vec(-.20,.70,-.62))
    local z = vec(1,.22,.10)
    z = norm(z-y*dot(z,y))
    local R = H*columns(cross(y,z),y,z)
    return p.H+H*vec(-.108,-.004,-.004)-R*vec(0,.079,.0125),R
end

--- Marv holds the handset out by its upper end. It hangs almost as it will at the ear, and Gus takes it from below.
b.OFFER = vec(.125,1.010,.130)
local function axes(y,z)
    y = norm(y)
    z = norm(z-y*dot(z,y))
    return columns(cross(y,z),y,z)
end
b.SERVED = axes(vec(-.06,.95,-.16),vec(.93,.04,-.28))

--- Where Gus holds out his hand. His thumb is up and his fingers point at Marv.
b.SHAKE = vec(-.045,.955,.155)

--- Where the telephone is, how it is turned and who has it.
function b.handset(f)
    if f<b.at("shot.call.start") or f>=b.at("shot.peel.start") then return prop.CRADLE,identity(),"cradle" end
    local p = d.body("G",f)
    local held,H = b.OFFER+vec(-.14,-.15,.05)*(1-b.go(f,"shot.call.start",-6,6)),b.SERVED
    local up = b.go(f,"shot.call.start",13,25)
    local down = b.go(f,"line.director.end",4,17)
    if up<=0 then return held,H,"M" end
    local at,R = against(p)
    if down<=0 then return mix(held,at,up)+vec(-.02,.02,.05)*sin(math.pi*up),slerp(H,R,up),"G" end
    return mix(at,vec(.03,.70,.30),down)+vec(-.05,0,.06)*sin(math.pi*down),slerp(R,identity(),b.go(f,"line.director.end",8,17)),"G"
end

b.BADGE,b.SLANT = vec(-.069,-.010,0),3

--- How far a shirt front stands out from the chest joint. Both shirts have the same shape.
function b.front(x,y)
    local t = x+.015
    return .1535-(1.70+.25*ease(y,-.05,-.005))*t*t-.30*math.max(0,y)
end

--- The sticker while Marv has it in his hand. We see its back until it turns over against the shirt.
function b.tag(p,f)
    local C = p.C
    local up = b.go(f,"shot.peel.start",-12,4)
    local show = p.S+C*vec(-.005,-.088,.262)-vec(0,.20,0)*(1-up)
    local home = p.S+C*(b.BADGE+vec(0,0,b.front(b.BADGE[1],0)+.004))
    local lift = b.go(f,"line.rhyme.start",44,58)
    show = show+C*vec(.012,.030,-.008)*lift
    local u = b.go(f,"moment.stick",-11,0)
    return mix(show,home,u)+C*vec(-.02,.02,.05)*sin(math.pi*u),C*ry(180*(1-ease(u,.25,.92)))*rz(mix(-2,b.SLANT,u)),u
end

--- How much of the paper is off its back, and where the fingers that pull it are in the sticker's space.
function b.peeled(f)
    local free = b.go(f,"line.rhyme.start",-6,30)
    local w,h = prop.STICKER[1],prop.STICKER[2]
    local pull = vec(-w/2+.010,h*.24,-.004)+vec(.98*w*free+.10*free*free,-.05*free,-.105*sin(math.pi*.62*free))
    return free,pull,b.go(f,"line.rhyme.start",31,45)
end

------------------------------------------------------------------ arms

local function trigger(o,R,guide)
    return d.spec(o+R*b.GRIP,guide,R*vec(1,0,0),R*vec(0,0,-1),"trigger")
end

--- Close the gaps between the fingers.
local function together(arm)
    for i,v in ipairs(b.CLOSE) do arm.spread[i] = v end
    return arm
end

--- One hand round a barrel of the binoculars.
local function barrel(side,o,R,C)
    local s = side=="L" and 1 or -1
    return d.touching(side,o+R*vec(s*(s>0 and .0865 or .0850),.001,.081),C*vec(s*.62,-1,.05),R*vec(-s*.34,.70,.62),R*vec(-s,-.22,-.02),"cup","palm")
end

--- The arm the crew has already solved, as something to start from or to end at.
local function solved(p,side,guide,shape)
    local fwd,palm = d.hand_axes(p,side)
    return d.spec(p.P["wrist."..side],guide,fwd,palm,shape or "rest")
end

--- A hand in the lap with its elbow close to the body. The seats are narrow.
local function tucked(p,s) return d.thigh(p,s,"rest",.17,.118,.25,.12) end

local hands = {M={},G={}}

function hands.M.R(p,f)
    local C = p.C
    local o,R = b.gun(f)
    if o then return trigger(o,R,vec(-.30,-.20,-1)) end
    if b.during(f,"shot.peel.start","moment.stick") then
        local at,T = b.tag(p,f)
        local free,pull,drop = b.peeled(f)
        local goal = at+T*pull+vec(-.05,-.42,.02)*drop
        return d.touching("R",goal,C*vec(-.75,-1,-.1),C*vec(.52,.62,-.30),C*vec(.72,-.35,-.55),"pinch","pinch")
    end
end

function hands.M.L(p,f)
    local C = p.C
    if b.during(f,"shot.call.start","shot.peel.start") then
        local o,R,who = b.handset(f)
        local give = d.touching("L",(who=="M" and o or b.OFFER)+b.SERVED*vec(-.0455,.096,-.006),vec(-1,-.25,.25),vec(.95,.02,.10),vec(.08,-.12,-1),"cup","palm")
        return d.blend(give,{b.go(f,"shot.call.start",12,21),tucked(p,1),{-.13,.16,.02}})
    end
    if f<b.at("shot.call.start") or b.during(f,"shot.reads.start","shot.chest.start") or f>=b.at("shot.last.start") then return tucked(p,1) end
    if b.during(f,"shot.peel.start","moment.stick") then
        local at,T,u = b.tag(p,f)
        local w = prop.STICKER[1]
        local pinch = d.touching("L",at+T*vec(-w/2+.012,-.012,.004),C*vec(.8,-1,-.1),C*vec(-.80,.55,.12),C*vec(-.10,.10,1),"pinch","pinch")
        local press = solved(d.crew("M",b.at("moment.stick")),"L",C*vec(.4,-1,.35),"flat")
        return d.blend(pinch,{ease(u,.1,1),press})
    end
end

function hands.G.R(p,f)
    local C = p.C
    local o,R = b.glasses(p,f)
    if o and f<b.at("shot.night.start") then return barrel("R",o,R,C) end
    if b.during(f,"shot.hugs.start","shot.radio.start") then
        local out = together(d.spec(b.SHAKE,vec(.15,-1,-.25),vec(-1,.08,-.10),vec(-.10,.06,1),"slab"))
        return d.blend(tucked(p,-1),{b.go(f,"word.hugs.shake",-9,9),out,{0,.05,.10}})
    end
    if b.during(f,"shot.radio.start","shot.call.start") then
        local turn = 46*b.go(f,"moment.off",-5,1)
        local back = b.go(f,"moment.off",4,14)
        local palm = rz(-turn)*vec(.92,-.30,-.05)
        return d.touching("R",b.KNOB+vec(0,0,-.012)+vec(.05,.035,-.15)*back,vec(-.5,-1,-.4),vec(-.16,-.10,1),palm,"pinch","pinch")
    end
    if b.during(f,"shot.call.start","shot.peel.start") then
        local q,Q,who = b.handset(f)
        local lift = b.go(f,"shot.call.start",14,24)
        local grip = d.touching("R",q+Q*vec(0,-.018,-.061),C*vec(mix(.35,-.30,lift),-1,.10),Q*vec(-.80,.60,-.05),Q*vec(0,0,1),"cup","palm")
        return d.blend(tucked(p,-1),{b.go(f,"shot.call.start",-2,12),grip,{-.13,-.02,-.05}})
    end
    if f<b.at("line.rhyme.end+24") or f>=b.at("shot.crowd.start") then return tucked(p,-1) end
end

function hands.G.L(p,f)
    local o,R = b.glasses(p,f)
    if o then return barrel("L",o,R,p.C) end
end

--- Seat them in the coupe, put their feet where the pedals are and give them what they hold.
function b.pose(key,f)
    local p = d.crew(key,f)
    if key~="M" and key~="G" then return p end
    local driver = key=="G"
    local feet = {}
    for _,s in ipairs{1,-1} do
        local out = (s>0)==driver
        feet[s==1 and "L" or "R"] = {{(driver and .37 or -.37)+s*(out and .101 or .138),.295,out and .534 or .586},ry(s*4),rx(-90)}
    end
    local arms = {}
    for _,side in ipairs{"L","R"} do arms[side] = hands[key][side] and hands[key][side](p,f) end
    return d.repose(p,next(arms) and arms or nil,feet)
end

--- Posture on top of the seated figure. He leans out of the window to shoot and Gus leans in to the radio.
function b.base(key,f)
    if key=="M" and b.during(f,"shot.bang.start","shot.night.start") then return {bz=6,x=-.075,by=-6} end
    if key=="G" and b.during(f,"shot.radio.start","shot.call.start") then return {bx=9,bz=6,by=-8} end
    if key=="G" and b.during(f,"shot.hugs.start","shot.radio.start") then return {by=-12*b.go(f,"word.hugs.shake",-9,9)} end
end

------------------------------------------------------------------ drawing

--- Stick the name on the wearer's right side, above the print.
function b.badge(m,p)
    local turn = rz(b.SLANT)
    m:at(p.S+p.C*b.BADGE,p.C*turn,function(m)
        prop.sticker(m,function(x,y)
            local q = b.BADGE+turn*vec(x,y,0)
            return b.front(q[1],q[2])
        end)
    end)
end

function b.wear(key,m,p)
    local f = p.frame
    if key=="G" then m:snapshot("bare") end
    if key=="M" then
        local o,R = b.gun(f)
        if o then m:at(o,R,function(m) d.pistol("moment.bang",1)(m,f) end) end
        if b.during(f,"shot.peel.start","moment.stick") then
            local at,T = b.tag(p,f)
            local free,pull,drop = b.peeled(f)
            m:at(at,T,function(m)
                prop.sticker(m)
                if drop<1 then prop.liner(m,free,pull+transpose(T)*vec(-.05,-.42,.02)*drop) end
            end)
        end
        if f>=b.at("moment.stick") and f<b.at("moment.swap") then b.badge(m,p) end
    else
        local o,R = b.glasses(p,f)
        if o then m:at(o,R,prop.binoculars) end
        if b.during(f,"shot.call.start","shot.peel.start") then
            local q,Q = b.handset(f)
            m:at(q,Q,prop.handset)
            prop.cord(m,q+Q*vec(0,-.105,-.010),vec(.01,.46,.44),.10)
        end
        if f>=b.at("moment.swap") then b.badge(m,p) end
    end
end

--- Draw what stands or moves in the street and lies on the dash.
function b.draw(m,f)
    local bang = b.at("moment.bang")
    local id = d.shot(f).id
    street.leaf(m,b.door(f))
    street.glass(m,f<=bang)
    street.shards(m,f-bang)
    if b.during(f,"shot.opens.start","shot.bang.start") then man.draw(m,b.walk(f)) end
    if not outside[id] then
        local t = f-b.at("moment.buzz")
        local shiver = t>=0 and t<11 and .0011*sin(2.4*t) or 0
        m:at(b.PHONE+vec(shiver,0,0),rx(b.TILT)*ry(180)*rz(150*shiver),function(m) prop.phone(m) end)
        prop.tuner(m)
        prop.cradle(m)
        if not b.during(f,"shot.call.start","shot.peel.start") then
            m:at(prop.CRADLE,prop.handset)
            prop.cord(m,prop.CRADLE+vec(0,-.095,-.012),vec(.05,.43,.40),.03)
        end
    end
    if f>=b.at("shot.dark.start") then
        crowd.all(m,f)
        m:at({0,2.95,8.35},nil,function(m) prop.banner(m,f) end)
    end
end

return b
