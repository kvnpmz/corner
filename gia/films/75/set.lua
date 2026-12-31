local d=require("house.drawing")
local cuffs=require("bonds")
local a=require("performance")
local lift=require("lift")
local office=require("clinic")
local kit=require("headset")
local panel=require("console")
local set={sets={clinic=office.clinic,doctor=office.doctor,cab=lift.build,bridge=cuffs.back,socket=panel.build},paint="glaze.glsl",light={clinic="inside",doctor="inside",cab="evening"},pose=a.pose}
function set.maps()
    local page=d.page(320,280,"391a23")
    page:fit("G",{37,18,283,262},"ffd787",true)
    local maps=office.maps()
    maps.level=page:grain(3)
    panel.maps(maps)
    return maps
end
function set.details(k,m,p)
    if k~="M" and k~="G" and k~="D" then lift.copy(m,p)
    elseif k=="M" and d.shot(p.frame).id=="reach" then
        local w=p.P["wrist.R"]
        local axis=norm(p.P["finger3-1.R"]-p.P["lowerarm01.R"])
        m:tube({w-.012*axis,w+.017*axis,w+.031*axis},{.047,.043,.038},"1b1b24","rib",24)
    elseif d.shot(p.frame).set~="cab" then kit.details(k,m,p) end
end
function set.values(f)
    return {lift=d.shot(f).set=="cab" and 1 or 0,surge=pulse(f,512,5)+pulse(f,729,5)+pulse(f,1018,6)}
end
function set.moving(m,f)
    local setname=d.shot(f).set
    if setname=="cab" then lift.move(m,f)
    elseif setname=="socket" then panel.move(m,f)
    elseif setname=="bridge" then cuffs.move(m,f,true)
    elseif setname=="clinic" and d.shot(f).id=="wires" then
        m:at(cuffs.position,function()
            cuffs.base(m)
            cuffs.move(m,f,false)
            m:box({0,-.463,0},{.106,.757,.131},"304854","metal")
        end)
    end
end
return set
