local d=require("house.drawing")
local wash=require("laundry")
local demo={grip=vec(-.163,.055,.03),muzzle=vec(.108,.1197,0)}
local function point(wrist,tilt)
    local r=ry(-90)*rz(tilt)
    return wrist-r*demo.grip,r
end
--- The aisle runs out of the garage toward the lens. Both partners remain behind the sand.
function demo.aim(f)
    local t=f-when("moment.bang")
    local lift=ease(t,-30,-9)-ease(t,12,25)
    local kick=ease(t,0,2)-ease(t,2,10)
    local wrist=mix(vec(.272,.933,.188),vec(.123,1.286,.442),lift)+vec(0,.028,-.044)*kick
    return point(wrist,-69+20*lift+9*kick)
end
local o,r=point(vec(.123,1.286,.442),-49)
local tip=o+r*demo.muzzle
demo.hit=tip+r:col(1)*((.695-tip.y)/r:col(1).y)
local sand=demo.hit
local function can(m)
    m:lathe(O,{{0,.216},{.018,.24},{.702,.24},{.714,.234},{.727,.234},{.727,.221},{.665,.221}},"883a27","metal",24,.41)
    for _,y in ipairs{.022,.243,.505,.708} do
        m:lathe(O,{{y-.016,.239},{y-.009,.247},{y+.012,.247},{y+.018,.234}},y==.708 and "c49a66" or "502c29","metal",24)
    end
    m:lathe(O,{{.556,.241},{.638,.241}},"d99846","metal",24)
    m:lathe(O,{{.678,.225},{.691,.166},{.695,0}},"e4ad64","plaster",24)
    for i=1,36 do
        local u,a=.038+i%9*.018,i*2.4
        m:ball({u*cos(a),.691-.012*(i%9/9)^3,u*sin(a)},{.012,.005,.015},i%3==1 and "ffda84" or "c58c4f","plaster",5)
    end
    m:at(O,ry(-49),function() m:hang("sand",.247,.115,{0,.396,.244},false) end)
end
local function spray(m,t)
    local u=t/30
    for j=1,45 do
        local v=1+(j*17%31)*.067
        local y=v*u-4.9*u*u
        if y>0 then
            local h=j*2.399
            local radius=(.13+.94*((j*43)%27/27))*u
            local size=.005+(j%6)*.0026
            m:ball({radius*cos(h),y,radius*sin(h)},{size,size*1.23,size},j%3==0 and "ffd984" or "de9851","grain",5)
        end
    end
    for i=1,7 do
        local q=u*(1+i*.1)
        if q<.43 then
            local h=2.39*i
            local rad=math.max(.001,(.023+.035*sin(q*8))*(1-ease(q,.24,.43)))
            m:ball({.5*q*cos(h),q*(1-q*2.1)*1.4,.5*q*sin(h)},{rad*.8,rad*1.36,rad},i%2==0 and "eeb962" or "f8d48a","plaster",7)
        end
    end
end
function demo.sand(m,f)
    m:at({sand.x,0,sand.z},function() m:part("sand_can",can) end)
    local t=f-when("moment.bang")
    if t>0 and t<21 then m:at(sand,function() spray(m,t) end) end
end
function demo.pistol(m,f)
    if d.shot(f).id=="report" then d.pistol("moment.bang",1.4)(m,f) end
end
function demo.cap(m,f) wash.head(m) end
function demo.prop(name,f)
    if name=="gun" then return demo.aim(f) end
    if name=="plunger" then return wash.cap(f),ry(0) end
    error(name)
end
return demo
