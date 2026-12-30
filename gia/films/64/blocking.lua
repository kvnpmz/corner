local d=require("house.drawing")
local paper=require("paper")
local curb=require("curb")
local b={W=.583,radio=vec(.05,.819,.209),cream=vec(-.119,.838,.302)}
local function chin(yaw,pitch,body,eye,up)
    return {yaw=yaw,pitch=pitch,by=body,gazeX=eye or 0,gazeY=up or 0}
end

--- Marv keeps looking at the wrong man until the end of I'm fine.
function b.base(k,f)
    if f>=1578 then return curb.base(k,f) end
    if k=="M" then
        if f<674 then
            local yr,pt,by=keys(f,{{0,-38,-26,-28},{47,-45,-22,-32},{73,-40,-29,-28},{148,-41,-22,-28},{214,-43,-26,-30},{272,-43,-20,-27},{298,-40,-17,-35},{330,-45,-19,-32},{346,-39,-27,-26},{594,-39,-25,-26},{650,-37,-23,-27},{673,32,-8,19}})
            local t=ease(f,646,651)
            return chin(yr-15*(1-ease(f,642,668)),pt,by,-19+37*t,13-9*t)
        elseif f<1161 then
            local a=pulse(f,679,10)
            return {by=24,bx=9*a,bz=-8*a,yaw=25-17*a,pitch=-11+36*a,gazeX=11,gazeY=5-a*22,brow=.2*pulse(f,922,8)}
        elseif f<1370 then
            return chin(24-14*pulse(f,1326,9),4+5*pulse(f,1326,8),0,15)
        elseif f<1492 then
            local t=ease(f,1432,1472)
            return chin(-16+8*t,-1-5*t,1,-10,2)
        end
        local a=ease(f,1514,1537)
        return chin(45-112*a,4-27*a,22-56*a,17-35*a,-7+17*a)
    elseif k=="G" then
        if f<767 then
            local yaw,pt,turn,eye,up=keys(f,{
                {0,-32,-8,-10,-15,7},{18,-32,-6,-10,-14,7},{50,-19,3,-9,-12,0},
                {164,-20,1,-6,-9,3},{210,-21,1,-6,-7,2},{220,-33,-8,-10,-15,7},{226,-34,-7,-10,-13,-18},{245,-28,23,-10,-9,-16},
                {277,-26,4,-8,-10,2},{334,-33,-6,-7,-11,7},{353,-22,2,-6,-11,-1},{378,-24,-3,-6,15,5},{394,22,-5,8,13,5},{416,-19,3,-8,-12,0},
                {488,-21,1,-8,-9,-3},{521,-18,2,-8,-10,-2},{565,-21,4,-9,-9,-5},{594,-19,1,-10,-11,-3},{599,-19,2,-10,20,-3},
                {629,19,10,6,2,-10},{658,15,7,2,3,-7},{708,17,6,2,4,-9},{725,31,1,9,19,3},{748,-16,0,-5,-11,4},{761,-38,13,-11,-14,-9}
            })
            local turnbody=ease(f,598,632)-ease(f,725,750)
            return {yaw=yaw-149*turnbody,pitch=pt,by=turn-133*turnbody,hips=-133*turnbody,gazeX=eye,gazeY=up,bx=2+5*pulse(f,761,8)}
        elseif f<830 then
            local down=ease(f,778,807)
            return {x=.15-.20*down,by=179-21*down,hips=179-21*down,yaw=168-38*down,bx=3+4*down,pitch=10+22*down,gazeX=-7,gazeY=-8}
        elseif f<1338 then
            local y,a,r,e,u=keys(f,{
                {830,14,9,2,-9,-12},{836,9,3,3,-3,-2},{839,8,3,3,-2,2},{856,8,1,3,-3,2},{862,5,0,2,-19,6},{875,-22,-5,-8,-15,8},
                {911,-22,-3,-7,-13,4},{933,-10,13,-3,3,-11},{954,-9,12,2,9,-10},{960,7,0,6,18,1},{973,24,-8,12,10,6},
                {990,-12,0,1,-11,-2},{1058,26,4,16,7,-2},{1088,29,3,16,-14,-1},{1104,-19,0,-3,-9,0},
                {1160,-20,2,-5,-7,1},{1199,-22,9,-5,-8,-9},{1215,-25,8,-6,-10,9},{1233,-31,-7,-8,-12,7},
                {1247,-24,-2,-7,-7,-1},{1270,-20,0,-5,-9,1},{1294,-32,7,-8,-11,-9},{1310,-24,0,-6,-6,2}
            })
            local face=chin(y,a,r,e,u)
            face.smile=.34*ease(f,1223,1250)
            return face
        elseif f<1492 then
            local face=chin(-53+21*ease(f,1361,1369),-6,-23,-14,9)
            face.smile=.55
            return face
        end
    end
end
function b.wall(f)
    local w=b.W
    local o=paper.nail
    local a=6*(1-ease(f,36,56))-1.1*pulse(f,57,2.35)
    if f>=1338 then a=-7*(1-ease(f,1342,1357))+.8*pulse(f,1358,2.25) end
    if f>=296 and f<=346 then return paper.flip(o,w,math.min(f-296,346-f)) end
    if f>=1547 then return paper.flip(o,w,f-1547) end
    local r=rz(a)
    local at=o+vec(0,.712*w,0)-r*vec(0,.712*w,0)
    return at,r,at+r*vec(.025,-.74*w,0)
end
function b.gift(f)
    local a=ease(f,1178,1201)
    return vec(-.319+.016*a,1.097-.03*a,.499),ry(11)*rz(-3+6*a)
end
function b.discard(f)
    local a=ease(f,1161,1207)
    local t=math.min(.60,math.max(0,f-1319)/30)
    local h=math.min(.792,2.23*t*t)
    return vec(-.813+.123*a,1.48-.35*a-h,.43+.26*a+.025*sin(5*t)),ry(8+2*a+27*t)*rz(4-10*a-15*t+20*h)*rx(6*a+11*sin(t*5)-5*h)
end
function b.tx(f)
    local a=ease(f,686,707)-ease(f,1076,1097)
    return mix(b.radio,vec(-.162,1.240,.238),a)+vec(.007,.056,.054)*sin(a*pi),rz(-15*a)*ry(16*a)
end
function b.gun(k,f,p)
    if k=="M" and f>=1370 and f<1492 then
        local t=ease(f,1370,1441)
        local wrist=vec(.642,1.694+.15*t-.042*pulse(f,1489,1.45),-.50)
        local r=ry(-90)*rz(90)
        return wrist,r
    elseif k=="G" and f>=730 and f<1145 then
        local t=ease(f,730,750)-ease(f,1114,1144)
        local r=p.R.root*ry(-18)*rz(-90)
        local w=p.P.root+p.R.root*vec(-.294,.07+.119*t,.047+.253*t)
        return w,r
    end
end
local grip=vec(-.163,.055,.030)
function b.trigger(k,p,f)
    local w,r=b.gun(k,f,p)
    if w then return d.spec(w,p.C*vec(-.86,-1,.02),r*vec(1,0,0),r*vec(0,0,-1),"trigger") end
end
function b.muzzle(k,p,f)
    local _,r=b.gun(k,f,p)
    if r then return p.P["wrist.R"]+r*(vec(.108,.1197,0)-grip),r*vec(1,0,0) end
end
local function finger(p,f,t,a)
    local o,r=b.wall(f)
    local point=o+r*vec(.231,-.371,.004)
    local guide=f<82 and vec(.26,-1,.42) or vec(.72,-.73,.22)
    local tip=d.touching("R",point,guide,vec(-.54,.78,-.68),vec(-.25,-.85,-.42),"point","index")
    return d.blend(a,{t,tip,vec(-.054,0,.16)})
end
local function right(p,f)
    local a=d.thigh(p,-1)
    if f<=81 then return finger(p,f,ease(f,9,30)-ease(f,58,80),a) end
    if f>=254 and f<373 or f>=1514 and f<1578 then
        local t=f<373 and ease(f,262,286)-ease(f,346,368) or ease(f,1524,1546)-ease(f,1565,1577)
        local _,_,pt=b.wall(f)
        local pinch=d.touching("R",pt,vec(-.6,-1,.38),vec(-.53,.79,-.42),vec(-.14,-.55,-.8),"pinch","pinch")
        return d.blend(a,{t,pinch,vec(-.025,.03,.205)})
    end
    if f>=1161 and f<1370 then
        local o,r=b.discard(math.min(1319,f))
        local pinch=d.touching("R",o+r*vec(.126,.263,0),vec(-.74,-1,-.02),vec(-.46,.17,1),vec(.22,-.96,.19),"pinch","pinch")
        return d.blend(pinch,{ease(f,1319,1338),d.hang(p,-1),vec(-.06,0,.037)})
    end
    return a
end
local function left(p,f)
    if f<665 or f>=1492 then return d.thigh(p,1) end
    if f>=1370 then return d.hang(p,1) end
    if f>=1161 then
        local o,r=b.gift(f)
        return d.touching("L",o+r*vec(.242,.126,.003),vec(.87,-1,-.25),vec(-.72,.15,.61),vec(-.63,-.06,-.85),"pinch","pinch")
    end
    local o,r=b.tx(f)
    local lift=ease(f,687,704)
    local edge=mix(vec(.055,.008,.010),vec(.058,-.031,.025),lift)
    local guide=mix(vec(.91,.19,.12),vec(1,-.38,-.42),lift)
    local fingers=mix(vec(-.19,-.93,.33),vec(-.73,.12,.66),lift)
    local palm=mix(vec(-.95,.16,-.15),vec(-.74,.05,-.71),lift)
    local hold=d.touching("L",o+r*edge,guide,r*fingers,r*palm,"hold","palm")
    local arm=d.blend(d.thigh(p,1),{ease(f,665,685),hold,vec(.132,.069,.156)})
    if f<685 then
        arm.guide=mix(vec(.85,.06,1.23),guide,ease(f,675,683))
        arm.wrist=arm.wrist+vec(.036,.015,.008)*pulse(f,680,5)*(1-ease(f,681,685))
    end
    return arm
end
function b.pose(k,f)
    if f>=1578 then return curb.pose(k,f) end
    local p=d.crew(k,f)
    if k=="M" then
        return d.repose(p,{L=left(p,f),R=b.trigger(k,p,f) or right(p,f)})
    elseif k=="G" then
        if f>=1492 then return curb.running(p,f) end
        local r=b.trigger(k,p,f)
        if f>=1338 and f<1370 then r=finger(p,f,ease(f,1333,1342)-ease(f,1361,1373),d.hang(p,-1)) end
        if r then d.repose(p,{R=r}) end
    end
    return p
end
function b.details(k,m,p)
    local f=p.frame
    if f>=1578 then return curb.details(k,m,p) end
    if k=="G" and f<1492 then
        m:at(p.P.root,p.R.root,function(m)
            local bend=ease(f,714,725)-ease(f,744,754)
            m:lathe({0,0,.06-.014*bend},{{-.019,.209,.148},{-.013,.228,.162},{-.006,.228,.161},{.034,.226,.161},{.059,.221,.157},{.092,.201,.147},{.119,.158,.124}},"efece8","cloth",24,.67,68,nil,nil,nil,0,.84-.27*bend)
        end)
    end
    local _,r=b.gun(k,f,p)
    if r then m:at(p.P["wrist.R"]-r*grip,r,function(m) d.pistol("moment.bang",.82)(m,f) end) end
end
return b
