local call=require("call")
local runner=require("runner")
local d=require("house.drawing")
local road=require("road")
local set={light={cool={.718,.68,.717},warm={.52,.405,.28},sun={-.25,.64,.71},sky={.6,.76,.82},far={5,36},haze={.88,.69,.51,.70},car={1,.96,.98},street=0},car=road.car}
local city=require("city")
set.street=true
set.sets={strip=city.strip,cross=city.cross,alley=city.alley}
set.moving=city.life
function set.pose(k,f)
 if k=="M" then return road.marv(f) end
 local p=d.crew(k,f)
 if k=="G" then return call.arms(p,f) end
 return runner.pose(p,f)
end
function set.details(k,m,p)
 if k=="T" then runner.details(m,p) end
 if k=="G" then
  local o,R=call.mobile(p.S,p.C,p.frame)
  m:at(o,R,function() call.phone(m,p.frame) end)
 end
end
function set.maps()
 local t={loot=d.sign("$",216,196,"e9ad4b","48251e","efae4d",true):grain(6)}
 city.maps(t)
 call.maps(t)
 return t
end
return set
