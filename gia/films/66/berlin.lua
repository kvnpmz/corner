local d=require("house.drawing")
local b={target=vec(2.16,1.132,-.031),muzzle=vec(.108,.1197,0)}
local green,lip,night="254451","537071","131d29"
--- A bracket stands past the near corner of the van, clear of the passenger compartment.
local function shackle(m)
    m:tube({{-.049,.05,0},{-.049,.109,0},{-.032,.134,0},{0,.147,0},{.032,.134,0},{.049,.109,0},{.049,.05,0}},.013,"d6c496","metal",10)
    m:box(O,{.173,.128,.077},"e9a039","metal",1.7)
    for _,y in ipairs{-.053,.053} do m:box({0,y,.04},{.174,.009,.009},"ffce6b","metal") end
    m:ball({0,.009,.039},{.017,.017,.003},"472b26")
    m:box({0,-.011,.039},{.017,.036,.006},"472b26")
    m:box({-.087,0,0},{.005,.112,.074},"f7bb52","metal")
end
function b.city(m)
    m:box({0,-.062,0},{34,.12,22},"50455a","plaster",.4)
    for i=-5,5 do
        local x=i*3.6
        local hgt=5.4+i%4
        local tint=({"a86551","c8966e","8b7370"})[1+i%3]
        local function facade()
            m:box({0,hgt*.5,0},{3.57,hgt,2.4},tint,"plaster",1.4)
            for j=0,3 do
                for _,s in ipairs{-.98,.03,1.04} do
                    local y=j*1.79+1.19
                    m:box({s,y,1.2},{.714,1.26,.117},"402f42","elm")
                    m:box({s,y,1.266},{.598,1.14,.018},(s*10+i+j)%3<1 and "f8b465" or "404964","grain")
                    m:box({s,y,1.284},{.033,1.15,.048},"352937")
                    m:box({s,y+.19,1.284},{.60,.038,.048},"352937")
                    m:box({s,y-.671,1.26},{.87,.085,.24},"d89976","plaster")
                end
            end
        end
        m:at({x,0,-5},facade)
        m:at({-5,0,x},ry(90),facade)
    end
end
function b.van(m)
    b.city(m)
    m:box({3.1,.29,-1.68},{1.68,.27,3.52},night,"metal")
    m:box({3.1,.376,.21},{1.92,.177,.22},lip,"metal")
    for _,x in ipairs{2.325,3.815} do
        m:box({x,1.33,-1.697},{.132,1.88,3.55},green,"metal")
        m:box({x,1.34,.09},{.151,1.874,.084},lip,"metal")
        m:box({x,.565,.146},{.125,.12,.04},"c43d27","grain")
    end
    m:box({3.12,1.33,-1.89},{1.66,1.88,.25},night,"metal")
    m:box({3.054,2.26,-1.58},{1.752,.21,3.493},green,"metal")
    m:box({3.47,1.23,.01},{.51,1.79,.14},green,"metal")
    m:box({2.293,1.229,.061},{.337,.057,.071},"8e8068","metal")
    m:box({2.158,1.218,.015},{.047,.12,.127},"725439","metal")
    m:box({3.078,2.087,.121},{1.507,.341,.102},green,"metal")
    m:hang("van",.63,.161,{2.807,2.149,.176},false,-1)
    m:hang("prison",.821,.108,{2.807,2.004,.176},false,-1)
end
function b.angle(f)
    return 96*(ease(f,1230,1247)-ease(f,1277,1294))
end
function b.door(m,f)
    m:at({3.265,0,.122},ry(b.angle(f)),function()
        m:box({-.456,1.16,0},{.912,1.519,.094},green,"metal")
        for _,x in ipairs{-.881,-.042} do
            m:box({x,1.169,.048},{.045,1.46,.034},lip,"metal")
            for i=0,9 do m:ball({x,.549+.14*i,.069},.01,"969185","metal") end
        end
        m:box({-.455,1.748,.049},{.683,.216,.027},night,"metal")
        for i=0,6 do m:box({-.739+.093*i,1.748,.071},{.018,.217,.022},lip,"metal") end
        m:box({-.455,1.409,.048},{.681,.321,.013},"203949","metal")
        m:box({-.755,1.087,.073},{.045,.181,.049},"ccb37a","metal")
        m:box({-.694,1.087,.098},{.151,.037,.042},"d2ac66","metal")
        m:box({-.50,.58,.05},{.806,.088,.01},"c1975d","metal")
    end)
    local u=math.max(0,f-1213)/30
    m:at(b.target+vec(u*.49,-4.91*u*u,.11*u),rz(-287*u)*ry(u*214),shackle)
    if u>0 and u<.39 then
        for j=1,22 do
            local a=j*2.4
            local vel=vec(cos(a),sin(a),.29)*(j%4*.42+.9)
            local q=b.target+u*vel-4.91*u*u*Y
            m:tube({q,q-vel*.024},.0028,"ffe189","grain",5,.4,-1)
        end
    end
end
local function lotion(m)
    m:lathe(O,{{-.106,0},{-.104,.049,.035},{-.093,.054,.038},{.061,.054,.038},{.076,.047,.034},{.091,.025},{.092,0}},"fff4d7","grain",16,.65,0,nil,nil,nil,0,.47)
    m:tube({{0,.09,0},{0,.114,0}},.027,"238781","grain",14)
    m:tube({{0,.114,0},{0,.121,0}},.027,"ffbf67","grain",14)
    for _,y in ipairs{.001,.056} do
        m:lathe(O,{{y,.055,.039},{y+.006,.055,.039}},"236e6b","grain",16,.51,0,nil,nil,nil,0,.47)
    end
    m:hang("label",.099,.046,{0,.031,.04},false,-1)
end
function b.bottle(f)
    local u=ease(f,1274,1291)
    return vec(2.615+.049*u,1.607-.44*u+.01*pulse(f,1261,6),.016-.09*u),rz(3+6*u)
end
--- Transform the ready hand and its brace together, then free the brace for the wheel.
function b.pistol(f)
    local lower=ease(f,1220,1230)
    local kick=pulse(f,1215,1.33)
    if f<=1213 then kick=0 end
    local R=rz(12*kick-67*lower)
    local back=ease(f,1214,1226)
    local o=vec(.858-.243*back-.048*kick,1.0123-.275*lower,-.031+.049*back)
    return o,R
end
function b.press(f)
    return pulse(f,1303,2.1)+ease(f,1308,1312)
end
function b.pose(k,f,p)
    if k=="G" then
        local u=ease(f,1214,1228)
        local push=b.press(f)
        p=d.ride(f,true,{},O,ry(0),{by=20-14*u,bx=-3+5*push,yaw=43+13*u,pitch=-3+3*push,roll=-3+3*push,gazeX=19,gazeY=2,brow=.15+.43*push,blink=pulse(f,1216,2)})
        local o,r=b.pistol(f)
        local ready=d.spec(o+r*vec(-.163,.055,-.03),{.43,-1,-.72},r*X,r*Z,"trigger")
        local brace=d.touching("R",o+r*vec(-.046,.041,.023),{-.5,-1,.72},r*vec(.94,.35,-.31),r*vec(-.33,.22,-1),"hold","fingers")
        local horn=d.touching("R",vec(.37,.983-.072*push,.152+.106*push),{-.5,-1,0},{.24,.7,.6},{.08,-.48,.93},"fist","fingers")
        return d.repose(p,{L=ready,R=d.blend(brace,{u,horn})})
    end
    local o,r=b.bottle(f)
    local jar=d.touching("R",o+r*vec(-.004,-.058,.037),{-.66,-1,-.17},r*vec(.95,.07,.12),r*vec(.14,.1,-1),"hold","fingers")
    local up=ease(f,1235,1253)
    local take=ease(f,1266,1278)
    local finger=d.spec(vec(2.973,1.351+.181*up,.076-.03*up),{1,-1,-.09},{.04,1,0},{.32,0,1},"point")
    local handle=vec(3.265,1.435,.122)+ry(b.angle(f))*vec(-.259,0,-.096)
    local pull=d.touching("L",handle,{1,-1,-.1},{.8,.41,.25},{.05,0,1},"cup","fingers")
    return d.repose(p,{R=jar,L=d.blend(finger,{take,pull})})
end
function b.moving(m,f)
    if d.shot(f).set=="car" then
        if f<1232 then
            local o,r=b.pistol(f)
            m:at(o,r,function() d.pistol(1213,1.18)(m,f) end)
        end
    else
        b.door(m,f)
        if f>=1231 and f<1296 then
            local o,r=b.bottle(f)
            m:at(o,r,lotion)
        end
    end
end
return b
