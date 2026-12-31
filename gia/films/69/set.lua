local d=require("house.drawing")
local c=require("corner")
local fleet=require("fleet")
local duty=require("duty")
local street=require("house.street")
local day={cool={.61,.605,.73},warm={.69,.51,.26},sun={-.68,.73,.52},haze={.58,.693,.755,.675},far={2.4,22},sky={.65,.78,.89},car={1,.97,1},street=0}
local set={paint="procession.glsl",
    sets={street=c.now,archive=c.avenue,road=c.avenue,drive=c.nextblock},pose=duty.pose,light={street=day,road=day,archive=day,drive="day"},street=true,
    car={street={pos={-3.45,0,-3.97},rot=ry(31),controls={}}}
}
function set.maps()
    local maps={}
    street.textures(maps,"CAFÉ DU PARC")
    local p=d.page(260,470,"243a47")
    local body=d.perform({y=.96,seat=0,by=-10,yaw=3,rx=-.25,ry=1.25,lx=.31,ly=.91},0)
    local center=body.H+vec(0,-.186,0)
    p:paste(d.portrait("M",body,center+vec(-.37,.381,1.12),center,42,{.49,.62,.67},248),6,93)
    maps.replay=d.sign("CAM 04",332,98,"1b2a36","fdf5cc"):grain(3)
    p:fit("CAM 04",{12,13,202,76},"f9eac3")
    p:ellipse({221,34,241,54},"ff4533")
    p:rectangle({24,412,236,424},"eddfb4")
    maps.feed=p:grain(4)
    fleet.maps(maps)
    return maps
end
local function monitor(m,f)
    local eye,aim,angle=d.lens(f)
    local z=norm(eye-aim)
    local x=norm(cross(Y,z))
    local y=norm(cross(z,x))
    local h=.32*math.tan(angle*pi/360)
    local w=.5625*h
    m:at(eye-.32*z,mat(x,y,z).T,function()
        m:hang("replay",.422*w,.070*h,{-.62*w,.874*h,0},false,-1)
        m:ball({-.347*w,.875*h,0},.033*w,f%30<23 and "ff4c34" or "8f3e37","grain",8,.5,-1)
        for _,a in ipairs{-1,1} do for _,b in ipairs{-1,1} do
            m:box({a*.865*w,b*.936*h,0},{.117*w,.0047*h,.0001},"d2ddd6","grain",1,-1)
            m:box({a*.919*w,b*.897*h,0},{.008*w,.082*h,.0001},"d2ddd6","grain",1,-1)
        end end
    end)
end
function set.values(f)
    local sh=d.shot(f)
    local screen=sh.set=="archive" or sh.id=="arrival"
    return {playback=screen and 1 or 0}
end
function set.moving(m,f)
    local shot=d.shot(f)
    c.passers(m,f)
    if shot.set=="archive" or shot.id=="arrival" then monitor(m,f) end
    if shot.set=="road" or shot.set=="drive" or shot.id=="through" then
        if shot.id=="arrival" or shot.id=="through" then fleet.approach(m,f) else fleet.drive(m,f) end
    end
    for _,who in ipairs(shot.visible) do
        if who=="G" then local o,r=duty.phone(f) m:at(o,r,duty.case) end
    end
end
function set.extra(f)
    if d.shot(f).set=="street" then return {d.shadow({.487,0,.527},{.36,.35},.75),d.shadow({.487,.668,.527},{.266,.26},.68)} end
    if d.shot(f).set=="road" or d.shot(f).set=="drive" or d.shot(f).id=="through" then return fleet.shade(f) end
    return array{}
end
return set
