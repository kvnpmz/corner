local d = require("house.drawing")
local prop = require("things")
local hall = require("hall")
local message = require("message")
local b = require("blocking")
local front = require("front")

local set = {
    paint="hall.glsl", sets={hall=hall.night,morning=hall.day,vault=hall.inside,street=front.build},
    light={
        hall={cool={.42,.44,.62},warm={.36,.30,.24},sun={.35,.8,.6},haze={.05,.07,.14,.7},far={4,13},sky={.03,.05,.14},car={1,1,1},street=0},
        vault={cool={.40,.44,.58},warm={.30,.30,.28},sun={.2,.7,-.7},haze={.05,.07,.14,.7},far={4,13},sky={.03,.05,.14},car={1,1,1},street=0},
        street={cool={.40,.41,.64},warm={.54,.42,.30},sun={.55,.62,.60},haze={.09,.11,.26,.72},far={5,40},sky={.03,.05,.145},car={.88,.74,1.00},street=0},
        morning={cool={.62,.60,.60},warm={.62,.50,.32},sun={.25,.45,.85},haze={.98,.90,.70,.55},far={2,9},sky={.75,.85,.95},car={1,1,1},street=0}
    },
    pose=b.pose
}

function set.maps()
    local maps = {}
    prop.maps(maps)
    hall.maps(maps)
    message.maps(maps)
    front.maps(maps)
    return maps
end

function set.car(f)
    if d.shot(f).set=="street" then return front.car(f) end
end

--- When Marv has the reading glasses. They belong to the man who can think.
function set.reads(f)
    if f>=b.at("shot.leaves.start") then return f<b.at("moment.fling") end
    return f>=b.at("shot.wait.start") or b.on(f,"morning1","morning2")
end

function set.details(k,m,p)
    local f = p.frame
    if k=="M" and d.shot(f).set=="street" then
        m:earpiece(p)
        local car = front.car(f)
        m:belt(p,1,car.pos,car.rot)
        if f<b.at("moment.fling")+18 then
            local q,Q = front.glasses(p,f)
            m:at(q,Q,function() prop.glasses(m) end)
        end
    elseif k=="M" then
        m:earpiece(p)
        local h,H = b.holster(p)
        m:at(h,H,function() prop.holster(m) end)
        if set.reads(f) then m:at(p.H,p.R.head,function() prop.glasses(m) end) end
        if f<b.at("shot.wait.start") and not b.on(f,"morning1","morning2","listen") then
            local o,R = b.torch(p,f)
            m:at(o,R,function() prop.torch(m,true) end)
        end
    else
        if not b.on(f,"listen") then prop.coat(m,p.P["lowerarm01.L"],p.P["wrist.L"],b.sway(f)) end
        if f>=b.at("shot.wait.start") and d.shot(f).set~="street" then
            local o,R = b.belted(p)
            m:at(o,R,function() d.pistol()(m,f) end)
        end
    end
end

function set.moving(m,f)
    local shot = d.shot(f)
    if shot.set=="morning" or shot.id=="last" then
        message.bezel(m,b.LENS,shot.id~="last" and "bar_play" or f<b.at("line.rhyme.end")+2 and "bar_rec" or "bar_off")
    end
    if shot.set=="morning" then return end
    if shot.set=="street" then
        front.moving(m,f)
        local k,K = b.key(f)
        if k then m:at(k,K,function() prop.key(m) end) end
        return
    end
    if shot.id=="listen" then hall.peek(m,b.PEEK) end
    m:at(hall.PAD,function() prop.keypad(m,b.screen(f)) end)
    m:at(hall.CLOCK,function() prop.clock(m,b.clock(f)) end)
    hall.vault(m,b.vault(f))
    hall.closet(m,b.closet(f))
    m:at(hall.SHELF+vec(0,.088,.02),function() prop.bottle(m) end)
    local k,K,who = b.key(f)
    if k and who~="gone" then m:at(k,K,function() prop.key(m) end) end
    local o,R = b.pistol(f)
    if o then m:at(o,R,function() d.pistol("moment.bang",1)(m,f) end) end
    local c,C = b.coin(f)
    if c then m:at(c,C,function() prop.coin(m) end) end
    if f>=b.at("shot.wait.start") then
        m:at(b.BUCKET,function() prop.bucket(m) end)
        if f>=b.at("moment.mop") then m:at(vec(1.86,.03,-.10),ry(62)*rx(88),function() prop.mop(m) end) end
    end
end

--- The light the little screen throws, as colour and strength.
local function shine(s)
    if s.green then return {.25,1,.50,.62} end
    if s.screen:sub(1,4)=="tiny" then return {1,.80,.45,.95} end
    if s.screen=="blank" then return {.35,.75,.95,.12} end
    if s.screen=="shut" then return {.35,.75,.95,.42} end
    return {.95,.80,.42,.55}
end

function set.values(f)
    local shot = d.shot(f)
    local day = shot.set=="morning"
    local torch,way = {0,0,0,0},{0,0,-1,.97}
    if not day and f<b.at("shot.wait.start") and not b.on(f,"listen") then
        local lens,_,_,ray = b.torch(d.body("M",f),f)
        torch,way = {lens[1],lens[2],lens[3],1.05},{ray[1],ray[2],ray[3],.968}
    end
    if shot.set=="street" then
        local stop,reverse = front.lights(f)
        local tail,ground = front.out(f,{0,.80,-2.45}),front.out(f,{0,.35,-2.75})
        return {
            torchAt=torch,torchWay=way,dawn=0,
            lampAt={{front.FACE+.2,1.3,.35,1.7},{tail[1],tail[2],tail[3],1.9+.7*stop},{ground[1],ground[2],ground[3],2.2},{front.CURB-.17,3.2,-10.9,3.6},{-.5,2.6,-2.1,1.3}},
            lampInk={{1,.72,.36,.9},{1,.12,.08,1.35*stop+.22},{1,.96,.86,.75*reverse},{1,.72,.36,.75},{1,.80,.45,.55}}
        }
    end
    local first = b.at("shot."..shot.id..".start")
    local glow = vec(0,0,0)
    local power = 0
    for i=0,5 do
        local c = shine(b.screen(math.max(first,f-i)))
        glow,power = glow+vec(c[1],c[2],c[3])*c[4]/6,power+c[4]/6
    end
    glow = glow/power
    local ajar = b.closet(f)/80
    local open = clip(select(1,b.vault(f))/70,0,1)
    return {
        torchAt=torch,torchWay=way,dawn=day and 1 or 0,
        lampAt={{.52,2.60,.40,1.5},{.24,1.56,.34,.85},{1.60,1.95,.10,1.7},{-.28,1.9,8.2,3.4},{-.94,1.72,-.62,1.5}},
        lampInk={{1,.62,.26,.75},{glow[1],glow[2],glow[3],power},{1,.74,.40,1.0*ajar},{.35,.48,.90,.55},{.86,.93,1,.72*open}}
    }
end

return set
