local d=require("house.drawing")
local B={lip=vec(-.083,1.104,.865),floor=.85}
local kick=d.pistol("moment.bang",2.45)
function B.gun(t)
    local ready=ease(t,-23,-5)-ease(t,14,33)
    local kickback=t>0 and pulse(t,2,1.6) or 0
    local w=vec(-.218+.14*ready-.049*kickback,1.046+.251*ready+.025*kickback,.214-.019*ready)
    local r=rz(-70+36*ready+16*kickback)
    return w-r*vec(-.163,.055,.03),r,w
end
function B.pose(p,t)
    local o,r,w=B.gun(t)
    return d.repose(p,{R=d.spec(w,p.C*vec(-.86,-1,.06),r*X,r*(-Z),"trigger")})
end
function B.impact()
    local o,r=B.gun(0)
    return o+r*vec(.619,.12,0)
end
function B.shell(t)
    local o,r=B.gun(0)
    local u=t/23
    local at=mix(o+r*vec(-.041,.144,.026),B.lip,u)+Y*(4.9*(19/30)^2*u*(1-u))
    return at
end
local function casing(m)
    m:tube({{0,-.034,0},{0,-.029,0},{0,-.025,0},{0,-.022,0},{0,.029,0}},{.017,.017,.013,.016,.016},"f3ab28","metal",12,.5)
    m:tube({{0,-.034,0},{0,-.029,0}},.018,"ffd367","grain",12,.33,-1)
    m:tube({{0,.025,0},{0,.032,0}},.0167,"ffd55e","metal",12)
    m:tube({{0,.032,0},{0,.0327,0}},.013,"5a3921","metal",12)
    m:box({0,.001,.016},{.006,.048,.002},"fff2ba","grain",1,-1)
end
local function bag(m)
    local h,l=.109,.072
    local function sheet(y,x,z)
        for _,i in ipairs{-1,1} do
            m:box({0,y,i*z},{x*2,.238,.005},"e2bc84","plaster",.54)
            m:box({i*x,y,0},{.004,.238,z*2},"c19663","plaster",.54)
        end
    end
    sheet(-.134,h,l)
    for _,s in ipairs{-1,1} do
        m:box({0,-.016,l*s},{h*2+.01,.034,.011},"ffe0a1","plaster")
        m:box({h*s,-.016,0},{.009,.034,l*2},"efcf8c","plaster")
        m:box({0,-.036,.008+l*s},{h*2+.01,.008,.005},"a23524","grain")
    end
    m:box({0,-.25,0},{h*2,.005,l*2},"8e6642","grain")
    m:hang("evidence",.199,.133,{0,-.129,l+.004},false,-1)
end
function B.bench(m)
    local a=B.lip
    m:at(a-vec(0,.254,0),function()
        for i=-1,1 do m:box({0,-.029,i*.161},{.91,.058,.159},"b77a4c","elm",.51) end
        for _,x in ipairs{-.34,.34} do
            for _,s in ipairs{-.14,.14} do
                m:box({x,-.45,s},{.071,.79,.064},"86502f","elm")
                m:ball({x,.001,s},{.007,.001,.007},"322423","metal")
            end
        end
        m:box({.006,.0006,0},{.228,.001,.152},"4f3425","grain")
    end)
end
function B.draw(m,f,t,gun)
    if gun then
        local o,r=B.gun(t)
        m:at(o,r,function() kick(m,f) end)
    end
    local clock=t<=6 and t or 6+(t-6)*.56
    local hit=pulse(t,40,1.88)
    m:at(B.lip-Y*.009*hit,rz(2.8*hit),bag)
    if clock>=1 and clock<=25 then
        m:at(B.shell(clock),rz(clock*39)*ry(clock*19),casing)
    end
    if t>0 and t<23 and gun then
        local c=B.impact()
        local u=t/30
        for i=1,32 do
            local v=vec(-.14+.83*cos(i*2.4),.81+1.99*(sin(i*18.43)*.5+.5),.83*sin(i*2.4)) 
            local p=c+v*u-4.9*u*u*Y
            local a=(.009+(i*i%7)*.004)*(1-ease(t,7,21))
            if p[2]>.33 and a>.001 then
                m:ball(p,{a,a*1.21,.87*a},({"ebbb75","874425","a35828","ce8953"})[1+i%4],"plaster",5)
            end
        end
    end
end
function B.map()
    local p=d.page(672,448,"fff4d5")
    p:rectangle({0,0,671,114},"a52b1d")
    p:fit("EVIDENCE",{18,9,654,104},"fff5d7")
    p:rectangle({8,120,664,438},nil,"392f29",4)
    p:fit("CASE",{30,147,211,193},"533939")
    p:fit("83",{239,137,329,197},"202639")
    p:line({225,201,627,201},"574232",4)
    for i=0,43 do local x=41+i*8 p:rectangle({x,244,x+1+i%5,391},"33282c") end
    p:fit("A",{488,239,597,391},"a52b1d")
    return p:grain(5)
end
return B
