local d = require("house.drawing")
local lot = require("lot")
local prop = require("things")
local b = require("blocking")

local set = {
    paint="lot.glsl", sets={lot=lot.build}, pose=b.pose,
    light={
        cool={.60,.60,.68}, warm={.74,.55,.35}, sun={.66,.62,.42},
        haze={.90,.78,.66,.5}, far={9,70}, sky={.60,.74,.86}, car={1.02,1,1}, street=0
    }
}

function set.maps()
    local maps = {}
    lot.maps(maps)
    prop.maps(maps)
    return maps
end

function set.car(f)
    return {pos={0,0,0},controls={},omit={"glass_L","glass_R"},glass=.84}
end

--- Hang a wire from a pad to where gravity leaves it, beside the face.
local function wire(p,at,turn,s)
    local H = p.R.head
    local a = at+turn*vec(0,.007,0)
    local out = a+H*vec(s*.050,.016,.016)
    local side = a+H*vec(s*.066,-.020,-.012)
    local low = side+vec(0,-.12,0)+H*vec(s*.010,0,-.016)
    local list = {}
    for i=0,12 do
        local u = i/12
        local v = 1-u
        list[i+1] = a*(v^3)+out*(3*u*v*v)+side*(3*u*u*v)+low*(u^3)
    end
    for i=1,4 do list[#list+1] = low+vec(0,-.035*i,0)+H*vec(-s*.004*i*i*.25,0,.002*i) end
    return list
end

function set.details(k,m,p)
    local f = p.frame
    if k=="M" then
        m:earpiece(p)
        local h,H = b.holster(p)
        m:at(h,H,function() prop.holster(m) end)
        if f>=b.at("line.mind.start")+30 then
            local q,Q = b.pocket(p)
            m:at(q,Q*ry(180),function() prop.pocket(m) end)
        end
        for _,pad in ipairs(b.pads(p,f)) do
            local spot,turn,s = table.unpack(pad)
            m:at(spot,turn,function() prop.electrode(m) end)
            m:tube(wire(p,spot,turn,s),.0021,s==1 and "c8322b" or "2d5fa8","grain",6,.6,62)
        end
    else
        m:at(p.S,p.C,function() prop.collar(m,"46291b",b.slack(f),b.grab(p,f)) end)
    end
end

function set.moving(m,f)
    local shot = d.shot(f).id
    local inside = shot=="window" or shot=="count"
    if not inside then
        m:at(b.PACK,ry(b.PACK_TURN),function() prop.carrier(m) end)
        local o,R = b.pistol(f)
        if o then m:at(o,R,function() d.pistol("moment.bang",1)(m,f) end) end
        for _,i in ipairs{1,5,6} do
            local v,V,has = b.bottle(i,f)
            if v then m:at(v,V*b.squeeze(i,f),function() prop.bottle(m,i) end) end
        end
        if b.during(f,"shot.phone.start","shot.clean.start") then
            local q,Q = b.phone(d.body("G",f),f)
            m:at(q,Q,function() prop.phone(m) end)
        end
    else
        local t = f-b.at("shot.window.start")+b.INTO
        local v,V,has = b.bottle(1,f)
        prop.glovebox(m,ease(t,20,32),has=="G" and 1 or nil)
        if has=="G" then m:at(v,V,function() prop.bottle(m,1) end) end
    end
end

return set
