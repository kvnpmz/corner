local d=require("house.drawing")
local o=require("objects")
local mem=require("memory")
local x={}

function x.pistol(p,f)
    local lift=ease(f,1682,1695)
    local recoil=pulse(f,1700,2.4)
    local rot=ry(-5)*rz(90+6*recoil)
    local wrist=p.S+vec(-.192-.049*lift,.143+.18*lift+.027*recoil,.236-.106*lift)
    return wrist-rot*{-.163,.055,.03},rot,wrist
end

local function handOver(p,f)
    local rise=ease(f,1290,1306)
    local w=mix(vec(-.323,1.189,.258),p.S+p.C*{.196,.046,.216},rise)
    if f>1500 then
        return d.touching("L",p.H+p.R.head*{.019,-.008,.155},{1,-.82,.37},{-1,.16,.01},{0,0,-1},"flat","palm")
    end
    return d.spec(w,p.C*{.59,-1,-.26},mix(vec(-.135,-.71,.89),vec(-.38,.46,.8),rise),{-.92,0,-.27},"hold")
end

function x.auctioneer(p,f)
    if f<1200 then
        local r=d.spec(p.S+p.C*{.156,-.141,.312},{.69,-1,0},{-.32,.69,.73},{-.78,-.22,-.22},"hold")
        return d.repose(p,{L=r})
    end
    local at,r,w=x.pistol(p,f)
    local arm=d.spec(w,p.C*{-.78,-1,-.49},r*{1,0,0},r*{0,0,-1},"trigger")
    return d.repose(p,{R=arm,L=handOver(p,f)})
end

local function plaster(m,p)
    for i=1,34 do
        local s=i%2==0 and 1 or -1
        m:ball(p.S+p.C*vec(s*(.117+.113*abs(sin(i*2.3))),.05+.01*cos(i),.025+.047*sin(i)),{.008+.009*abs(sin(i)),.009,.01},"f5dec4","plaster",6,.51,8)
    end
end

function x.gavel(m,p,f)
    if f<1200 then
        m:at(d.grip(p,"L"),p.C*rx(-21)*rz(-7),function()
            m:box({-.056,.04,.005},{.173,.147,.006},"ead6aa","grain",1,8)
            for i=1,4 do m:box({-.061,.006+i*.016,.009},{.094+.028*(i%2),.003,.002},"a97c52","elm",1,8) end
        end)
        return
    end
    local pos,r=x.pistol(p,f)
    m:at(pos,r,function() d.pistol({1211,1698},.87)(m,f) end)
    plaster(m,p)
    if f>=1290 then
        local tip=d.grip(p,"L",{5})
        local swing=sin((f-1289)*.35)*math.exp(-.039*(f-1290))
        if f>1600 then swing=.56*sin((f-1698)*.32) end
        m:at(tip+vec(.007,-.026,.008),rx(-64*(1-ease(f,1290,1303))),function() o.keys(m,33*swing-12) end)
    end
end

function x.marv(p,f)
    if f<1450 then return p end
    local draw=ease(f,1456,1466)
    local sweep=ease(f,1466,1490)
    local finish=ease(f,1508,1548)
    local w=p.S+p.C*mix(vec(-.336,-.499,.153),vec(-.303+.255*sweep,.014,.51),draw)
    w=mix(w,p.S+p.C*{-.255,.016,.259},finish)
    local a=d.spec(w,p.C*{-.54,-1,-.31},p.C*{.86,.23,.32},p.C*{.27,.09,-1},"cup")
    local feet
    if f>=1521 and f<1551 then
        local u=ease(f,1528,1538)-ease(f,1540,1551)
        feet={L={vec(.27+.122*u,.092+.067*u,.158*u),ry(7+44*u)*rx(8*u),null}}
    end
    return d.repose(p,{R=a},feet)
end

function x.show(m,p,f)
    o.lot(m,p)
    if f>=1035 and f<1475 then o.dots(m,p,(f-1038)*.29,ease(f,1464,1475)) end
    if f>=1458 then
        local palm=d.grip(p,"R")
        m:at(palm+p.C*vec(-.008,-.008,-.045),rz(-9*(1-ease(f,1456,1465))+4*sin(.09*f)*(1-ease(f,1510,1548))),o.bottle)
    end
end

function x.gus(p,f)
    if f<208 then
        local arms={}
        for side,s in pairs({L=1,R=-1}) do
            arms[side]=d.spec(p.S+p.C*{s*.157,-.31,.275},p.C*{s*.8,-1,.12},p.C*{-.22*s,-.14,1},p.C*{0,1,.14},"cup")
        end
        return d.repose(p,arms)
    end
    if f>=765 and f<1020 then
        local lift=ease(f,776,799)-ease(f,985,1006)
        local w=p.S+p.C*vec(.226,-.416+.447*lift,.307-.119*lift)
        return d.repose(p,{L=d.spec(w,p.C*{.62,-1,-.24},p.C*{-.38,.22,1},p.C*{-1,0,-.39},"hold")})
    end
    return p
end

function x.inventory(m,p,f)
    if f<196 then
        local a=(d.grip(p,"R")+d.grip(p,"L"))*.5
        m:at(a+p.C*{0,.067,.004},p.C*rx(8+ease(f,173,196)*24),o.vest)
    elseif f>=765 and f<1020 then
        local u=ease(f,776,799)-ease(f,985,1006)
        m:at(mix(p.P["wrist.L"],d.grip(p,"L"),.84),p.C*rz(-12)*rx(54*(1-u)),function() o.paddle(m,13) end)
    elseif f>1700 then
        for i=1,62 do
            local t=(f-1703-(i%14)*.97)
            local y=.159-.043*abs(sin(i*2.9))+math.max(0,-t)*.067
            m:ball(p.H+p.R.head*vec(sin(i*5.6)*.081,y,.082*cos(i*1.8)),{.009,.009,.012},"ffe8ca","plaster",6,.6,8)
        end
        if f>1726 then plaster(m,p) end
    end
end

function x.drop(m,f)
    local u=ease(f,195,209)
    local kick=1-(1-ease(f,1533,1558))^2
    local pos=vec(.225+.163*(1-u)+.84*kick,.044+.37*(1-u)+.016*pulse(f,211,2),.489+.092*kick)
    m:at(pos,ry(-48*kick+18*(1-u))*rx(-9*(1-u)),o.vest)
    if f<218 then
        for _,s in ipairs{-1,1} do
            local t=ease(f,205,218)
            local at=pos+vec(s*.156+.23*t,.044+.42*t,.097+.17*t)
            local wrist=mem.hand(m,"G",s==1 and "L" or "R",at,{-.24*s,-.74,-.5},{0,-.56,.88},"cup","palm")
            m:tube({wrist,wrist+vec(.38*s,.67,.39)},{.036,.076},"f4f0e8","cloth",10,.7,8)
        end
    end
end

function x.keydrop(m,f)
    local u=ease(f,1179,1195)
    local leave=ease(f,1194,1205)
    local pos=vec(-.356+.15*(1-u),1.127+.316*(1-u)+.016*pulse(f,1198,1.5),.296)
    m:at(pos,rx(-84*u),function() o.keys(m,-32+16*u) end)
    local wrist=mem.hand(m,"G","R",pos+vec(.021+.31*leave,.015+.229*leave,.009),{-1,-.36,.052},{-.14,-1,0},"pinch","pinch")
    m:tube({wrist,wrist+vec(.43,.16,.024)},{.038,.068},"fff4e7","cloth",9,.76,8)
end
return x
