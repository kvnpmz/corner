local street=require("house.street")
local d=require("house.drawing")
local c={rank=vec(.487,.667,.527)}
local tar="34313a"
local orange="ff571c"
local ivory="ffe8bb"
--- A black rubber foot, two reflective rank bands and the dark opening in the rolled lip.
function c.cone(m)
    m:box({0,.027,0},{.472,.054,.472},"25212b","rib",3)
    m:box({0,.056,0},{.438,.02,.438},"553238","grain")
    local rings={{.064,.208},{.091,.209},{.103,.189},{.322,.151},{.423,.133},{.526,.115},{.628,.097},{.862,.055},{.873,.058},{.896,.057},{.90,.039}}
    for i=1,#rings-1 do
        local a,b=rings[i],rings[i+1]
        local colour=(i==4 or i==6) and "fff3d8" or i==2 and "e93c15" or orange
        m:tube({{0,a[1],0},{0,b[1],0}},{a[2],b[2]},colour,"grain",14,.55,0,nil,nil,false)
    end
    m:tube({{0,.875,0},{0,.899,0}},.04,"672922","grain",14)
end
local function stripes(m,width)
    m:box({0,0,0},{width,.155,.053},ivory,"elm",2)
    for i=1,math.floor(width/.29) do
        local x=-width/2+.29*i-.255
        m:quad({{x,-.077,.028},{x+.146,-.077,.028},{x+.248,.077,.028},{x+.102,.077,.028}},"e54727","plaster")
    end
end
function c.gate(m)
    for _,x in ipairs{-.74,.74} do
        m:box({x,.46,0},{.072,.92,.075},"164353","elm")
        m:box({x,.045,0},{.154,.09,.48},"23222a","metal")
        m:ball({x,.99,0},{.075,.087,.075},"ffb136","grain")
    end
    for _,y in ipairs{.765,.4} do m:at({0,y,.069},function() stripes(m,1.74) end) end
end
local function post(m)
    m:tube({{0,0,0},{0,.46,0},{0,.87,0},{0,3.8,0}},{.131,.104,.058,.043},"1c3941","metal")
    for _,y in ipairs{.1,.49,.86,3.53} do m:tube({{0,y,0},{0,y+.067,0}},y>0.7 and .074 or .128,"a27848","metal") end
    m:tube({{0,3.72,0},{0,3.81,0},{0,4.46,0}},{.075,.201,.313},"ffdd8f","grain",6)
    m:tube({{0,4.41,0},{0,4.53,0},{0,4.732,0}},{.359,.366,.038},"263842","metal",6)
    for i=1,6 do m:at(O,ry(i*60),function() m:tube({{0,3.8,.2},{0,4.44,.313}},.022,"223643","metal") end) end
end
local function broken(m)
    local r=rng(499)
    for i=1,21 do
        local a=6.283*i/21
        local x,z=.49*sin(a),.54*cos(a)
        m:ball({x,.002,z},{r:uniform(.05,.15),.018,r:uniform(.06,.165)},i%3==1 and "aa8876" or "37313a","plaster",6)
        if i%3==0 then m:tube({{x,.003,z},{1.23*x,.004,1.26*z},{1.25*x+.135,.004,1.45*z}},.012,"282837","plaster",4) end
    end
    m:ball({0,0,0},{.55,.021,.61},"272334","plaster",13)
    m:ball({0,.019,0},{.43,.01,.451},"4c6070","metal",9)
    m:ball({-.23,.03,.02},{.075,.004,.27},"9fa6a2","metal",6)
end
local function block(m,passing)
    m:box({-2,-.094,0},{40,.18,86},"655660","plaster",.62)
    for i=-8,8 do
        m:box({-4,.001,4.2*i},{.09,.002,2.11},"eab45c","plaster")
    end
    for _,x in ipairs{-7.79,-.365} do m:box({x,.001,0},{.08,.002,60},"d6b483","plaster") end
    local rand=rng(689)
    for _,side in ipairs{1,-1} do
        local edge=side==1 and 1.9 or -8.29
        m:at({edge,0,0},ry(side==-1 and 180 or 0),function()
            m:box({1.45,.042,0},{2.91,.084,80},"b1917c","plaster")
            m:quad({{0,.086,37},{2.9,.086,37},{2.9,.086,-37},{0,.086,-37}},"e0d2c4","setts",{1,25})
            for i=-24,24 do m:box({.025,.055,i*1.11},{.18,.11,1.097},"d6ba91","plaster") end
            for i=-3,3 do
                m:at({2.87,.09,i*8-1.7},ry(-90),function() street.building(m,(i+4+side*2)%9,rand,math.abs(i)>1) end)
            end
            for _,z in ipairs{-12.8,-3.42,6,15.4} do
                m:at({.28,.09,z},post)
                street.bouquet(m,{.62,.09,z+.39},rand,"ea452c",.55,11)
            end
        end)
    end
    for _,s in ipairs{-1,1} do
        for i=-1,1 do
            m:at({i*8-3,0,s*28},ry(s==1 and 180 or 0),function() street.building(m,4+i,rand,true) end)
        end
    end

    if passing then return end
    m:at({1.2,0,-1.04},ry(-13),c.gate)

    m:at({-2.98,0,-4.82},broken)
end
function c.avenue(m) block(m,false) end
function c.nextblock(m)
    block(m,true)
    for _,s in ipairs{-1,1} do
        for i=-3,3 do
            m:at({s==1 and 2.274 or -8.76,.09,7*i+1.2},ry(-90*s),function()
                m:tube({{0,0,0},{0,5.11,0}},.058,"29404b","metal")
                m:ball({0,5.111,0},.106,"c59355","metal")
                m:at({0,4.76,.019},rx(-25),function()
                    m:tube({{0,0,0},{0,0,1.508}},.033,"dfa859","metal")
                    m:at({0,-.413,.84},ry(-90),function() m:hang("flag",1.31,.8,{0,0,0}) end)
                    m:at({0,-.413,.84},ry(90),function() m:hang("flag",1.31,.8,{0,0,.005}) end)
                end)
            end)
        end
    end
end
function c.now(m)
    c.avenue(m)
    m:at({-1.26,0,-1.82},ry(21),c.gate)
    for _,x in ipairs{-6.55,-4.68,-2.84,-.9,.96} do m:at({x,0,-6.95},c.gate) end
    m:at(c.rank,ry(-8),function()
        m:box({0,-.331,0},{.481,.662,.481},"243b46","metal")
        m:box({0,-.023,0},{.52,.046,.52},"354652","metal")
        m:box({0,-.637,0},{.526,.06,.526},"292636","metal")
        m:at({0,-.187,.258},function() stripes(m,.48) end)
        m:at({0,-.376,.258},function() stripes(m,.48) end)
        c.cone(m)
    end)
end
function c.passers(m,f)
    for i=1,9 do
        local dir=i%2==1 and -1 or 1
        local z=(5.1*i+dir*f*.031)%36-18
        m:walker(i,f,{i%3==0 and -9.5 or 3.05+.58*(i%2),.09,z},dir==1 and 0 or 180,false,32+i%5)
    end
end
return c
