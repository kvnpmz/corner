local curb=require("curb")
local paper=require("paper")
local room=require("room")
local b=require("blocking")
local set={paint="light.glsl",
    sets={street=curb.build,room=room.build},pose=b.pose,details=b.details,car=curb.car,
    light={room={cool={.40,.39,.63},warm={.43,.35,.21},sun={.61,.45,.69},haze={.05,.08,.21,.72},far={5,19},sky={.07,.102,.235},car={1,1,1},street=0},street="day"}
}
function set.moving(m,f)
    if f>=1578 then curb.moving(m,f) else room.moving(m,f) end
end
function set.maps()
    local maps=paper.maps()
    curb.maps(maps)
    return maps
end
function set.values(f)
    local d=require("house.drawing")
    local x,z,p=5,0,0
    local run=0
    local morning=f>=1578
    local gus=vec(-10,0,1)
    if f<1040 then
        for _,a in ipairs{37,248,422,574,887} do
            if math.abs(f-a)<52 then
                x=(a==574 and .83 or a==37 and -.7 or 0)+(f-a)*.069
                p=1
            end
        end
    elseif f<1492 then
        x=.815+(1-ease(f,1045,1075))*2.71
        p=.97
    elseif f<1578 then
        local row=d.row("G",f)
        x,z,p,run=1.02,row.z,1-ease(f,1520,1548),1
    elseif f<1672 then
        local row=d.row("G",f)
        gus=vec(row.x,row.z,0)
    end
    return {morning=morning and 1 or 0,hunt={x,z,p,run},lamp=1-.94*ease(f,1492,1541),bang=f>=1488 and f<1492 and (1492-f)*.25 or 0,fugitives=gus}
end
return set
