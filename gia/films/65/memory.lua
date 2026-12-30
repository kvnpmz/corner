local d=require("house.drawing")
local o=require("objects")
local aim=require('aim')
local mem={}
local function sight(m)
    m:part("scope",function()
        for j=0,63 do
            local function edge(t,r) return {r*cos(pi*t/32),r*sin(pi*t/32),0} end
            m:quad({edge(j,.199),edge(j,.55),edge(j+1,.55),edge(j+1,.199)},"090a16","flat",nil,nil,-1)
        end
        o.oval(m,0,0,.001,.201,.201,.005,"312536")
        o.oval(m,0,0,.001,.198,.198,.002,"957854")
        o.oval(m,0,0,.001,.025,.025,.0008,"1a1020")
        for i=0,3 do
            m:at({0,0,.001},rz(90*i),function()
                m:box({0,.115,0},{.0013,.169,.001},"1b1020","flat",1,-1)
                for j=1,4 do
                    m:box({0,.039+.03*j,0},{j%2==0 and .017 or .009,.0016,.001},"241b28","flat",1,-1)
                end
            end)
        end
    end)
end

local function inside(m,j)
    local c=j==1 and "572332" or "133853"
    m:ball({-.274,-.048,-.159},{.23,.291,.09},c,"cloth",11,.56,60)
    m:box({-.183,-.194,-.108},{.56,.073,.14},c,"cloth",3,60)
    m:box({0,.661,-.535},{2,1.8,.09},"152945","grain",3,60)
    m:ball({j==1 and .186 or -.186,.628,-.327},.098,"ffedc8","grain",24,.79,-1)
    for i=0,24 do
        m:ball({.427*sin(i*73),.61+.28*cos(i*43),-.326},.002+.002*abs(sin(i)),"f4dcae","flat",6,.5,-1)
    end
    if j==1 then
        m:box({0,0,-.236},{.95,.542,.1},"c46c41","plaster",2,60)
        m:tube({{-.157,-.179,-.072},{-.157,.089,-.072}},.012,"ce8e4d","metal",8,.6,8)
        m:lathe({-.157,.091,-.072},{{-.069,.074},{.038,.047},{.039,0}},"ffda87","rib",12,.3,-1)
        for _,s in ipairs{1,-1} do
            m:box({.02,s*.226,.203},{.77,.054,.093},"773a2b","elm",2,60)
            m:box({s*.26,0,.2},{.042,.492,.071},"bd7842","elm",1,60)
        end
    else
        m:box({0,0,-.278},{2,.59,.12},"e3b665","rib",2,60)
        for _,s in ipairs{1,-1} do
            m:box({0,s*.235,.192},{3,.115,.083},"bb3038","elm",2,60)
            m:box({0,s*.185,.235},{3,.023,.061},"f7cd94","metal",2,60)
            for i=0,1 do m:box({s*(.248+.62*i),0,.191},{.092,.422,.074},"993e36","elm",2,60) end
        end
        m:box({0,.327,.168},{3,.079,.12},"deedfe","plaster",3,60)
        for j=0,7 do m:box({.076*j-.32,-.228,.24},{.044,.061,.008},"e2ad59","metal",1,60) end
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

function mem.scope(m,p,f)
    local v=aim.pair(f)
    local u=aim.recoil(v,f)
    local x=v.person=="P" and -.039 or .039
    local at=p.H+vec(x+.058*v.direction*u,-.011-.117*u,.144)
    m:at(at,ry(v.direction*(8+24*u))*rx(4-33*u),function()
        m:tube({{0,0,0},{0,0,.17},{0,0,.207},{0,0,.26}},{.031,.035,.055,.055},"181c2a","metal",16,.65,8)
        for _,z in ipairs{.015,.208,.257} do
            local r=z<.1 and .036 or .057
            m:tube({{0,0,z},{0,0,z+.009}},r,"987650","metal",16,.65,8)
        end
        m:tube({{0,0,.26},{0,0,.269}},.05,"0c0d21","grain",16,.65,8)
        m:tube({{0,0,.269},{0,0,.27}},.041,"18536a","metal",16,.75,8)
        m:ball({-.013,.013,.27},{.018,.007,.004},"a8e0f2","flat",9,.65,-1)
        m:tube({{0,-.024,.144},{0,-.36,.144}},.015,"36333a","metal",10,.7,8)
    end)
end

function mem.draw(m,f)
    local v=aim.pair(f)
    local h=aim.height(v)
    if v.draw then
        local j=v.id=="lamp" and 1 or 2
        local x,y=aim.skip(v,f)
        m:at({.155+x,h+.278+y,0},function()
            m:part("carriage"..j,function() inside(m,j) end)
        end)
        if j==2 then
            for i=1,31 do
                local pt=vec(.155+(i*.179-f*.042)%1-.5,h+.278+(i*.137-f*.015)%.61-.31,.366+(i%7)*.014)
                m:tube({pt,pt+{.019,.009,0}},.0019,"effaff","flat",5,.5,-1)
            end
        end
        m:at({.155,h+.256,.562},sight)
    else
        for i=-7,7 do
            m:tube({{.155+.097*i,0,-.376},{.155+.097*i,2.7,-.376}},.081,i%2==0 and "661030" or "841831","cloth",10,.85,61)
        end
    end
    m:box({.155,h-.419,.629},{1,.843,.034},v.draw and "192c46" or "342032","plaster",2,60)
    for i=-3,3 do
        m:box({.155+.139*i,h-.23,.65},{.008,.44,.009},"7c6050","elm",1,60)
    end
    m:box({.155,h,1.84},{.67,v.draw and .069 or .009,.006},"151124","grain",1,-1)
    for _,s in ipairs{-1,1} do
        m:box({.155,h+s*(v.draw and .034 or .004),1.848},{.66,.002,.003},"c79055","grain",1,-1)
    end
end
return mem
