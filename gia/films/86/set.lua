local remote=require("switch")
local d=require("house.drawing")
local chase=require("chase")
local block=require("block")
local mine=require("cellar")
local court=require("belfry")
local van=require("wagon")
local function section(m)
    block.street(m)
    mine.build(m)
end
local function law(m)
    block.street(m)
    court.tower(m)
end
local function lot(m)
    block.street(m)
    m:box({-5,-.117,5.976},{36,.222,8},"62596a","plaster",.66)
    m:box({-5,.033,2.137},{36,.062,.144},"dfbd7a","plaster")
    for i=-11,6 do m:box({i,.002,2.168},{.972,.045,.269},"a8836a","plaster") end
    m:box({-5,-.031,3.65},{36,.06,2.74},"957668","plaster",.77)
end
local set={paint="copper.glsl",street=true,sets={road=block.street,section=section,plan=lot,law=law,quay=lot,ride=lot},maps=block.maps,
light={cool={.60,.586,.685},warm={.69,.46,.295},sun={-.48,.68,.68},haze={.91,.676,.54,.49},sky={.63,.774,.909},far={5.5,27},car={1.08,.96,.978},street=0}}
function set.car(f)
    return chase.car(f)
end
local function driver(f)
    local car=chase.car(f)
    local a=d.row("M",f)
    local side=ease(f,1220,1244)-ease(f,1255,1279)+ease(f,1490,1534)
    local ahead=ease(f,1560,1578)
    local u={by=2-7*side,bx=2*pulse(f,1298,10),yaw=4-11*side+12*ahead,pitch=1+4*pulse(f,1565,8),roll=side-2*ahead,
        gazeX=3-15*side+16*ease(f,1555,1560),gazeY=-2-6*pulse(f,1559,9),
        blink=pulse(f,1226,2.2)+pulse(f,1551,2.45),brow=.133*pulse(f,1253,9)+.14*ahead,smile=.051*ahead}
    for _,k in ipairs{"jaw","fric","round","wide"} do u[k]=a[k] end
    return d.ride(f,true,car.controls,car.pos,car.rot,u)
end
function set.pose(k,f)
    if k=="M" and f>=1101 then return driver(f) end
    local p=d.crew(k,f)
    if k=="M" and f>=294 and f<=342 then return remote.pose(p,f) end
    if k=="M" and f>=815 and f<=881 then return court.arm(p,f) end
    return p
end
function set.details(k,m,p)
    if k=="M" and p.frame>=1101 then
        local car=chase.car(p.frame)
        m:at(car.rot*vec(0,.026,.008),function()
            m:belt(p,1,car.pos,car.rot)
        end)
    end
end
local handlers={
    law=court.draw,
    section=function(m,f) chase.draw(m,f) if f>1220 then van.draw(m,f) end end,
    quay=van.draw
}
function set.moving(m,f)
    if f>=294 and f<=342 then remote.draw(m,f) end
    local fn=handlers[d.shot(f).set]
    if fn then fn(m,f) end
end
function set.values(f)
    return {rig=chase.rig(f),spark=f==851 and .82 or f==852 and .35 or 0,below=d.shot(f).set=="section" and 1 or 0}
end
return set
