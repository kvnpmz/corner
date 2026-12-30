--- A quiet old street that runs away from us along +Z. Our sidewalk and the houses behind it are at -X, the road at +X.
local shops = require("house.street")
local box = shops.box
local street = {CURB=1.55, FAR=9.6, WALL=-4.9, CROSS={21,29}}
local sides = {-1,1}
local STONE,ROAD = -13,-12

--- Uneven slabs, wide enough for a chair, two agents and a parked coupe.
local function sidewalk(m,x0,x1)
    local random = rng(6001)
    local tones = {"cdab8b","c4a182","d3b394","c9a688"}
    local count = math.floor((x1-x0)/1.02+.5)
    local w = (x1-x0)/count
    for i=0,count-1 do
        for j=-9,58 do
            box(m,x0+w*(i+.5),-.085+random:uniform(-.004,.004),j*.92+(i%2)*.46,w-.012,.17,.908,random:choice(tones),"plaster",STONE)
        end
    end
end

local function curb(m,x,s)
    for j=-9,54 do box(m,x+s*.09,-.046,j,.20,.104,.988,"ecc9a2","plaster",STONE) end
end

local function lamp(m)
    m:lathe({0,0,0},{{0,.11,.11},{.12,.115,.115},{.50,.070,.070},{.62,.050,.050},{2.90,.036,.036},{2.98,.13,.13},{3.05,.12,.12}},"25323c","grain",9,.4,-11)
    m:lathe({0,3.02,0},{{0,.12,.12},{.48,.19,.19},{.50,0,0}},"ffe9b8","grain",8,.3,-14)
    m:lathe({0,3.52,0},{{0,.24,.24},{.06,.22,.22},{.24,.07,.07},{.30,0,0}},"25323c","grain",9,.3,-11)
end

--- A clipped tree in a wooden tub.
local function tree(m,seed)
    local random = rng(seed)
    m:lathe({0,0,0},{{0,.26,.26},{.42,.32,.32},{.45,.30,.30},{.45,0,0}},"7c4c31","elm",10,.4,-11)
    m:tube({{0,.4,0},{.02,1.0,.01},{0,1.6,0}},{.045,.040,.035},"5b3b2b","elm",7,.5,-11)
    for i=1,9 do
        local a,h = i*2.4,random:uniform(1.55,2.35)
        m:ball({.26*cos(a),h,.26*sin(a)},{random:uniform(.30,.42),random:uniform(.27,.36),random:uniform(.30,.42)},random:choice{"5f7d3f","6d8b47","4f6d37"},"grain",9,.8,-11)
    end
end

function street.build(m)
    for _,v in ipairs{{street.WALL,street.CURB-.05},{street.FAR+.15,street.FAR+3.2}} do
        m:quad({{v[1],-.02,58},{v[2],-.02,58},{v[2],-.02,-9},{v[1],-.02,-9}},"8a6a52","plaster",{4,40},nil,STONE)
    end
    m:quad({{street.CURB,-.10,56},{street.FAR,-.10,56},{street.FAR,-.10,-9},{street.CURB,-.10,-9}},"ffffff","setts",{4,30},nil,ROAD)
    for _,s in ipairs(sides) do
        local a,b = s*11,s*46
        m:quad({{math.min(a,b),-.11,street.CROSS[2]},{math.max(a,b),-.11,street.CROSS[2]},{math.max(a,b),-.11,street.CROSS[1]},{math.min(a,b),-.11,street.CROSS[1]}},"ffffff","setts",{18,4},nil,ROAD)
    end
    sidewalk(m,street.WALL,street.CURB-.08)
    curb(m,street.CURB-.10,0)
    sidewalk(m,street.FAR+.20,street.FAR+3.2)
    curb(m,street.FAR+.02,1)
    local random = rng(60)
    local near = {4,7,1,8,2,5}
    for i,z in ipairs{-5.2,2.85,10.9,33.3,41.35,49.4} do
        m:at({street.WALL,0,z},ry(90),function() shops.building(m,near[i],random,i>4) end)
    end
    local far = {3,0,6,8,2,7}
    for i,z in ipairs{-5.2,2.85,10.9,33.3,41.35,49.4} do
        m:at({street.FAR+3.2,0,z},ry(-90),function() shops.building(m,far[i],random,i>4) end)
    end
    for i=-2,2 do
        m:at({2.3+8.03*i,0,58},ry(180),function() shops.building(m,(i+5)%9,random,true) end)
    end
    for _,z in ipairs{8.6,31.0,44} do m:at({street.CURB-.55,0,z},lamp) m:at({street.FAR+.62,0,z+3},lamp) end
    for i,v in ipairs{{-4.25,8.2},{-4.25,12.6},{street.FAR+2.5,4.6},{street.FAR+2.5,13.8},{-4.25,-3.9}} do m:at({v[1],0,v[2]},function() tree(m,60+i) end) end
    for i,v in ipairs{{8.55,7.8,"b36844",false},{8.55,14.4,"d1ad78",true},{8.55,36,"345764",false},{2.55,38,"918258",false},{2.55,45,"46616a",true}} do
        m:at({v[1],-.10,v[2]},ry(i<4 and 0 or 180),function() shops.car(m,{0,0,0},v[3],v[4]) end)
    end
end

street.lamp = lamp
return street
