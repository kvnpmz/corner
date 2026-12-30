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

--- How long the man has been walking. He is already in the hall when we cut to the door.
function b.walk(f) return f-b.at("moment.door")+2 end

--- How far the black door stands open, in degrees.
function b.door(f)
    if f<b.at("line.tonight.start") or f>=b.at("shot.night.start") then return 0 end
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
    if f>=buzz then screen = .12+.92*ease(f,buzz,buzz+8)-.04*ease(f,buzz+12,buzz+40) end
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

--- The pistol points straight up all the time it is out of the window. The shot pushes it down a little. Then it goes down behind his shoulder, so that it never passes in front of his face.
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

b.SHAKE = vec(-.045,.955,.155)
b.COPY,b.SLOPE = vec(.121,1.004,.702),rx(30)*ry(180)*rz(-4)

function b.display(f)
    if f<b.at("moment.buzz") then return "sleep" end
    return f<b.at("moment.anniversary") and "wifi" or "happy"
end

--- The card comes out of Marv's lap just as he names himself.
function b.card(f)
    if not b.during(f,"shot.answer.start","shot.reads.start") then return end
    local up = b.go(f,"word.rhyme.gus",-4,10)
    local settle = b.go(f,"word.rhyme.gus",10,17)
    local slow = b.go(f,"line.rhyme.start",19,59)
    local at = vec(-.292,.690,.122)+vec(.043,.263,-.024)*up+vec(0,.020,.032)*slow
    return at+vec(0,-.016,.006)*settle+vec(0,0,.043)*sin(math.pi*up),ry(50-16*up)*rx(-55+51*up)*rz(9-14*up+4*settle)
end

--- One arm stays extended for the hug while the other raises the award into the headlights.
function b.prize(f)
    local up = b.go(f,"moment.beams",16,49)
    local rest = b.go(f,"moment.beams",49,61)
    local wave = .006*sin(f*.12)
    return vec(.715,1.295+.223*up-.018*rest+wave,4.26-.06*up),ry(188)*rx(-11+8*up)*rz(9-12*up+2*rest)
end

local function pinch(side,at,T,size,y)
    local s = side=="L" and 1 or -1
    local grasp = at+T*vec(s*(size[1]/2-.006),y,0)
    return d.touching(side,grasp,T*vec(s*.5,-1,-.45),T*vec(-s*.72,.63,.10),T*vec(-s*.1,-.05,1),"pinch","pinch")
end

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

--- A hand in the lap with its elbow close to the body. The seats are narrow.
local function tucked(p,s) return d.thigh(p,s,"rest",.17,.118,.25,.12) end

local hands = {M={},G={}}

function hands.M.R(p,f)
    local o,R = b.gun(f)
    if o then return trigger(o,R,vec(-.30,-.20,-1)) end
end

function hands.M.L(p,f)
    local at,T = b.card(f)
    if at then return pinch("L",at,T,prop.ID,-.022) end
    return tucked(p,1)
end

function hands.G.R(p,f)
    local C = p.C
    local o,R = b.glasses(p,f)
    if o and f<b.at("shot.night.start") then return barrel("R",o,R,C) end
    if b.during(f,"shot.hugs.start","shot.watch.start") then
        local out = together(d.spec(b.SHAKE,vec(.15,-1,-.25),vec(-1,.08,-.10),vec(-.10,.06,1),"slab"))
        return d.blend(tucked(p,-1),{b.go(f,"word.hugs.shake",-9,9),out,{0,.05,.10}})
    end
    if b.during(f,"shot.radio.start","shot.compare.start") then
        local turn = 46*b.go(f,"moment.off",-5,1)
        local back = b.go(f,"moment.off",4,14)
        local palm = rz(-turn)*vec(.92,-.30,-.05)
        return d.touching("R",b.KNOB+vec(0,0,-.012)+vec(.05,.035,-.15)*back,vec(-.5,-1,-.4),vec(-.16,-.10,1),palm,"pinch","pinch")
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
    if key=="D" then
        local at,T = b.prize(f)
        return d.repose(p,{R=pinch("R",at,T,prop.AWARD,-.053)})
    end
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
    if key=="G" and b.during(f,"shot.radio.start","shot.compare.start") then return {bx=9,bz=6,by=-8} end
    if key=="G" and b.during(f,"shot.hugs.start","shot.watch.start") then return {by=-12*b.go(f,"word.hugs.shake",-9,9)} end
end

function b.wear(key,m,p)
    local f = p.frame
    if key=="G" then
        m:snapshot("bare")
        local o,R = b.glasses(p,f)
        if o then m:at(o,R,prop.binoculars) end
    elseif key=="M" then
        local o,R = b.gun(f)
        if o then m:at(o,R,function(m) d.pistol("moment.bang",1)(m,f) end) end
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
        m:at(b.PHONE+vec(shiver,0,0),rx(b.TILT)*ry(180)*rz(150*shiver),function(m) prop.phone(m,b.display(f)) end)
        m:at(b.COPY,b.SLOPE,function(m) prop.certificate(m,true) end)
        local at,T = b.card(f)
        if at then m:at(at,T,prop.card) end
        prop.tuner(m)
        prop.cradle(m)
        m:at(prop.CRADLE,prop.handset)
        prop.cord(m,prop.CRADLE+vec(0,-.095,-.012),vec(.05,.43,.40),.03)
    end
    if f>=b.at("moment.beams") then
        local at,T = b.prize(f)
        m:at(at,T,prop.certificate)
    end
    if f>=b.at("shot.dark.start") then
        crowd.all(m,f)
        m:at({0,2.95,8.35},nil,function(m) prop.banner(m,f) end)
    end
end

return b
