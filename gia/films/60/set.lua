local d = require("house.drawing")
local b = require("blocking")
local street = require("street")
local chair = require("chair")
local limo = require("limo")
local giant = require("barbara")
local prop = require("things")
local marker = require("marker")
local villa = require("villa")
local shops = require("house.street")

local morning = {
    cool={.58,.60,.69}, warm={.74,.56,.35}, sun={.46,.66,-.50},
    haze={.90,.78,.64,.5}, far={10,64}, sky={.58,.74,.88}, car={1.02,1,1}, street=0
}
--- The same morning when we look at the far side of the street, with the sun on his face.
local across = {
    cool={.60,.61,.68}, warm={.72,.56,.37}, sun={-.78,.42,.20},
    haze={.90,.78,.64,.5}, far={10,64}, sky={.58,.74,.88}, car={1.02,1,1}, street=0
}
local evening = {
    cool={.53,.46,.53}, warm={.86,.55,.25}, sun={.50,.42,-.76},
    haze={.98,.76,.52,.55}, far={12,70}, sky={.97,.76,.53}, car={1.04,.96,.95}, street=0
}
local facing = {
    cool={.60,.50,.52}, warm={.74,.46,.22}, sun={.52,.40,.75},
    haze={.98,.76,.52,.55}, far={8,60}, sky={.97,.76,.53}, car={1.04,.96,.95}, street=0
}
local set = {
    paint="paint.glsl", street=true, pose=b.pose,
    sets={street=street.build,across=street.build,villa=villa.build,cabin=villa.build,home=street.build},
    light={street=morning,across=across,villa=evening,cabin=facing,home=evening}
}

function set.maps()
    local maps = {}
    shops.textures(maps)
    marker.maps(maps)
    prop.maps(maps)
    villa.maps(maps)
    return maps
end

--- The shot lights up whatever is next to the muzzle for 2 frames.
function set.values(f)
    local since = f-b.at("moment.bang")
    if since<0 or since>1 then return {flash=0,flashAt=vec(0,0,0)} end
    return {flash=since==0 and 1 or .45,flashAt=b.muzzle(f)}
end

function set.car(f) return b.coupe(f) end

--- Two turns of rope over the missile and in through the windows.
local function ropes(m)
    for _,z in ipairs{.28,-.62} do
        local path = {}
        for i=0,16 do
            local a = -.5*pi+pi*i/16
            path[i+1] = {.183*sin(a)*1.02,1.560+.183*cos(a),z}
        end
        table.insert(path,1,{-.62,1.285,z}) table.insert(path,1,{-.70,1.16,z})
        path[#path+1] = {.62,1.285,z} path[#path+1] = {.70,1.16,z}
        m:tube(path,.012,"e9d6a4","rib",7,.5,64)
    end
end

--- What waits at the villa, and what leaves on the roof.
local function later(m,f)
    local shot = b.shot(f)
    if shot=="dot" or shot=="neither" then
        local o,R = b.screen(f)
        m:at(o,R,function() prop.screen(m,b.blink(f)) end)
    end
    if shot=="dot" then
        local p = d.pose("G",f)
        local w,e = p.P["wrist.R"],p.P["lowerarm01.R"]
        m:hands("G",p,"R")
        m:tube({mix(w,e,.02),mix(w,e,.12),mix(w,e,.6),e},{.037,.043,.052,.058},"e9e6dd","rib",16,.7,60,{3,4})
    end
    if shot=="neither" then return end
    if shot~="away" then
        m:at(b.CANS[1],ry(20),function() villa.can(m,false) end)
        m:at(b.CANS[2],ry(-35),function() villa.can(m,true) end)
    end
    local o,R = b.missile(f)
    m:at(o,R,function() prop.missile(m) end)
    o,R = b.free(f)
    m:at(o,R,function() chair.board(m,"free",shot=="away" and .74 or .84,shot=="away" and .398 or .452) end)
    if shot=="away" then
        local c = b.coupe(f)
        m:at(c.pos,c.rot,function() ropes(m) end)
    end
end

function set.details(k,m,p)
    if k=="M" then m:earpiece(p) end
    if k=="G" and b.shot(p.frame)=="oneeye" then
        m:at(p.H+p.R.head*vec(-.0337,-.0015,.0739),p.R.head,function()
            m:ball({0,0,0},{.0196,.0168,.0180},"7c4526","flat",20,.7,64)
            m:tube({{-.0145,-.0050,.0115},{-.0075,-.0090,.0160},{.0010,-.0100,.0172},{.0090,-.0080,.0155},{.0150,-.0035,.0105}},{.0008,.0015,.0017,.0015,.0008},"1d0f0a","flat",6,.5,64)
        end)
    end
end

function set.moving(m,f)
    if b.later(f) then return later(m,f) end
    m:at(b.CHAIR,ry(b.TURN),function()
        chair.build(m)
        m:at(chair.CUP,ry(b.shot(f)=="lotion" and -90 or 0),prop.bottle)
    end)
    local at,turn = b.sign(f)
    if at then m:at(at,turn,chair.sign) end
    local car = b.limo(f)
    if car then m:at(car,ry(180),function() limo.build(m,b.PARKED[3]-car[3],b.sink(f)) end) end
    if b.shot(f)=="rise" and f>b.at("moment.bang") then
        for _,v in ipairs(b.birds(f)) do m:at(v.at,v.turn,function() prop.bird(m,v.flap) end) end
        prop.air(m,f-b.at("moment.bang"),b.HOLE-vec(.02,b.sink(f),0),vec(-.80,.45,-.40))
    end
    if b.shot(f)=="pov" then
        local p = d.pose("M",f)
        local w,e = p.P["wrist.L"],p.P["lowerarm01.L"]
        m:hands("M",p,"L")
        m:tube({mix(w,e,.02),mix(w,e,.12),mix(w,e,.6),e},{.037,.043,.052,.058},"1a1922","rib",16,.7,60,{3,4})
        m:at(b.PHONE,b.PHONE_TURN,function() prop.phone(m) end)
    end
    if b.shot(f)=="eyes" then
        local p = d.pose("B",f)
        giant.arm(m,p)
    end
    if b.shot(f)=="tuck" and b.deep(f)<1 then
        local o,R = b.tracker(f)
        m:at(o,R,function() prop.tracker(m,b.blink(f)) end)
    end
end

return set
