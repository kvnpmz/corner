local d=require("house.drawing")
local b=require("service")
local deluxe=require("deluxe")
local shop=require("shop")
local window=require("window")
local interior={cool={.544,.527,.574},warm={.559,.435,.342},sun={-.45,.67,.653},haze={.21,.118,.071,.4},far={2.6,5.73},sky={.21,.24,.35},car={1,1,1},street=0}
local set={
    pose=b.pose,details=b.details,
    sets={shop=shop.room,mirror=function(m) shop.room(m) shop.glass(m) end,street=shop.street,window=window.wall},
    light={shop=interior,mirror=interior,street="day",window=interior},
    car={street={pos={.25,0,.022},rot=ry(50)}},paint="lacquer.glsl"
}
function set.maps()
    return {deluxe=d.sign("DELUXE",830,218,"173336","d0a15b","9a6e3b",true):grain(6),
        barber=d.sign("BARBER SHOP",1420,206,"142f35","ffe4a6","c59556",true):grain(5),
        open=d.sign("OPEN",324,130,"a22a31","fffad2","eed089"):grain(4),
        closed=d.sign("CLOSED",864,261,"8d2835","ffe9b8","edc784",true):grain(5)}
end
function set.moving(m,f)
    local name=d.shot(f).set
    if name=="street" then shop.pole(m,-.755,1.61,-1.55,.745,f)
    elseif name=="window" then window.blind(m,f)
    else deluxe.chair(m,f) end
end
function set.values(f)
    local name=d.shot(f).set
    local t=f-when("moment.bang")
    return {salon=(name=="shop" or name=="mirror") and 1 or 0,silver=name=="mirror" and 1 or 0,flare=t==0 and 1 or t==1 and .46 or 0,glow=name=="window" and (1-ease(t,4,26)) or 0}
end
return set
