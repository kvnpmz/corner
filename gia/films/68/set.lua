local spray=require("spray")
local gear=require("gear")
local crew=require("crew")
local lake=require("basin")
local d=require("house.drawing")
local set={pose=crew.pose,sets={lake=lake.basin},paint="lake.glsl",light={cool={.65,.68,.79},warm={.69,.45,.27},sun={-.51,.68,.54},haze={.93,.61,.49,.47},far={5,33},sky={.44,.63,.78},car={1,1,1},street=0}}
function set.maps() return {label=gear.label(),hullid=d.sign("GIA   68",560,100,"852c16","ffdc91"):grain(4)} end
local height=gear.level
function set.moving(m,f)
    if f<1250 then m:part("dinghy",lake.dinghy) end
    gear.raft(m,f)
    local a,r=gear.pail(f)
    m:at(a,r,function() m:part("bucket",gear.bucket) end)
    lake.surface(m,height(f))
    spray.moving(m,f)
end
function set.values(f) return {swell=f/30,level=height(f),tied=ease(f,941,1112)} end
return set
