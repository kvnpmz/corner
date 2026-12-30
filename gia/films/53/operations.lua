local b = require("blocking")
local d = require("house.drawing")
local profiles = require("profiles")
local PANEL,CHROME = "242137","787798"
local ops = {PANEL=PANEL,CHROME=CHROME}

--- Type the click log and all five signs at their final resolution.
function ops.maps()
    local maps = profiles.maps()
    local page = d.page(560,860,"fff4d5")
    page:rectangle({30,26,530,121},"321c36")
    page:fit("PENTAGON",{58,44,501,102},"fff6dd")
    page:fit("CLICK LOG    /    M.   01",{70,149,490,186},"37152f")
    for j=0,10 do
        local y = 214+55*j
        page:line({38,y,517,y},"744454",2)
        page:text(string.format("%02d",j+1),99,y+27,"542d43",31)
        page:text("MEET NOW",309,y+26,"be163c",39)
    end
    for _,x in ipairs{15,545} do
        for y=32,859,36 do page:ellipse({x-7,y-7,x+7,y+7},"827285") end
    end
    maps.log = page:grain(412)
    local signs = {{"dept","PENTAGON   /   OPERATIONS",1380},{"war","WAR ROOM",740},
        {"badge","ACCESS",480},{"sec","SECURE   01",640},{"exit","EXIT",440}}
    for _,v in ipairs(signs) do
        local k,s,w = table.unpack(v)
        maps[k] = d.sign(s,w,132,"261d35","ffe6ac","b58d70"):grain(23)
    end
    return maps
end

local function terminal(m)
    m:box({0,0,-.029},{.592,.461,.05},PANEL,"metal")
    m:box({0,0,-.007},{.57,.436,.013},"544760","metal")
    m:box({0,-.194,-.034},{.049,.143,.054},"5d5770","metal")
    m:box({0,-.262,-.012},{.24,.018,.137},"514961","metal")
    m:box({.24,-.218,.001},{.015,.004,.003},"ff9f92","grain",1,-1)
    m:box({0,.017,-.067},{.29,.212,.033},"323142","metal")
    for j=0,8 do
        m:box({0,.061-j*.012,-.086},{.232,.006,.004},"110f1c","metal")
    end
    m:hang("sec",.143,.032,{0,-.073,-.085},true)
end

local function seat(m)
    m:box({0,.397,0},{.472,.082,.434},"4b2842","cloth")
    m:box({0,.659,-.244},{.437,.518,.062},"38213b","rib",1,0,nil,rx(-8))
    m:box({0,.669,-.241},{.47,.478,.084},"61344a","cloth",1,0,nil,rx(-8))
    m:tube({{0,.081,0},{0,.39,0}},.052,"676385","metal")
    for s=0,4 do
        m:at(O,ry(s*72),function()
            m:box({0,.064,.122},{.04,.035,.26},"4a4055","metal")
            m:ball({0,.03,.24},.033,PANEL,"grain",6)
        end)
    end
end

local function keyboard(m)
    m:box({.235,.761,.464},{.378,.021,.148},"242034","metal")
    for j=0,3 do
        for i=0,12 do
            if j~=0 or i<=4 or i>=10 then
                local space = j==0 and i==4
                m:box({.068+i*.027+(space and .067 or 0),.775,.414+j*.034},
                    {space and .157 or .023,.013,.029},(i==0 or i==12) and "88718f" or "ac9ca9","rib")
            end
        end
    end
    m:box({.006,.753,.46},{.136,.004,.209},"553452","cloth")
    m:ball({.005,.775,.456},{.038,.025,.062},"e5cabc","grain")
    m:box({.005,.799,.48},{.003,.001,.04},PANEL)
    m:ball({.005,.80,.475},{.005,.004,.012},"9a5371","rib")
    m:tube({{.013,.757,.509},{.017,.761,.603},{-.034,.757,.671},{-.041,.762,.785},{.03,.776,.97}},.0034,PANEL)
    for _,x in ipairs{.56,.72,.87} do
        m:box({x,.753,.99},{.11,.006,.156},"e4c195","grain",1,0,nil,ry(4))
    end
end

local depths,rows = {-1.46,-2.92,-4.38},{}
for i,z in ipairs(depths) do
    for _,x in ipairs{-3.21,-1.92,-.64,.64,1.92,3.21} do
        rows[#rows+1] = {x,z,i-1}
    end
end

--- Keep a clear sight line across the end station.
function ops.room(m)
    m:box({1.59,1.93,-.242},{.08,3.86,2.17},"7c6579","plaster")
    for _,z in ipairs{-1.266,.771} do
        m:box({1.537,1.92,z},{.034,3.84,.059},"46364d","metal")
    end
    m:box({0,2.66,-6.293},{20,9,.36},"554561","plaster")
    m:box({0,-.051,0},{18,.102,18},"43324d","elm")
    for _,x in ipairs{-5.02,5.02} do
        m:box({x,2.98,0},{.09,7,13},"766379","plaster")
        for z=-6,5 do m:box({x*.982,2.88,z},{.182,6,.064},"473553","metal") end
    end
    m:box({0,3.61,-6.079},{4.13,3.136,.142},"100f1e","metal")
    m:box({0,3.61,-6.036},{3.936,2.99,.066},"7a4c64","metal")
    for _,y in ipairs{1.958,5.255,5.98} do
        m:box({0,y,-6.01},{10,.102,.214},CHROME,"metal")
        m:box({0,y-.044,-5.898},{10,.016,.011},"fa567e","grain",1,-1)
    end
    m:hang("dept",3.39,.351,{0,5.624,-5.982},false,-1)
    for _,side in ipairs{-1,1} do
        for i=0,4 do
            local x = side*(2.24+i*.59)
            m:box({x,3.264,-6.018},{.48,5.28,.195},"322847","metal")
            m:box({x-.213,3.45,-5.896},{.027,4.73,.037},"b63967","grain",1,-1)
            for j=0,14 do
                m:box({x,1.663+.264*j,-5.903},{.278,.135,.078},"484260","rib")
                m:box({x+.009,1.663+.264*j,-5.86},{.067,.014,.019},j%4~=0 and "e67282" or "f7b576","grain",1,-1)
            end
        end
    end
    for i,z in ipairs(depths) do
        local h = i-1
        m:box({0,.476+h*.187,z},{8.6,.89,.658},"3f3658","metal")
        m:box({0,.935+h*.187,z},{8.62,.047,.74},"ae6c86","elm")
        m:box({0,.897+h*.187,z+.328},{8.58,.025,.021},"f85285","grain",1,-1)
        for _,y in ipairs{.235,.543} do
            m:box({0,y+h*.187,z+.339},{8.55,.021,.041},"211930")
        end
    end
    for _,row in ipairs(rows) do
        local x,z,h = table.unpack(row)
        m:at({x,1.227+h*.187,z-.058},terminal)
        m:box({x,.976+h*.187,z+.197},{.435,.027,.16},PANEL,"metal")
        m:box({x,.896+h*.187,z+.58},{.462,.314,.085},"231f35","cloth")
    end
    m:box({.203,.715,.731},{1.53,.07,.842},"845274","elm")
    m:box({.245,.658,1.099},{1.397,.052,.086},PANEL,"metal")
    m:box({.245,.682,1.155},{1.38,.009,.004},"d94c7c","grain",1,-1)
    for _,x in ipairs{-.365,.852} do m:box({x,.348,.76},{.132,.686,.62},PANEL,"metal") end
    m:at({.34,0,0},ry(-8),seat)
    m:at(b.MON,ry(180),terminal)
    keyboard(m)
end

function ops.paper(f)
    local u = ease(f,751,780)
    return vec(-.125,1.228-.267*u,.365-.154*u),ry(157)*rx(-61+54*u)*rz(4-12*u)
end

function ops.list_y(f)
    return .093-.206*ease(f,447,510)
end

local function draw_paper(m,f)
    local at,R = ops.paper(f)
    m:at(at,R,function()
        m:box({0,0,-.002},{.229,.352,.003},"f9dcae","grain")
        m:hang("log",.229,.352,O,false,-1)
        for j=0,10 do m:box({.016,.076-.018*j,-.004},{.112,.004,.001},"bb968b","grain") end
        m:box({0,.115,-.004},{.178,.023,.001},"cf9e87","grain")
    end)
end

local function pointer(m,x,y,scale)
    m:at({x,y,.003},function()
        for _,row in ipairs{{1,"2c1227",0},{.72,"fff9e5",.0003}} do
            local size,col,z = table.unpack(row)
            local pts = {}
            for i,q in ipairs{{0,0,0},{0,-46,0},{14,-35,0},{37,-35,0}} do
                pts[i] = vec(q)*scale*size+{.002*(1-size)*10,-.006*(1-size)*6,z}
            end
            m:quad(pts,col,"grain",nil,nil,-1)
            m:box({.019*scale*1000,-.04*scale*1000,z},{12*scale*size,26*scale,.00017},col,"grain",1,-1,nil,rz(26))
        end
    end)
end

local function damage(m)
    m:at({.55*550/1200,.55*402/1200,.0004},function()
        for i=0,10 do
            local a = i*32.72
            local r = .015+sin(i*11)*.005
            m:at(O,rz(a),function()
                m:box({0,r*.5,.0002},{.0008,r,.0002},"402635","grain",1,-1)
            end)
        end
        m:ball({0,0,.0003},{.012,.012,.0006},"56303e","grain",10,.75,-1)
        m:ball({.0002,.0003,.0009},{.0104,.0104,.0006},"fff1cb","grain",8,.75,-1)
        m:ball({-.0005,-.0005,.0014},{.0096,.0097,.0006},"0b0812","grain",9,.75,-1)
    end)
end

local function ad(m,f,w)
    m:hang("ad"..b.profile(f),w,w*.75,O,false,-1)
    if f>=1669 then
        m:at({0,-.264*w,.0007},function()
            if f<1706 and f%14<9 then m:box({-.352*w,0,0},{.007*w,.061*w,.0005},"301124","grain",1,-1) end
            for i,t in ipairs(b.KEYS) do
                if f>=t then
                    local r = .031*w*(1+.124*pulse(f,t,2))
                    m:ball({w*(i-4.5)*.091,0,0},{r,r,.0005},"2d1127","grain",12,.75,-1)
                end
            end
        end)
    end
end

--- Synchronize the wall and all monitors while the damaged one keeps its hole.
function ops.screens(m,f)
    m:at({0,3.61,-6},function() ad(m,f,3.84) end)
    for _,row in ipairs(rows) do
        local x,z,h = table.unpack(row)
        m:at({x,1.227+h*.187,z-.058},function() ad(m,f,.55) end)
    end
    m:at(b.MON,ry(180),function()
        ad(m,f,.55)
        if f<623 or f>=710 then
            damage(m)
            m:at({.252,.184,-.055},function()
                m:ball(O,{.016,.016,.003},"cba491","metal",8)
                m:ball({0,0,-.002},{.012,.012,.003},"100b19","grain",7)
            end)
        end
        if f<664 or f>=713 then
            local u,v = ease(f,637,641),ease(f,1660,1689)
            local x,y = .246+(1-u)*-.014,.178+(1-u)*-.019
            if f>=712 or f<623 then x,y=mix(.245,.068,v),mix(.178,-.143,v) end
            pointer(m,x,y,(f>=1650 and .00107 or .00065)*(1-.19*pulse(f,642,1.55)))
        end
    end)
    local shot = d.shot(f)
    if shot.id=="mouse" then m:box({-.01,.795,.483},{.022,.006,.033},"eec4ad","cloth") end
    if f<1550 then
        for _,key in ipairs(shot.visible) do if key=="G" then draw_paper(m,f) end end
    end
end

return ops
