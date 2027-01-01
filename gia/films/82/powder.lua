local l=require("lake")
local d=require("house.drawing")
local snow={}

local function track(m,k)
    local edge=l.foot
    local rise=0
    local sidel=-.695
    local sider=.796
    local darker="91a8c4"
    local white="fff8ef"
    for i=1,16 do
        local z=mix(l.foot,l.tip,i/16)
        local h=l.slope(z)*k
        m:quad({{sidel,rise,edge},{sidel,h,z},{sider,h,z},{sider,rise,edge}},white,"plaster")
        for _,x in ipairs{sidel,sider} do
            m:quad({{x,-.01,edge},{x,-.01,z},{x,h,z},{x,rise,edge}},darker,"plaster")
            m:quad({{x-.008,rise*.83,edge},{x-.008,h*.83,z},{x-.008,h,z},{x-.008,rise,edge}},"d6e2f2","plaster")
        end
        edge=z
        rise=h
    end
    m:box({.049,.48*k,l.tip-.018},{1.5,.965*k,.045},"a7c1d5","plaster")
    for _,x in ipairs{sidel,sider} do
        local a={}
        for j=0,8 do
            local z=mix(l.foot,l.tip,j/8)
            a[#a+1]=vec(x,l.slope(z)*k,z)
        end
        m:tube(a,.034,white,"grain",6)
    end
end

--- The bank folds toward the lane while airborne chunks hide the newly packed face.
function snow.bank(m,f)
    local t=f-when("moment.bang")-9
    local falls=ease(t,3,23)
    local k=ease(t,11,28)
    local r=rng(905)
    local white={"faf6f4","e8f2f7","d9e8ef","fff2e7"}
    local function lump(x,y,z,w,h,depth,id)
        m:ball({x,y,z},{w,h,depth},white[1+id%4],"plaster",8,.297)
    end
    for i=1,26 do
        local z=r:uniform(-1.95,.09)
        local x=r:uniform(1.52,3.17)
        local h=1.37*exp(-.56*z*z)
        local size=r:uniform(.43,.84)
        lump(x,.09+(h*.64+.11)*(1-falls),34.07+z,size,.29+size*(1-.84*falls),size*1.07,i)
    end
    local roll=ease(t,1,18)
    for i=1,9 do
        local x=1.72-.81*roll
        local z=34.61-r:uniform(.1,1.19)
        local size=r:uniform(.31,.65)
        lump(x-.43*roll,(1.63+.16*sin(i*3))*(1-falls)-k,z-.46*falls,size,size,size,i)
    end
    if t>3 and t<34 then
        local mass=ease(t,3,19)
        for i=0,21 do
            local u=i/21
            local h=.71*(1-ease(t,19,34))
            local z=34.4-(.32+2.21*u)*mass
            lump(1.2-mass*1.49,1.04-mass*1.18+h*.47,z,h,h*.96,h,i)
        end
    end
    if k>0 then
        track(m,k)
        for i=1,17 do
            local z=r:uniform(32.12,34.87)
            local a=r:uniform(.10,.32)*k
            lump(-.693,0,z,a,a*.56,a*1.6,i)
        end
    end
    if t>=0 and t<49 then
        for i=1,90 do
            local v=t-r:uniform(0,6)
            local size=r:uniform(.035,.241)
            local y=1.26+v*r:uniform(-.077,.16)-.0061*v^2
            local x=.98-v*r:uniform(.015,.128)
            local z=34.32+v*r:uniform(-.132,.073)
            if v>=0 and y>0 then lump(x,y,z,size,size*1.04,size,i) end
        end
        if t<5 then
            local s=(5-t)*.076
            m:ball({.49,1.18,34.21},{s*.57,s,s},"fff3b0","grain",8,.37,-1)
        end
    end
end

function snow.chips(m,f)
    local n=f-when("moment.down")
    local pop=f-when("moment.fly")
    local r=rng(7514)
    if n>=0 and n<=24 or pop>=-3 and pop<25 then
        local hit=n>=0
        local t=hit and n or pop+3
        for i=1,38 do
            local x=r:uniform(-.18,.18)+r:uniform(-.032,.032)*t
            local y=math.max(0,r:uniform(.011,.084)*t-.0045*t^2)
            local z=r:uniform(-.05,.1)+r:uniform(-.033,.046)*t
            if not hit then y=y+.961-.0022*t*t end
            local a=r:uniform(.007,.027)
            if y>0 then m:ball({x,y,z+(hit and 39.7 or 34.61)},{a,a*.7,a*2},"fff6d9","grain",5,.11) end
        end
    end
end

function snow.flurry(m,f)
    local id=d.shot(f).id
    if id=="circle" or id=="proof" or id=="ignition" or id=="quote" then return end
    local z=0
    if f>800 and f<1087 or id=="stopped" then z=34 end
    local r=rng(8732)
    for i=1,117 do
        local x=r:uniform(-5,5)+.57*sin(.021*f+i*.37)
        local y=(r:uniform(0,4)-f*r:uniform(.004,.016))%4
        local depth=z+r:uniform(-7,-.42)
        local radius=r:uniform(.004,.025)
        m:ball({x,y,depth},radius,"f4f1eb","grain",4,.25,-1)
    end
end
return snow
