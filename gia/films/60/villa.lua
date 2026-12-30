--- Where the chair went. A quiet street that ends at Barbara's villa, late in the day, with every blind shut.
--- We look along +Z. The sidewalk is at -X, which is on our right, and the road is at +X.
local draw = require("house.drawing")
local shops = require("house.street")
local street = require("street")
local box = shops.box
local villa = {CURB=.30, FAR=6.70, WALL=-2.75, FACE=11.0, MIDDLE=-.35}
local sides = {-1,1}
local STONE,ROAD,PLAIN,PAINT,STEEL = -13,-12,-11,64,65
local stucco,trim,slat = "efc98e","fbecd0","ffffff"

--- A row of slabs along the street, or across it.
local function slabs(m,x0,x1,z0,z1,seed)
    local random = rng(seed)
    local tones = {"c3b0a2","b9a698","cbb8a9","bfac9d"}
    local count,rows = math.floor((x1-x0)/.96+.5),math.floor((z1-z0)/.92+.5)
    local w,l = (x1-x0)/count,(z1-z0)/rows
    for i=0,count-1 do
        for j=0,rows-1 do
            box(m,x0+w*(i+.5),-.085+random:uniform(-.004,.004),z0+l*(j+.5),w-.012,.17,l-.012,random:choice(tones),"plaster",STONE)
        end
    end
end

--- A cypress, a clipped hedge and a loose bush.
local function cypress(m,x,z,h,seed)
    local random = rng(seed)
    m:tube({{x,0,z},{x,.6,z}},.07,"5b3b2b","elm",6,.5,PLAIN)
    m:lathe({x,.35,z},{{0,0,0},{.10,.30,.30},{h*.28,.44,.42},{h*.60,.36,.35},{h*.86,.18,.18},{h,0,0}},"41592f","grain",9,.8,PLAIN)
    for i=1,16 do
        local a,u = i*2.4,random:uniform(.10,.86)
        local r = .44*(1-math.abs(u-.32)*.9)
        m:ball({x+r*.80*cos(a),.35+h*u,z+r*.80*sin(a)},{random:uniform(.13,.20),random:uniform(.24,.38),random:uniform(.13,.20)},random:choice{"4d6936","3b5229","587640"},"grain",7,.8,PLAIN)
    end
end

local function hedge(m,x0,x1,z0,z1,h,seed)
    local random = rng(seed)
    box(m,(x0+x1)/2,h/2,(z0+z1)/2,x1-x0,h,z1-z0,"4c6636","grain",PLAIN)
    local long = math.max(x1-x0,z1-z0)
    for i=1,math.floor(long*3.2) do
        m:ball({random:uniform(x0,x1),h-.05+random:uniform(-.06,.08),random:uniform(z0,z1)},{random:uniform(.20,.32),random:uniform(.14,.22),random:uniform(.20,.32)},random:choice{"587640","4d6936","658349"},"grain",7,.8,PLAIN)
    end
end

--- A low garden wall along the street with a cap and square piers.
local function garden(m,x,z0,z1,seed)
    box(m,x,.42,(z0+z1)/2,.26,.84,z1-z0,"dcae7c","plaster",PLAIN)
    box(m,x,.87,(z0+z1)/2,.36,.07,z1-z0,trim,"plaster",PLAIN)
    for z=z0,z1+.01,3.4 do
        box(m,x,.56,z,.42,1.12,.42,"e4b988","plaster",PLAIN)
        box(m,x,1.15,z,.52,.08,.52,trim,"plaster",PLAIN)
    end
end

--- A window you can't see into. Both shutters are closed and the bar is down.
local function shut(m,x,y,w,h,i)
    box(m,x,y,-.03,w+.26,h+.26,.10,trim,"plaster",PLAIN)
    for _,s in ipairs(sides) do
        m:quad({{x+s*w/4+w/4,y-h/2,-.105},{x+s*w/4-w/4,y-h/2,-.105},{x+s*w/4-w/4,y+h/2,-.105},{x+s*w/4+w/4,y+h/2,-.105}},slat,"slats2",{1,1},nil,PLAIN)
    end
    box(m,x,y,-.112,.030,h,.022,"16352f","elm",PLAIN)
    box(m,x,y-.05,-.125,w*.86,.055,.022,"16352f","elm",PLAIN)
    box(m,x,y-h/2-.13,-.13,w+.42,.10,.26,trim,"plaster",PLAIN)
end

--- The house itself, facing us. Its middle is at x 0 and its front at z 0.
local function house(m)
    local w,h = 9.6,6.5
    box(m,0,h/2,3.0,w,h,6.0,stucco,"plaster",PLAIN)
    box(m,0,.30,-.05,w+.10,.60,.16,"cf9d6b","plaster",PLAIN)
    box(m,0,3.32,-.05,w+.06,.16,.16,trim,"plaster",PLAIN)
    box(m,0,h-.06,-.12,w+.30,.24,.34,trim,"plaster",PLAIN)
    for _,s in ipairs(sides) do
        for j=0,8 do box(m,s*(w/2-.17),.72+.70*j,-.045,j%2==0 and .44 or .32,.50,.10,trim,"plaster",PLAIN) end
    end
    local a,b,top = w/2+.55,.55,2.5
    local eave = h+.05
    m:quad({{a,eave,-b},{-a,eave,-b},{-a+2.9,eave+top,3.0},{a-2.9,eave+top,3.0}},"b4583a","rib",{14,5},nil,PLAIN)
    m:quad({{-a,eave,-b},{-a,eave,6.5},{-a+2.9,eave+top,3.0},{-a+2.9,eave+top,3.0}},"a04c32","rib",{10,5},nil,PLAIN)
    m:quad({{a,eave,6.5},{a,eave,-b},{a-2.9,eave+top,3.0},{a-2.9,eave+top,3.0}},"a04c32","rib",{10,5},nil,PLAIN)
    box(m,0,eave-.05,2.95,2*a,.10,7.1,"8a4630","elm",PLAIN)
    box(m,2.35,h+2.05,2.3,.62,1.9,.62,"d79c68","plaster",PLAIN)
    box(m,2.35,h+3.05,2.3,.80,.14,.80,trim,"plaster",PLAIN)
    for i,x in ipairs{-3.55,-1.80,0,1.80,3.55} do
        shut(m,x,4.86,1.02,1.86,i)
        if i~=3 then shut(m,x,1.86,1.02,2.00,i+5) end
    end
    box(m,0,1.42,-.05,1.70,2.84,.14,trim,"plaster",PLAIN)
    box(m,0,1.32,-.13,1.26,2.50,.08,"5a2f22","elm",PLAIN)
    for _,s in ipairs(sides) do
        for _,y in ipairs{.62,1.30,2.02} do box(m,s*.31,y,-.18,.46,.52,.04,"713d2b","elm",PLAIN) end
        m:ball({s*.07,1.25,-.23},.045,"d9a94a","metal",8,.6,PLAIN)
        m:lathe({s*1.18,2.05,-.30},{{0,.05,.05},{.06,.12,.12},{.34,.15,.15},{.40,.04,.04},{.44,0,0}},"ffe2a8","grain",8,.4,-14)
    end
    box(m,0,3.42,-.62,2.5,.14,1.15,trim,"plaster",PLAIN)
    for i=-6,6 do box(m,i*.19,3.90,-1.14,.035,.86,.035,"2a2f33","metal",PLAIN) end
    box(m,0,4.34,-1.14,2.45,.06,.07,"2a2f33","metal",PLAIN)
    for i=0,2 do box(m,0,.09+.14*i,-.75+.24*i,2.2-.24*i,.18,.90,"d8b48c","plaster",PLAIN) end
    local random = rng(77)
    for i=1,9 do
        m:at({random:uniform(-.62,.62),.47+.030*(i%4),-.40+random:uniform(-.10,.10)},ry(random:uniform(-70,70))*rx(90),function()
            m:tube({{0,-.17,0},{0,.17,0}},.040,random:choice{"efe6d2","e2d7bf","d8cdb6"},"cloth",8,.6,PLAIN)
        end)
    end
end

--- Letters in the name of whoever lives here.
local PAPER = {"fff8e8","f3e3c4","e9eef2","f7d9c6","dfe7ea","fff1cf"}

local function letter(m,at,rot,w,h,c,stamp)
    m:at(at,rot,function()
        m:box({0,0,0},{w,h,.006},c,"cloth",2,PAINT)
        m:tube({{-w*.48,h*.47,-.0045},{0,h*.05,-.0050},{w*.48,h*.47,-.0045}},.0016,"b8a88c","flat",4,.4,PAINT)
        m:box({w*.36,h*.30,-.0045},{w*.16,h*.26,.002},stamp,"flat",2,PAINT)
    end)
end

--- A big old box on a post. It says BARBARA to the street on both sides and hasn't been opened in a month.
villa.BOX = vec(-.33,0,-3.95)
function villa.mailbox(m)
    local w,h,l,y = .60,.30,.36,.96
    m:part("mailbox",function()
        m:lathe({0,0,0},{{0,.075,.075},{.05,.060,.060},{.08,.043,.043},{y,.040,.040}},"6b4630","elm",8,.5,PAINT)
        m:box({0,y+.012,0},{w*.86,.030,l*.92},"5a3a28","elm",2,PAINT)
        local rings = {}
        for _,z in ipairs{-l/2-.012,-l/2,l/2,l/2+.012} do
            local k,ring = math.abs(z)>l/2 and .965 or 1,{}
            for i=0,20 do
                local a = pi*i/20
                ring[i+1] = {w/2*k*cos(a),y+.03+h+.150*k*sin(a),z}
            end
            ring[#ring+1] = {-w/2*k,y+.03,z}
            ring[#ring+1] = {w/2*k,y+.03,z}
            rings[#rings+1] = ring
        end
        m:rings(rings,"2d6f77","metal",.5,PAINT,{2,2})
        for _,s in ipairs(sides) do
            local ring = {}
            for i=0,20 do local a = pi*i/20 ring[i+1] = {w/2*.93*cos(a),y+.035+h+.138*sin(a),s*(l/2+.013)} end
            m:tube(ring,.009,"b98a48","metal",6,.5,STEEL)
            m:at({0,y+.155,s*(l/2+.016)},ry(s==1 and 0 or 180),function()
                m:box({0,0,-.004},{.545,.172,.012},"b98a48","metal",2,STEEL)
                m:hang("nameplate",.525,.154,{0,0,.0035},false,PAINT)
            end)
        end
        m:tube({{w/2+.014,y+.12,.02},{w/2+.014,y+.42,.02}},.010,"b3261f","metal",6,.5,PAINT)
        m:box({w/2+.014,y+.395,-.045},{.010,.075,.125},"d33a2c","metal",2,PAINT)
        m:box({0,y+.345,-l/2-.018},{.500,.075,.016},"14292c","flat",1,PAINT)
        local random = rng(603)
        for i=1,17 do
            local x = -.225+.45*((i*7)%17)/16
            local out = random:uniform(.03,.15)
            letter(m,{x,y+.350+random:uniform(-.018,.055),-l/2-out},rx(random:uniform(-78,-28))*rz(random:uniform(-24,24)),random:uniform(.15,.23),random:uniform(.10,.14),random:choice(PAPER),random:choice{"c2452f","2f6f8f","6b8f3a"})
        end
        for i=1,3 do
            local x = -.17+.17*(i-1)
            m:tube({{x,y+.345,-l/2+.03},{x+.02,y+.390,-l/2-.12},{x+.03,y+.400,-l/2-.24}},{.034,.036,.034},({"efe6d2","e6dcc6","f4ecda"})[i],"cloth",9,.6,PAINT)
            m:tube({{x+.017,y+.384,-l/2-.10},{x+.020,y+.388,-l/2-.12}},.0375,"b3261f","flat",9,.6,PAINT)
        end
        for i=1,14 do
            local a,r = i*2.4,.18+.36*((i*5)%14)/14
            letter(m,{r*cos(a),.008+.004*(i%4),-.10+r*sin(a)},ry(random:uniform(0,360))*rx(90),random:uniform(.16,.24),random:uniform(.11,.15),random:choice(PAPER),random:choice{"c2452f","2f6f8f","6b8f3a"})
        end
        m:box({.27,.085,-.16},{.27,.17,.22},"c99a61","cloth",2,PAINT,nil,ry(24))
        m:box({.27,.085,-.16},{.274,.174,.045},"e4cf9f","cloth",2,PAINT,nil,ry(24))
    end)
end

--- A dented steel can, with or without its lid.
function villa.can(m,lid)
    m:part(lid and "can" or "opencan",function()
        m:lathe({0,0,0},{{0,0,0},{0,.225,.225},{.03,.235,.235},{.04,.225,.225},{.24,.243,.243},{.25,.252,.252},{.27,.252,.252},{.28,.245,.245},{.50,.262,.262},{.51,.271,.271},{.53,.271,.271},{.54,.264,.264},{.72,.276,.276},{.735,.288,.288},{.75,.276,.276},{.75,0,0}},"8f9aa0","metal",20,.5,STEEL)
        for i=0,11 do
            local a = i*pi/6
            m:tube({{.236*cos(a),.05,.236*sin(a)},{.276*cos(a),.71,.276*sin(a)}},.007,"7b868c","metal",5,.5,STEEL)
        end
        for _,s in ipairs(sides) do m:tube({{s*.262,.50,-.07},{s*.315,.47,-.05},{s*.315,.47,.05},{s*.262,.50,.07}},.011,"6e787e","metal",6,.5,STEEL) end
        if lid then
            m:lathe({0,.752,0},{{0,.292,.292},{.030,.292,.292},{.050,.240,.240},{.085,.10,.10},{.090,0,0}},"9aa5ab","metal",20,.5,STEEL)
            m:tube({{-.075,.835,0},{-.050,.880,0},{.050,.880,0},{.075,.835,0}},.012,"6e787e","metal",6,.5,STEEL)
        end
    end)
end

--- An evening sky on a board far behind everything, warm at the roofs and dusky blue at the top.
function villa.sky(m,z,s)
    m:quad({{95*s,-14,z},{-95*s,-14,z},{-95*s,62,z},{95*s,62,z}},"ffffff","dusk",{1,1},nil,-1)
end

function villa.maps(maps)
    local sky = draw.page(256,512,"f6c48c")
    local random = rng(6300)
    local rows = {{0,"6f86a8"},{.30,"93a0b4"},{.52,"d3b3a2"},{.68,"f3c08e"},{.80,"fbd3a0"},{1,"f7c792"}}
    for y=0,511 do
        local u = y/511
        for i=1,#rows-1 do
            local a,b = rows[i],rows[i+1]
            if u>=a[1] and u<=b[1] then
                local c = mix(col(a[2]),col(b[2]),(u-a[1])/(b[1]-a[1]))*255
                sky:line({0,y,256,y},string.format("%02x%02x%02x",math.floor(c[1]),math.floor(c[2]),math.floor(c[3])),1)
            end
        end
    end
    for i=1,26 do
        local x,y = random:uniform(-20,250),random:uniform(150,350)
        local w,h = random:uniform(16,60),random:uniform(2,6)
        local tone = random:choice{"f0b79a","f7cfa6","dba79a"}
        sky:ellipse({x,y,x+w,y+h},tone)
        sky:ellipse({x+w*.2,y-h*.6,x+w*.8,y+h*.7},tone)
    end
    maps.dusk = sky:grain(63,.02)
    local p = draw.page(1000,294,"fbeccb")
    p:rectangle({12,12,987,281},nil,"8a5a35",8)
    p:fit("BARBARA",{44,40,956,254},"2a1b45")
    maps.nameplate = p:grain(62,.03)
end

function villa.build(m)
    m:quad({{-30,-.115,30},{34,-.115,30},{34,-.115,-46},{-30,-.115,-46}},"8f9a5a","grain",{30,40},nil,PLAIN)
    villa.sky(m,72,1)
    villa.sky(m,-72,-1)
    m:quad({{villa.CURB,-.10,5.6},{villa.FAR,-.10,5.6},{villa.FAR,-.10,-46},{villa.CURB,-.10,-46}},"ffffff","setts",{3,26},nil,ROAD)
    slabs(m,villa.WALL+.05,villa.CURB-.18,-30,5.6,6101)
    slabs(m,villa.FAR+.18,villa.FAR+2.6,-30,5.6,6102)
    slabs(m,villa.WALL+.05,villa.FAR+2.6,5.6,8.0,6103)
    for j=-30,5 do
        box(m,villa.CURB-.09,-.046,j+.5,.20,.104,.988,"ecc9a2","plaster",STONE)
        box(m,villa.FAR+.09,-.046,j+.5,.20,.104,.988,"ecc9a2","plaster",STONE)
    end
    for i=0,6 do box(m,villa.CURB+.45+i*.98,-.046,5.60,.968,.104,.20,"ecc9a2","plaster",STONE) end
    garden(m,villa.WALL,-29,5.0,1)
    garden(m,villa.FAR+2.75,-29,5.0,2)
    hedge(m,villa.WALL-1.05,villa.WALL-.30,-29,4.6,1.75,611)
    hedge(m,villa.FAR+3.05,villa.FAR+3.90,-29,4.6,1.95,612)
    for _,v in ipairs{{-7.4,-1.55},{.85,9.8}} do
        local mid,wide = (v[1]+v[2])/2,v[2]-v[1]
        box(m,mid,.45,8.15,wide,.90,.28,"e2ae72","plaster",PLAIN)
        box(m,mid,.93,8.15,wide,.08,.38,trim,"plaster",PLAIN)
    end
    for _,x in ipairs{-1.75,1.05} do
        box(m,x,.95,8.15,.46,1.90,.46,"eab676","plaster",PLAIN)
        box(m,x,1.94,8.15,.58,.10,.58,trim,"plaster",PLAIN)
        m:ball({x,2.13,8.15},.17,trim,"plaster",12,.6,PLAIN)
    end
    for i=0,11 do
        local x = -1.47+.205*i
        m:tube({{x,.08,8.15},{x,1.34+.26*sin(pi*i/11),8.15},{x,1.42+.26*sin(pi*i/11),8.15}},{.015,.015,.002},"23282c","metal",5,.4,PLAIN)
    end
    for _,y in ipairs{.22,1.10} do box(m,-.35,y,8.15,2.34,.045,.035,"23282c","metal",PLAIN) end
    m:at({villa.MIDDLE,0,villa.FACE},function() house(m) end)
    hedge(m,-7.0,-1.95,8.7,9.3,1.25,613)
    hedge(m,1.30,8.6,8.7,9.3,1.35,614)
    for i,v in ipairs{{-6.1,10.2,6.4},{5.7,10.4,7.0},{-7.7,13,8.2},{7.6,13.6,7.6},{villa.WALL-.75,-9.6,5.0},{villa.WALL-.75,-14.8,5.8},{villa.WALL-.75,1.9,5.4},{villa.FAR+3.5,-6.2,5.6},{villa.FAR+3.5,-12.0,6.2},{villa.FAR+3.5,2.6,5.2},{villa.WALL-.75,-21,6.2},{villa.FAR+3.5,-19,5.8}} do
        cypress(m,v[1],v[2],v[3],620+i)
    end
    for _,z in ipairs{-7.3,-20} do m:at({villa.FAR+.62,0,z},street.lamp) end
    m:at({villa.WALL+.55,0,-17},street.lamp)
    local random = rng(6200)
    for i=-2,2 do
        m:at({2.0+8.03*i,0,-46},function() shops.building(m,(i+6)%9,random,true) end)
    end
    for i,v in ipairs{{villa.FAR-1.05,-11.5,"5f7f93",false},{villa.FAR-1.05,-24,"b98a5a",true}} do
        m:at({v[1],-.10,v[2]},ry(180),function() shops.car(m,{0,0,0},v[3],v[4]) end)
    end
    m:at(villa.BOX,villa.mailbox)
end

return villa
