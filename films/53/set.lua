local d = require("house.drawing")
local lights = require("house.lights")
local b = require("blocking")
local ops = require("operations")
local duet = require("duet")
local outside = require("outside")
local pink = {}
for k,v in pairs(lights.inside) do pink[k]=v end
pink.cool,pink.warm,pink.sun = {.57,.4,.6},{.71,.31,.44},{.1,.72,-.55}

local set = {
    props={pistol=d.pistol("moment.bang",.69)},
    sets={room=ops.room,gate=outside.gate,hall=outside.hall,street=outside.street},
    light={room=pink,street="evening",hall="night",gate=pink},
    maps=ops.maps,paint="pink.glsl",dress=require("dates").dress
}

--- Support the paper from below and move the index down the log.
function set.report(p,f)
    local a,r = ops.paper(f)
    local left
    if f<751 and d.shot(f).id~="log" then
        left = d.touching("L",a+r*{-.1042,.034,-.00388},{1,-.49,.98},r*{-.26,.50,-.83},r*{.94,.33,-.1},"hold","pinch")
    else
        left = d.touching("L",a+r*{-.106,.06,.001},{.3,-1,-.75},r*{1,.19,0},r*{0,0,-1},"pinch","pinch")
    end
    local u = ease(f,419,447)-ease(f,509,540)
    local index = d.touching("R",a+r*{.068,ops.list_y(f),.008},{-.55,-1,-.4},r*{-.7,.43,-.61},r*{0,-1,0},"point","index")
    return d.repose(p,{L=left,R=d.blend(d.hang(p,-1),{u,index,{-.021,.015,.057}})})
end

function set.feet(p)
    local ankles = {}
    for _,s in ipairs{1,-1} do
        ankles[s==1 and "L" or "R"] = {{.571+.096*s,.826,.622+.024*s},ry(13+s*5)*rx(-64),rx(-90)}
    end
    return d.repose(p,nil,ankles)
end

function set.pose(k,f)
    local shot = d.shot(f)
    local key = shot.id
    if key=="ride" then
        return d.ride(f,k=="M",nil,{0,0,b.distance(f)},nil,{
            yaw=(k=="C" and 12 or -12)*(1-ease(f,1496,1514)),roll=k=="C" and 10 or 0,
            smile=.4,blink=.85*pulse(f,k=="C" and 1495 or 1519,2.4)})
    end
    if key=="passenger" and k=="C" then return duet.passenger(f) end
    local p = d.crew(k,f)
    if key=="passenger" then return duet.hold(p,f) end
    if key=="escort" and k=="M" then return duet.offer(p,f) end
    if (key=="escort" or key=="wave") and k=="C" then return duet.greeting(p,f) end
    if key=="type" then return duet.private(p,f) end
    if key=="check" then
        local tuck = ease(f,1618,1644)
        local left = d.spec({.547,1.194-.252*tuck,.399},{.84,-1,-.34},{.02,.14,1},{-1,.08,.08},"pinch")
        local reach = d.spec({.095,1.062-.192*tuck,.336},{-1,-1,-.6},{-.34,-.23,1},{0,-1,0},"loose")
        return d.repose(p,{L=left,R=reach})
    end
    if shot.set=="room" then
        if k=="G" and f<1550 then return set.report(p,f) end
        if k=="M" and (f<623 or f>=733) then return set.feet(p) end
        if k=="M" and f<655 then
            local tap = d.touching("R",{.006,.817-.018*pulse(f,638,2.65),.483},{-.4,-1,-.5},
                {-.33,-.34,.94},{0,-1,0},"point","index")
            return d.repose(p,{R=tap})
        end
    end
    return p
end

function set.move(m,f)
    local place = d.shot(f).set
    if place=="room" then ops.screens(m,f) end
    if place=="gate" then outside.gate_move(m,f) end
    if place=="hall" then
        for j=1,7 do outside.latch(m,j,f) end
    end
end

function set.car(f)
    if d.shot(f).set=="street" then
        local travel = b.distance(f)
        return {pos={0,0,travel},controls={door_right=b.door(f),travel=travel},glass=false}
    end
end

function set.details(k,m,p)
    local f = p.frame
    local shot = d.shot(f)
    if shot.id=="ride" then
        if k=="M" then m:belt(p,1,{0,0,b.distance(f)})
        else duet.strap(m,p,b.distance(f)) end
    end
    if k=="C" and shot.set=="gate" then duet.computer(m,p) end
    if shot.id=="check" then
        m:at(d.grip(p,"L"),ry(52)*rz(-6),function()
            m:box({-.076,-.019,0},{.231,.353,.003},"eed9b4","grain")
            for j=0,10 do m:box({-.082,.056-j*.017,.002},{.129,.005,.001},"be978b","grain") end
        end)
    end
    if shot.id=="type" then
        m:at({.556,.914,.49},ry(44)*rz(-2),function()
            m:box({0,0,0},{.231,.353,.003},"eed9b4","grain")
            for j=0,10 do m:box({.006,.073-j*.017,.002},{.133,.006,.001},"be928b","grain") end
        end)
    end
end

return set
