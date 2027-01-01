local d=require("house.drawing")
local lane=require("range")
local mobile=require("mobile")
local b={}
local function worn(p)
    local w=p.P["wrist.R"]
    local arm=norm(w-p.P["lowerarm01.R"])
    local front=vec(-.18,.9,.85)
    local n=norm(front-arm*dot(front,arm))
    return w-arm*.024,columns(arm,cross(n,arm),n)
end
local function lifted(f)
    return ease(f,90,106)-ease(f,175,200)+ease(f,413,435)-ease(f,478,502)+ease(f,1084,1106)-ease(f,1151,1171)
end
function b.on(f)
    return f>=106 and f<1060
end
local function wrist(f,p)
    local u=lifted(f)
    local bump=.007*sin(f*2.75)*((f>=107 and f<125 or f>=435 and f<449 or f>1038 and f<1060) and 1 or 0)
    local up=d.spec({-.314,1.248+.009*sin(f*.13)+bump,.36},{-1,-.75,.36},{.95,.035,-.26},{-.07,-.89,-.47},"loose")
    return d.blend(d.hang(p,-1),{u,up})
end
function b.wreck(f)
    local lift=ease(f,0,15)
    local u=ease(f,39,94)
    return mix(vec(-.161,1.324+.172*lift-.007*sin(f*.31),.306),vec(-.219,1.031,.527),u),ry(5-8*u)*rx(-11-79*u)*rz(-13+11*lift+8*u)
end
--- The white sleeve owns the turquoise handset all the way through.
function b.print(k,f)
    local x=k=="G" and -1 or 1
    local a=k=="G" and ease(f,1482,1507) or ease(f,1436,1459)
    local rise=k=="G" and ease(f,1467,1490) or ease(f,1423,1448)
    local pair=ease(f,1458,1487)
    local knock=ease(f,1671,1687)-.37*ease(f,1687,1696)
    local pos=vec(x*(.173-.091*pair-.028*knock),1.18+.174*rise+.005*sin(f*.157+x)-.004*x,.302-.032*(1-rise)+.006*sin(f*.11+x))
    local angle=-x*(78-70*a)
    return pos,ry(angle)*rx(-8+4*a)*rz(x*(2+3*(1-rise)+1*knock))
end
function b.choose(k,f)
    local x=k=="G" and -1 or 1
    local up=ease(f,k=="G" and 1332 or 1314,k=="G" and 1354 or 1336)
    local press=.009*pulse(f,k=="G" and 1384 or 1359,2)
    return vec(x*(.29+.182*up),1.11+.231*up-press,.325-.037*up),ry(-x*9)*rx(29-7*up)*rz(x*6)
end
local function hold(k,o,r)
    local x=k=="G" and -1 or 1
    local side=x==-1 and "L" or "R"
    local target=o+r*vec(x*.012,-.064,.008)
    return d.touching(side,target,{-x*.82,-1,-.35},r*vec(x*.94,.41,.08),r*vec(.1,.22,-1),"hold","fingers")
end
local function raised(k,f)
    local x=k=="G" and -1 or 1
    local side=x==-1 and "R" or "L"
    local o,r=b.print(k,f)
    local tip=o+r*vec(x*.002,-.076,.01)
    return d.touching(side,tip,{x*.81,-1,-.26},vec(-x*.92,.46,.085),vec(.09*x,.17,-1),"hold","fingers")
end
local function delivery(k,f,p)
    local x=k=="G" and -1 or 1
    local side=x==-1 and "L" or "R"
    local o,r=b.choose(k,f)
    local target=o+r*vec(-x*.012,-.037,.008)
    local grip=d.touching(side,target,{-x*.78,-1,.21},r*vec(x*.95,.12,.21),r*vec(.08,.1,-1),"hold","fingers")
    return d.blend(d.hang(p,-x),{ease(f,1295,1321),grip})
end
local function clerk(f,p)
    local arms={}
    for _,key in ipairs{"R","L"} do
        local x=key=="R" and 1 or -1
        local press=x==1 and (pulse(f,607,3)+pulse(f,1052,3)+.9*pulse(f,225,3)) or 0
        local point=x==1 and vec(.331,1.126-.057*press,.866) or vec(-.192,1.029,.929)
        local arm=d.touching(key,point,{x*.88,-1,.21},{x*.284,-.18-.35*press,-1},{0,-1,.24},x==1 and "point" or "flat",x==1 and "index" or "fingers")
        arms[key]=arm
    end
    return d.repose(p,arms)
end
local function send(k,f,p)
    local x=k=="G" and -1 or 1
    local o,r=b.choose(k,f)
    local hit=k=="G" and 1384 or 1359
    local gap=1-pulse(f,hit,3)
    local pt=o+r*vec(.003*x+.043*x*gap,-.037,-.009-.058*gap)
    local tap=d.touching(x==-1 and "R" or "L",pt,{x*.8,-1,.17},{-x,.46,.82},{.2*x,-1,.32},"point","index")
    return d.blend(d.hang(p,x),{ease(f,hit-30,hit-6),tap})
end
function b.pose(k,f)
    local p=d.crew(k,f)
    if k=="G" and f>=68 and f<91 then return lane.pose(f,p) end
    if k=="C" then return clerk(f,p) end
    local arm={}
    if k=="G" then
        arm.R=wrist(f,p)
        if f<106 then arm.L=hold("G",b.wreck(f)) end
    end
    local side=k=="G" and "L" or "R"
    if f>=1401 then arm[k=="G" and "R" or "L"]=raised(k,f)
    elseif f>=1295 then
        arm[side]=delivery(k,f,p)
        arm[k=="G" and "R" or "L"]=send(k,f,p)
    end
    return d.repose(p,arm)
end
function b.details(k,m,p)
    if k=="G" then
        local o,r=worn(p)
        m:at(o,r,function() mobile.watch(m,b.on(p.frame)) end)
    elseif k=="C" then
        m:at(p.S+p.C*vec(.092,-.034,.161),p.C*ry(19)*rz(2),function()
            m:box(O,{.125,.06,.008},"c28a46","metal")
            m:hang("badge",.12,.056,{0,0,.005})
        end)
    end
end
function b.draw(m,f,shot)
    if f<1401 then
        local o,r=b.wreck(f)
        m:at(o,r,function() mobile.draw(m,"237578","shattered") end)
        if f>=1295 then
            for _,k in ipairs{"M","G"} do
                local p,R=b.choose(k,f)
                m:at(p,R*ry(180),function() mobile.draw(m,k=="G" and "237578" or "ca6233",(k=="M" and f>=1359 or k=="G" and f>=1384) and "sent" or "send") end)
            end
        end
    else
        for _,k in ipairs{"M","G"} do
            local o,r=b.print(k,f)
            m:at(o,r*ry(180),function() mobile.draw(m,k=="G" and "237578" or "ca6233",nil,true) end)
        end
    end
end
return b
