local d=require("house.drawing")
local b={}
function b.wall(m)
    m:box({0,0,-.33},{1.6,1.6,.05},"e6dbb9","plaster")
    for i=-4,4 do
        for j=-3,3 do
            m:box({.16*i,.16*j,-.302},{.155,.155,.014},j==1 and "183e42" or (i+j)%2==0 and "54878a" or "529599","plaster")
        end
    end
    m:box({0,.162,-.296},{1.4,.014,.01},"cf9f62","metal")
end
local function glass(m)
    m:lathe(O,{{-.1,.038},{-.095,.048},{.062,.048},{.086,.024},{.102,.024},{.104,0}},"79c4b8","grain",14)
    m:lathe(O,{{-.095,.0485},{-.086,.0485}},"dcfef1","grain",14)
    m:box({0,.027,.047},{.088,.055,.006},"e5c587","grain")
    m:hang("lotion",.086,.049,{0,.027,.0502},false,-1)
    for _,s in ipairs{-1,1} do
        m:tube({{.037*s,-.075,.031},{.037*s,.056,.031},{.017*s,.084,.018}},.0026,"caffea","grain",5)
    end
end
local function pump(m)
    m:lathe(O,{{0,.025},{.018,.025},{.019,.011},{.034,.011},{.034,0}},"db9d43","metal",14)
    m:box({.022,.037,0},{.073,.011,.029},"fbe7b1","metal")
    m:box({.054,.031,0},{.009,.014,.028},"ecb46c","metal")
end
function b.crush(m,f)
    local t=math.max(0,f-449)/30
    local curl=ease(f,446,452)
    local o=vec(0,-.07+.069*ease(f,318,343)-.022*pulse(f,455,4),0)
    local r=rz(-7+6*ease(f,323,365)+7*curl)
    local p=d.perform({y=.96,seat=0},f)
    local hold=d.touching("R",o+r*vec(.005,-.041,.049),{-.4,-1,0},r*vec(.94,.135,.27),r*vec(.53,0,-1),"hold","fingers")
    local fist=d.spec(hold.wrist+vec(.018,.003,0),hold.guide,hold.fwd,hold.palm,"fist")
    local hand=d.blend(hold,{curl,fist})
    local wrist=hand.wrist
    hand.wrist=vec(-.17,1.309,.288)
    d.repose(p,{R=hand})
    m:at(wrist-p.P["wrist.R"],function() m:hands("M",p,"R") end)
    m:tube({wrist+vec(.013,.002,0),wrist+vec(-.04,-.024,-.03),wrist+vec(-.255,-.199,-.181)},{.035,.046,.065},"171825","cloth",16)
    m:tube({wrist,wrist+vec(-.033,-.021,-.018)},.044,"242131","rib",16)
    m:at(o,r,function()
        m:at({.53*t,.101+1.52*t-4.9*t*t,0},rz(-460*t),pump)
        if f<449 then glass(m) return end
        for i=1,29 do
            local ang=2.4*i
            local u=.036+t*(.38+(i%5)*.32)
            local pos=vec(u*cos(ang),.016+.015*(i%9-4)+t*(.16+.19*(i%8))-4.9*t*t,.038+u*.36*sin(ang))
            m:at(pos,rx(470*t+i*72)*rz(320*t+83*i),function()
                local c=({"6db5ae","d0fff3","95dcce","d7b761"})[i%4+1]
                m:box(O,{.009+.006*(i%3),.014+.007*(i%4),.004},c,"grain")
            end)
        end
    end)
end
return b
