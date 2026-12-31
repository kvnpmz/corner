local d=require("house.drawing")
local r=require("receiver")
local suite=require("suite")
local list=require("list")
local prop=require("props")
local hall=require("hall")
local cordon=require("cordon")
local warm=require("house.lights").inside
local landing={}
for k,v in pairs(warm) do landing[k]=v end
landing.cool={.67,.58,.56}
landing.sun={.45,.35,.81}
landing.warm={.54,.45,.41}
local set={street=true,sets={suite=suite.room,hall=hall.corridor,street=cordon.build},props={phone=r.handset},light={suite="inside",hall=landing,street="day"}}
function set.maps()
    local maps={fans=suite.wallpaper(),memo=list.paper(),
      lotion=d.sign("LOTION",420,194,"fff7cf","15444a","20675b"):grain(11),
      hotel=d.sign("GRAND HOTEL",1024,456,"163a3e","ffe1a0","ce9952",true):grain(17),
      roomno=d.sign("606",416,195,"432825","f5c570","efb865",true):grain(37),
      maid=d.sign("HOUSEKEEPING",816,172,"174f48","fff3ce","ffcc7a"):grain(84)}
    cordon.maps(maps)
    return maps
end
local function fob(m,p,side,angle)
    local a=side=="R" and d.grip(p,side,{1,2})+vec(0,-.006,.008)
        or d.grip(p,side,{2})+vec(.004,-.012,.001)
    m:at(a,ry(14),function(m) prop.keys(m,angle,side=="L" and -46 or 0) end)
end
function set.details(key,m,p)
    local f=p.frame
    if key=="M" and f<232 then
        m:at(d.grip(p,"R")+vec(-.031,.032,-.077),ry(26),prop.lotion)
    elseif key=="M" and f>=1014 and f<1116 then
        fob(m,p,"R",21*sin((f-1038)*.204)*exp(-.026*(f-1038)))
    elseif key=="G" and f>=1555 then
        fob(m,p,"L",19*sin((f-1557)*.21))
    end
end
function set.moving(m,f)
    local shot=d.shot(f)
    if shot.set=="suite" then
        r.flex(m,f)
        list.draw(m,f)
        if f>=232 then m:at({-.583,.832,.486},ry(28),prop.lotion) end
    elseif shot.set=="street" then cordon.move(m,f)
    elseif shot.set=="hall" then hall.move(m,f,shot.id=="released") end
end
set.car={street={pos={-.04,0,-1.29},rot=ry(84)}}
set.paint="siren.glsl"
function set.values(f)
    local outside=d.shot(f).set=="street"
    local gain=.58*ease(f,1082,1094)*(1-.69*ease(f,1218,1242))*(1-ease(f,1430,1470))
    if f>1554 then gain=0 end
    return {spill=outside and 0 or gain,phase=cordon.blue(f),yard=outside and 1 or 0}
end
return set
