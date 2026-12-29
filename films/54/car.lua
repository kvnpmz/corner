local d=require("house.drawing")
local o=require("objects")
local linen=require("linen")
local car={}
local hub=vec(.37,.879,.318)
local knob=vec(-.088,.744,.407)
local tilt=rx(23)
local tau=2*math.pi

function car.plan(f)
    local z=math.max(0,f-1747)/47
    local distance=6.7*z*z
    return {pos={.096*distance,0,distance},rot=ry(8*ease(f,1747,1775)),controls={door_left=42*(1-ease(f,1563,1588)),travel=distance,wheel_spin=distance*169,front_steer=7*(ease(f,1745,1760)-ease(f,1774,1794))}}
end

local function white(f)
    local slide=ease(f,1592,1614)
    local at=mix(vec(.413,.778,-.015),vec(.557,.372,-.144),slide)
    return at+vec(.02,.025,.037)*sin(slide*math.pi),rx(14-7*slide)*ry(2+47*slide)*rz(-9+116*slide)
end

local function cloth(f)
    if f<1622 then
        local x,y,z=keys(f,{
            {1588,.351,.734,.041},{1598,.274,.709,.049},{1615,.203,.82,.138},{1622,.221,.995,.255}
        })
        return vec(x,y,z)
    end
    if f<1668 then
        local a,lift=keys(f,{{1622,151,.062},{1627,160,0},{1649,16,0},{1655,22,0},{1662,58,.031},{1668,81,.113}})
        local r=a*tau/360
        return hub+tilt*vec(.17*cos(r),.17*sin(r),-.041-lift)
    end
    local x,y,z=keys(f,{
        {1668,.397,1.094,.242},{1677,.183,.767,.175},{1697,.098,.718,.186},{1705,.036,.748,.304},
        {1715,-.077,.765,.38},{1721,-.105,.728,.379},{1726,-.079,.746,.38},{1736,.062,.689,.279},{1741,.163,.62,.074}
    })
    return vec(x,y,z)
end

local function driver(p,f)
    local arms={}
    if f<1669 then
        local at,r=white(f)
        local pick=at+r*vec(.034,-.135,.045)
        local u=ease(f,1611,1645)
        local v=ease(f,1652,1669)
        local place=mix(mix(pick,vec(.558,.712,.076),u),p.P["wrist.L"],v)
        local hand=mix(mix(r*vec(-.39,.92,0),vec(0,.66,.55),u),vec(0,.29,1),v)
        local palm=mix(mix(r*vec(0,0,-1),vec(-1,0,-.15),u),vec(-.98,-.21,-.08),v)
        arms.L=d.spec(place,{.55,-1,-.42},hand,palm,v>.65 and "wheel" or u>.44 and "loose" or "slab")
    end
    if f<1744 then
        local pos=cloth(f)
        local u=ease(f,1612,1629)
        local ready=ease(f,1667,1678)
        local v=ease(f,1682,1707)
        local rim=mix(vec(.11,.7,.7),vec(.21,.34,.87),ready)
        local fwd=mix(mix(vec(.66,.14,.73),rim,u),vec(-.61,.15,.85),v)
        local palm=mix(mix(vec(.49,.06,-1),vec(.05,-.78,.6),u),vec(-.64,-.48,-.42),v)
        local offset=vec(.003,-.006,-.038)
        arms.R=d.touching("R",pos+offset,{-.49,-1,-.46},fwd,palm,"hold","pinch")
    end
    return d.repose(p,arms)
end

local function passenger(p,f)
    if f<1678 or f>1725 then return p end
    local finger=knob+vec(.0,.001,0)
    local start=vec(-.222,.681,.056)
    local u=ease(f,1678,1692)
    local v=ease(f,1696,1711)
    local pos=mix(mix(start,finger,u),start,v)
    pos=pos+vec(-.018,.052,-.032)*sin((u-v)*math.pi)
    local fingerline=mix(vec(.17,.21,.95),vec(.68,-.061,.76),u-v)
    local arm=d.touching("L",pos,{.275,-1,-.38},fingerline,{.11,-1,.073},"point","index")
    return d.repose(p,{L=arm})
end

function car.pose(key,f)
    local plan=car.plan(f)
    local drives=key=="G"
    local down=ease(f,1562,1586)-ease(f,1726,1743)
    local check=ease(f,1687,1705)-ease(f,1727,1741)
    local row=drives and {pitch=down*16,yaw=-16*check,gazeX=-8*check,gazeY=-9*down,brow=-.21,smile=-.06} or {pitch=check*10,yaw=9*check}
    local p=d.ride(f,drives,plan.controls,plan.pos,plan.rot,row)
    if f>=1744 then return p end
    if drives then return driver(p,f) end
    return passenger(p,f)
end

function car.detail(key,m,p,f)
    local plan=car.plan(f)
    m:belt(p,key=="G" and 1 or -1,plan.pos,plan.rot)
end

function car.moving(m,f)
    local phone,turn=white(f)
    if f<1615 then
        m:at(phone,turn,function(m) o.phone(m,true) end)
    end
    if f<1742 then
        local r=rz(-8+13*sin(f*.11))*ry(180+69*ease(f,1606,1621)+83*ease(f,1616,1630)+28*ease(f,1630,1648))
        linen.wipe(m,f,cloth(f),r,phone,turn)
    end
    if f>=1692 then
        m:box({0,.746,.417},{.122,.036,.003},"eabe53","grain",1,-1)
        for i=-6,6 do
            m:box({i*.009,.748,.415},{.0018,i%2==0 and .014 or .009,.001},"4b2c1e","grain")
        end
        m:box({.026,.746,.414},{.0028,.027,.001},"aa2021","grain")
    end
end

return car
