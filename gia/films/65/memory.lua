local d=require("house.drawing")
local o=require("objects")
local mem={}
local function sight(m)
    m:part("scope",function()
        for j=0,63 do
            local function edge(t,r) return {r*cos(pi*t/32),r*sin(pi*t/32),1.09} end
            m:quad({edge(j,.104),edge(j,.29),edge(j+1,.29),edge(j+1,.104)},"090a16","flat",nil,nil,-1)
        end
        o.oval(m,0,0,1.09,.106,.106,.004,"312536")
        o.oval(m,0,0,1.09,.102,.102,.001,"957854")
        o.oval(m,0,0,1.09,.019,.019,.00064,"1a1020")
        for i=0,3 do
            m:at({0,0,1.091},rz(90*i),function()
                m:box({0,.055,0},{.00081,.108,.001},"1b1020","flat",1,-1)
                for j=1,4 do
                    m:box({0,.02+.015*j,0},{j%2==0 and .011 or .006,.001,.001},"241b28","flat",1,-1)
                end
            end)
        end
    end)
end

local function inside(m,j)
    local c=({"572332","133853","361c25"})[j]
    m:ball({-.285,-.048,-.054},{.23,.291,.09},c,"cloth",11,.56,60)
    m:box({-.183,-.144,.013},{.56,.073,.14},c,"cloth",3,60)
    if j==1 then
        m:box({0,0,-.236},{.95,.8,.1},"d88752","plaster",2,60)
        m:tube({{-.22,-.149,0},{-.22,.123,0}},.015,"ce8e4d","metal",8,.6,8)
        m:lathe({-.22,.142,0},{{-.093,.128},{.068,.074},{.069,0}},"ffda87","rib",12,.3,-1)
        m:ball({.194,.607,-.327},.113,"ffedc8","grain",18,.79,-1)
        for _,s in ipairs{1,-1} do
            m:box({.02,s*.249,.203},{.77,.054,.093},"773a2b","elm",2,60)
            m:box({s*.327,0,.2},{.042,.492,.071},"bd7842","elm",1,60)
        end
    elseif j==2 then
        m:box({0,0,-.278},{2,1,.12},"e3b665","rib",2,60)
        for _,s in ipairs{1,-1} do
            m:box({0,s*.289,.192},{3,.158,.083},"bb3038","elm",2,60)
            m:box({0,s*.216,.235},{3,.029,.061},"f7cd94","metal",2,60)
            for i=0,1 do m:box({s*(.335+.739*i),0,.191},{.114,.422,.074},"993e36","elm",2,60) end
        end
        m:box({0,.399,.168},{3,.092,.12},"deedfe","plaster",3,60)
        for j=0,7 do m:box({.076*j-.32,-.29,.24},{.044,.061,.008},"e2ad59","metal",1,60) end
    else
        m:ball({0,-.036,-.236},{.46,.341,.21},"3c6557","metal",14,.6,60)
        m:tube({{0,.203,0},{0,.31,0}},.027,"222433","metal",9,.69,60)
        for _,s in ipairs{-1,1} do
            m:tube({{s*.17,.2,.159},{s*.247,.113,.159},{s*.261,-.12,.159},{s*.175,-.203,.159}},.033,"2f4244","metal",8,.73,60)
            m:ball({0,s*.197,.13},{.232,.052,.09},"2b4d48","elm",12,.6,60)
        end
        m:ball({.176,.203,.17},.027,"ff493b","flat",9,.69,-1)
    end
end

function mem.hand(m,key,side,at,dir,palm,shape,point)
    local p=d.perform({x=0,y=.96,z=0,seat=0})
    local arm=d.touching(side,{0,0,0},{0,-1,0},dir,palm,shape,point)
    local wrist=vec(at)+arm.wrist
    arm.wrist=vec(side=="R" and -.21 or .21,1.28,.23)
    d.repose(p,{[side]=arm})
    m:at(wrist-p.P["wrist."..side],function() m:hands(key,p,side) end)
    return wrist
end

function mem.draw(m,f)
    local j=f<485 and 1 or f<525 and 2 or 3
    local t=f-({442,485,525})[j]
    local skip=ease(t,25,37)
    local y=.006*sin(.36*t)-(({.598,.126,0})[j])*skip
    local x=.006*cos(t*.4)-(({.197,.68,0})[j])*skip
    m:at({x,y,0},rz((j==2 and -9 or 3)*skip),function()
        m:part("carriage"..j,function() inside(m,j) end)
        if j==3 then
            m:at({0,.297,.012},ry(t*29),function()
                m:box({0,0,0},{1.02,.016,.068},"151a2f","metal",1,60)
                m:box({0,0,0},{.06,.013,.98},"151a2f","metal",1,60)
            end)
        end
        local u=ease(t,1,15)
        m:at({.036,-.04,.076},rz(7*(1-u)),o.bottle)
        local wrist=mem.hand(m,"M","L",{-.251+.257*u,-.069,.142},{.96,.12,-.1},{0,0,-1},"cup","palm")
        m:tube({{-.437,-.129,.06},wrist},{.062,.035},"222135","cloth",10,.66,8)
    end)
    if j==2 then
        for i=1,38 do
            local pt=vec((i*.179-f*.059)%1-.5,(i*.137-f*.028)%.86-.41,.26+(i%7)*.031)
            m:tube({pt,pt+{.031,.012,0}},.003,"effaff","flat",5,.5,-1)
        end
    end
    sight(m)
end
return mem
