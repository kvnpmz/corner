local d=require("house.drawing")
local flare={fire=1656,cut=1664,sky={0,1.17,1.9,0,1.17+sin(rad(23)),1.9-cos(rad(23)),56}}
local bore=vec(.270,.078,.022)

--- The wrist carries the pistol up in an arc and takes the kick a beat before the shoulder.
function flare.pose(f)
    local t=f-flare.fire
    local lift=ease(t,-34,-13)
    local arc=sin(lift*pi)
    local kick=ease(t,0,2)-ease(t,2,10)
    local settle=ease(t,-13,-7)
    local w=vec(.744+.022*lift-.011*arc-.012*kick,
        .937+.389*lift-.013*settle-.034*kick+.004*cos(t*.21),
        .291-.082*lift+.045*arc-.016*kick)
    local angle=37+36*lift-1.7*settle+8*kick
    return w,ry(-49+35*lift)*rz(angle)*rx(-6+5*lift)
end

function flare.hold(f)
    local pos,r=flare.pose(f)
    local a=d.spec(pos,{.46,-1,.28},r*X,r*Z,"trigger")
    local pull=ease(f,flare.fire-5,flare.fire)-ease(f,flare.fire+6,flare.fire+14)
    a.thumb=vec(0,21,18)
    a.oppose=36
    a.curl[1]=vec(13+7*pull,28+10*pull,12+4*pull)
    a.curl[4]=vec(46,54,27)
    return a
end

--- Short safety orange barrel with a rolled lip, brass hinge and checkered black stock.
local function launcher(m)
    local ink="2d2531"
    local orange="ff6018"
    local brass="ffc66a"
    local z=bore.z
    m:at({.064,0,z},rz(-12),function()
        m:box(O,{.039,.134,.025},ink,"rib")
        m:box({0,-.057,0},{.062,.024,.045},"1f1b24","grain")
        m:box({0,-.063,0},{.061,.009,.046},orange,"grain")
        m:box({0,.053,0},{.053,.034,.031},"c13514","grain")
        for _,side in ipairs{-1,1} do
            m:ball({0,-.044,side*.022},.005,brass,"metal",7)
        end
    end)
    m:box({.087,.064,z},{.137,.051,.044},orange,"grain")
    m:box({.054,.085,z},{.067,.043,.056},"ed4012","grain")
    m:tube({{.038,.077,z},{.017,.096,z},{.004,.096,z}},.009,ink,"metal",7)
    m:tube({{.080,-.002,z},{.128,-.002,z},{.149,.003,z},{.157,.021,z},{.156,.044,z}},.0055,ink,"metal",8)
    m:at(bore,rz(-90),function()
        m:lathe(O,{{-.215,0},{-.215,.030},{-.201,.038},{-.19,.038},{-.186,.035},{-.019,.035},{-.016,.039},{-.004,.039},{0,.034},{0,.027}},orange,"grain",12,.37)
        m:lathe(O,{{0,.027},{-.054,.026},{-.054,0}},"2a1520","grain",12)
        m:lathe(O,{{-.084,.0357},{-.060,.0357}},"ffdb79","grain",12)
        m:lathe(O,{{-.029,.0356},{-.018,.0356}},"ae2815","metal",12)
        for i=0,2 do m:lathe(O,{{-.169+i*.013,.0368},{-.164+i*.013,.0368}},"c53815","grain",12) end
    end)
    m:box({.234,.117,z},{.017,.016,.012},ink,"metal")
    for _,s in ipairs{-1,1} do
        m:ball({.147,.037,z+.026*s},{.015,.015,.010},ink,"metal",10)
        m:ball({.147,.037,z+.032*s},.010,brass,"metal",10)
        m:box({.05,.061,z+.029*s},{.048,.009,.006},"6f2626","grain")
    end
end

function flare.muzzle(f)
    local w,r=flare.pose(f)
    return w+r*bore,r*X
end

function flare.draw(m,f)
    local w,r=flare.pose(f)
    local t=f-flare.fire
    m:at(w,r,function()
        m:part("flare",launcher)
        local x=.116-.006*ease(t,-5,0)
        m:tube({{.119,.043,bore.z},{x,.024,bore.z},{x+.003,.018,bore.z}},.004,"30202b","metal",6)
    end)
    if t<0 then return end
    local start,axis=flare.muzzle(flare.fire)
    if t<4 then
        local a=({1,.84,.55,.28})[t+1]
        m:at(w+r*bore,r,function()
            for i=0,10 do
                local h=i*2.4
                local u=vec(.068+.051*sin(i*4),.101*cos(h),.101*sin(h))
                m:tube({O,u*a},{.029*a,.001},i%2==0 and "ff7220" or "fff298","grain",5,.47,70)
            end
            m:ball({.047*a,0,0},{.078*a,.043*a,.045*a},"fffad2","grain",7,.6,70)
        end)
    end
    local tip=start+axis*(.094+.122*t)
    m:tube({start+axis*(.06*t),tip},{.004,.019},"ff5226","grain",7,.5,70)
    m:ball(tip,.034,"fff8ba","grain",8,.5,70)
    for i=1,19 do
        local p=start+axis*(.02+t*.042+.036*sin(i*12)*t)+vec(.011*cos(i*8),-.0021*t,.012*sin(i*4))*t
        local b=.008*(1-t/14)
        m:ball(p,{b,b*1.66,b},"ffca60","grain",5,.5,70)
    end
end

local axis=rx(23)
local scale=12/1203.66
local function sky(x,y,z) return vec(x*scale,y*scale,(z or 0)*scale) end
local function ember(m,p,r,tint,k)
    m:ball(p,{scale*r,scale*r*(k or 1),scale*r},tint,"grain",5,.55,70)
end
local function ascent(t)
    return sky((t-13)*12+3*sin(.5*t),100+(t-13)*(36-.51*t),8*t)
end

--- Each branch arrives at a letter as it catches fire.
local function branches(m,t)
    for row=0,2 do
        local n=row==2 and 6 or 4
        for i=1,n do
            local life=3+row*7+(i-.5)*1.32
            local step=(t-13)/life
            if step>0 and step<1.17 then
                local x=(i-.5-n*.5)*(n==6 and 97 or 126)
                local y=300-row*195
                local function place(u)
                    return sky(x*u+12*sin(i*5.2)*sin(u*pi),100+(y-100)*u+56*u*(1-u),140-126*u)
                end
                local k=1-ease(step,.84,1.17)
                local p=place(step)
                m:tube({place(step*.5),place(step*.78),p},{.001,.009*k,.021*k},"ff7e2c","grain",5,.5,70)
                ember(m,p,5.1*k,"ffffad")
            end
        end
    end
end

--- A single bright head climbs above the ridge, trailing red sparks on the way up.
local function climb(m,t)
    local age=t-13
    if age>22 then return end
    local head=ascent(math.min(t,13))
    if age<=0 then
        m:tube({ascent(t-6),ascent(t-2),head},{.013,.065,.129},"ff3616","grain",7,.5,70)
        ember(m,head,16,"ff6122",1.34)
        ember(m,head+sky(0,3,10),12,"fffabc",1.32)
    end
    local r=rng(109)
    for i=1,132 do
        local a=r:uniform(-3,12.8)
        local d=t-a
        local vx,vy=r:uniform(-2,2),r:uniform(-4,3)
        local life=r:uniform(9,22)
        local size=r:uniform(1.8,4.4)
        if d>0 and d<life then
            local p=ascent(a)+sky(vx*d+sin(a*3.8)*6,vy*d-.12*d*d,2)
            ember(m,p,size*(1-d/life),i%3==0 and "ff4025" or "ffd854",1.72)
        end
    end
end

--- The flare breaks into a fan of burning stars that drift apart and fall around the letters.
local function burst(m,t)
    local age=t-13
    if age<0 then return end
    local r=rng(1620)
    for i=1,94 do
        local a=i*2.4
        local vx=r:uniform(4.2,14)*cos(a)
        local vy=r:uniform(9,18)*sin(a)+2
        local s=r:uniform(1.9,4.55)
        local endTime=r:uniform(17,49)
        local z=r:uniform(-3,3)
        local function star(u)
            local flight=33*(1-exp(-u/33))
            return sky(vx*flight,100+vy*flight-.147*u*u,z*flight)
        end
        if age<endTime then
            local k=1-ease(age,endTime*.4,endTime)
            local p=star(age+1)
            if age<21 and i%2==0 then
                m:tube({star(math.max(0,age-4)),star(math.max(.5,age-1)),p},{.002,.011*k,.028*k},"ff9a40","grain",5,.5,70)
            end
            ember(m,p,k*s,i%3==1 and "ff442a" or "ffef8b",1.2)
        end
    end
    if age<7 then
        local p=sky(0,100,108)
        local k=1-ease(age,1,7)
        for i=1,12 do
            local a=i*2.4
            m:tube({p,p+sky(65*cos(a),93*sin(a),20)*k},{.132*k,.005},"ffb74b","grain",6,.5,70)
        end
        ember(m,p+sky(0,0,17),27*k,"ffffb1")
    end
end

--- A few falling cinders stay alive while the hot lettering floats downwind.
local function scatter(m,t)
    local r=rng(6608)
    for i=1,360 do
        local row=i%3
        local x=r:uniform(-1,1)*(row==2 and 287 or 242)
        local y=300-row*195+(i%2==0 and 1 or -1)*r:uniform(57,86)
        local d=t-19-7*row-x*.012-r:uniform(0,79)
        local life=r:uniform(9,28)
        local vx=r:uniform(-2,2)
        local vy=r:uniform(-2.6,3.8)
        if d>0 and d<life then
            local size=(1.8+1.6*abs(sin(i*9.4)))*sin(pi*d/life)
            local p=sky(x+.10*t+vx*d,y+vy*d-.16*d*d-.002*t*t,sin(i)*122)
            ember(m,p,size,i%3==1 and "ff4931" or "ffda76",1.55)
        end
    end
end

function flare.message(m,f)
    local age=f-flare.cut
    m:at(vec(0,1.17,1.9)-axis*Z*12,axis,function()
        climb(m,age)
        burst(m,age)
        branches(m,age)
        scatter(m,age)
    end)
end
return flare
