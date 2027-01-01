local d=require("house.drawing")
local t=require("target")
local r={}
local gold,edge,night,wine,green,cream,wood="d99746","f6bf64","192733","a82731","215057","f6d498","703d29"
local function badge()
    local p=d.page(630,620,"143339")
    for i=0,2 do
        local x=65+32*i
        p:polygon({{x,176-i*32},{315,252-i*32},{630-x,176-i*32},{630-x-9,199-i*32},{315,275-i*32},{x+9,199-i*32}},gold)
    end
    p:ellipse({200,78,430,308},night,edge,10)
    for i=0,2 do
        local a=28*i
        p:ellipse({233+a,111+a,397-a,275-a},i==2 and wine or nil,cream,9)
    end
    p:fit("GIA",{65,320,565,501},cream,true)
    p:rectangle({75,534,555,546},gold)
    p:rectangle({134,561,496,569},gold)
    return p:grain(8)
end
local function dial()
    local p=d.page(520,520,"172534")
    p:ellipse({5,5,515,515},"fae6b7",gold,9)
    for i=1,60 do
        local a=pi*i/30
        local u,v=sin(a),-cos(a)
        local z=i%5==0 and 205 or 227
        p:line({260+235*u,260+235*v,260+z*u,260+z*v},night,z==205 and 10 or 4)
        if i%5==0 then p:text(tostring(i//5),260+u*165,260+v*165,night,56,nil,"mm") end
    end
    p:line({260,260,256,132},night,17)
    p:line({260,260,218,63},night,11)
    p:ellipse({244,244,276,276},wine)
    return p:grain(5)
end
function r.maps()
    local q=t.maps()
    q.dial=dial()
    q.emblem=badge()
    q.closed=d.sign("CLOSED",766,212,"8e2327","ffedbb","db9d58",true):grain(6)
    q.lotion=d.sign("LOTION",500,180,"ffefc1","124044","187675"):grain(5)
    q.agency=d.sign("G I A",640,198,"19363a","efbd75","c99252",true):grain(6)
    for i=1,3 do q["lane"..i]=d.sign("0"..i,272,224,"214850",cream,gold):grain(6) end
    return q
end
local function locker(m)
    m:box(O,{.475,2.12,.195},night,"metal")
    m:box({0,0,.11},{.452,2.066,.048},green,"metal")
    for _,y in ipairs{-.78,.78} do
        for i=0,4 do m:box({0,y+i*.037,.143},{.28,.017,.018},"102733","metal") end
    end
    m:box({0,.524,.143},{.19,.102,.021},gold,"metal")
    m:box({0,.524,.156},{.154,.068,.013},"edd6ae","plaster")
    m:box({.147,.137,.16},{.045,.245,.056},night,"metal")
    m:tube({{.143,.092,.184},{.143,.092,.221},{.143,.243,.221},{.143,.243,.184}},.012,edge,"metal")
    for _,y in ipairs{-.81,.61} do m:box({-.222,y,.133},{.012,.18,.03},"9a6551","metal") end
end
local function dome(m)
    m:tube({{0,0,0},{0,-.22,0}},.018,night,"metal")
    m:lathe(O,{{-.29,.144},{-.235,.074},{-.194,.044},{-.193,0}},green,"metal",16)
    m:ball({0,-.293,0},{.132,.044,.132},"ffe1ab","grain",14,.64,-1)
    m:lathe(O,{{-.302,.145},{-.285,.146}},gold,"metal",16)
end
local function clubhouse(m)
    m:box({0,1.6,-2.735},{9.2,3.24,.15},"99634b","plaster",.42)
    for i=-22,22 do
        m:box({i*.21,1.25,-2.63},{.206,2.53,.062},i%3==0 and "83472e" or "915637","elm",.81)
    end
    for _,y in ipairs{.1,.94,1.05,2.42,2.54,2.97} do
        m:box({0,y,-2.55},{9.2,.079,.13},wood,"elm")
        m:box({0,y+.04,-2.51},{9.2,.016,.06},gold,"metal")
    end
    for i=-2,2 do
        local x=i*1.76
        if i~=0 then
            for j=-1,1 do
                m:at({x+j*.485,1.14,-2.39},function(m) m:part("locker",locker) end)
            end
        end
        m:at({x,3.03,-1.76},function(m) m:part("dome",dome) end)
        m:box({x+.88,1.52,-2.46},{.136,3.06,.24},"512f25","elm")
    end
    m:box({0,1.45,-2.42},{1.19,1.174,.08},gold,"metal")
    m:hang("emblem",1.138,1.123,{0,1.45,-2.375},false,-1)
    m:box({0,2.38,-2.415},{.595,.595,.10},night,"metal")
    m:hang("dial",.576,.576,{0,2.38,-2.358},false,-1)
    for _,s in ipairs{-1,1} do
        m:box({s*4.17,1.5,.12},{.14,3,5.8},"b49776","plaster")
        m:box({s*4.08,.64,0},{.066,1.28,5.3},green,"elm")
        for j=0,6 do
            local z=-2.25+.72*j
            m:box({s*4.025,2.08,z},{.08,1.12,.644},"775139","elm")
            m:box({s*3.974,2.08,z},{.04,1.019,.56},"ffdda6","grain",1,-1)
            for a=0,6 do
                m:box({s*3.935,1.616+.144*a,z},{.05,.066,.59},"67483d","elm")
            end
        end
    end
end
local function rope(m)
    for _,x in ipairs{-1.13,1.13} do
        m:at({x,0,.945},function(m)
            m:lathe(O,{{0,.162},{.031,.16},{.048,.095},{.081,.052},{.157,.025},{1.09,.022},{1.12,.044},{1.135,.035}},gold,"metal",14)
            m:ball({0,1.171,0},.053,edge,"metal")
        end)
    end
    local pts={}
    for i=-12,12 do pts[#pts+1]={1.122*i/12,.903+.18*(i/12)^2,.945} end
    m:tube(pts,.036,"9a162b","grain",10)
    for _,s in ipairs{-1,1} do
        m:tube({{s*1.023,1.057,.945},{s*1.127,1.087,.945}},.043,gold,"metal",11)
        m:tube({{s*.22,.92,.947},{s*.22,.777,.97}},.009,edge,"metal")
    end
    m:box({0,.757,.959},{.622,.188,.026},wood,"elm")
    m:hang("closed",.612,.181,{0,.757,.976},false,-1)
end
local function lanes(m)
    for i=-1,1 do
        local x=t.at.x+i*2.53
        for _,s in ipairs{-1,1} do
            m:box({x+.994*s,.006,5.8},{.055,.009,9.31},gold,"grain")
            m:box({x+.19*s,2.782,6.07},{.048,.08,8.47},"59372e","metal")
        end
        m:box({x,2.678,2.285},{2.46,.364,.12},green,"elm")
        m:hang("lane"..(i+2),.35,.29,{x,2.678,2.216},true,-1)
        for j=1,5 do
            local z=1.04+j*1.87
            m:box({x,2.91,z},{2.52,.19,.22},"35444d","metal")
            for _,s in ipairs{-1,1} do
                m:box({x+.842*s,2.76,z},{.149,.083,1.433},night,"metal")
                m:box({x+.842*s,2.71,z},{.106,.033,1.34},"ffe3b6","grain",1,-1)
            end
        end
        if i~=0 then m:hang("face",1.1,1.1,{x,1.49,9.54},true,-1) end
    end
    for i=-2,1 do
        local x=t.at.x+(i+.5)*2.53
        m:box({x,1.48,6.34},{.127,3,8.4},"253443","grain")
        for j=0,15 do
            local z=2.39+.52*j
            m:box({x,1.58,z},{.158,2.59,.491},j%2==0 and "22525c" or "1e4852","plaster")
            m:box({x,1.47,z},{.167,.128,.508},j%2==0 and "b87d43" or "dda34a","metal")
        end
        m:box({x,1.4,2.11},{.18,2.8,.128},wood,"elm")
        m:box({x,1.4,2.041},{.06,2.8,.02},gold,"metal")
    end
    for i=1,16 do
        m:box({0,.202*i,10.11},{9.6,.195,.134},"3b3d45","metal",1,0,nil,rx(-17))
    end
    t.build(m)
end
function r.build(m)
    m:box({0,-.04,4.12},{9.24,.08,14.4},"5e4437","elm",.57)
    m:box({0,3.164,4.12},{9.24,.23,14.4},"596265","plaster")
    m:box({0,.004,1.45},{9.23,.005,.17},"e49f4b","grain")
    clubhouse(m)
    rope(m)
    lanes(m)
end
return r
