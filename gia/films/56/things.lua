local d = require("house.drawing")
local apt = require("apartment")
local prop = {TIP=vec(0,-.065,.345),BASE=vec(-.078,.952,1.77),POT=vec(-.37,.685,-.114)}

--- Letter the hotel hanger and the phone's two speaker states.
function prop.maps()
    local card = d.page(640,690,"ffeab8")
    for _, row in ipairs{{14,6},{25,2}} do
        local inset,w = table.unpack(row)
        card:rectangle({inset,inset,640-inset,690-inset},nil,"a05c39",w)
    end
    for _,x in ipairs{218,269,320,371,422} do
        card:polygon({{x,58},{x+7,71},{x+23,73},{x+11,85},{x+14,101},{x,94},{x-14,101},{x-11,85},{x-23,73},{x-7,71}},"b17029")
    end
    card:fit("DO",{97,133,543,273},"722431",true)
    card:fit("NOT",{51,311,589,431},"722431",true)
    card:fit("DISTURB",{45,477,595,577},"722431",true)
    card:line({155,609,485,609},"a35b39",5)
    card:polygon({{292,610},{320,594},{348,610},{320,626}},"a35b39")
    local out = {hotel=card:grain(3)}
    for j=0,1 do
        local page = d.page(450,900,j == 0 and "0f3441" or "0b5149")
        page:fit("MARV",{21,34,429,138},"fff7d0")
        for i=-7,7 do
            local r = 16+(i*i*913%37)
            page:line({225+23*i,222-r,225+23*i,222+r},"69fbbc",10)
        end
        page:ellipse({135,326,315,506},j == 1 and "faf1cf" or "308c82")
        local colour = "0a5158"
        page:polygon({{170,398},{192,398},{221,375},{221,461},{192,438},{170,438}},colour)
        for _,rad in ipairs{24,42} do
            page:arc({210-rad,418-rad,210+rad,418+rad},-54,54,colour,8)
        end
        page:rounded_rectangle({119,690,331,790},50,"ef4338")
        page:arc({171,725,279,786},185,355,"fff9f5",14)
        out["marv"..j] = page:grain(2)
    end
    return out
end

function prop.phone(m, on)
    m:box({0,0,0},{.091,.18,.014},"161724","metal",4)
    m:box({0,.001,.006},{.089,.178,.005},"31394b","metal")
    m:box({.046,.023,0},{.003,.032,.006},"daa469","metal")
    m:box({-.024,.064,.009},{.032,.033,.006},"28303b","metal")
    for i=-1,1,2 do m:ball({-.024,.064+.007*i,.012},{.006,.006,.002},"081322","grain") end
    m:hang(on and "marv1" or "marv0",.085,.169,{0,.001,-.00745},true,-1)
end

--- Place the grip at the origin and the end of the spout at TIP.
function prop.enamel(m)
    m:tube({{0,-.224,0},{0,-.22,0},{0,-.082,0},{0,-.07,0}},{.093,.104,.101,.088},"219861","metal",18,.67)
    for _,row in ipairs{{-.22,.106,"0b503d"},{-.211,.106,"ffd65e"},{-.085,.103,"ffe19a"},{-.077,.1,"145541"}} do
        local h,r,c = table.unpack(row)
        m:tube({{0,h,0},{0,h+.006,0}},r,c,"metal",18,.64)
    end
    m:tube({{0,-.071,0},{0,-.067,0}},.064,"0d3240","grain",14)
    m:tube({{0,-.075,-.081},{0,-.028,-.083},{0,0,-.066},{0,0,.067},{0,-.023,.084},{0,-.079,.081}},.012,"1b754f","metal",10,.6)
    m:tube({{0,0,-.057},{0,0,.057}},.013,"ecc161","metal",10,.8)
    m:tube({{0,-.186,.071},{0,-.17,.127},{0,-.065,.321}},{.042,.033,.012},"33ae72","metal",12,.67)
    m:tube({{0,-.068,.312},{0,-.065,.339}},{.012,.029},"ffcd72","metal",12,.45,62)
    m:tube({{0,-.065,.337},prop.TIP},.029,"db9937","metal",12,.6,62)
    for j=0,7 do
        local t = j*2*pi/8
        m:ball({.019*cos(t),-.065+.019*sin(t),.345},{.0024,.0024,.0003},"5e3b2a","grain",5)
    end
    for s=-1,1,2 do
        m:at({s*.102,-.145,0},ry(90*s),function()
            for angle=0,300,60 do
                m:at(nil,rz(angle),function() m:ball({0,.02,0},{.009,.016,.002},"fff0af","grain",7,.3,64) end)
            end
            m:ball({0,0,.002},{.012,.012,.003},"ef9a30","grain",8,.3,64)
        end)
    end
end

function prop.can(m)
    m:part("can",prop.enamel)
end

local dark = {"317541","2c7f50","589935"}
local bright = {"92c53c","61ae3f","b2d854"}

--- Bend trapped leaves over the lip and down the outside of the pot.
function prop.frond(m, a, h, w, n, shade, drop, fold)
    n, shade, drop, fold = n or 8, shade or 0, drop or 0, fold or 0
    m:at({0,.212,0},ry(a),function()
        local function stem(r)
            local upright = vec(.009+w*(.26*r+.74*r*r),h*(2*r-r*r)-drop*r^4,.017*sin(r*3.14))
            if fold == 0 then return upright end
            local rim = vec(.009+.178*(1-(1-math.min(1,r/.91))^2.1),.123*sin(2.9*r)-.207*r^3,.01*sin(r*3.14))
            rim[1] = rim[1]-.041*ease(r,.62,.95)
            return mix(upright,rim,fold)
        end
        local pts = {}
        for i,t in ipairs(linspace(0,1,10)) do pts[i] = stem(t) end
        m:tube(pts,linspace(.004,.001,10),"8eb439","elm",5,.3,64)
        for j=0,n-1 do
            local t = .14+.81*j/n
            local reach = .074*(.49+.51*sin(t*3.3))*(1-.26*t)
            for s=-1,1,2 do
                local b = stem(t+.012*s)
                local delta = stem(t+.108)-b
                local tip = b+delta+{.009,-.008,s*reach}
                local v = (b+tip)*.5+{0,.009,0}
                local u = delta*.385
                m:quad({b,v-u,tip,v},dark[shade+1],"grain",{.42,.42},nil,64)
                m:quad({b,v+u,tip,v},bright[shade+1],"grain",{.42,.42},nil,64)
            end
        end
    end)
end

function prop.fern(m)
    m:tube({{0,0,0},{0,.014,0},{0,.185,0},{0,.211,0}},{.093,.103,.138,.138},"ce5c32","plaster",18,.48)
    local rings = {
        {.01,.102,"973929",.015},{.159,.136,"87392c",.014},{.174,.148,"eb7540",.047},
        {.211,.15,"ffaf59",.009},{.115,.127,"ffe092",.009},{.096,.123,"ffc55a",.006}
    }
    for _,row in ipairs(rings) do
        local h,rad,c,l = table.unpack(row)
        m:tube({{0,h,0},{0,h+l,0}},rad,c,"plaster",18,.44)
    end
    m:tube({{0,.219,0},{0,.222,0}},.134,"392329","grain",18)
    for j=0,15 do
        m:at(nil,ry(22.5*j),function()
            m:box({0,.072,.117},{.019,.019,.003},"ffce7d","plaster",4,0,nil,rz(45)*rx(8))
        end)
    end
    for i=0,10 do
        prop.frond(m,11+i*137.508,.116+.036*(i%5),.27-.015*i,9-i//4,i%3,i<4 and .16 or .052)
    end
end

function prop.plant(m, wind, trapped)
    m:part("fern",prop.fern)
    m:at({0,.22,0},rz(wind or 0),function()
        m:at({0,-.22,0},function()
            prop.frond(m,-72+13*(trapped or 0),.093,.23,8,2,.038,trapped)
            prop.frond(m,172,.273,.126,8,0,.01)
        end)
    end)
end

--- Solve an insert hand on its owner's skeleton with the wrist out of shot.
function prop.hand(m, key, target, direction, side, shape, point, palm)
    side, shape, point, palm = side or "R", shape or "pinch", point or "pinch", palm or {0,0,-1}
    local p = d.perform({x=0,y=.96,z=0,seat=0})
    local arm = d.touching(side,{0,0,0},{0,-1,0},direction,palm,shape,point)
    local wrist = target+arm.wrist
    arm.wrist = vec(-.21,1.28,.23)
    d.repose(p,{[side]=arm})
    m:at(wrist-p.P["wrist."..side],function() m:hands(key,p,side) end)
    return wrist
end

--- Slip the crook down behind the brass and let its weight pull it vertical.
function prop.hanger(m, t)
    local u = ease(t,1,16)
    local down = ease(t,16,24)
    local put = apt.KNOB+{.293*(1-u),.102-.127*down,.09*(1-u)-.027*ease(t,10,18)}
    local angle = -22*(1-u)+12*(u-down)+8*sin(.34*(t-24))*exp(-math.max(t-24,0)*.132)*down
    local R = rz(angle)
    m:at(put,R,function()
        m:box({0,-.153,0},{.182,.196,.004},"ffebbc","grain",3,64)
        m:hang("hotel",.182,.196,{0,-.153,.003},false,64)
        m:box({.066,.002,0},{.05,.119,.004},"ffebbc","grain",3,64)
        m:box({0,-.042,0},{.182,.028,.004},"ffebbc","grain",3,64)
        local function at(theta,r)
            return {r*cos(theta),.024+r*sin(theta),.0001}
        end
        local steps = linspace(-.32,3.56,16)
        for i=1,#steps-1 do
            local a,b = steps[i],steps[i+1]
            m:quad({at(a,.047),at(a,.081),at(b,.081),at(b,.047)},"ffebbc","grain",{.1,.23},nil,64)
        end
    end)
    if t < 39 then
        local away = ease(t,24,38)
        local grasp = put+R*{.077,-.047,.007}+{.34*away,.023*away,.056*away}
        local w = prop.hand(m,"M",grasp,{-1,.18,-.24})
        m:tube({w,w+{.09,-.02,.024},w+{.27,-.05,0}},{.034,.041,.046},"e3a672","grain",10,.72)
        m:tube({w+{.025,0,.007},w+{.082,-.015,.02},w+{.255,-.06,.006}},{.064,.073,.086},"faf1da","cloth",13,.63,64,{2,2})
        m:tube({w+{.028,0,.007},w+{.044,-.004,.011}},.068,"fff9eb","cloth",13,.66,64)
    end
end

--- Fold the belt and the two lines of stitching around the pot.
function prop.seat(m, t)
    for _,row in ipairs{{-.305,"693435"},{-.154,"ab4741"},{-.041,"b45242"}} do
        local y,c = table.unpack(row)
        m:box({0,y,0},{.411,y<-.1 and .145 or .077,.438},c,"cloth",3)
        for edge=-1,1,2 do m:tube({{-.203,y+edge*.061,.22},{.204,y+edge*.061,.22}},.006,"dda051","cloth",6) end
    end
    local slide = ease(t,-15,17)
    local release = ease(t,27,38)
    local bounce = pulse(t,19,3)
    prop.plant(m,11*pulse(t,39,5)-4*pulse(t,46,4),1-release)
    local hook = vec(.226,.002,-.026)
    local buckle = mix(vec(-.27,.30,.205),hook,slide)+{0,-.013*bounce,.079*sin(pi*slide)}
    local path = {
        vec(-.36,.429,-.233),vec(-.335,.344,.028),mix({-.32,.351,.077},{-.122,.194,.123},slide),
        mix({-.283,.313,.188},{-.041,.152,.172},slide),mix({-.274,.304,.213},{.111,.108,.176},slide),
        mix({-.275,.304,.213},{.153,.073,.125},slide),buckle
    }
    for i=1,#path-1 do
        local a,b = path[i],path[i+1]
        for _,row in ipairs{{0,.029,"1a182b"},{.023,.001,"b49177"},{-.023,.001,"8b7974"}} do
            local off,w,c = table.unpack(row)
            local e = vec(.43,.90,0)
            local n = vec(0,0,off ~= 0 and .001 or 0)
            m:quad({a+(off-w)*e+n,b+(off-w)*e+n,b+(off+w)*e+n,a+(off+w)*e+n},c,"cloth",{.5,1},nil,64)
        end
    end
    m:box(hook,{.063,.08,.06},"471f28","metal",3)
    m:box(hook+{0,.008,.031},{.043,.042,.01},"fa3927","metal",3,64)
    m:box(buckle+{0,.034,0},{.049,.041,.028},"c7b99e","metal")
    if t < 49 then
        local tip = mix(buckle+{.013,.046,.032},vec(.059,.141,.171),ease(t,18,26))
        tip = tip+{.061*release+.36*ease(t,38,48),.147*release,.026*release}
        local w = prop.hand(m,"G",tip,{-1,-.31,-.15},"R","pinch","pinch",{.18,-.7,-.81})
        m:tube({w,w+{.048,.006,.005},w+{.076,.014,.009}},{.031,.035,.036},"a76143","grain",10,.7)
        m:tube({w+{.046,.006,.005},w+{.104,.019,.011},w+{.35,.074,.028}},{.041,.052,.06},"f4eee8","grain",12,.68,64)
    end
end

return prop
