local d=require("house.drawing")
local t={at=vec(-.545,1.49,9.5)}
local ink,red,paper,brass,black="132634","cb3725","fff2c9","c69250","172331"
local function face()
    local p=d.page(864,864,"ebdcb3")
    for i=0,6 do
        local r=395-56*i
        p:ellipse({432-r,432-r,432+r,432+r},i==6 and red or i%2==0 and ink or paper)
    end
    for a=0,3 do
        local x,y=cos(pi*a*.5),sin(pi*a*.5)
        for i=0,4 do
            local u=366-i*56
            p:text(tostring(4+i),432+x*u,432+y*u,i%2==0 and paper or ink,30,nil,"mm")
        end
    end
    return p:grain(7)
end
local function lock()
    local p=d.page(850,920,"dea441")
    p:rectangle({21,18,829,902},nil,ink,8)
    p:rectangle({36,31,814,889},nil,paper,3)
    p:fit("LOCK",{166,86,684,280},ink)
    p:ellipse({235,284,615,664},ink,paper,10)
    p:ellipse({268,317,582,631},"ba853e","050e22",6)
    p:ellipse({284,333,566,615},"ffc763")
    p:fit("DOOR",{211,688,639,814},ink)
    return p:grain(6)
end
local function privacy()
    local p=d.page(720,450,"802638")
    p:rectangle({19,18,701,432},nil,brass,7)
    p:rectangle({31,27,689,423},nil,"d6b474",2)
    p:fit("DO NOT",{78,53,642,209},paper,true)
    p:fit("DISTURB",{49,226,671,388},paper,true)
    return p:grain(6)
end
function t.maps()
    return {face=face(),lock=lock(),private=privacy(),pass=d.sign("PASS",620,160,"24634e","fff8b9","b7d18c"):grain(5)}
end
local function housing(m)
    m:box({0,0,-.11},{1.22,1.33,.13},black,"metal")
    m:box({0,0,-.04},{1.145,1.26,.067},"814b32","elm")
    m:hang("face",1.08,1.08,{0,0,0})
    for _,s in ipairs{-1,1} do
        m:box({s*.591,0,.008},{.04,1.3,.084},brass,"metal")
        m:box({s*.476,.724,-.106},{.081,.358,.082},"53463b","metal")
        for _,y in ipairs{-.55,-.19,.19,.55} do m:ball({s*.591,y,.053},.014,"31252e","metal") end
    end
    m:tube({{-.59,.623,.054},{.59,.623,.054}},.05,black,"metal",14)
    m:box({0,-.765,-.063},{.785,.227,.094},black,"metal")
    m:box({0,-.765,-.011},{.751,.183,.016},"342f2d","grain")
end
function t.build(m)
    m:at(t.at,ry(180),housing)
end
function t.lift(f)
    local t0=when("moment.bang")
    return math.max(0,ease(f,t0+5,t0+17)-.055*pulse(f,t0+19,2.4))
end
function t.animate(m,f)
    local n=f-when("moment.bang")-1
    m:at(t.at,ry(180),function(m)
        local up=t.lift(f)
        local bottom=-.601+1.214*up
        if up<.997 then
            m:quad({{-.572,bottom,.034},{.572,bottom,.034},{.572,.61,.034},{-.572,.61,.034}},"ffffff","lock",{1,math.max(.001,(.61-bottom)/1.211)},nil,-1)
            m:tube({{-.57,bottom,.047},{.57,bottom,.047}},.024,brass,"metal",10)
            local h=math.max(0,n)/30
            if n<21 then
                m:at({.095*h, -4.91*h*h, .044+.59*h},rx(h*513)*ry(-130*h),function(m)
                    m:tube({{0,0,0},{0,0,.06}},.16,"891f20","metal",22,.42)
                    m:ball({0,0,.06},{.157,.157,.061},"ff3923","grain",22,.76,-1)
                    m:ball({-.046,.061,.112},{.047,.018,.004},"ffb577","grain",8,.6,-1)
                end)
            end
        end
        if n>=0 then
            for i=1,10 do
                local a=i*2.4
                m:ball({.039*cos(a),.043*sin(a),.009},{.022,.021,.004},"faf2d3","grain",6,.2)
            end
            m:ball({0,0,.016},{.05,.05,.006},"080f1c","grain",11,.15)
            if n<=17 then
                local dt=n/30
                for i=1,23 do
                    local phi=i*2.381
                    local v=vec(2.08*cos(phi),2.5*sin(phi),1.34)*(.57+.15*(i%6))
                    local a=vec(0,0,.165)+v*dt-4.91*dt*dt*Y
                    m:at(a,ry(i*51+n*16)*rz(i*24+n*18),function(m)
                        m:box(O,{.036,.064,.009},({paper,red,"ffa032"})[1+i%3],"grain",1,-1)
                    end)
                end
            end
        end
        if n>=20 then
            m:hang("pass",.718,.168,{0,-.765,.002},false,-1)
            for _,s in ipairs{-1,1} do
                m:ball({s*.464,-.765,0},.064,black,"metal")
                m:ball({s*.464,-.765,.021},.05,"adf277","grain",12,.64,-1)
            end
        end
    end)
end
return t
