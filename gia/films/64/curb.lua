local d=require("house.drawing")
local paper=require("paper")
local curb={}
function curb.car(f)
    local t=f-1686
    if f<1578 then return end
    local travel=.061*t+.00032*math.max(0,t)^2
    return {pos=vec(-travel,0,2.10),rot=ry(-90),controls={travel=travel},omit={"glass_L"}}
end
function curb.lotion(m)
    m:lathe({0,0,0},{{-.114,0,0},{-.114,.045,.035},{-.097,.051,.039},{.048,.046,.034},{.076,.034,.032},{.085,.020,.020},{.086,0,0}},"fff2c9","grain",14,.55,64)
    m:lathe({0,0,0},{{.082,.022},{.111,.023},{.114,.011},{.133,.011}},"178c99","grain",12,.48,64)
    m:box({.021,.134,0},{.085,.017,.026},"25c6bc","grain",1,64)
    m:box({0,.007,.036},{.078,.089,.006},"28949c","cloth",1,64)
    m:hang("cream",.076,.083,{0,.007,.040},false,60)
end
function curb.maps(maps)
    local p=d.page(190,200,"187d80")
    p:ellipse({52,20,138,106},"ecd895")
    p:fit("LOTION",{5,118,185,165},"fffce6")
    maps.cream=p:grain(2)
end
curb.build=require("facade").build
function curb.turn(f)
    return paper.flip(paper.post,.51,f-1770)
end
function curb.moving(m,f)
    local o,r=curb.turn(f)
    paper.sheet(m,"G",.51,o,r)
    paper.pin(m,paper.post,.51)
end
function curb.details(k,m,p)
    if k=="H" then
        local o=d.grip(p,"R",{2,3,4})+vec(.020,0,-.007)
        m:at(o,rz(-8+5*sin(.10*p.frame)),curb.lotion)
    end
    if k=="G" then
        local w,e=p.P["wrist.L"],p.P["lowerarm01.L"]
        m:tube({mix(w,e,.06),mix(w,e,.21)},.039,"1a2027","cloth")
        m:ball(mix(w,e,.136)+vec(0,.028,.013),{.026,.018,.027},"f8edbb","metal")
    end
end
local function raises(p,s,f)
    local lift=ease(f,1628+s*2,1651+s*3)-ease(f,1719+s*2,1743+s*2)
    local start=d.hang(p,s)
    if s<0 then
        local lap=1-ease(f,1615,1639)
        start=d.spec(p.S+vec(-.267,-.33,.12+.20*lap),vec(-.85,-1,-.6),vec(.2,.13,1),vec(1,.05,0),"hold")
    end
    local up=d.spec(p.S+vec(s*.312,.228,.120),vec(s*.9,-1,.1),s==1 and vec(-.10,1,.05) or vec(.95,.18,.34),s==1 and vec(-.12,-.04,1) or vec(-.3,0,1),s==1 and "flat" or "hold")
    local a=d.blend(start,{lift,up,vec(s*.107,0,.16)})
    if s==1 and f>=1750 then
        local _,_,v=curb.turn(f)
        local lift=math.max(0,(v.z-paper.post.z)/.373)
        local pinch=d.touching("L",v,vec(-.22,-1,.56),vec(.56,.86-.41*lift,-.27+1.44*lift),vec(-.81,.44,-.36+.63*lift),"pinch","pinch")
        a=d.blend(a,{ease(f,1751,1769),pinch,vec(.015,.015,.081)})
    end
    return a
end
--- The arm opposite the leading foot comes up as Gus pushes off.
function curb.running(p,f)
    local stride=p.C.T*(p.P["foot.L"]-p.P["foot.R"])
    local t=f<1578 and 1 or ease(f,1644,1655)
    local function arm(s)
        local lift=s*math.max(-1,math.min(1,-stride.z/.76))
        local wrist=p.S+p.C*vec(s*(.262-.043*lift),-.194+.165*lift,.232+.219*lift)
        local reach=d.spec(wrist,p.C*vec(s*.71,-.96,-.9),p.C*vec(-s*.36,.55+.2*lift,1),p.C*vec(-s,.04,-.33),"fist")
        if t==1 then return reach end
        return d.blend(d.hang(p,s),{t,reach,vec(s*.023,.012,.038)})
    end
    return d.repose(p,{L=arm(1),R=arm(-1)})
end
function curb.pose(k,f)
    if k=="M" then
        local car=curb.car(f)
        return d.ride(f,true,car.controls,car.pos,car.rot,{yaw=-4,pitch=2})
    end
    local p=d.crew(k,f)
    if k=="H" then
        return d.repose(p,{L=raises(p,1,f),R=raises(p,-1,f)})
    elseif f>=1644 then
        return curb.running(p,f)
    elseif f<1619 then
        local a=d.spec(p.S+vec(.028,-.20,.35),vec(.8,-1,.01),vec(-1,.14,.15),vec(0,-1,-.2),"loose")
        local b=d.spec(p.S+vec(-.095,-.19,.33),vec(-.84,-1,0),vec(.95,-.21,.11),vec(.01,-1,0),"point")
        local t=ease(f,1603,1619)
        d.repose(p,{L=d.blend(a,{t,d.thigh(p,1)}),R=d.blend(b,{t,d.thigh(p,-1)})})
    end
    return p
end
function curb.base(k,f)
    if k=="H" then
        local a=keys(f,{{1598,0},{1615,53},{1660,47},{1689,-3},{1722,-52},{1741,-60},{1756,74}})
        return {yaw=a*.91,by=a*(.36-.24*ease(f,1743,1758)),gazeX=a*.17,pitch=6+13*pulse(f,1742,8),bz=-5*ease(f,1752,1768)}
    elseif k=="G" then
        local l=ease(f,1599,1613)
        local r=ease(f,1634,1653)
        local ready=ease(f,1639,1654)-ease(f,1655,1665)
        return {pitch=34*(1-l)-3*l,bx=11*(1-l)+9*ready,yaw=40*l-54*r-34*ready,by=11*l-11*r-26*ready,gazeX=8*l-13*r,smile=.64*ease(f,1624,1640)}
    end
end
function curb.endings(actions)
    for _,a in ipairs{
        {"waited","G","place",1578,{sit={-.59,0,0},seat=.45}},
        {"bench","H","place",1578,{sit={.036,0,0},seat=.45}},
        {"giveup","H","place",1639,{stand=true,over=25}},
        {"getset","G","place",1646,{stand=true,over=24}},
        {"go","G","walk",1654,{to={-2.8,.50},gait="dash",leaving=true,face=-90}},
        {"flinch","H","blink",1732}
    } do actions[#actions+1]=a end
end
return curb
