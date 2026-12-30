local d=require("house.drawing")
local o=require("objects")
local mem=require("memory")
local aim=require("aim")
local x={}

function x.pistol(p,f)
    local rot=ry(-5)*rz(90+5*pulse(f,1231,2.4))
    local wrist=p.S+vec(-.192,.143,.236)
    return wrist-rot*{-.163,.055,.03},rot,wrist
end

local function handOver(p,f)
    local rise=ease(f,1301,1317)
    local w=mix(vec(-.323,1.217+.036*(1-ease(f,1296,1301)),.258),p.S+p.C*{.196,.046,.216},rise)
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

function x.ring(p,f)
    local tip=d.grip(p,"L",{5})
    local swing=sin((f-1301)*.35)*math.exp(-.039*(f-1301))
    local lift=ease(f,1301,1307)
    local pos=mix(vec(-.356,1.127+.088*lift,.296),tip+vec(.007,-.026,.008),lift)
    return pos,rx(-84*(1-ease(f,1303,1313))),33*swing*ease(f,1301,1306)-16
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
    m:at(pos,r,function() d.pistol({"moment.bang"},.87)(m,f) end)
    plaster(m,p)
    if f>=1301 then
        local at,rot,angle=x.ring(p,f)
        m:at(at,rot,function() o.keys(m,angle) end)
    end
end

function x.marv(p,f)
    local v=aim.pair(f)
    local past=v and v.draw
    if not past and f<1466 then return p end
    local start=past or 1465
    local draw=ease(f,start,start+10)
    local finish=past and 0 or ease(f,1544,1561)
    local w=p.S+p.C*mix(vec(-.318,-.501,.126),vec(past and -.251 or -.303,.014,past and .274 or .423),draw)
    w=mix(w,p.S+p.C*{-.255,.016,.259},finish)
    if not past then w=w+vec(0,.059*(ease(f,1475,1483)-ease(f,1551,1562)),0) end
    local a=d.spec(w,p.C*{-.54,-1,-.31},p.C*{.86,.23,.32},p.C*{.27,.09,-1},"cup")
    local feet
    if past then
        local lift=vec(0,aim.floor("M",f),0)
        feet={L={p.P["foot.L"]+lift,ry(7),null},R={p.P["foot.R"]+lift,ry(-7),null}}
    elseif f>=1595 and f<1628 then
        local u=ease(f,1605,1615)-ease(f,1617,1628)
        feet={L={vec(.27+.122*u,.092+.067*u,.158*u),ry(7+44*u)*rx(8*u),null}}
    end
    return d.repose(p,{R=a},feet)
end

function x.bottle(p,f)
    local v=aim.pair(f)
    local start=v and v.draw or 1465
    local turn=-9*(1-ease(f,start,start+10))+3*sin(.09*f)*(1-ease(f,1510,1548))
    return d.grip(p,"R")+p.C*vec(-.008,-.008,-.045),rz(turn)
end

function x.show(m,p,f)
    local v=aim.pair(f)
    if not (v and v.draw) then
        o.lot(m,p)
        if f>=770 and f<=1559 then o.dots(m,p) end
    end
    if (v and v.draw) or f>=1466 then
        local pos,r=x.bottle(p,f)
        m:at(pos,r,o.bottle)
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
    if f>=829 and f<1074 then
        local lift=ease(f,840,863)-ease(f,1040,1061)
        local w=p.S+p.C*vec(.226+.044*lift,-.416+.407*lift,.307)
        return d.repose(p,{L=d.spec(w,p.C*{.48,-1,-.24},p.C*{-.38,.22+.36*lift,1},p.C*{-1,0,-.39},"hold")})
    end
    return p
end

function x.inventory(m,p,f)
    if f<196 then
        local a=(d.grip(p,"R")+d.grip(p,"L"))*.5
        m:at(a+p.C*{0,.067,.004},p.C*rx(8+ease(f,173,196)*24),o.vest)
    elseif f>=829 and f<1074 then
        local u=ease(f,840,863)-ease(f,1040,1061)
        m:at(mix(p.P["wrist.L"],d.grip(p,"L"),.84),p.C*rz(-12)*rx(54*(1-u)),function() o.paddle(m,13) end)
    end
end

function x.drop(m,f)
    local u=ease(f,195,209)
    local kick=1-(1-ease(f,1610,1635))^2
    local pos=vec(.225+.163*(1-u)+.84*kick,.044+.37*(1-u)+.016*pulse(f,211,2),.489+.092*kick)
    m:at(pos,ry(-48*kick+18*(1-u))*rx(-9*(1-u)),o.vest)
    if f<230 then
        for _,s in ipairs{-1,1} do
            local t=ease(f,208,227)
            local at=pos+vec(s*(.156+.401*t),.044+.454*t,.097+.123*t)
            local wrist=mem.hand(m,"G",s==1 and "L" or "R",at,{-.24*s,-.74,-.5},{0,-.56,.88},"cup","palm")
            m:tube({wrist,wrist+vec(.38*s,.67,.39)},{.036,.076},"f4f0e8","cloth",10,.7,8)
        end
    end
end

function x.keydrop(m,f)
    local u=ease(f,1198,1214)
    local leave=ease(f,1213,1224)
    local pos=vec(-.356+.15*(1-u),1.127+.316*(1-u)+.016*pulse(f,1198,1.5),.296)
    m:at(pos,rx(-84*u),function() o.keys(m,-32+16*u) end)
    local wrist=mem.hand(m,"G","R",pos+vec(.021+.31*leave,.015+.229*leave,.009),{-1,-.36,.052},{-.14,-1,0},"pinch","pinch")
    m:tube({wrist,wrist+vec(.43,.16,.024)},{.038,.068},"fff4e7","cloth",9,.76,8)
end
return x
