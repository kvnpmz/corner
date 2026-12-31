local o=require("office")
local d=require("house.drawing")
local p={}
local plum,teal,gold,navy="802e2e","205250","ebb958","1b253c"
local function hall(m)
    o.floor(m)
    m:box({0,.002,0},{1.95,.005,9},"96402e","cloth",1.3)
    for _,x in ipairs{-.873,.873} do
        m:box({x,.006,0},{.045,.004,9},gold,"cloth")
    end
    for _,s in ipairs{-1,1} do
        m:at({s*2.09,0,-1.24},function() o.panels(m,2.36) end)
        m:box({s*.914,1.24,-1.1},{.109,2.55,.26},teal,"elm")
        m:box({s*.845,1.24,-.962},{.034,2.53,.016},gold,"metal")
        m:box({s*.852,1.14,-1.764},{.036,2.31,1.202},"503929","elm")
        m:ball({s*1.124,1.822,-.926},{.086,.152,.087},"ffcb6d","grain",9,.42,-1)
        for _,y in ipairs{1.69,1.949} do m:ball({s*1.124,y,-.926},{.085,.047,.088},gold,"metal",8) end
    end
    m:box({0,3.394,-1.24},{1.897,2,.13},"d0995e","plaster")
    m:box({0,2.579,-1.09},{2.011,.522,.29},teal,"elm")
    m:box({0,2.286,-1.07},{2.121,.062,.291},gold,"metal")
    m:box({0,1.55,-4.48},{6,3.2,.19},"34585c","plaster")
    m:hang("seal",1.26,1.26,{0,1.6,-4.36})
    for j=-1,1 do
        m:box({1.81*j,2.876,-3.2},{1.49,.14,.076},"ffd38b","grain",1,-1)
    end
end
function p.pay(m)
    hall(m)
    o.sign(m,"pay",0,2.567,-.906,1.488,.363)
end
function p.exit(m)
    o.floor(m)
    m:at({0,0,.34},ry(180),function()
        for _,s in ipairs{-1,1} do
            m:at({s*2.02,0,0},function() o.panels(m,2.4) end)
            m:box({s*.811,1.207,.112},{.123,2.422,.191},teal,"elm")
            m:box({s*.746,1.182,.199},{.025,2.357,.021},gold,"metal")
        end
        m:box({0,2.927,0},{1.699,1.186,.136},"c3915f","plaster")
        m:box({0,2.519,.112},{1.758,.417,.175},teal,"elm")
        o.sign(m,"exit",0,2.53,.221,.758,.297)
        m:box({0,.004,0},{1.538,.009,.175},gold,"metal")
        m:box({0,3.113,-2.153},{5,.31,5},"52352e","plaster")
        m:box({0,1.684,-4.424},{7,3.39,.115},"253e47","plaster")
        m:hang("seal",1.24,1.24,{0,1.843,-4.351})
        for j=-2,2 do
            m:box({j*.86,.648,-4.282},{.768,1.32,.094},"2d5255","elm")
            m:box({j*.86,2.705,-4.282},{.768,.05,.094},gold,"metal")
        end
        for _,s in ipairs{-1,1} do
            m:box({s*1.484,1.566,-2.193},{.036,3.24,4.379},"38282c","elm")
            for j=1,6 do m:box({s*1.458,1.562,-j*.6},{.048,3.224,.187},"6d432d","elm") end
        end
    end)
end
function p.fraud(m)
    hall(m)
    o.sign(m,"fraud",0,2.567,-.906,1.736,.349)
end
function p.lift(m)
    o.floor(m)
    m:at({0,0,-1.234},function() o.panels(m,9) end)
    m:box({-.34,1.183,-.987},{1.829,2.418,.235},"393138","metal")
    for j=-1,1,2 do
        local x=-.34+j*.391
        m:box({x,1.108,-.868},{.769,2.216,.06},"9d7351","metal")
        m:box({x,1.108,-.835},{.683,2.133,.021},"bc9366","metal")
        for k=-1,1 do m:box({x+.064*k,1.138,-.82},{.026,1.462,.013},"7e523c","metal") end
    end
    o.sign(m,"lift",-.34,2.449,-.815,.795,.32)
    o.sign(m,"stairs",1.135,1.857,-.94,.917,.283)
    m:box({1.113,1.537,-.914},{.612,.082,.074},plum)
    for j=-1,1,2 do m:box({1.314,1.54+j*.085,-.915},{.251,.081,.073},plum,"grain",1,0,{0,0},rz(-j*44)) end
    m:box({.707,1.191,-.943},{.12,.238,.091},"483333","metal")
    for j=0,1 do m:ball({.707,1.146+.095*j,-.878},.034,gold,"metal") end
end
local function size(i) return .935+.034*(i%5) end
local function pass(m,id,t,pos,yaw,speed)
    local scale=size(id)
    local period=scale*(1.14+.097*(id%4))/speed
    m:walker(id,t,pos,yaw,false,period)
    return period
end
local staff={1,2,3,5,8,9,13,14}
local team={8,3,1,2,9,5,13,14}
local function group(m,f,shot)
    local delta=f-shot.start
    local side=shot.set=="lift"
    local ids=shot.set=="pay" and staff or team
    for j=1,6 do
        local lane=j%2==0 and 1 or -1
        local t=delta-(j-1)*12
        local at=side and {-1.12,0,.176+lane*.413} or {.375*lane,.005,.245}
        pass(m,ids[j],t,at,side and 90 or 0,.042)
    end
end
function p.watch(m)
    o.floor(m)
    m:box({0,1.52,-1.3},{7,3.12,.146},"1a2d35","metal")
    m:box({0,.774,-.54},{2.744,.104,.894},"422c27","elm")
    m:box({0,.382,-.676},{2.578,.709,.561},"261d27","elm")
    for j=1,4 do
        local x,y=(j%2==0 and .431 or -.431),j<=2 and 1.228 or 1.893
        m:box({x,y,-.866},{.839,.651,.573},"49575b","metal")
        m:box({x,y,-.569},{.79,.608,.064},"1f2330","metal")
        m:hang("feed"..j,.706,.508,{x,y+.006,-.532},false,-1)
        m:ball({x+.33,y-.279,-.532},.011,"f44117","grain",6,.4,-1)
    end
    o.sign(m,"monitor",0,2.396,-.621,1.749,.213)
    for i=-1,1,2 do
        m:box({i*1.08,1.481,-.693},{.407,2.95,.401},"1d2b30","metal")
        for j=1,11 do
            m:box({i*1.08,.46+j*.193,-.467},{.378,.178,.027},"46575b","metal")
            for k=1,4 do m:box({i*1.08-.134+.041*k,.451+j*.193,-.447},{.022,.036,.009},k==3 and "fe6755" or "55c974","grain",1,-1) end
        end
    end
    m:box({0,.868,-.277},{.664,.049,.252},"aaa27e","metal")
    for i=-6,6 do for j=1,4 do m:box({i*.046,.899,-.401+j*.048},{.041,.021,.042},"5b5652","metal") end end
end
local function vacant(m,t)
    m:at({.08,0,.486},ry(134-101*ease(t/55)),function()
        m:tube({{0,.055,0},{0,.461,0}},.054,"615759","metal")
        for j=0,4 do
            m:at(O,ry(j*72),function()
                m:tube({O+{0,.108,0},{.352,.075,0}},.036,navy,"metal")
                m:ball({.36,.044,0},.044,"1a1421")
            end)
        end
        m:ball({0,.491,0},{.348,.087,.321},"6a3827","cloth",16)
        m:box({0,.701,-.249},{.155,.535,.041},"413030","metal")
        m:ball({0,.903,-.258},{.317,.272,.082},"703625","cloth",12)
        m:box({0,.93,-.326},{.423,.121,.018},"21192b","grain")
        m:hang("security",.409,.109,{0,.928,-.336},true)
    end)
end
function p.street(m)
    m:box({0,-.052,1},{22,.093,17},"bca182","plaster")
    for i=-8,8 do for j=-3,11 do
        m:box({i*.818,-.034,j*.67},{.811,.068,.662},j%2==0 and "d6b994" or "cda889","plaster")
    end end
    m:box({0,2.849,-2.971},{18,5.701,.598},"bd8355","plaster",1.22)
    for i=-7,7 do m:box({i*1.2,1.73,-2.595},{1.182,3.49,.2},"c98b57","plaster") end
    for _,s in ipairs{-1,1} do
        for j=1,3 do
            local x=s*(.64+j*1.36)
            m:tube({{x,0,-2.24},{x,3.51,-2.24}},{.279,.212},"f3ce92","plaster",12,.18)
            for _,y in ipairs{.139,3.316} do m:box({x,y,-2.245},{.666,.264,.664},"daa868","plaster") end
        end
        m:box({s*.801,1.671,-2.404},{1.61,3.326,.173},"35282a","elm")
        for j=0,2 do m:box({s*(.3+j*.492),1.52,-2.292},{.04,2.985,.066},gold,"metal") end
        m:box({s*1.213,2.701,-2.191},{.477,.182,.085},"ffc183","grain",1,-1)
    end
    m:box({0,3.55,-2.18},{15,.699,.787},teal,"elm")
    o.sign(m,"agency",0,3.545,-1.75,5.627,.567)
    for j=0,2 do m:box({0,3.95+.095*j,-2.193},{15,.091,1.083+.227*j},j==1 and "934834" or "f0bf84","plaster") end
    for i=-4,4 do
        m:box({1.678*i,5.14,-2.603},{1.231,1.773,.262},teal,"elm")
        for k=-1,1 do m:box({1.678*i+.391*k,5.14,-2.443},{.026,1.771,.06},gold,"metal") end
    end
end
local function weight(m)
    m:tube({{-.116,0,0},{.116,0,0}},.021,"f5518a","metal",10)
    for s=-1,1,2 do
        m:tube({{s*.066,0,0},{s*.078,0,0},{s*.131,0,0},{s*.143,0,0}},{.047,.067,.067,.051},"ff4789","plaster",8,.27)
        m:tube({{s*.101,0,0},{s*.108,0,0}},.069,"ff9bbc","grain",8,.24)
    end
end
local function lead(m,t,period)
    local i=4
    local phase=t/period+.381*i
    local hip=.909+.021*cos(4*math.pi*phase)
    m:at({0,0,.044*t},ry(0)*size(i),function()
        m:at({0,hip+.662,.022},ry(11*sin(.063*t+i)),function()
            m:lathe(O,{{.039,.104,.121},{.082,.113,.128},{.143,.132,.138},{.163,.112,.121},{.169,0}},navy,"cloth",14)
            m:ball({0,.043,.108},{.122,.012,.091},"151829","metal",14)
            m:lathe(O,{{.074,.115,.13},{.087,.12,.132}},gold,"metal",16)
            m:ball({0,.116,.139},{.025,.028,.008},gold,"metal")
            for s=-1,1,2 do
                m:box({.043*s,-.001,.111},{.074,.034,.012},"15172b","metal",1,0,{0,0},ry(13*s))
                m:box({.031*s,.006,.121},{.034,.003,.005},"d2ab98","metal")
            end
            m:box({0,0,.115},{.027,.009,.009},navy)
            m:ball({0,-.056,.112},{.052,.013,.013},"382326","grain",8)
        end)
        m:box({0,hip+.314,.13},{.293,.088,.02},navy,"cloth")
        m:hang("security",.276,.068,{0,hip+.315,.142},false,-1)
        for s=-1,1,2 do
            local u=(phase+(s<0 and .5 or 0))%1
            local swing=ease(u,.5,1)
            local rot=rx(51*(1.14+.097*(i%4))*(.25-u+swing))
            local at=vec(s*.183,hip+.426,0)+rot*{s*.061,-.554,.088}
            m:at(at,rot*rz(-6*s),function() m:part("pinkbell",weight) end)
        end
    end)
end
function p.parade(m,t)
    local period=pass(m,4,t,{0,0,0},0,.044)
    for j,i in ipairs{1,2,3,5,8,9,13,14} do
        local depth=math.floor((j-1)/2)
        pass(m,i,t,{(j%2==0 and 1 or -1)*(.496+.039*depth),0,-1.093-depth*.941},0,.044)
    end
    lead(m,t,period)
end
function p.move(m,f,shot)
    if shot.set=="watch" then vacant(m,f-shot.start)
    elseif shot.set=="street" then p.parade(m,f-when("shot.champion.start")+12)
    else group(m,f,shot) end
end
return p
