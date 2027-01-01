local d=require("house.drawing")
local w=require("laundry")
local demo=require("demo")
local g=require("garage")
local u=require("upstairs")
local function garage(m)
    g.room(m)
    u.chute(m)
end
local function shadows(f)
    if d.shot(f).set=="flat" then return u.shadows(f) end
    return g.shadows()
end
local light={cool={.632,.634,.704},warm={.53,.411,.26},sun={-.13,.59,.89},haze={.76,.52,.31,.55},far={2.6,10},sky={.6,.72,.84},car={1,.99,1},street=0}
local set={paint="spark.glsl",extra=shadows,sets={garage=garage,flat=u.room},light={garage=light,flat='inside'},car={garage={pos={-.96,0,-2.47},rot=ry(68)}},props={gun=demo.pistol,plunger=demo.cap}}
function set.maps()
    local maps={
        parcel=d.sign("LAUNDRY",512,128,"ede2bd","20303c","b6894b"):grain(3),
        brand=d.sign("LIDO",336,100,"f1e7d4","23505a"):grain(3),
        lotion=d.sign("LOTION",480,192,"ffefd4","163946","e9915e"):grain(4),
        wash=d.sign("WASH",310,135,"172531","afd7ee"):grain(3),
        spin=d.sign("SPIN",310,135,"172531","ffd06c"):grain(4),
        done=d.sign("END",310,135,"182e2c","9efabe"):grain(4),
        sand=d.sign("SAND",320,144,"fae3b9","532a21","904834"):grain(4)
    }
    for i=1,4 do maps["apt"..i]=d.sign(({"2A","3B","4C","5D"})[i],376,168,"fff3d2","543220","b17148"):grain(5) end
    return maps
end
function set.moving(m,f)
    if d.shot(f).set=="flat" then return u.action(m,f) end
    u.delivery(m,f)
    w.wash(m,f)
    demo.sand(m,f)
end
function set.values(f)
    return {spark=({[0]=.83,[1]=.59,[2]=.25,[3]=.115,[4]=.036})[f-when("moment.bang")] or 0}
end
return set
