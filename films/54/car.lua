local d=require("house.drawing")
local o=require("objects")
local linen=require("linen")
local car={}
local hub=vec(.37,.879,.318)
local knob=vec(-.088,.744,.407)
local tilt=rx(23)
local tau=2*math.pi

function car.plan(f)
    local z=math.max(0,f-1752)/47
    local distance=6.7*z*z
    return {pos={.096*distance,0,distance},rot=ry(8*ease(f,1752,1780)),controls={door_left=42*(1-ease(f,1580,1593)),travel=distance,wheel_spin=distance*169,front_steer=7*(ease(f,1750,1765)-ease(f,1779,1799))}}
end

function car.white(f)
    local slide=ease(f,1597,1619)
    local at=mix(vec(.413,.815,-.015),vec(.557,.366,-.133),slide)
    return at+vec(.057,.046,-.015)*sin(slide*math.pi),rx(22-15*slide)*ry(2+47*slide)*rz(-9+116*slide)
end

local function cloth(f)
    if f<1627 then
        local x,y,z=keys(f,{
            {1593,.294,.787,.118},{1603,.263,.77,.131},{1620,.204,.851,.159},{1627,.221,.995,.255}
        })
        return vec(x,y,z)
    end
    if f<1673 then
        local a,lift=keys(f,{{1627,151,.062},{1632,160,0},{1654,16,0},{1660,22,0},{1667,58,.031},{1673,81,.113}})
        local r=a*tau/360
        return hub+tilt*vec(.174*cos(r),.174*sin(r),-.041-lift)
    end
    local x,y,z=keys(f,{
        {1673,.397,1.094,.242},{1682,.183,.767,.175},{1702,.098,.718,.186},{1710,.036,.748,.304},
        {1720,-.097,.778,.387},{1722,-.108,.768,.376},{1726,-.123,.742,.37},{1729,-.11,.75,.374},{1731,-.098,.761,.38},
        {1741,.062,.689,.279},{1746,.163,.62,.074}
    })
    return vec(x,y,z)
end

function car.fabric(f)
    local u=ease(f,1617,1634)
    local v=ease(f,1677,1713)
    local fwd=norm(mix(mix(vec(.66,.34,.89),vec(.11,.48,.87),u),vec(-.58,.16,.88),v))
    local palm=mix(mix(vec(.47,-.91,-.08),vec(.04,-.92,.51),u),vec(-.19,-.97,-.12),v)
    local turn=align(norm(fwd*dot(fwd,palm)-palm),fwd)
    local at=cloth(f)
    local grip=at-turn*vec(-.018,.026,.035)
    return at,turn,grip,fwd,palm
end

local function driver(p,f)
    local arms={}
    do
        local at,r=car.white(f)
        local pick=at+r*vec(.0055,-.145,.049)
        local u=ease(f,1616,1650)
        local v=ease(f,1661,1676)
        local place=mix(mix(pick,vec(.558,.712,.076),u),p.P["wrist.L"]+vec(.016,.002,-.03),v)+vec(.028,0,-.018)*sin(v*math.pi)
        local hand=mix(mix(r*vec(-.24,.92,0),vec(0,.66,.55),u),vec(0,.29,1),v)
        local palm=mix(mix(r*vec(.06,0,-1),vec(-1,0,-.15),u),vec(-.98,-.21,-.08),v)
        arms.L=d.spec(place,{.55,-1,-.42},hand,palm,v>.65 and "wheel" or u>.44 and "loose" or "slab")
    end
    do
        local _,_,grip,fwd,palm=car.fabric(f)
        local elbow=mix(vec(-1.12,-1,-.46),vec(-.49,-1,-.46),ease(f,1617,1634))
        arms.R=d.touching("R",grip,elbow,fwd,palm,"cup","pinch")
    end
    return d.repose(p,arms)
end

local function passenger(p,f)
    if f<1683 or f>1730 then return p end
    local finger=knob+vec(.0,.001,0)
    local start=vec(-.222,.681,.056)
    local u=ease(f,1683,1697)
    local v=ease(f,1701,1716)
    local pos=mix(mix(start,finger,u),start,v)
    pos=pos+vec(-.018,.052,-.032)*sin((u-v)*math.pi)
    local fingerline=mix(vec(.17,.21,.95),vec(.68,-.061,.76),u-v)
    local arm=d.touching("L",pos,{.275,-1,-.38},fingerline,{.11,-1,.073},"point","index")
    return d.repose(p,{L=arm})
end

function car.pose(key,f)
    local plan=car.plan(f)
    local drives=key=="G"
    local down=ease(f,1567,1591)-ease(f,1731,1748)
    local check=ease(f,1692,1710)-ease(f,1732,1746)
    local row=drives and {pitch=down*16,yaw=-16*check,gazeX=-8*check,gazeY=-9*down,brow=-.21,smile=-.06} or {pitch=check*10,yaw=9*check}
    local p=d.ride(f,drives,plan.controls,plan.pos,plan.rot,row)
    if f>=1749 then return p end
    if drives then return driver(p,f) end
    return passenger(p,f)
end

function car.detail(key,m,p,f)
    local plan=car.plan(f)
    m:belt(p,key=="G" and 1 or -1,plan.pos,plan.rot)
end

function car.cell(m,f)
    local phone,turn=car.white(f)
    m:at(phone,turn,function(m) o.phone(m,true) end)
end

function car.towel(m,f)
    local at,turn,grip=car.fabric(f)
    linen.wipe(m,f,at,turn,grip)
end

function car.moving(m,f)
    if f<1620 then car.cell(m,f) end
    if f<1747 then car.towel(m,f) end
    if f>=1697 then
        m:box({0,.746,.417},{.122,.036,.003},"eabe53","grain",1,-1)
        for i=-6,6 do
            m:box({i*.009,.748,.415},{.0018,i%2==0 and .014 or .009,.001},"4b2c1e","grain")
        end
        m:box({.026,.746,.414},{.0028,.027,.001},"aa2021","grain")
    end
end

return car
