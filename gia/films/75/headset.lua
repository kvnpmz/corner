local d=require("house.drawing")
local kit={}
local charcoal,pearl,gilt,brass,glow="151c2c","b4d5ce","f1ad43","a45a20","ffb131"
local function ring(m,x,y,z,r,t,col)
    local pts={}
    for j=0,32 do
        local a=math.pi*j/16
        pts[#pts+1]={x+r*cos(a),y+r*sin(a),z}
    end
    m:tube(pts,t,col,"metal",7)
end
local function surgeon(m)
    m:lathe(O,{{.043,.101,.113,0,-.004},{.063,.112,.127,0,-.005},{.114,.112,.128,0,-.008},{.142,.103,.113,0,-.009},{.148,.058,.071},{.146,0}},"3c877b","cloth",24,.72)
    m:lathe(O,{{.036,.103,.119},{.04,.107,.124},{.063,.109,.127},{.064,.11,.127}},"182732","rib",24)
    m:at({.022,.083,.132},ry(17)*rx(-9),function()
        m:ball(O,{.054,.054,.011},"493126","metal",24)
        m:ball({0,0,.006},{.049,.049,.01},"b2c3c5","metal",24)
        ring(m,0,0,.012,.046,.003,"f2d6a7")
        m:ball({.007,.012,.011},{.036,.029,.005},"e1eadf","metal",16)
        m:ball({0,0,.016},{.011,.011,.004},"23262c","metal",16)
        ring(m,0,0,.017,.011,.0015,"926337")
    end)
    for _,s in ipairs{-1,1} do
        ring(m,s*.039,.002,.112,.028,.0029,"35252a")
        ring(m,s*.039,.001,.114,.028,.0012,"ffd484")
        m:tube({{s*.066,.004,.112},{s*.077,.005,.069},{s*.084,.001,.008}},.0027,"503324","metal",7)
        m:tube({{s*.002,-.044,.11},{s*.017,-.044,.109},{s*.032,-.048,.102},{s*.043,-.057,.09}},{.005,.009,.009,.004},"c5baa1","cloth",9)
        for j=1,5 do
            local x=s*(.004+j*.0048)
            m:tube({{x,-.041,.117-.004*j/5},{x+s*.011,-.05,.112-.007*j/5}},.0009,"7f766a","grain",4)
        end
    end
    m:tube({{-.012,.006,.113},{0,.01,.119},{.012,.006,.113}},.0026,"b2864e","metal",7)
end
local function transmitter(m)
    local path={}
    for j=-14,14 do
        local a=j*math.pi/28
        path[#path+1]={sin(a)*.127,.016+.169*cos(a),-.021}
    end
    m:tube(path,.013,charcoal,"rib",10)
    for i,x in ipairs(path) do path[i]={x[1]*1.007,x[2]*1.007,x[3]+.011} end
    m:tube(path,.004,pearl,"metal",7)
    for _,s in ipairs{-1,1} do
        m:ball({s*.098,.034,.017},{.027,.041,.045},charcoal,"rib",14)
        m:box({s*.124,.027,.019},{.025,.065,.074},"38606a","metal")
        m:box({s*.127,.027,.057},{.023,.047,.006},gilt,"metal")
        m:box({s*.127,.027,.061},{.015,.034,.004},charcoal)
        m:ball({s*.139,.026,.026},{.009,.022,.025},brass,"metal",12)
        m:tube({{s*.124,.052,.015},{s*.122,.105,-.018}},.005,gilt,"metal")
    end
    m:box({0,.181,-.018},{.098,.031,.063},charcoal,"grain")
    m:box({0,.184,.014},{.065,.019,.006},brass,"metal")
    for _,s in ipairs{-1,1} do m:ball({s*.041,.18,.015},.004,pearl,"metal",8) end
end
function kit.on(k,f)
    return f<(k=="M" and 929 or 1394)
end
function kit.details(k,m,p)
    local f=p.frame
    local doc=k=="D"
    local s=k=="M" and 1 or k=="G" and -1 or 0
    local c=doc and "db6046" or k=="M" and "ec9c31" or "47bfcb"
    local on=kit.on(k,f)
    local live=on and (doc and "ff5637" or k=="M" and "ffbf32" or "5efaff") or "2c3837"
    local r=p.R.head
    m:at(p.H,r,function()
        if doc then m:part("surgeon",surgeon) end
        m:part("reader",transmitter)
        for _,side in ipairs{-1,1} do
            m:box({side*.127,.026,.064},{.012,.029,.005},live,"grain",1,on and -1 or 0)
            m:ball({side*.145,.028,.027},{.007,.014,.014},live,"grain",10,.5,on and -1 or 0)
        end
        local n=math.floor(3+1.8*sin(f*.17)+1.2*sin(f*.53))
        for i=-2,2 do m:box({.012*i,.184,.018},{.008,.011,.003},i+2<=n and live or charcoal,"flat",1,on and -1 or 0) end
        m:tube({{0,.194,-.017},{0,.225,-.017}},.012,gilt,"metal",10)
        m:tube({{0,.221,-.017},{0,.244,-.017}},.01,c,"rib",10)
    end)
    local q=p.H+r*vec(0,.242,-.017)
    local x=doc and -.14 or s*.509
    m:tube({q,q+r*vec(0,.051,0),{x,doc and 2.12 or 1.839,.03},{x,2.4,.03},{x,3.24,.03}},.0088,c,"rib",10)
    if doc then
        m:at(p.S,p.C,function()
            m:box({.082,-.121,.153},{.109,.05,.009},"e6d1a2","metal")
            m:hang("doctor",.104,.044,{.082,-.121,.16},false,-1)
        end)
    end
end
return kit
