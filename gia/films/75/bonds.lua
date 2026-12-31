local d=require("house.drawing")
local h=require("inserts")
local cuffs={position=vec(0,.842,.294)}
local blue,steel,light,deep,red,brass,gold="304854","7c9197","c5d7d3","162333","bb3726","cd8b29","ffd251"
local function collar(m,a,b)
    for i=0,15 do
        local v=math.rad(a+(b-a)*(i+.5)/16)
        local r=rz(math.deg(v))
        m:box({.057*cos(v),.057*sin(v),0},{.014,.0138,.066},steel,"metal",1,0,nil,r)
        for _,s in ipairs{-1,1} do
            m:box({.057*cos(v),.057*sin(v),s*.031},{.017,.0138,.005},light,"metal",1,0,nil,r)
        end
        m:box({.065*cos(v),.065*sin(v),0},{.002,.0138,.032},blue,"metal",1,0,nil,r)
    end
end
function cuffs.base(m)
    m:box({0,-.133,.127},{.387,.08,.781},deep,"metal")
    m:box({0,-.095,.127},{.376,.017,.77},light,"metal")
    m:box({0,-.087,.127},{.361,.008,.749},"587875","plaster",2.3)
    for _,s in ipairs{-1,1} do
        m:box({.184*s,-.075,.127},{.009,.028,.755},light,"metal")
        m:box({.105*s,-.068,0},{.129,.032,.079},blue,"metal")
        m:at({.105*s,0,0},function() m:part("baseBand",function() collar(m,180,360) end) end)
        m:box({.162*s,0,0},{.025,.031,.071},blue,"metal")
        m:ball({.162*s,0,.035},{.01,.01,.005},light,"metal",12)
        m:ball({.162*s,0,.04},{.004,.004,.001},deep,"metal",10)
    end
    m:box({0,-.023,0},{.103,.135,.091},blue,"metal")
    m:box({0,.041,0},{.101,.009,.092},steel,"metal")
    m:lathe(O,{{.045,.042},{.051,.042},{.055,.036},{.055,0}},brass,"metal",24)
    m:lathe(O,{{.055,.031},{.056,.031},{.056,0}},deep,"metal",24)
    m:box({0,-.014,.048},{.079,.048,.009},deep,"metal")
    for _,s in ipairs{-1,1} do h.screw(m,s*.043,-.058,.047) end
    m:box({0,-.061,.298},{.194,.039,.419},"456368","metal")
    m:box({0,-.04,.298},{.18,.005,.406},"b0c8bc","metal")
    m:box({0,-.035,.298},{.163,.009,.392},"314852","grain",1.75)
    for _,s in ipairs{-1,1} do
        m:box({s*.09,-.03,.296},{.011,.03,.412},steel,"metal")
        m:box({s*.09,-.015,.296},{.006,.003,.412},light,"metal")
    end
end
local function key(m)
    h.arc(m,O,.026,0,360,.0065,gold)
    h.arc(m,vec(0,0,.005),.026,0,360,.0016,"fff0ad")
    m:box({-.069,0,0},{.092,.011,.01},gold,"metal")
    m:box({-.069,.004,.005},{.088,.002,.002},"fff1aa","metal")
    m:box({-.04,0,0},{.008,.019,.014},brass,"metal")
    m:box({-.101,-.008,0},{.027,.016,.01},gold,"metal")
    for _,x in ipairs{-.092,-.109} do m:box({x,-.018,0},{.009,.012,.01},gold,"metal") end
end
function cuffs.key(f)
    local x,y,z,a,b,t=keys(f,{
        {0,.038,-.023,.381,88,0,-6},{1255,.038,-.023,.381,88,0,-6},{1260,.046,-.021,.309,89,0,5},
        {1269,.052,-.021,.143,89,0,-5},{1273,.048,-.02,.125,89,0,1},{1279,.049,-.023,.134,89,0,-2},
        {1305,.049,-.023,.134,89,0,-2},{1319,.037,.159,.061,25,73,0},{1327,0,.202,0,0,90,0},
        {1331,0,.202,0,0,90,0},{1341,0,.122,0,0,90,0},{1344,0,.125,0,0,90,0},{1354,0,.125,0,0,90,-82}})
    return vec(x,y,z),ry(t)*rz(b)*rx(a),t
end
function cuffs.angle(f)
    return keys(f,{{0,0},{1356,0},{1363,109},{1367,99},{1372,104}})
end
function cuffs.move(m,f,macro)
    local opened=cuffs.angle(f)
    local a,r,t=cuffs.key(f)
    m:at({0,.056,0},ry(f<1320 and 0 or t),function()
        m:lathe(O,{{0,.026},{.002,.026},{.002,0}},"daa141","metal",24)
        m:box({.005,.003,0},{.032,.001,.009},"161422","flat")
        m:ball({-.007,.003,0},{.007,.001,.007},"191425","flat",14)
    end)
    local led=f<1355 and "ff4b26" or "45ffc7"
    m:box({0,-.014,.055},{.059,.017,.005},led,"flat",1,-1)
    for _,s in ipairs{-1,1} do
        m:at({s*.162,0,0},rz(-s*opened),function()
            m:at({-s*.057,0,0},function() m:part("upperBand",function() collar(m,0,180) end) end)
        end)
        if macro then
            local k=s<0 and "G" or "M"
            local side=s<0 and "L" or "R"
            local p=d.pose(k,math.min(f,1364))
            local w=p.P["wrist."..side]-cuffs.position
            local lift=ease(f,1365+(s+1)*2,1381+(s+1)*2)
            local pull=vec(s*.059*lift,.175*lift,-.068*lift)
            local elbow=p.P["lowerarm01."..side]-cuffs.position-pull*.47
            local shoulder=p.P["upperarm01."..side]-cuffs.position-pull
            m:at(pull-cuffs.position,function() m:hands(k,p,side) end)
            local cloth=s<0 and "f7f2e7" or "1a1922"
            m:at(pull,function()
                m:tube({shoulder,mix(shoulder,elbow,.77),elbow,mix(elbow,w,.23),mix(elbow,w,.52),
                    w+vec(0,0,-.075),w+vec(0,0,-.045),w+vec(0,0,.003)},
                    {.082,.068,.063,.061,.054,.048,.045,.035},cloth,"cloth",20)
                m:tube({w+vec(0,0,-.021),w+vec(0,0,.011)},.042,cloth,"rib",16)
            end)
        end
    end
    m:at(a,r,function() m:part("brassKey",key) end)
    if f>=1251 and f<=1266 then
        local x=ease(f,1255,1266)
        h.contact(m,"D","R",vec(.043,-.012,.409-.041*pulse(f,1259,4))+x*vec(0,.084,.126),{.03,-.44,-1},{0,-1,.17},"point","index",{0,.4,1})
    end
    if f>=1280 and f<1369 then
        local q=1-ease(f,1280,1304)+ease(f,1356,1369)
        local where=a+r*vec(.022,.004,0)+q*vec(.21,.101,.008)
        h.contact(m,"M","L",where,{-1,-.5,.1},{.18,-.16,1},"pinch","pinch",{1,.52,-.12})
    end
end
function cuffs.back(m)
    m:box({0,-.075,-.525},{2.5,1.8,.105},"244857","elm")
    m:box({0,-.712,.01},{2.5,1,1.9},"2b4552","plaster")
    cuffs.base(m)
end
return cuffs
