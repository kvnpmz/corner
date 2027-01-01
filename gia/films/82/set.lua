local d=require("house.drawing")
local l=require("lake")
local shore=require("shore")
local snow=require("powder")
local set={
    sets={winter=shore.build},maps=shore.maps,paint="frost.glsl",
    light={cool={.61,.62,.755},warm={.62,.445,.307},sun={-.61,.65,.46},sky={.98,.693,.549},haze={.81,.715,.772,.72},far={6,55},car={1.03,.97,1.04},street=0},
    car=l.car
}

local function cloth(f)
    local a=.565+.331*sin((f-385)*.246)
    return vec(-.175*cos(a),.193+.012*sin(a),.63+.174*sin(a))+vec(-.21,.24,-.12)*ease(f,430,442),ry(deg(a))*rz(35)
end

local function scrub(p,f)
    local o,r=cloth(f)
    local hand=d.touching("R",o+r*vec(0,.015,0),{-.62,-1,-.6},{.59,-.63,.57},{.39,-.45,-.94},"cup","fingers")
    return d.repose(p,{R=hand})
end

local function play(p,f)
    local off=ease(f,655,661)
    local at,r=l.stone(math.min(f,657))
    local w=at+r*vec(-.048,.407+.092*off,-.092)
    local arm=d.spec(w,{-.84,.13,-.51},r*vec(.82,-.634,.06),r*vec(-.634,-.82,.036),"cup")
    return d.repose(p,{R=arm})
end

local function fire(p,f)
    local o,r=l.gun(f)
    local ready=d.spec(o+r*vec(-.163,.055,-.03),{.56,-1,-.35},r*X,r*Z,"trigger")
    local brace=d.touching("R",o+r*vec(-.046,.041,.023),{-.59,-1,-.58},r*vec(.94,.35,-.31),r*vec(-.33,.22,-1),"hold","fingers")
    return d.repose(p,{L=ready,R=brace})
end

local function seated(f)
    local c=l.car(f)
    local eye=ease(f,1363,1370)-ease(f,1518,1530)
    local answer=ease(f,1578,1606)
    local head=ease(f,1367,1383)-ease(f,1515,1531)
    local row=d.row("M",f)
    local channels={bx=-2,yaw=22*head+29*answer,gazeX=12*eye+11*answer,gazeY=-6+6*eye+8*answer,pitch=8*(1-head-answer)+1.5*pulse(f,1630,5),
        roll=-3*head,by=7*answer,bz=-2*head,blink=pulse(f,1361,2.6)+pulse(f,1634,2.3),brow=.12*pulse(f,1616,8)}
    for _,k in ipairs{"jaw","fric","round","wide"} do channels[k]=row[k] end
    return d.ride(f,true,c.controls,c.pos,c.rot,channels)
end

local positions={wax=scrub,launch=play,shot=fire}
function set.pose(k,f)
    if k=="M" and f>=1351 then return seated(f) end
    local p=d.crew(k,f)
    local pose=positions[d.shot(f).id]
    return pose and pose(p,f) or p
end
function set.details(k,m,p)
    if k=="M" and p.frame>=1351 then
        local c=l.car(p.frame)
        m:belt(p,1,c.pos+c.rot*vec(.022,.042,.076),c.rot)
    end
end

function set.moving(m,f)
    local id=d.shot(f).id
    snow.bank(m,f)
    snow.chips(m,f)
    snow.flurry(m,f)
    local p,r=l.stone(f)
    m:at(p,r,function() m:part("redstone",shore.rock) end)
    if f<675 then m:at({.232,0,.868},ry(-31),shore.lotion) end
    if id=="wax" then
        local o,q=cloth(f)
        m:at(o,q,function()
            m:ball(O,{.081,.027,.103},"ffc24f","grain",9)
            m:ball({.013,-.014,-.034},{.065,.027,.085},"f09b35","grain",9)
        end)
    end
    if id=="shot" then
        local o,q=l.gun(f)
        m:at(o,q,function() d.pistol("moment.bang",1.40)(m,f) end)
    end
end
function set.values(f)
    return {circle=rad(l.lap(f)),polish=ease(f,374,422),report=f<904 and 0 or .72*pulse(f,905,2.3)}
end
function set.extra(f)
    local p=l.stone(f)
    return {d.shadow({0,0,p.z},{.24+p.y*.21,.21+p.y*.12},.72/(1+3*p.y)),d.shadow({.232,0,.868},{.1,.074},.45)}
end
return set
