local d=require("house.drawing")
local r={shots={1454,1482,1510},base=vec(0,1.026,.419),muzzle=vec(.108,.1197,0)}
function r.fire(f)
    local kick,light=0,0
    for _,at in ipairs(r.shots) do
        local t=f-at
        if t>=0 and t<16 then
            kick=keys(t,{{0,0},{2,1},{8,-.15},{15,0}})
            light=keys(t,{{0,.8},{1,.96},{3,.24},{6,0}})
        end
    end
    return kick,light
end
function r.pistol(f)
    local k=r.fire(f)
    local up=ease(f,1418,1452)
    local down=ease(f,100,170)
    local lift=.054*(1-down)+.213*up-.103*ease(f,1532,1570)+.012*pulse(f,47,20)
    local rest,offset,tilt=keys(f,{{0,0,0,0},{74,0,0,0},{161,-.024,-.032,9},{231,-.015,-.036,10},{354,-.058,-.047,11},{430,-.034,-.046,9},{537,-.049,-.044,11},{698,-.022,-.039,7},{806,-.065,-.046,12},{961,-.088,-.046,12},{1091,-.078,-.046,12},{1185,-.012,-.034,8},{1320,-.012,-.034,8},{1405,-.028,-.032,8},{1452,0,0,0}})
    local W=vec(-.309-.036*up+offset*.88,1.365+lift-.041*k+rest+.099*(ease(f,165,226)-ease(f,332,404))+.059*(ease(f,504,534)-ease(f,615,660)),.302-.057*up+offset*.54)
    local R=ry(223-29*up)*rz(62+17*up+10*k+tilt)
    return W-R*vec(-.146,.051,.01),R,W
end
function r.pump(f)
    local show=ease(f,978,1022)
    local turn=ease(f,990,1032)
    local lift=show-ease(f,1125,1161)
    return r.base+vec(.032*lift,.163*lift,.038*lift),ry(-116*turn)*rz(-6*lift)
end
local function pumpHand(f,p)
    if f>=77 and f<=194 then
        local rise=ease(f,77,100)-ease(f,166,194)
        local reach=ease(f,90,109)-ease(f,156,178)
        local dip=ease(f,107,125)
        local close=d.spec({.012-.052*dip,1.526-.087*dip,.362},{.98,-.62,-.16},{-.94,.08,.35},{-.1,-.98,.07},"flat")
        -- Lift behind the nozzle before the palm sweeps left.
        local up=d.spec({.135,1.415,.222},{.60,-.9,-.08},{-.91,.28,.23},{-.24,-.94,.1},"flat")
        return d.blend(d.hang(p,-1),{rise*(1-reach),up},{reach,close})
    end
    local w=ease(f,940,977)-ease(f,1164,1204)
    local o,R=r.pump(f)
    local roll=ease(f,989,1032)
    local arm=d.touching("R",o+vec(-.03,.217,.012+.011*roll),{.59,-1,-.35},{.48-.32*roll,.28,.78},{.83,.09,-.5+.19*roll},"hold","fingers")
    local a=d.blend(d.hang(p,-1),{w,arm})
    a.wrist=a.wrist+vec(.062,0,.072)*sin(pi*w)
    return a
end
local function salute(f,p)
    local o,R,W=r.pistol(f)
    local two=ease(f,652,687)-ease(f,707,763)
    local pledge=ease(f,1159,1198)-ease(f,1373,1425)
    local L=d.blend(d.hang(p,1),{two,d.spec({-.076,1.392,.272},{.45,-1,.02},{.24,1,0},{0,.14,1},"two")},{pledge,d.spec({-.094,1.358,.197},{.71,-1,-.24},{-.93,.32,.12},{-.21,-.23,-1},"flat")})
    L.wrist=L.wrist+Z*(.097*(sin(pi*two)+sin(pi*pledge)))
    return d.repose(p,{R=d.spec(W,{-.75,-1,-.56},R*X,-R*Z,"trigger"),L=L})
end
local function mourn(f,p)
    return d.repose(p,{R=pumpHand(f,p)})
end
local staging={G=salute,M=mourn}
function r.pose(k,f)
    return staging[k](f,d.crew(k,f))
end
function r.details(k,m,p)
    if k=="M" then
        local w=p.P["wrist.R"]
        local a=norm(w-p.P["lowerarm01.R"])
        local h=norm(p.P["finger3-1.R"]-w)
        m:tube({w-.032*a,w-.007*a,w+.02*h,w+.046*h},{.029,.032,.029,.024},"c77e58","grain",14,.67,8)
        return
    end
    for _,side in ipairs{"L","R"} do
        local w=p.P["wrist."..side]
        local h=norm(p.P["finger3-1."..side]-w)
        local a=norm(w-p.P["lowerarm01."..side])
        m:tube({w-.055*a,w-.016*a,w,w+.022*h,w+.042*h},{.028,.028,.028,.03,.027},"814a33","grain",14,.8,8)
        m:ball(w,.029,"834c36","flesh",14,.72,8)
        m:tube({w-.052*a,w-.018*a,w-.005*a},{.044,.045,.042},"e2dacf","rib",16,.72,8)
    end
end
return r
